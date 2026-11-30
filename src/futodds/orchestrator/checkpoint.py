"""Persistent JSON checkpoint ledger with atomic write-and-rename.

The ledger is owned by the Grok/PRE-MATCH orchestrator. It must never be
stored as Codex ``MASTER_CHECKPOINT.json`` and never written under a
Codex Parquet MASTER folder.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable

from futodds.orchestrator.atomic import atomic_write_json, read_json
from futodds.orchestrator.errors import CheckpointError, CodexMasterWriteError
from futodds.orchestrator.fingerprints import fingerprint_paths, manifest_for_paths, sha256_file

LEDGER_SCHEMA = "futodds.orchestrator.checkpoint.v1"
FORBIDDEN_LEDGER_NAMES = frozenset({"MASTER_CHECKPOINT.json", "MASTER_LOCK.json", "ingest_state.json"})


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def assert_not_codex_master_path(path: str | Path) -> None:
    """Refuse ledger paths that would collide with Codex Parquet MASTER."""
    dest = Path(path)
    name = dest.name
    lowered = str(dest).replace("\\", "/").lower()
    if name in FORBIDDEN_LEDGER_NAMES:
        raise CodexMasterWriteError(
            f"Refusing orchestrator ledger path {str(dest)!r}: the name "
            f"{name!r} is reserved for Codex Parquet MASTER."
        )
    if "/master/" in lowered or lowered.endswith("/master") or "/parquet_master/" in lowered:
        # Allow isolated bench folders that explicitly say 'isolated' or 'orchestrator'.
        if "isolated" not in lowered and "orchestrator" not in lowered and "bench" not in lowered:
            raise CodexMasterWriteError(
                f"Refusing orchestrator ledger path {str(dest)!r}: looks like a "
                "Codex Parquet MASTER location."
            )


@dataclass
class StageRecord:
    stage: str
    status: str = "pending"  # pending | running | completed | failed | skipped
    input_fingerprint: str | None = None
    output_fingerprint: str | None = None
    started_at: str | None = None
    finished_at: str | None = None
    outputs: list[str] = field(default_factory=list)
    error: str | None = None
    attempt: int = 0
    skip_reason: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "StageRecord":
        known = {k: data[k] for k in cls.__dataclass_fields__ if k in data}  # type: ignore[attr-defined]
        return cls(**known)


class CheckpointStore:
    """JSON ledger of stage fingerprints, status and outputs."""

    def __init__(self, path: str | Path):
        self.path = Path(path)
        assert_not_codex_master_path(self.path)
        self._data: dict[str, Any] = self._load()

    def _empty(self) -> dict[str, Any]:
        return {
            "schema": LEDGER_SCHEMA,
            "created_at": _utc_now(),
            "updated_at": _utc_now(),
            "codex_master_written": False,
            "stages": {},
            "last_run_id": None,
        }

    def _load(self) -> dict[str, Any]:
        if not self.path.exists():
            return self._empty()
        try:
            data = read_json(self.path)
        except (OSError, ValueError) as exc:
            raise CheckpointError(f"Cannot read checkpoint ledger {self.path}: {exc}") from exc
        if not isinstance(data, dict) or "stages" not in data:
            raise CheckpointError(f"Checkpoint ledger {self.path} is not a valid orchestrator ledger.")
        data.setdefault("schema", LEDGER_SCHEMA)
        data.setdefault("codex_master_written", False)
        return data

    def reload(self) -> None:
        self._data = self._load()

    def save(self) -> None:
        assert_not_codex_master_path(self.path)
        self._data["updated_at"] = _utc_now()
        self._data["schema"] = LEDGER_SCHEMA
        self._data["codex_master_written"] = False
        atomic_write_json(self.path, self._data)

    def snapshot(self) -> dict[str, Any]:
        return {
            "path": str(self.path),
            "updated_at": self._data.get("updated_at"),
            "stages": {name: rec.to_dict() for name, rec in self.iter_records()},
            "codex_master_written": False,
        }

    def iter_records(self) -> Iterable[tuple[str, StageRecord]]:
        for name, raw in sorted(self._data.get("stages", {}).items()):
            yield name, StageRecord.from_dict({"stage": name, **raw})

    def get(self, stage: str) -> StageRecord | None:
        raw = self._data.get("stages", {}).get(stage)
        if raw is None:
            return None
        return StageRecord.from_dict({"stage": stage, **raw})

    def _put(self, record: StageRecord) -> None:
        self._data.setdefault("stages", {})[record.stage] = record.to_dict()
        self.save()

    def mark_running(self, stage: str, input_fingerprint: str) -> StageRecord:
        previous = self.get(stage)
        attempt = (previous.attempt if previous else 0) + 1
        record = StageRecord(
            stage=stage,
            status="running",
            input_fingerprint=input_fingerprint,
            started_at=_utc_now(),
            attempt=attempt,
        )
        self._put(record)
        return record

    def mark_completed(
        self,
        stage: str,
        *,
        outputs: list[str] | None = None,
        output_fingerprint: str | None = None,
    ) -> StageRecord:
        previous = self.get(stage) or StageRecord(stage=stage)
        outputs = list(outputs or previous.outputs)
        if output_fingerprint is None and outputs:
            existing = [p for p in outputs if Path(p).exists()]
            if existing:
                output_fingerprint = manifest_for_paths(existing)["digest"]
        previous.status = "completed"
        previous.outputs = outputs
        previous.output_fingerprint = output_fingerprint
        previous.finished_at = _utc_now()
        previous.error = None
        previous.skip_reason = None
        self._put(previous)
        return previous

    def mark_failed(self, stage: str, error: str) -> StageRecord:
        previous = self.get(stage) or StageRecord(stage=stage, status="running")
        previous.status = "failed"
        previous.error = error
        previous.finished_at = _utc_now()
        self._put(previous)
        return previous

    def mark_skipped(self, stage: str, reason: str, *, input_fingerprint: str | None = None) -> StageRecord:
        previous = self.get(stage) or StageRecord(stage=stage)
        previous.status = "skipped"
        previous.skip_reason = reason
        previous.finished_at = _utc_now()
        if input_fingerprint is not None:
            previous.input_fingerprint = input_fingerprint
        self._put(previous)
        return previous

    def outputs_exist(self, record: StageRecord) -> bool:
        if not record.outputs:
            return False
        return all(Path(p).is_file() or Path(p).is_dir() for p in record.outputs)

    def should_skip(self, stage: str, input_fingerprint: str) -> bool:
        """Skip when the stage already completed with identical inputs and live outputs."""
        record = self.get(stage)
        if record is None:
            return False
        if record.status != "completed":
            return False
        if record.input_fingerprint != input_fingerprint:
            return False
        if record.outputs and not self.outputs_exist(record):
            return False
        if record.outputs and record.output_fingerprint:
            existing = [p for p in record.outputs if Path(p).exists()]
            current = manifest_for_paths(existing)["digest"]
            if current != record.output_fingerprint:
                return False
        return True

    def incomplete_stages(self, planned: Iterable[str]) -> list[str]:
        """Stages that must run on --resume (pending, running, failed, or missing)."""
        out: list[str] = []
        for name in planned:
            record = self.get(name)
            if record is None or record.status in {"pending", "running", "failed"}:
                out.append(name)
        return out


def fingerprint_stage_inputs(paths: Iterable[str | Path], *, extra: dict[str, Any] | None = None) -> str:
    return fingerprint_paths(paths, extra=extra)
