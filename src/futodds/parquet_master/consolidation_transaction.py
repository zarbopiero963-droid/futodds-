"""Isolated transactional executor for consolidation tests and VPS preparation.

The backend is intentionally in-memory and refuses official mode. It models
create-only staging, CAS/fencing, atomic commit, rollback and recovery without
opening Drive, SQLite, checkpoints or MASTER_LOCK.
"""
from __future__ import annotations
from copy import deepcopy
from dataclasses import dataclass
from typing import Any, Mapping

from futodds.parquet_master.consolidation import (
    AppendOnlyJournal, ConsolidationPlanError, authorize_apply,
    build_self_contained_manifests, sha256_json,
)


class TransactionConflict(ConsolidationPlanError):
    """CAS, fencing or create-only conflict."""


@dataclass(frozen=True)
class VersionedValue:
    value: dict[str, Any]
    etag: str


class InMemoryTransactionalBackend:
    """Deterministic isolated backend with create-only objects and atomic CAS."""

    def __init__(self, initial_state: Mapping[str, Any], *, official: bool = False, etag: int = 1) -> None:
        if official:
            raise ConsolidationPlanError("isolated transaction backend refuses official mode")
        self._state = deepcopy(dict(initial_state))
        self._etag = int(etag)
        self._objects: dict[str, dict[str, Any]] = {}
        self._journal: list[dict[str, Any]] = []

    def read_state(self) -> VersionedValue:
        return VersionedValue(deepcopy(self._state), str(self._etag))

    def create_only(self, name: str, payload: Mapping[str, Any]) -> dict[str, Any]:
        candidate = deepcopy(dict(payload))
        if name in self._objects:
            if self._objects[name] != candidate:
                raise TransactionConflict(f"create-only conflict: {name}")
            return deepcopy(self._objects[name])
        self._objects[name] = candidate
        return deepcopy(candidate)

    def read_object(self, name: str) -> dict[str, Any] | None:
        value = self._objects.get(name)
        return deepcopy(value) if value is not None else None

    def append_journal(self, entry: Mapping[str, Any]) -> None:
        candidate = deepcopy(dict(entry))
        if self._journal and candidate.get("sequence") <= self._journal[-1].get("sequence", 0):
            if candidate in self._journal:
                return
            raise TransactionConflict("journal sequence is not append-only")
        self._journal.append(candidate)

    def read_journal(self) -> tuple[dict[str, Any], ...]:
        return tuple(deepcopy(self._journal))

    def cas_state(self, *, expected_etag: str, fencing_token: int, value: Mapping[str, Any]) -> VersionedValue:
        if expected_etag != str(self._etag):
            raise TransactionConflict(f"CAS mismatch: expected {expected_etag}, actual {self._etag}")
        if not isinstance(fencing_token, int) or fencing_token <= 0:
            raise TransactionConflict("invalid fencing token")
        current_fence = int(self._state.get("fencing_token") or 0)
        if fencing_token < current_fence:
            raise TransactionConflict(f"stale fencing token: writer {fencing_token}, current {current_fence}")
        self._state = deepcopy(dict(value))
        self._state["fencing_token"] = fencing_token
        self._etag += 1
        return self.read_state()


