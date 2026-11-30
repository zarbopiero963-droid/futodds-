"""Constants for Parquet MASTER. Folder IDs are inventory only; never write Codex MASTER."""

from __future__ import annotations

# Production Codex MASTER locations (READ-ONLY unless --authorize-takeover on a
# later, explicitly approved run). This package never writes them by default.
CODEX_MASTER_FOLDER_ID = "1YY48NyTQhXCWFpwNHZ8U3VsDfCzNvFKV"
CODEX_LOSSLESS_FOLDER_ID = "19iKUW-bLjDar09JNoyhOht0BS_mzcx2X"
CODEX_CHECKPOINTS_FOLDER_ID = "1NTC4t1tBHVl7zju91gj5fSCB9ZLM6PiF"
CODEX_MANIFEST_FOLDER_ID = "1hGLDz7Fd7oF7CGq9Cti3lyKb_3A-HZjH"
CODEX_SCRIPTS_FOLDER_ID = "1oqSRTlfdgwfTgi-VYN7DaeJcNoerN3Ic"
CODEX_AUDIT_FOLDER_ID = "10fUWKHboTXdYJHFYo9Hi3skF8tbtNXY3"

CODEX_RESERVED_FOLDER_IDS = frozenset(
    {
        CODEX_MASTER_FOLDER_ID,
        CODEX_LOSSLESS_FOLDER_ID,
        CODEX_CHECKPOINTS_FOLDER_ID,
        CODEX_MANIFEST_FOLDER_ID,
        CODEX_SCRIPTS_FOLDER_ID,
        CODEX_AUDIT_FOLDER_ID,
    }
)

ORIGINAL_PARQUET_FOLDER_ID = "1PB_vaUp7q_vo11BU9YxO1OoW7xzEBvna"
CSV_MASTER_AUDIT_FOLDER_ID = "10Wiyoa4cCfCVKM44WSYg-5hLIyDt03D2"

RESERVED_LOCK_NAME = "MASTER_LOCK.json"
RESERVED_CHECKPOINT_NAME = "MASTER_CHECKPOINT.json"

# Pinned official authorized objects (trusted config in git — never taken
# from a handover record). Captured read-only on 2026-11-30 19:23–19:24
# Europe/Rome. This package never writes these files.
OFFICIAL_MASTER_LOCK_FILE_ID = "1XcXnUKby9ohsCcVN97s3plB9IxY7ofa7"
OFFICIAL_MASTER_CHECKPOINT_FILE_ID = "1JRelOhLpSM1OjXWRkUITATvji6ktypa4"

AUTHORIZED_OBJECTS_NAME = "AUTHORIZED_HANDOVER_OBJECTS.json"
SCHEDULER_STATUS_NAME = "WRITER_SCHEDULER.json"

# Days that Codex recorded as PARTIAL / reference-only and that MUST be
# queued for a full standard recertification (target 437/437, zero skips).
EXPLICIT_RECERTIFY_FILES = ("2025-09-16.parquet",)

# Minimum filenames that make a Codex LOSSLESS day a standard package.
STANDARD_PACKAGE_MARKERS = (
    "match_snapshots__",
    "nested_fields__",
    "residual_payloads__",
    "fixtures__",
)

REQUIRED_LOCK_FIELDS = ("status", "owner", "expires_at", "acquired_at")

INTRA_GATES = (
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
DRIVE_RESTORE_GATE = "DRIVE_RESTORE_PASS"
