"""Self-contained 10-gate adaptive Parquet MASTER certification package.

This package has no dependency on box-only paths such as ``/workspace``. All
directories are supplied by the caller. Default mode is isolated: Codex
``MASTER_LOCK.json``, ``MASTER_CHECKPOINT.json`` and ``LOSSLESS_PRODUCTS`` are
never written unless an operator explicitly authorizes a fail-closed takeover.
"""

from __future__ import annotations

from futodds.parquet_master.checkpoint import CheckpointStore, assert_positive_evidence
from futodds.parquet_master.config import CROSS_FILE_GATE, DRIVE_RESTORE_GATE, INTRA_GATES
from futodds.parquet_master.drive import GoogleDriveStore
from futodds.parquet_master.gates import run_cross_file_gate, run_intra_file_gates, specialized_coverage
from futodds.parquet_master.lock import MasterLock, inspect_lock
from futodds.parquet_master.process import process_one
from futodds.parquet_master.workers import AdaptiveWorkerPool, plan_workers

__version__ = "1.1.0"

OFFICIAL_INTRA_GATES = INTRA_GATES
CROSS_FILE_GATE = CROSS_FILE_GATE
OFFICIAL_GATES = INTRA_GATES + (CROSS_FILE_GATE,)
SPECIALIZED_GATES = (
    "BACK_LAY_ODDS_PASS",
    "OPTA_ITEMS_PASS",
    "PRESSURE_PASS",
    "TIME_WINDOWS_PASS",
    "DYNAMIC_FIELDS_PASS",
    DRIVE_RESTORE_GATE,
)

# Back-compat name still imported by older tests.
DEFAULT_RESUME_FROM = "2025-09-27.parquet"

__all__ = [
    "OFFICIAL_GATES",
    "OFFICIAL_INTRA_GATES",
    "CROSS_FILE_GATE",
    "DRIVE_RESTORE_GATE",
    "SPECIALIZED_GATES",
    "DEFAULT_RESUME_FROM",
    "CheckpointStore",
    "MasterLock",
    "GoogleDriveStore",
    "AdaptiveWorkerPool",
    "assert_positive_evidence",
    "inspect_lock",
    "plan_workers",
    "process_one",
    "run_intra_file_gates",
    "run_cross_file_gate",
    "specialized_coverage",
    "__version__",
]