class IsolatedConsolidationTransaction:
    """Crash-resumable transaction state machine over an isolated backend."""

    def __init__(self, *, plan: Mapping[str, Any], backend: InMemoryTransactionalBackend,
                 fencing_token: int, timestamp_utc: str) -> None:
        self.plan = deepcopy(dict(plan))
        self.backend = backend
        self.fencing_token = fencing_token
        self.timestamp_utc = timestamp_utc
        self.journal = AppendOnlyJournal(backend.read_journal())
        self.stage_name = f"CONSOLIDATION_STAGE__{plan.get('plan_sha256')}.json"
        self.rollback_name = f"CONSOLIDATION_ROLLBACK__{plan.get('plan_sha256')}.json"

    def _record(self, event_id: str, event_type: str, payload: Mapping[str, Any]) -> dict[str, Any]:
        entry = self.journal.append(
            event_id=event_id, event_type=event_type, payload=payload,
            timestamp_utc=self.timestamp_utc,
            plan_sha256=str(self.plan.get("plan_sha256")),
            precondition_hash=str(self.plan.get("precondition_hash")),
            fencing_token=self.fencing_token,
        )
        self.backend.append_journal(entry)
        return entry

    def stage(self, *, current_preconditions: Mapping[str, Any]) -> dict[str, Any]:
        gate = authorize_apply(
            self.plan, current_preconditions=current_preconditions,
            explicit_authorization=True, authorised_vps=True, pr16_approved=True,
            valid_lock=True, fencing_token=self.fencing_token,
        )
        if gate["verdict"] != "PASS":
            raise TransactionConflict("stage refused: " + ",".join(gate["errors"]))
        rebuilt = build_self_contained_manifests(self.plan)
        if rebuilt["verdict"] != "PASS":
            raise TransactionConflict("stage refused: rebuilt manifests are not PASS")
        before = self.backend.read_state()
        payload = {
            "schema": "FUTODDS_MASTER_CONSOLIDATION_STAGE_V1",
            "plan_sha256": self.plan["plan_sha256"],
            "precondition_hash": self.plan["precondition_hash"],
            "before_state": before.value,
            "before_state_sha256": sha256_json(before.value),
            "before_etag": before.etag,
            "rebuilt": rebuilt,
            "fencing_token": self.fencing_token,
        }
        payload["stage_sha256"] = sha256_json(payload)
        stored = self.backend.create_only(self.stage_name, payload)
        self._record(
            f"{self.plan['plan_sha256']}:stage", "STAGED",
            {"stage_sha256": stored["stage_sha256"], "before_etag": before.etag},
        )
        return stored

    def commit(self) -> dict[str, Any]:
        staged = self.backend.read_object(self.stage_name)
        if not staged:
            raise TransactionConflict("commit requires an existing stage")
        unsigned_stage = {key: value for key, value in staged.items() if key != "stage_sha256"}
        if staged.get("stage_sha256") != sha256_json(unsigned_stage):
            raise TransactionConflict("stage hash mismatch")
        if staged.get("plan_sha256") != self.plan.get("plan_sha256"):
            raise TransactionConflict("stage belongs to another plan")
        current = self.backend.read_state()
        target = {
            "manifests": staged["rebuilt"]["manifests"],
            "artifact_commits": staged["rebuilt"]["artifact_commits"],
            "plan_sha256": self.plan["plan_sha256"],
            "precondition_hash": self.plan["precondition_hash"],
            "status": "CONSOLIDATED",
        }
        target_with_fence = {**target, "fencing_token": self.fencing_token}
        if current.etag != staged.get("before_etag"):
            if current.value == target_with_fence:
                return {"status": "ALREADY_COMMITTED", "etag": current.etag}
            raise TransactionConflict("commit CAS precondition changed")
        committed = self.backend.cas_state(
            expected_etag=current.etag, fencing_token=self.fencing_token, value=target,
        )
        rollback = {
            "schema": "FUTODDS_MASTER_CONSOLIDATION_ROLLBACK_V1",
            "plan_sha256": self.plan["plan_sha256"],
            "before_state": staged["before_state"],
            "before_state_sha256": staged["before_state_sha256"],
            "committed_etag": committed.etag,
            "committed_state_sha256": sha256_json(committed.value),
            "fencing_token": self.fencing_token,
        }
        rollback["rollback_sha256"] = sha256_json(rollback)
        self.backend.create_only(self.rollback_name, rollback)
        self._record(
            f"{self.plan['plan_sha256']}:commit", "COMMITTED",
            {"etag": committed.etag, "state_sha256": rollback["committed_state_sha256"],
             "rollback_sha256": rollback["rollback_sha256"]},
        )
        return {"status": "COMMITTED", "etag": committed.etag}

    def rollback(self) -> dict[str, Any]:
        receipt = self.backend.read_object(self.rollback_name)
        if not receipt:
            raise TransactionConflict("rollback receipt is missing")
        unsigned = {key: value for key, value in receipt.items() if key != "rollback_sha256"}
        if receipt.get("rollback_sha256") != sha256_json(unsigned):
            raise TransactionConflict("rollback receipt hash mismatch")
        current = self.backend.read_state()
        if sha256_json(current.value) != receipt.get("committed_state_sha256"):
            restored_shape = {**receipt["before_state"], "fencing_token": self.fencing_token}
            if current.value == restored_shape:
                return {"status": "ALREADY_ROLLED_BACK", "etag": current.etag}
            raise TransactionConflict("rollback current state hash mismatch")
        restored = self.backend.cas_state(
            expected_etag=current.etag, fencing_token=self.fencing_token,
            value=receipt["before_state"],
        )
        expected = {**receipt["before_state"], "fencing_token": self.fencing_token}
        if restored.value != expected:
            raise TransactionConflict("rollback verification failed")
        self._record(
            f"{self.plan['plan_sha256']}:rollback", "ROLLED_BACK",
            {"etag": restored.etag, "restored_sha256": sha256_json(restored.value)},
        )
        return {"status": "ROLLED_BACK", "etag": restored.etag}

    def recover(self) -> dict[str, Any]:
        stage = self.backend.read_object(self.stage_name)
        receipt = self.backend.read_object(self.rollback_name)
        events = [entry.get("event_type") for entry in self.backend.read_journal()]
        current = self.backend.read_state()
        if receipt and "COMMITTED" in events:
            if sha256_json(current.value) == receipt.get("committed_state_sha256"):
                return {"status": "COMMITTED", "next_action": "rollback-or-finish"}
            expected = {**receipt["before_state"], "fencing_token": self.fencing_token}
            if current.value == expected:
                return {"status": "ROLLED_BACK", "next_action": "none"}
            return {"status": "BLOCKED", "next_action": "manual-investigation"}
        if stage:
            return {"status": "STAGED", "next_action": "commit"}
        return {"status": "NEW", "next_action": "stage"}
