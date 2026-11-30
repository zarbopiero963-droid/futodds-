"""Atomic MASTER checkpoint with chronological resume.

The default resume point preserves the 11 Codex-certified days and starts at
``2025-09-27.parquet``. Writes to a production ``MASTER_CHECKPOINT.json`` are
refused in isolated mode. Isolated runs use a local checkpoint file (any other
name, or a path clearly marked isolated/bench/tmp/test).
"""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from futodds.parquet_master.atomic import atomic_write_json, read_json
from futodds.parquet_master.errors import CheckpointError, IsolatedModeError

CHECKPOINT_SCHEMA = "PARQUET_MASTER_CHECKPOINT_V1"
DEFAULT_RESUME_FROM = "2025-09-27.parquet"
DEFAULT_CERTIFIED_BEFORE = 11
LAST_CODEX_CERTIFIED_DAY = "2025-09-26"
RESERVED_CHECKPOINT_NAME = "MASTER_CHECKPOINT.json"


def _utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def looks_like_production_checkpoint(path: Path) -> bool:
    """Reserved production name is always treated as Codex MASTER."""
    if path.name == RESERVED_CHECKPOINT_NAME:
        return True
    lowered = str(path).replace("\\", "/").lower()
    return "lossless_products" in lowered


def source_sort_key(name: str) -> str:
    """Calendar order of daily ``YYYY-MM-DD.parquet`` files."""
    return Path(name).name


class CheckpointStore:
    """Atomic JSON ledger of certified days and the next resume file."""

    def __init__(
        self,
        path: str | Path,
        *,
        mode: str = "isolated",
        resume_from: str = DEFAULT_RESUME_FROM,
        certified_before: int = DEFAULT_CERTIFIED_BEFORE,
    ) -> None:
        self.path = Path(path)
        self.mode = mode
        self.default_resume_from = resume_from
        self.certified_before = int(certified_before)
        if self.path.exists():
            self._data = read_json(self.path)
            if not isinstance(self._data, dict):
                raise CheckpointError(f"unreadable checkpoint at {self.path}")
        else:
            self._data = self._empty()

    def _empty(self) -> dict[str, Any]:
        return {
            "schema": CHECKPOINT_SCHEMA,
            "created_at": _utc(),
            "updated_at": _utc(),
            "mode": self.mode,
            "codex_certified_days_preserved": self.certified_before,
            "last_codex_certified_day": LAST_CODEX_CERTIFIED_DAY,
            "resume_from": self.default_resume_from,
            "committed": [],
            "blocked": [],
            "status": "READY",
        }

    @property
    def data(self) -> dict[str, Any]:
        return self._data

    def committed_files(self) -> list[str]:
        return [str(e["source_file"]) for e in self._data.get("committed", [])]

    def next_resume_file(self) -> str:
        committed = self.committed_files()
        if not committed:
            return self._data.get("resume_from") or self.default_resume_from
        last = max(committed, key=source_sort_key)
        # Next calendar day after the latest committed YYYY-MM-DD.parquet.
        stem = Path(last).stem
        try:
            y, m, d = (int(p) for p in stem.split("-"))
            from datetime import date, timedelta
            nxt = date(y, m, d) + timedelta(days=1)
            return f"{nxt.isoformat()}.parquet"
        except ValueError:
            return self.default_resume_from

    def should_skip(self, source_file: str) -> bool:
        """True if this file is already committed or precedes the Codex resume point."""
        name = Path(source_file).name
        if name in self.committed_files():
            return True
        # All days strictly before 2025-09-27.parquet are the preserved Codex
        # history and must not be reprocessed, even if only the last day was
        # named in the seeded ledger.
        if source_sort_key(name) < source_sort_key(self.default_resume_from):
            return True
        return False

    def _guard_write(self) -> None:
        if self.mode == "isolated" and looks_like_production_checkpoint(self.path):
            raise IsolatedModeError(
                f"isolated mode refuses to write production checkpoint {self.path}"
            )

    def persist(self) -> None:
        self._guard_write()
        self._data["updated_at"] = _utc()
        self._data["resume_from"] = self.next_resume_file()
        atomic_write_json(self.path, self._data)

    def seed_codex_history(self, certified_days: list[str] | None = None) -> None:
        """Record the 11 Codex-certified days as already committed, without rerun."""
        if certified_days is None:
            # Conservative seed: only the known last day is named; the count is
            # preserved so resume still starts at 2025-09-27.parquet.
            certified_days = [f"{LAST_CODEX_CERTIFIED_DAY}.parquet"]
        existing = set(self.committed_files())
        for name in certified_days:
            if Path(name).name in existing:
                continue
            self._data.setdefault("committed", []).append(
                {
                    "source_file": Path(name).name,
                    "status": "CODEX_MASTER_PASS_PRESERVED",
                    "preserved": True,
                    "committed_at": self._data.get("created_at"),
                }
            )
        self._data["codex_certified_days_preserved"] = self.certified_before
        self._data["resume_from"] = self.default_resume_from
        self.persist()

    def commit_day(self, result: dict[str, Any], *, previous_required: str | None = None) -> dict[str, Any]:
        """Append one certified day in calendar order (transactional)."""
        source_file = Path(result["source_file"]).name
        if result.get("status") != "MASTER_PASS_INTRA" or not result.get("official_intra_file_pass", True):
            entry = {
                "source_file": source_file,
                "status": result.get("status"),
                "reason": "intra-file certification did not pass",
            }
            self._data.setdefault("blocked", []).append(entry)
            self._data["status"] = "BLOCKED"
            self.persist()
            raise CheckpointError(f"{source_file} failed intra-file certification; later days blocked")
        committed = self.committed_files()
        if source_file in committed:
            return {"source_file": source_file, "status": "ALREADY_COMMITTED"}
        # Reject if any committed non-preserved file is later (calendar order).
        later = [
            e["source_file"]
            for e in self._data.get("committed", [])
            if not e.get("preserved") and source_sort_key(e["source_file"]) > source_sort_key(source_file)
        ]
        if later:
            raise CheckpointError(
                f"refusing out-of-order commit of {source_file}; later days already committed: {later}"
            )
        if previous_required and previous_required not in committed and not self.should_skip(previous_required):
            raise CheckpointError(
                f"cannot commit {source_file}: required previous {previous_required} is not committed"
            )
        entry = {
            "source_file": source_file,
            "status": "MASTER_PASS",
            "source_sha256": result.get("source_sha256"),
            "official_intra_file_pass": True,
            "cross_file": (result.get("cross_file") or {}).get("CROSS_FILE_RECONSTRUCTION_PASS"),
            "drive_restore": (result.get("drive_restore") or {}).get("DRIVE_RESTORE_PASS"),
            "committed_at": _utc(),
            "preserved": False,
        }
        self._data.setdefault("committed", []).append(entry)
        self._data["status"] = "READY"
        self._data["resume_from"] = self.next_resume_file()
        self.persist()
        return entry
