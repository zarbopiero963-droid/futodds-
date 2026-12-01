"""Crash-safe filesystem backend for an explicitly isolated VPS workspace.

This backend never discovers or opens official MASTER paths.  The caller must
create a dedicated empty root; the backend creates an isolation marker and
persists state, create-only receipts and a hash-chain journal beneath it.
"""
from __future__ import annotations

import json
import os
from copy import deepcopy
from pathlib import Path
from typing import Any, Mapping

from futodds.parquet_master.consolidation import ConsolidationPlanError
from futodds.parquet_master.consolidation_transaction import (
    TransactionConflict,
    VersionedValue,
)

MARKER = ".FUTODDS_CONSOLIDATION_ISOLATED_V1.json"
STATE = "STATE.json"
OBJECTS = "objects"
JOURNAL = "JOURNAL.jsonl"
MUTEX = ".transaction-mutex"


def _canonical(value: Any) -> bytes:
    return (
        json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
        + "\n"
    ).encode("utf-8")


def _atomic_write(path: Path, payload: Mapping[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + f".tmp-{os.getpid()}")
    with temporary.open("xb") as handle:
        handle.write(_canonical(payload))
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(temporary, path)
    if os.name != "nt":
        descriptor = os.open(path.parent, os.O_RDONLY)
        try:
            os.fsync(descriptor)
        finally:
            os.close(descriptor)


def _read_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise TransactionConflict(f"unreadable persistent object: {path.name}") from exc
    if not isinstance(value, dict):
        raise TransactionConflict(f"persistent object is not a JSON object: {path.name}")
    return value


class PersistentIsolatedBackend:
    """Filesystem implementation of the isolated transactional backend API."""

    def __init__(
        self,
        root: str | Path,
        *,
        initial_state: Mapping[str, Any] | None = None,
        create: bool = False,
        official: bool = False,
    ) -> None:
        if official:
            raise ConsolidationPlanError("persistent isolated backend refuses official mode")
        self.root = Path(root).resolve()
        self.marker = self.root / MARKER
        self.state_path = self.root / STATE
        self.objects_path = self.root / OBJECTS
        self.journal_path = self.root / JOURNAL
        self.mutex_path = self.root / MUTEX
        if create:
            self._create(initial_state)
        self._verify_marker()
        if not self.state_path.is_file():
            raise TransactionConflict("isolated persistent state is missing")

    def _create(self, initial_state: Mapping[str, Any] | None) -> None:
        self.root.mkdir(parents=True, exist_ok=True)
        existing = [item for item in self.root.iterdir() if item.name != MARKER]
        if not self.marker.exists() and existing:
            raise TransactionConflict("refusing to initialise a non-empty unmarked directory")
        marker = {
            "schema": "FUTODDS_CONSOLIDATION_ISOLATED_WORKSPACE_V1",
            "official": False,
        }
        if self.marker.exists():
            if _read_json(self.marker) != marker:
                raise TransactionConflict("isolation marker mismatch")
        else:
            _atomic_write(self.marker, marker)
        self.objects_path.mkdir(exist_ok=True)
        if not self.state_path.exists():
            envelope = {"etag": 1, "value": deepcopy(dict(initial_state or {}))}
            _atomic_write(self.state_path, envelope)
        elif initial_state is not None:
            current = _read_json(self.state_path)
            if current.get("value") != dict(initial_state):
                raise TransactionConflict("initial state conflicts with existing workspace")

    def _verify_marker(self) -> None:
        marker = _read_json(self.marker)
        if (
            marker.get("schema") != "FUTODDS_CONSOLIDATION_ISOLATED_WORKSPACE_V1"
            or marker.get("official") is not False
        ):
            raise TransactionConflict("workspace is not explicitly isolated")

    def _acquire_mutex(self) -> None:
        try:
            self.mutex_path.mkdir()
        except FileExistsError as exc:
            raise TransactionConflict("persistent transaction mutex is already held") from exc

    def _release_mutex(self) -> None:
        try:
            self.mutex_path.rmdir()
        except OSError as exc:
            raise TransactionConflict("cannot release persistent transaction mutex") from exc

    def read_state(self) -> VersionedValue:
        envelope = _read_json(self.state_path)
        etag = envelope.get("etag")
        value = envelope.get("value")
        if not isinstance(etag, int) or etag < 1 or not isinstance(value, dict):
            raise TransactionConflict("invalid persistent state envelope")
        return VersionedValue(deepcopy(value), str(etag))

    def _safe_object_path(self, name: str) -> Path:
        if not name or Path(name).name != name or name in {".", ".."}:
            raise TransactionConflict("unsafe persistent object name")
        return self.objects_path / name

    def create_only(self, name: str, payload: Mapping[str, Any]) -> dict[str, Any]:
        path = self._safe_object_path(name)
        candidate = deepcopy(dict(payload))
        if path.exists():
            existing = _read_json(path)
            if existing != candidate:
                raise TransactionConflict(f"create-only conflict: {name}")
            return existing
        _atomic_write(path, candidate)
        return candidate

    def read_object(self, name: str) -> dict[str, Any] | None:
        path = self._safe_object_path(name)
        return _read_json(path) if path.exists() else None

    def read_journal(self) -> tuple[dict[str, Any], ...]:
        if not self.journal_path.exists():
            return ()
        entries: list[dict[str, Any]] = []
        try:
            with self.journal_path.open("r", encoding="utf-8") as handle:
                for number, line in enumerate(handle, 1):
                    if not line.endswith("\n"):
                        raise TransactionConflict(f"partial journal line: {number}")
                    value = json.loads(line)
                    if not isinstance(value, dict):
                        raise TransactionConflict(f"invalid journal line: {number}")
                    entries.append(value)
        except (OSError, json.JSONDecodeError) as exc:
            raise TransactionConflict("unreadable persistent journal") from exc
        return tuple(entries)

    def append_journal(self, entry: Mapping[str, Any]) -> None:
        candidate = deepcopy(dict(entry))
        existing = self.read_journal()
        if existing and candidate.get("sequence") <= existing[-1].get("sequence", 0):
            if candidate in existing:
                return
            raise TransactionConflict("journal sequence is not append-only")
        encoded = _canonical(candidate)
        with self.journal_path.open("ab") as handle:
            handle.write(encoded)
            handle.flush()
            os.fsync(handle.fileno())

    def cas_state(
        self,
        *,
        expected_etag: str,
        fencing_token: int,
        value: Mapping[str, Any],
    ) -> VersionedValue:
        self._acquire_mutex()
        try:
            current = self.read_state()
            if current.etag != str(expected_etag):
                raise TransactionConflict(
                    f"CAS mismatch: expected {expected_etag}, actual {current.etag}"
                )
            if not isinstance(fencing_token, int) or fencing_token <= 0:
                raise TransactionConflict("invalid fencing token")
            current_fence = int(current.value.get("fencing_token") or 0)
            if fencing_token < current_fence:
                raise TransactionConflict(
                    f"stale fencing token: writer {fencing_token}, current {current_fence}"
                )
            next_value = deepcopy(dict(value))
            next_value["fencing_token"] = fencing_token
            _atomic_write(
                self.state_path,
                {"etag": int(current.etag) + 1, "value": next_value},
            )
            return self.read_state()
        finally:
            self._release_mutex()
