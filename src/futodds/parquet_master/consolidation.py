"""Deterministic, storage-agnostic dry-run planner for 2025-09-16..18.

This module never opens Drive, SQLite, checkpoints or MASTER_LOCK.  It only
validates supplied metadata snapshots and emits a machine-readable plan.
"""
from __future__ import annotations

import hashlib
import json
import re
import uuid
from datetime import datetime, timezone
from typing import Any, Mapping, Sequence

PLAN_SCHEMA = "FUTODDS_MASTER_CONSOLIDATION_PLAN_V1"
TARGET_DAYS = ("2025-09-16", "2025-09-17", "2025-09-18")
REQUIRED_ARTIFACT_FIELDS = (
    "logical_name", "physical_name", "drive_file_id", "drive_url",
    "logical_path", "size_bytes", "sha256", "rows", "schema_version",
    "schema", "layout", "semantics", "provenance", "role", "dependencies", "verification_status",
    "verification_evidence",
)
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
RUN_ID_RE = re.compile(r"^successor:[a-zA-Z0-9._-]+:[0-9a-f-]{36}$")
DRIVE_ID_RE = re.compile(r"^[a-zA-Z0-9_-]+$")
EXPECTED_MUTATIONS = (
    "stage-self-contained-manifests",
    "rebuild-artifact-commits",
    "compare-manifest-sqlite-checkpoint",
    "atomic-promote-staged-state",
)
EXPECTED_ROLLBACK_PLAN = (
    "verify-journal-tail",
    "restore-precondition-state-by-hash",
    "verify-rollback-hash",
)


class ConsolidationPlanError(ValueError):
    """The snapshot cannot safely produce an applicable plan."""


