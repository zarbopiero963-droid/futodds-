"""Self-contained 10-gate adaptive Parquet MASTER certification package.

This package has no dependency on box-only paths such as ``/workspace``. All
directories are supplied by the caller. Default mode is isolated: Codex
``MASTER_LOCK.json``, ``MASTER_CHECKPOINT.json`` and ``LOSSLESS_PRODUCTS`` are
never written unless an operator explicitly authorizes a fail-closed takeover.
"""

from __future__ import annotations

from futodds.parquet_master.checkpoint import DEFAULT_RESUME_FROM, CheckpointStore
from futodds.parquet_master.gates import run_cross_file_gate, run_intra_file_gates, specialized_coverage
from futodds.parquet_master.lock import MasterLock, inspect_lock
from futodds.parquet_master.process import process_one
from futodds.parquet_master.workers import plan_workers

__version__ = "1.0.0"

OFFICIAL_INTRA_GATES = (
    "READ_PASS",
    "PRESERVATION_PASS",
    "ROUNDTRIP_PASS",
    "TRACEABILITY_PASS",
    "NESTED_COMPLETE_PASS",
    "QUERY_PASS",
    "TEMPORAL_PASS",
    "PARTITION_SIZE_PASS",
    "ANTI_LEAKAGE_PASS",
)
CROSS_FILE_GATE = "CROSS_FILE_RECONSTRUCTION_PASS"
OFFICIAL_GATES = OFFICIAL_INTRA_GATES + (CROSS_FILE_GATE,)
SPECIALIZED_GATES = (
    "BACK_LAY_ODDS_PASS",
    "OPTA_ITEMS_PASS",
    "PRESSURE_PASS",
    "TIME_WINDOWS_PASS",
    "DYNAMIC_FIELDS_PASS",
    "DRIVE_RESTORE_PASS",
)

__all__ = [
    "OFFICIAL_GATES",
    "OFFICIAL_INTRA_GATES",
    "CROSS_FILE_GATE",
    "SPECIALIZED_GATES",
    "DEFAULT_RESUME_FROM",
    "CheckpointStore",
    "MasterLock",
    "inspect_lock",
    "plan_workers",
    "process_one",
    "run_intra_file_gates",
    "run_cross_file_gate",
    "specialized_coverage",
    "__version__",
]
