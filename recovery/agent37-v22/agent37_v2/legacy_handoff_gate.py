"""Read-only cross-check of the paused legacy MASTER records.

A released legacy lock does not prove that the legacy scheduler cannot restart.
This guard is a cutover prerequisite, not a fencing lease or a write permit.
"""
from datetime import date
import re

from .drive_v2_cas import Snapshot, _STRONG_ETAG
from .master_transition import _mapping, _pinned
from .state import require


_FILE = re.compile(r"\d{4}-\d{2}-\d{2}\.parquet")
_ID = re.compile(r"[A-Za-z0-9_-]{1,256}")


def inspect_handoff(checkpoint_reader, lock_reader, *, checkpoint_sha, lock_sha):
    """Require two matching overlapping reads of each independently pinned record."""
    checkpoint = checkpoint_reader()
    lock = lock_reader()
    require(type(checkpoint) is Snapshot and type(lock) is Snapshot
            and checkpoint.record_id != lock.record_id, "HANDOFF_DISTINCT_RECORDS_REQUIRED")
    require(_pinned(checkpoint.body, checkpoint_sha, 1048576)
            and _pinned(lock.body, lock_sha, 1048576), "HANDOFF_RECORD_PIN_MISMATCH")
    require(checkpoint_reader() == checkpoint and lock_reader() == lock, "HANDOFF_CHANGED_DURING_OBSERVATION")
    cp, lk = _mapping(checkpoint.body), _mapping(lock.body)
    for record in (cp, lk):
        require(record.get("processing_state") == "STOPPED_CONTROLLED"
                and record.get("transfer_authorized") is False
                and record.get("new_parquet_started") is False
                and "in_progress_parquet" in record and record["in_progress_parquet"] is None,
                "HANDOFF_NOT_CONTROLLED_STOP")
    require(cp.get("checkpoint_version") == "MASTER_UNIFIED_V2"
            and cp.get("status") == "PAUSED_HANDOVER_PENDING_PR16"
            and lk.get("status") == "RELEASED_HANDOVER",
            "HANDOFF_LEGACY_STATE_MISMATCH")
    for first, second, check in (
        ("next_file", "next_file", _FILE),
        ("handover_report_drive_id", "handover_report_drive_id", _ID),
        ("transfer_gate", "transfer_gate", None),
    ):
        value = cp.get(first)
        require(type(value) is str and 0 < len(value) <= 256
                and (check is None or check.fullmatch(value))
                and value == lk.get(second), "HANDOFF_CROSS_LINK_MISMATCH")
    require(lk.get("committed_checkpoint_sha256") == checkpoint_sha
            and type(cp.get("master_pass_files")) is int and cp["master_pass_files"] == 13
            and type(lk.get("master_pass_files_after")) is int and lk["master_pass_files_after"] == 13
            and type(cp.get("total_files")) is int and cp["total_files"] == 437,
            "HANDOFF_CROSS_LINK_MISMATCH")
    prev, next_file = cp.get("last_master_pass"), cp["next_file"]
    require(type(prev) is str and _FILE.fullmatch(prev), "HANDOFF_DAY_MISMATCH")
    try:
        consecutive = (date.fromisoformat(next_file[:-8]) - date.fromisoformat(prev[:-8])).days == 1
    except ValueError:
        consecutive = False
    require(consecutive, "HANDOFF_DAY_MISMATCH")
    return {"status": "LEGACY_PAUSE_PAIR_OBSERVED", "master_pass": 13, "total": 437,
            "legacy_writer_excluded": False, "production_write_authorized_by_report": False}


class LegacyPauseGuard:
    """Stop on any legacy version drift throughout one candidate service session.

    This detects drift; only operational writer exclusion can close the gap
    between a read of one object and a write to another object.
    """

    def __init__(self, checkpoint_reader, lock_reader, *, checkpoint_sha, lock_sha,
                 expected_etags=None):
        require(expected_etags is None or (type(expected_etags) is tuple
                and len(expected_etags) == 2 and all(type(tag) is str and _STRONG_ETAG.fullmatch(tag)
                                                    for tag in expected_etags)),
                "HANDOFF_LEGACY_ETAG_PIN")
        self._expected_etags = expected_etags
        self._checkpoint_reader = checkpoint_reader
        self._lock_reader = lock_reader
        self._pins = {"checkpoint_sha": checkpoint_sha, "lock_sha": lock_sha}
        self._observed = None
        self.check()

    def check(self):
        pair = []

        def observed(reader):
            value = reader()
            pair.append(value)
            return value

        inspect_handoff(lambda: observed(self._checkpoint_reader),
                        lambda: observed(self._lock_reader), **self._pins)
        stable = tuple(pair[:2])
        if self._expected_etags is not None:
            require(tuple(item.etag for item in stable) == self._expected_etags,
                    "HANDOFF_LEGACY_VERSION_DRIFT")
        if self._observed is None:
            self._observed = stable
        require(stable == self._observed, "HANDOFF_LEGACY_VERSION_DRIFT")
        return True
