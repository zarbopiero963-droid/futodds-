"""Offline recovery plan and durable admission journal for historical results.

This module never calls a provider, saves result rows or restores source CSV
features. A recorded receipt represents an external validation, not a PASS
issued by this journal.
"""
from __future__ import annotations

from contextlib import contextmanager
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import re
import sqlite3

from futodds.warehouse.gaps import mid_archive_gap_dates

_SHA256 = re.compile(r"[0-9a-f]{64}")


def _require_digest(value: str) -> None:
    if not isinstance(value, str) or _SHA256.fullmatch(value) is None:
        raise ValueError("A lowercase SHA-256 digest is required.")


@dataclass(frozen=True)
class ResultRecoveryPlan:
    source_date_inventory_sha256: str
    source_zip_manifest_sha256: str
    days: tuple[str, ...]

    def __post_init__(self) -> None:
        _require_digest(self.source_date_inventory_sha256)
        _require_digest(self.source_zip_manifest_sha256)
        if not isinstance(self.days, tuple) or self.days != tuple(
            day for day in mid_archive_gap_dates() if day in self.days
        ):
            raise ValueError("Recovery days must be unique, ordered October gap dates.")

    @classmethod
    def from_verified_inventory(cls, inventory: dict) -> ResultRecoveryPlan:
        """Consume the report of verify_csv_inventory, not provider output."""
        missing = inventory["missing_source_file_dates_in_observed_span"]
        if not isinstance(missing, list) or not all(isinstance(day, str) for day in missing):
            raise ValueError("Invalid source inventory.")
        return cls(inventory["source_date_inventory_sha256"],
                   inventory["source_zip_manifest_sha256"],
                   tuple(day for day in mid_archive_gap_dates() if day in missing))

    @property
    def sha256(self) -> str:
        payload = ["result-recovery/v1", self.source_date_inventory_sha256,
                   self.source_zip_manifest_sha256, self.days]
        return hashlib.sha256(json.dumps(payload, separators=(",", ":")).encode("ascii")).hexdigest()


class ResultRecoveryJournal:
    """Single-host SQLite checkpoint; an ambiguous intent blocks the queue."""

    def __init__(self, path: Path, plan: ResultRecoveryPlan) -> None:
        self.path = Path(path).resolve()
        self.plan = plan

    @contextmanager
    def _transaction(self, *, create: bool = False):
        mode = "rwc" if create else "rw"
        conn = sqlite3.connect(f"{self.path.as_uri()}?mode={mode}", uri=True)
        try:
            conn.execute("PRAGMA synchronous=FULL")
            conn.execute("BEGIN IMMEDIATE")
            yield conn
            conn.commit()
        except BaseException:
            conn.rollback()
            raise
        finally:
            conn.close()

    def initialize(self) -> None:
        """Explicit initialization; reopening never resets progress."""
        with self._transaction(create=True) as db:
            db.execute("CREATE TABLE IF NOT EXISTS plan (id INTEGER PRIMARY KEY CHECK(id=1), sha TEXT NOT NULL)")
            db.execute("""CREATE TABLE IF NOT EXISTS attempts (
                day TEXT PRIMARY KEY NOT NULL,
                state TEXT NOT NULL CHECK(state IN ('INTENT','RECEIPT_RECORDED')),
                receipt_sha TEXT,
                CHECK((state='INTENT') = (receipt_sha IS NULL))
            )""")
            db.execute("INSERT OR IGNORE INTO plan VALUES (1, ?)", (self.plan.sha256,))
            self._read(db)

    def _read(self, db: sqlite3.Connection) -> list[tuple[str, str, str | None]]:
        if db.execute("SELECT id, sha FROM plan").fetchall() != [(1, self.plan.sha256)]:
            raise ValueError("Checkpoint does not match the authorized source plan.")
        rows = db.execute("SELECT day,state,receipt_sha FROM attempts ORDER BY day").fetchall()
        if tuple(row[0] for row in rows) != self.plan.days[:len(rows)]:
            raise ValueError("Checkpoint days must match a contiguous source-plan prefix.")
        for i, (_, state, receipt) in enumerate(rows):
            if state == "INTENT" and receipt is None and i == len(rows) - 1:
                continue
            if state != "RECEIPT_RECORDED":
                raise ValueError("Malformed recovery checkpoint state.")
            _require_digest(receipt)
        return rows

    def begin_next(self) -> str | None:
        """Durably reserve the next day; do not retry an unresolved intent."""
        with self._transaction() as db:
            rows = self._read(db)
            if rows and rows[-1][1] == "INTENT":
                raise RuntimeError("The previous outcome is ambiguous; replay is blocked.")
            if len(rows) == len(self.plan.days):
                return None
            day = self.plan.days[len(rows)]
            db.execute("INSERT INTO attempts VALUES (?, 'INTENT', NULL)", (day,))
            return day

    def record_verified_receipt(self, day: str, receipt_sha256: str) -> None:
        """Record a caller-verified results-only receipt, idempotent on exact replay."""
        _require_digest(receipt_sha256)
        with self._transaction() as db:
            rows = self._read(db)
            if (day, "RECEIPT_RECORDED", receipt_sha256) in rows:
                return
            if not rows or rows[-1] != (day, "INTENT", None):
                raise ValueError("Receipt does not match the pending date or recorded digest.")
            db.execute("UPDATE attempts SET state='RECEIPT_RECORDED', receipt_sha=? WHERE day=?",
                       (receipt_sha256, day))

    def status(self) -> dict[str, str]:
        with self._transaction() as db:
            states = {day: state for day, state, _ in self._read(db)}
            return {day: states.get(day, "NOT_RUN") for day in self.plan.days}