def canonical_bytes(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def sha256_json(value: Any) -> str:
    return hashlib.sha256(canonical_bytes(value)).hexdigest()


def _utc(value: str, field: str) -> datetime:
    if not isinstance(value, str) or not value.endswith("Z"):
        raise ConsolidationPlanError(f"{field} must be an RFC3339 UTC timestamp ending in Z")
    try:
        parsed = datetime.fromisoformat(value[:-1] + "+00:00")
    except ValueError as exc:
        raise ConsolidationPlanError(f"{field} is not a valid RFC3339 timestamp") from exc
    if parsed.tzinfo != timezone.utc:
        raise ConsolidationPlanError(f"{field} is not UTC")
    return parsed


def make_successor_run_id(holder: str, *, nonce: uuid.UUID | None = None) -> str:
    """Create an identifier; generation alone never authorises apply."""
    if not holder or not re.fullmatch(r"[a-zA-Z0-9._-]+", holder):
        raise ConsolidationPlanError("successor holder is empty or unsafe")
    return f"successor:{holder}:{nonce or uuid.uuid4()}"


def validate_successor_run_id(run_id: str, previous_run_id: str) -> None:
    if not isinstance(run_id, str) or not RUN_ID_RE.fullmatch(run_id):
        raise ConsolidationPlanError("successor_run_id is empty or malformed")
    if not previous_run_id or run_id == previous_run_id:
        raise ConsolidationPlanError("successor_run_id must be linked to and distinct from previous_run_id")


def _artifact_errors(artifact: Mapping[str, Any], day: str) -> list[str]:
    logical = artifact.get("logical_name", "<unnamed>")
    errors = [
        f"{day}:{logical}:missing:{field}"
        for field in REQUIRED_ARTIFACT_FIELDS
        if field not in artifact or artifact[field] in (None, "")
    ]
    digest = artifact.get("sha256")
    if digest and (not isinstance(digest, str) or not SHA256_RE.fullmatch(digest)):
        errors.append(f"{day}:{logical}:invalid:sha256")
    for field in ("logical_name", "physical_name", "logical_path", "schema_version", "role"):
        value = artifact.get(field)
        if not isinstance(value, str) or not value.strip():
            errors.append(f"{day}:{logical}:invalid:{field}")
    drive_file_id = artifact.get("drive_file_id")
    if not isinstance(drive_file_id, str) or not DRIVE_ID_RE.fullmatch(drive_file_id):
        errors.append(f"{day}:{logical}:invalid:drive_file_id")
    drive_url = artifact.get("drive_url")
    expected_url = (
        f"https://drive.google.com/file/d/{drive_file_id}/view"
        if isinstance(drive_file_id, str) else None
    )
    if not isinstance(drive_url, str) or drive_url != expected_url:
        errors.append(f"{day}:{logical}:invalid:drive_url")
    size_bytes = artifact.get("size_bytes")
    if (
        not isinstance(size_bytes, int)
        or isinstance(size_bytes, bool)
        or size_bytes <= 0
    ):
        errors.append(f"{day}:{logical}:invalid:size_bytes")
    rows = artifact.get("rows")
    if not isinstance(rows, int) or isinstance(rows, bool) or rows < 0:
        errors.append(f"{day}:{logical}:invalid:rows")
    if artifact.get("verification_status") != "VERIFIED":
        errors.append(f"{day}:{logical}:not-verified")
    evidence = artifact.get("verification_evidence")
    if not isinstance(evidence, Mapping):
        errors.append(f"{day}:{logical}:invalid:verification_evidence")
    else:
        if evidence.get("reference_reachable") is not True:
            errors.append(f"{day}:{logical}:reference-unreachable")
        if evidence.get("remote_readback") is not True:
            errors.append(f"{day}:{logical}:remote-readback-not-verified")
        if evidence.get("sha256_verified") != digest:
            errors.append(f"{day}:{logical}:verified-sha256-mismatch")
        if evidence.get("size_bytes_verified") != size_bytes:
            errors.append(f"{day}:{logical}:verified-size-mismatch")
        if evidence.get("rows_verified") != rows:
            errors.append(f"{day}:{logical}:verified-rows-mismatch")
        if not isinstance(evidence.get("method"), str) or not evidence.get("method"):
            errors.append(f"{day}:{logical}:verification-method-missing")
        try:
            _utc(evidence.get("verified_at_utc"), "verification_evidence.verified_at_utc")
        except ConsolidationPlanError as exc:
            errors.append(f"{day}:{logical}:{exc}")
    if not isinstance(artifact.get("schema"), Mapping) or not artifact.get("schema"):
        errors.append(f"{day}:{logical}:invalid:schema")
    dependencies = artifact.get("dependencies")
    if not isinstance(dependencies, list):
        errors.append(f"{day}:{logical}:invalid:dependencies")
    elif (
        any(not isinstance(item, str) or not item for item in dependencies)
        or len(set(dependencies)) != len(dependencies)
    ):
        errors.append(f"{day}:{logical}:invalid:dependencies")
    schema = artifact.get("schema")
    if isinstance(schema, Mapping):
        for field_name, descriptor in schema.items():
            if not isinstance(descriptor, Mapping):
                errors.append(f"{day}:{logical}:schema:{field_name}:descriptor-not-object")
                continue
            if not descriptor.get("type"):
                errors.append(f"{day}:{logical}:schema:{field_name}:missing-type")
            if not isinstance(descriptor.get("nullable"), bool):
                errors.append(f"{day}:{logical}:schema:{field_name}:missing-nullability")
            if str(descriptor.get("type", "")).lower().startswith("decimal"):
                precision = descriptor.get("precision")
                scale = descriptor.get("scale")
                if (
                    not isinstance(precision, int)
                    or isinstance(precision, bool)
                    or precision <= 0
                    or not isinstance(scale, int)
                    or isinstance(scale, bool)
                    or scale < 0
                    or scale > precision
                ):
                    errors.append(f"{day}:{logical}:schema:{field_name}:missing-decimal-precision")
    if not isinstance(artifact.get("layout"), Mapping) or not artifact.get("layout"):
        errors.append(f"{day}:{logical}:invalid:layout")
    if not isinstance(artifact.get("semantics"), Mapping) or not artifact.get("semantics"):
        errors.append(f"{day}:{logical}:invalid:semantics")
    if not isinstance(artifact.get("provenance"), Mapping) or not artifact.get("provenance"):
        errors.append(f"{day}:{logical}:invalid:provenance")
    return errors


def build_dry_run_plan(
    snapshot: Mapping[str, Any],
    *,
    as_of_utc: str,
    clock_skew_tolerance_seconds: int = 300,
) -> dict[str, Any]:
    """Return a deterministic no-write plan; incomplete evidence is BLOCKED."""
    as_of = _utc(as_of_utc, "as_of_utc")
    if clock_skew_tolerance_seconds < 0:
        raise ConsolidationPlanError("clock skew tolerance cannot be negative")
    validate_successor_run_id(
        str(snapshot.get("successor_run_id") or ""),
        str(snapshot.get("previous_run_id") or ""),
    )
    errors: list[str] = []
    days = snapshot.get("days")
    if not isinstance(days, Mapping):
        raise ConsolidationPlanError("days must be an object")
    errors.extend(f"unexpected-day:{day}" for day in sorted(set(days) - set(TARGET_DAYS)))
    errors.extend(f"missing-day:{day}" for day in sorted(set(TARGET_DAYS) - set(days)))

    normalized_days: list[dict[str, Any]] = []
    for day in TARGET_DAYS:
        record = days.get(day)
        if not isinstance(record, Mapping):
            continue
        artifacts = record.get("artifacts")
        if not isinstance(artifacts, Sequence) or isinstance(artifacts, (str, bytes)):
            errors.append(f"{day}:artifacts-not-array")
            artifacts = []
        if day == "2025-09-17" and len(artifacts) != 16:
            errors.append(f"{day}:expected-16-artifacts:actual-{len(artifacts)}")
        if not isinstance(record.get("source_tier"), str) or not record.get("source_tier"):
            errors.append(f"{day}:missing-source-tier")
        ordered = sorted(
            (dict(item) for item in artifacts if isinstance(item, Mapping)),
            key=lambda item: (str(item.get("logical_name")), str(item.get("drive_file_id"))),
        )
        if len(ordered) != len(artifacts):
            errors.append(f"{day}:non-object-artifact")
        seen: set[str] = set()
        for artifact in ordered:
            errors.extend(_artifact_errors(artifact, day))
            logical = str(artifact.get("logical_name"))
            evidence = artifact.get("verification_evidence")
            if isinstance(evidence, Mapping):
                try:
                    verified_at = _utc(
                        evidence.get("verified_at_utc"),
                        "verification_evidence.verified_at_utc",
                    )
                    if abs((verified_at - as_of).total_seconds()) > clock_skew_tolerance_seconds:
                        errors.append(f"clock-skew:{day}:{logical}:verification_evidence")
                except ConsolidationPlanError:
                    pass  # _artifact_errors emits the precise timestamp error.
            if logical in seen:
                errors.append(f"{day}:duplicate-logical-name:{logical}")
            seen.add(logical)
        normalized_days.append({
            "day": day,
            "source_tier": record.get("source_tier"),
            "artifacts": ordered,
        })

    times = snapshot.get("timestamps") or {}
    if not isinstance(times, Mapping):
        errors.append("timestamps-not-object")
        times = {}
    parsed_times: dict[str, str] = {}
    for name in ("payload_time", "drive_modified_time", "commit_time"):
        try:
            stamp = _utc(str(times.get(name) or ""), name)
            parsed_times[name] = stamp.isoformat().replace("+00:00", "Z")
            if abs((stamp - as_of).total_seconds()) > clock_skew_tolerance_seconds:
                errors.append(f"clock-skew:{name}")
        except ConsolidationPlanError as exc:
            errors.append(str(exc))

    preconditions = {
        "official_checkpoint_sha256": snapshot.get("official_checkpoint_sha256"),
        "official_sqlite_sha256": snapshot.get("official_sqlite_sha256"),
        "official_manifest_set_sha256": snapshot.get("official_manifest_set_sha256"),
        "previous_run_id": snapshot.get("previous_run_id"),
        "successor_run_id": snapshot.get("successor_run_id"),
        "pr16_approved_required": True,
        "authorised_vps_required": True,
        "valid_lock_required_at_apply": True,
    }
    for name in (
        "official_checkpoint_sha256",
        "official_sqlite_sha256",
        "official_manifest_set_sha256",
    ):
        if not isinstance(preconditions[name], str) or not SHA256_RE.fullmatch(preconditions[name]):
            errors.append(f"invalid-precondition:{name}")
    verdict = "PASS" if not errors else "BLOCKED"
    body = {
        "schema": PLAN_SCHEMA,
        "mode": "dry-run",
        "official_writes": False,
        "as_of_utc": as_of_utc,
        "clock_skew_tolerance_seconds": clock_skew_tolerance_seconds,
        "verdict": verdict,
        "errors": sorted(set(errors)),
        "expected": {"days": list(TARGET_DAYS), "artifacts_2025_09_17": 16},
        "actual": {"days": normalized_days, "timestamps": parsed_times},
        "preconditions": preconditions,
        "precondition_hash": sha256_json(preconditions),
        "mutations": [] if verdict != "PASS" else list(EXPECTED_MUTATIONS),
        "rollback_plan": list(EXPECTED_ROLLBACK_PLAN),
        "apply_enabled": False,
    }
    body["plan_sha256"] = sha256_json(body)
    return body


JOURNAL_GENESIS = "0" * 64
APPLY_REQUIRED_FLAGS = (
    "explicit_authorization",
    "authorised_vps",
    "pr16_approved",
    "valid_lock",
)


def _plan_semantic_errors(plan: Mapping[str, Any]) -> list[str]:
    """Revalidate plan meaning independently of its self-declared hash."""
    errors: list[str] = []
    if plan.get("expected") != {
        "days": list(TARGET_DAYS),
        "artifacts_2025_09_17": 16,
    }:
        errors.append("unexpected-plan-scope")
    if plan.get("mutations") != list(EXPECTED_MUTATIONS):
        errors.append("unexpected-mutation-plan")
    if plan.get("rollback_plan") != list(EXPECTED_ROLLBACK_PLAN):
        errors.append("unexpected-rollback-plan")

    tolerance = plan.get("clock_skew_tolerance_seconds")
    if not isinstance(tolerance, int) or isinstance(tolerance, bool) or tolerance < 0:
        errors.append("invalid-clock-skew-tolerance")
        tolerance = 0
    try:
        as_of = _utc(plan.get("as_of_utc"), "as_of_utc")
    except ConsolidationPlanError as exc:
        errors.append(str(exc))
        as_of = None

    actual = plan.get("actual")
    if not isinstance(actual, Mapping):
        return errors + ["actual-not-object"]
    days = actual.get("days")
    if not isinstance(days, list):
        errors.append("actual-days-not-array")
        days = []
    actual_day_names = [item.get("day") for item in days if isinstance(item, Mapping)]
    if len(actual_day_names) != len(days) or actual_day_names != list(TARGET_DAYS):
        errors.append("actual-day-sequence-mismatch")
    for day in days:
        if not isinstance(day, Mapping):
            continue
        day_name = str(day.get("day"))
        if not isinstance(day.get("source_tier"), str) or not day.get("source_tier"):
            errors.append(f"{day_name}:missing-source-tier")
        artifacts = day.get("artifacts")
        if not isinstance(artifacts, list):
            errors.append(f"{day_name}:artifacts-not-array")
            continue
        if day_name == "2025-09-17" and len(artifacts) != 16:
            errors.append(f"{day_name}:expected-16-artifacts:actual-{len(artifacts)}")
        names: set[str] = set()
        ordering: list[tuple[str, str]] = []
        for artifact in artifacts:
            if not isinstance(artifact, Mapping):
                errors.append(f"{day_name}:non-object-artifact")
                continue
            errors.extend(_artifact_errors(artifact, day_name))
            logical = str(artifact.get("logical_name"))
            evidence = artifact.get("verification_evidence")
            if isinstance(evidence, Mapping) and as_of is not None:
                try:
                    verified_at = _utc(
                        evidence.get("verified_at_utc"),
                        "verification_evidence.verified_at_utc",
                    )
                    if abs((verified_at - as_of).total_seconds()) > tolerance:
                        errors.append(
                            f"clock-skew:{day_name}:{logical}:verification_evidence"
                        )
                except ConsolidationPlanError:
                    pass  # _artifact_errors emits the precise timestamp error.
            if logical in names:
                errors.append(f"{day_name}:duplicate-logical-name:{logical}")
            names.add(logical)
            ordering.append((logical, str(artifact.get("drive_file_id"))))
        if ordering != sorted(ordering):
            errors.append(f"{day_name}:artifact-order-not-canonical")

    timestamps = actual.get("timestamps")
    if not isinstance(timestamps, Mapping):
        errors.append("actual-timestamps-not-object")
        timestamps = {}
    if set(timestamps) != {"payload_time", "drive_modified_time", "commit_time"}:
        errors.append("timestamp-set-mismatch")
    for name in ("payload_time", "drive_modified_time", "commit_time"):
        try:
            stamp = _utc(timestamps.get(name), name)
            if as_of is not None and abs((stamp - as_of).total_seconds()) > tolerance:
                errors.append(f"clock-skew:{name}")
        except ConsolidationPlanError as exc:
            errors.append(str(exc))

    preconditions = plan.get("preconditions")
    if isinstance(preconditions, Mapping):
        for name in (
            "official_checkpoint_sha256",
            "official_sqlite_sha256",
            "official_manifest_set_sha256",
        ):
            value = preconditions.get(name)
            if not isinstance(value, str) or not SHA256_RE.fullmatch(value):
                errors.append(f"invalid-precondition:{name}")
        for name in (
            "pr16_approved_required",
            "authorised_vps_required",
            "valid_lock_required_at_apply",
        ):
            if preconditions.get(name) is not True:
                errors.append(f"invalid-precondition:{name}")
        try:
            validate_successor_run_id(
                preconditions.get("successor_run_id"),
                preconditions.get("previous_run_id"),
            )
        except ConsolidationPlanError as exc:
            errors.append(str(exc))
    return errors


def validate_plan(
    plan: Mapping[str, Any],
    *,
    current_preconditions: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Independently re-hash a plan and optionally compare live preconditions.

    This function is read-only.  A PASS means only that the plan is internally
    consistent and still matches the supplied snapshot; it never grants write
    authority.
    """
    errors: list[str] = []
    if plan.get("schema") != PLAN_SCHEMA:
        errors.append("unsupported-plan-schema")
    if plan.get("mode") != "dry-run" or plan.get("official_writes") is not False:
        errors.append("plan-is-not-no-write-dry-run")
    if plan.get("apply_enabled") is not False:
        errors.append("dry-run-apply-enabled")
    errors.extend(_plan_semantic_errors(plan))
    unsigned = dict(plan)
    claimed_plan_hash = unsigned.pop("plan_sha256", None)
    if claimed_plan_hash != sha256_json(unsigned):
        errors.append("plan-hash-mismatch")
    preconditions = plan.get("preconditions")
    if not isinstance(preconditions, Mapping):
        errors.append("preconditions-not-object")
    else:
        if plan.get("precondition_hash") != sha256_json(preconditions):
            errors.append("precondition-hash-mismatch")
        if current_preconditions is not None:
            current_hash = sha256_json(dict(current_preconditions))
            if current_hash != plan.get("precondition_hash"):
                errors.append("current-preconditions-changed")
    if plan.get("verdict") != "PASS" or plan.get("errors"):
        errors.append("source-plan-not-pass")
    return {
        "schema": "FUTODDS_MASTER_CONSOLIDATION_PLAN_VALIDATION_V1",
        "verdict": "PASS" if not errors else "BLOCKED",
        "errors": sorted(set(errors)),
        "plan_sha256": claimed_plan_hash,
        "precondition_hash": plan.get("precondition_hash"),
        "official_writes": False,
    }


def authorize_apply(
    plan: Mapping[str, Any],
    *,
    current_preconditions: Mapping[str, Any],
    explicit_authorization: bool = False,
    authorised_vps: bool = False,
    pr16_approved: bool = False,
    valid_lock: bool = False,
    fencing_token: int | None = None,
) -> dict[str, Any]:
    """Evaluate apply gates without performing apply or touching a lock."""
    validation = validate_plan(plan, current_preconditions=current_preconditions)
    flags = {
        "explicit_authorization": explicit_authorization,
        "authorised_vps": authorised_vps,
        "pr16_approved": pr16_approved,
        "valid_lock": valid_lock,
    }
    errors = list(validation["errors"])
    errors.extend(f"missing-apply-gate:{name}" for name in APPLY_REQUIRED_FLAGS if flags[name] is not True)
    if not isinstance(fencing_token, int) or fencing_token <= 0:
        errors.append("missing-or-invalid-fencing-token")
    return {
        "schema": "FUTODDS_MASTER_CONSOLIDATION_APPLY_AUTH_V1",
        "verdict": "PASS" if not errors else "BLOCKED",
        "errors": sorted(set(errors)),
        "plan_sha256": plan.get("plan_sha256"),
        "precondition_hash": plan.get("precondition_hash"),
        "fencing_token": fencing_token,
        "gates": flags,
        "apply_performed": False,
    }


class AppendOnlyJournal:
    """In-memory hash-chain journal used by isolated executors and tests.

    Persistence backends must use create-only append semantics.  This class
    rejects mutation, reordering and conflicting retries before any backend is
    called.
    """

    def __init__(self, entries: Sequence[Mapping[str, Any]] | None = None) -> None:
        self._entries: list[dict[str, Any]] = []
        for entry in entries or ():
            self._append_existing(dict(entry))

    @property
    def entries(self) -> tuple[dict[str, Any], ...]:
        return tuple(dict(entry) for entry in self._entries)

    @property
    def tail_hash(self) -> str:
        return self._entries[-1]["entry_hash"] if self._entries else JOURNAL_GENESIS

    def _append_existing(self, entry: dict[str, Any]) -> None:
        expected_sequence = len(self._entries) + 1
        if entry.get("sequence") != expected_sequence:
            raise ConsolidationPlanError("journal sequence gap or reorder")
        if entry.get("previous_hash") != self.tail_hash:
            raise ConsolidationPlanError("journal previous_hash mismatch")
        unsigned = dict(entry)
        claimed = unsigned.pop("entry_hash", None)
        if claimed != sha256_json(unsigned):
            raise ConsolidationPlanError("journal entry hash mismatch")
        self._entries.append(entry)

    def append(
        self,
        *,
        event_id: str,
        event_type: str,
        payload: Mapping[str, Any],
        timestamp_utc: str,
        plan_sha256: str,
        precondition_hash: str,
        fencing_token: int,
    ) -> dict[str, Any]:
        _utc(timestamp_utc, "journal.timestamp_utc")
        if not event_id or not event_type:
            raise ConsolidationPlanError("journal event id/type is empty")
        if not SHA256_RE.fullmatch(str(plan_sha256)) or not SHA256_RE.fullmatch(str(precondition_hash)):
            raise ConsolidationPlanError("journal plan/precondition hash is invalid")
        if not isinstance(fencing_token, int) or fencing_token <= 0:
            raise ConsolidationPlanError("journal fencing token is invalid")
        for existing in self._entries:
            if existing["event_id"] == event_id:
                candidate = dict(existing)
                candidate.pop("sequence")
                candidate.pop("previous_hash")
                candidate.pop("entry_hash")
                desired = {
                    "event_id": event_id,
                    "event_type": event_type,
                    "timestamp_utc": timestamp_utc,
                    "plan_sha256": plan_sha256,
                    "precondition_hash": precondition_hash,
                    "fencing_token": fencing_token,
                    "payload": dict(payload),
                }
                if candidate != desired:
                    raise ConsolidationPlanError("conflicting retry for existing journal event_id")
                return dict(existing)
        entry = {
            "sequence": len(self._entries) + 1,
            "event_id": event_id,
            "event_type": event_type,
            "timestamp_utc": timestamp_utc,
            "plan_sha256": plan_sha256,
            "precondition_hash": precondition_hash,
            "fencing_token": fencing_token,
            "previous_hash": self.tail_hash,
            "payload": dict(payload),
        }
        entry["entry_hash"] = sha256_json(entry)
        self._entries.append(entry)
        return dict(entry)

    def verify(self) -> dict[str, Any]:
        try:
            AppendOnlyJournal(self._entries)
        except ConsolidationPlanError as exc:
            return {"verdict": "FAIL", "error": str(exc), "entries": len(self._entries)}
        return {"verdict": "PASS", "tail_hash": self.tail_hash, "entries": len(self._entries)}


def schema_contract(artifact: Mapping[str, Any]) -> dict[str, Any]:
    """Return the structural contract used for cross-day compatibility."""
    return {
        "schema_version": artifact.get("schema_version"),
        "schema": artifact.get("schema"),
        "layout": artifact.get("layout"),
        "semantics": artifact.get("semantics"),
        "role": artifact.get("role"),
    }


def verify_schema_compatibility(plan: Mapping[str, Any]) -> dict[str, Any]:
    """Compare same logical products across days, including semantic metadata."""
    validation = validate_plan(plan)
    errors = list(validation["errors"])
    contracts: dict[str, tuple[str, str]] = {}
    checked = 0
    for day in (plan.get("actual") or {}).get("days") or []:
        day_name = str(day.get("day"))
        for artifact in day.get("artifacts") or []:
            logical = str(artifact.get("logical_name"))
            contract_hash = sha256_json(schema_contract(artifact))
            checked += 1
            previous = contracts.get(logical)
            if previous and previous[0] != contract_hash:
                errors.append(
                    f"schema-incompatible:{logical}:{previous[1]}:{day_name}"
                )
            else:
                contracts[logical] = (contract_hash, day_name)
    return {
        "schema": "FUTODDS_MASTER_SCHEMA_COMPATIBILITY_V1",
        "verdict": "PASS" if not errors else "BLOCKED",
        "errors": sorted(set(errors)),
        "artifacts_checked": checked,
        "logical_contracts": {
            name: {"contract_sha256": value[0], "first_day": value[1]}
            for name, value in sorted(contracts.items())
        },
        "official_writes": False,
    }


def build_self_contained_manifests(plan: Mapping[str, Any]) -> dict[str, Any]:
    """Rebuild day manifests and artifact_commits from verified plan evidence."""
    compatibility = verify_schema_compatibility(plan)
    if compatibility["verdict"] != "PASS":
        return {
            "schema": "FUTODDS_MASTER_REBUILT_MANIFEST_SET_V1",
            "verdict": "BLOCKED",
            "errors": compatibility["errors"],
            "manifests": [],
            "artifact_commits": [],
            "official_writes": False,
        }
    manifests: list[dict[str, Any]] = []
    commits: list[dict[str, Any]] = []
    predecessor: str | None = None
    for day in (plan.get("actual") or {}).get("days") or []:
        artifacts = []
        for artifact in day.get("artifacts") or []:
            record = {
                key: artifact[key]
                for key in REQUIRED_ARTIFACT_FIELDS
            }
            record["schema_contract_sha256"] = sha256_json(schema_contract(artifact))
            record["artifact_sha256"] = sha256_json(record)
            artifacts.append(record)
            commit_payload = {
                "day": day["day"],
                "logical_name": record["logical_name"],
                "artifact_sha256": record["artifact_sha256"],
                "source_sha256": record["sha256"],
                "provenance": record["provenance"],
                "dependencies": record["dependencies"],
                "previous_artifact_commit": predecessor,
                "plan_sha256": plan["plan_sha256"],
            }
            commit_id = sha256_json(commit_payload)
            commits.append({"artifact_commit_id": commit_id, **commit_payload})
            predecessor = commit_id
        manifest_body = {
            "schema": "FUTODDS_MASTER_SELF_CONTAINED_DAY_MANIFEST_V1",
            "day": day["day"],
            "source_tier": day.get("source_tier"),
            "plan_sha256": plan["plan_sha256"],
            "precondition_hash": plan["precondition_hash"],
            "artifacts": artifacts,
        }
        manifest_body["manifest_sha256"] = sha256_json(manifest_body)
        manifests.append(manifest_body)
    result = {
        "schema": "FUTODDS_MASTER_REBUILT_MANIFEST_SET_V1",
        "verdict": "PASS",
        "errors": [],
        "manifests": manifests,
        "artifact_commits": commits,
        "official_writes": False,
    }
    result["manifest_set_sha256"] = sha256_json(result)
    return result


def compare_manifest_sqlite_checkpoint(
    rebuilt: Mapping[str, Any],
    *,
    sqlite_artifact_commits: Sequence[Mapping[str, Any]],
    checkpoint_days: Sequence[str],
) -> dict[str, Any]:
    """Independent value comparison; no source is trusted as authoritative."""
    errors: list[str] = []
    expected_commits = {
        item.get("artifact_commit_id"): item
        for item in rebuilt.get("artifact_commits") or []
    }
    actual_commits = {
        item.get("artifact_commit_id"): dict(item)
        for item in sqlite_artifact_commits
    }
    if expected_commits != actual_commits:
        missing = sorted(set(expected_commits) - set(actual_commits))
        extra = sorted(set(actual_commits) - set(expected_commits))
        changed = sorted(
            key for key in set(expected_commits) & set(actual_commits)
            if expected_commits[key] != actual_commits[key]
        )
        errors.extend(f"sqlite-missing:{key}" for key in missing)
        errors.extend(f"sqlite-extra:{key}" for key in extra)
        errors.extend(f"sqlite-mismatch:{key}" for key in changed)
    manifest_days = [item.get("day") for item in rebuilt.get("manifests") or []]
    if list(checkpoint_days) != manifest_days:
        errors.append("checkpoint-day-sequence-mismatch")
    return {
        "schema": "FUTODDS_MASTER_THREE_WAY_RECONCILIATION_V1",
        "verdict": "PASS" if not errors else "BLOCKED",
        "errors": errors,
        "manifest_days": manifest_days,
        "checkpoint_days": list(checkpoint_days),
        "artifact_commits_expected": len(expected_commits),
        "artifact_commits_actual": len(actual_commits),
        "official_writes": False,
    }
