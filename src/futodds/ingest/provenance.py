"""Inventory of reusable Drive scripts and their GitHub migration status.

READ-ONLY documentation. Nothing here writes to Codex Parquet MASTER.
"""

from __future__ import annotations

from typing import Any

# Folder IDs from docs/drive-map.json (verified 2026-11-29 / 2026-11-30).
DW_SCRIPTS_FOLDER_ID = "1YdJQbDJx255G8z4ibQT2Q51JAai2cJUd"
MASTER_SCRIPTS_FOLDER_ID = "1oqSRTlfdgwfTgi-VYN7DaeJcNoerN3Ic"
CSV_MASTER_SCRIPTS_FOLDER_ID = "1FRmCczNt-lIEH4s41NoKQthpkI6rJbdW"

# Reuse classes:
#   REUSABLE_PATTERN   — idea / algorithm migrated into this library
#   DOCUMENT_ONLY      — inspect for context, do not run against MASTER
#   CODEX_MASTER_ONLY  — writes or finalises Parquet MASTER; do not invoke
#   DAY_SPECIFIC       — one-off Codex finalisers; do not generalise blindly

DRIVE_SCRIPTS: list[dict[str, Any]] = [
    {
        "name": "analyze_file.py",
        "folder": "DATA_WAREHOUSE/SCRIPTS",
        "folder_id": DW_SCRIPTS_FOLDER_ID,
        "drive_file_id": "1vBAOhoOtpFdNWrW8YztASNdrY02eHGf9",
        "reuse": "REUSABLE_PATTERN",
        "migrated_to": "futodds.ingest.parquet_schema.inspect_parquet",
        "notes": "Whole-file analysis pattern; rewritten as a library helper.",
    },
    {
        "name": "analyze_lowmem.py",
        "folder": "DATA_WAREHOUSE/SCRIPTS",
        "folder_id": DW_SCRIPTS_FOLDER_ID,
        "drive_file_id": "1faQmAjDBV3Oe8AVzp3o9A0QlSyT7SnLe",
        "reuse": "REUSABLE_PATTERN",
        "migrated_to": "futodds.ingest.parquet_schema.iter_record_batches",
        "notes": "Low-memory sequential analysis; use RecordBatch streaming.",
    },
    {
        "name": "analyze_stream.py",
        "folder": "DATA_WAREHOUSE/SCRIPTS",
        "folder_id": DW_SCRIPTS_FOLDER_ID,
        "drive_file_id": "1S1Wpyn1Sg3ym2U1ZwVH18M_EY-gb2A92",
        "reuse": "REUSABLE_PATTERN",
        "migrated_to": "futodds.ingest.parquet_schema.iter_record_batches",
        "notes": "Streaming parquet pattern reused in the GitHub helper.",
    },
    {
        "name": "classify_327.py",
        "folder": "DATA_WAREHOUSE/SCRIPTS",
        "folder_id": DW_SCRIPTS_FOLDER_ID,
        "drive_file_id": "12Xj3jF5fqMec5RRU4M2aot84iTfqWXYW",
        "reuse": "DOCUMENT_ONLY",
        "migrated_to": "futodds.science.catalog (511-slot registry supersedes 327-only classifier)",
        "notes": "Historical 327 classifier; catalog_511.json is now authoritative.",
    },
    {
        "name": "classify_364.py",
        "folder": "DATA_WAREHOUSE/SCRIPTS",
        "folder_id": DW_SCRIPTS_FOLDER_ID,
        "drive_file_id": "1RNj2U-aLb6mPC5iAcBTMnXRwJ1nsRe9y",
        "reuse": "DOCUMENT_ONLY",
        "migrated_to": None,
        "notes": "Legacy 364-row matrix; superseded by the 511-slot registry.",
    },
    {
        "name": "dw_persist.py",
        "folder": "DATA_WAREHOUSE/SCRIPTS",
        "folder_id": DW_SCRIPTS_FOLDER_ID,
        "drive_file_id": "1Bw0kYecboykAtNHQ3YZQTK77UFMzv_Q4",
        "reuse": "REUSABLE_PATTERN",
        "migrated_to": "futodds.warehouse.schemas (registry contracts only in this PR)",
        "notes": "Persistence helpers; do not point them at Parquet MASTER.",
    },
    {
        "name": "dw_post.py",
        "folder": "DATA_WAREHOUSE/SCRIPTS",
        "folder_id": DW_SCRIPTS_FOLDER_ID,
        "drive_file_id": "1i1kYznupzdKHFnMkEwsfQ5B7zXQGYSCD",
        "reuse": "DOCUMENT_ONLY",
        "migrated_to": None,
        "notes": "Post-processing for DW products; review before any reuse.",
    },
    {
        "name": "merge_checkpoints.py",
        "folder": "DATA_WAREHOUSE/SCRIPTS",
        "folder_id": DW_SCRIPTS_FOLDER_ID,
        "drive_file_id": "1CttTgkRYSx5bpwcQsA9qFU5bwVUEMW6Y",
        "reuse": "DOCUMENT_ONLY",
        "migrated_to": None,
        "notes": "Merges DW checkpoints. Do not merge into Codex MASTER checkpoints.",
    },
    {
        "name": "partita_zero_onefile.py",
        "folder": "DATA_WAREHOUSE/SCRIPTS",
        "folder_id": DW_SCRIPTS_FOLDER_ID,
        "drive_file_id": "19i58GL6nj3GdlStKm3h9sZWzcVV1vSbr",
        "reuse": "DOCUMENT_ONLY",
        "migrated_to": None,
        "notes": "Partita Zero extractor; out of scope for this foundation PR.",
    },
    {
        "name": "partition_product.py",
        "folder": "DATA_WAREHOUSE/SCRIPTS",
        "folder_id": DW_SCRIPTS_FOLDER_ID,
        "drive_file_id": "1D61YTF8gAkr6PanAKDJbxa87p-riruaP",
        "reuse": "REUSABLE_PATTERN",
        "migrated_to": "futodds.warehouse.schemas.PARTITION_MANIFEST",
        "notes": "Partition product writer pattern; CSV_MASTER may reuse later.",
    },
    {
        "name": "watch_analyze.py",
        "folder": "DATA_WAREHOUSE/SCRIPTS",
        "folder_id": DW_SCRIPTS_FOLDER_ID,
        "drive_file_id": "1kD-3y5SmOeTkagA_mjSVLVeqWF7GyUux",
        "reuse": "DOCUMENT_ONLY",
        "migrated_to": None,
        "notes": "Watcher around analyze_*; not required for the library.",
    },
    # MASTER/SCRIPTS — Codex pipeline. Do not run while Codex holds the lock.
    {
        "name": "dw_ingest_autonomous.py",
        "folder": "MASTER/SCRIPTS",
        "folder_id": MASTER_SCRIPTS_FOLDER_ID,
        "drive_file_id": "180n7rHRB2GH4BbjEM9iq8aMVg2T8IkW6",
        "reuse": "CODEX_MASTER_ONLY",
        "migrated_to": None,
        "notes": "Autonomous Parquet MASTER ingest. Do not invoke from the Grok CSV pipeline.",
    },
    {
        "name": "build_master_release.py",
        "folder": "MASTER/SCRIPTS",
        "folder_id": MASTER_SCRIPTS_FOLDER_ID,
        "drive_file_id": "1xhm9r7FnCF8O6Mmv3FXdD4W5MIq2Hgeb",
        "reuse": "CODEX_MASTER_ONLY",
        "migrated_to": None,
        "notes": "Builds a MASTER release. Forbidden while Codex holds MASTER_LOCK.",
    },
    {
        "name": "close_master_commit.py",
        "folder": "MASTER/SCRIPTS",
        "folder_id": MASTER_SCRIPTS_FOLDER_ID,
        "drive_file_id": "1RSQd30yOrgt_6V1EfWxX-yj3jr2XN5FJ",
        "reuse": "CODEX_MASTER_ONLY",
        "migrated_to": None,
        "notes": "Closes a MASTER commit / checkpoint. Do not run from this repo's jobs.",
    },
    {
        "name": "finalize_master_day.py",
        "folder": "MASTER/SCRIPTS",
        "folder_id": MASTER_SCRIPTS_FOLDER_ID,
        "drive_file_id": "1bD9Q_jAaONkpqEmJwcAe9nB_NkeG5g7m",
        "reuse": "CODEX_MASTER_ONLY",
        "migrated_to": None,
        "notes": "Generic MASTER day finaliser. Codex-owned.",
    },
    {
        "name": "finalize_2025-09-24.py",
        "folder": "MASTER/SCRIPTS",
        "folder_id": MASTER_SCRIPTS_FOLDER_ID,
        "drive_file_id": "1l_EmzJTyQgUxJUKv8HvhmhSpHNn5VOmA",
        "reuse": "DAY_SPECIFIC",
        "migrated_to": None,
        "notes": "One-off Codex finaliser. Do not generalise or rerun casually.",
    },
    {
        "name": "finalize_2025-09-25.py",
        "folder": "MASTER/SCRIPTS",
        "folder_id": MASTER_SCRIPTS_FOLDER_ID,
        "drive_file_id": "1DltZHUursEhOtq_vQiAKBOp0C5tlNqE8",
        "reuse": "DAY_SPECIFIC",
        "migrated_to": None,
        "notes": "One-off Codex finaliser.",
    },
    {
        "name": "finalize_2025-09-26.py",
        "folder": "MASTER/SCRIPTS",
        "folder_id": MASTER_SCRIPTS_FOLDER_ID,
        "drive_file_id": "1U4qd1uXVMAuC8xcekpd-M3hFq-5tQVI5",
        "reuse": "DAY_SPECIFIC",
        "migrated_to": None,
        "notes": "One-off Codex finaliser.",
    },
    {
        "name": "master_pilot_audit.py",
        "folder": "MASTER/SCRIPTS",
        "folder_id": MASTER_SCRIPTS_FOLDER_ID,
        "drive_file_id": "16sA3lXr-UijfUlRXzjqMeFoNRRd6OLVM",
        "reuse": "DOCUMENT_ONLY",
        "migrated_to": "futodds.reconcile.parquet_master_anomalies (read-only plan/verifier)",
        "notes": "Useful as a read-only audit reference when the exclusive lock is free.",
    },
    {
        "name": "verify_grok_products.py",
        "folder": "MASTER/SCRIPTS",
        "folder_id": MASTER_SCRIPTS_FOLDER_ID,
        "drive_file_id": "1kLcRsEiBRnwH3S7ugfRYlspajDL8G2aV",
        "reuse": "DOCUMENT_ONLY",
        "migrated_to": "futodds.reconcile.parquet_master_anomalies",
        "notes": "Needed to verify 2025-09-16 reference certification; run only when lock-free.",
    },
    {
        "name": "build_day_indexes.py",
        "folder": "MASTER/SCRIPTS",
        "folder_id": MASTER_SCRIPTS_FOLDER_ID,
        "drive_file_id": "19X56V2IRV-U7j6xks2pFU0oZy-t9fmP4",
        "reuse": "CODEX_MASTER_ONLY",
        "migrated_to": None,
        "notes": "Writes MASTER indexes. Related to the duplicate INDEXES anomaly.",
    },
    {
        "name": "partition_nested.py",
        "folder": "MASTER/SCRIPTS",
        "folder_id": MASTER_SCRIPTS_FOLDER_ID,
        "drive_file_id": "1w7LM--5ZUPTTc9wMYZN-jGmfDLaBhe2d",
        "reuse": "DOCUMENT_ONLY",
        "migrated_to": None,
        "notes": "Nested payload partition helper.",
    },
    {
        "name": "partition_product.py",
        "folder": "MASTER/SCRIPTS",
        "folder_id": MASTER_SCRIPTS_FOLDER_ID,
        "drive_file_id": "1v7TU0lXi-fFuc0bxGx3SraEMEl7vkfLO",
        "reuse": "DOCUMENT_ONLY",
        "migrated_to": None,
        "notes": "MASTER copy of partition_product; distinct from the DW version.",
    },
    {
        "name": "partition_product_preserve_order.py",
        "folder": "MASTER/SCRIPTS",
        "folder_id": MASTER_SCRIPTS_FOLDER_ID,
        "drive_file_id": "1d0kS1Gg0x4s2q0xP-0S1Lb3ODUlZJLU4",
        "reuse": "DOCUMENT_ONLY",
        "migrated_to": None,
        "notes": "Order-preserving partition writer used in lossless products.",
    },
    {
        "name": "master_supplemental_generic.py",
        "folder": "MASTER/SCRIPTS",
        "folder_id": MASTER_SCRIPTS_FOLDER_ID,
        "drive_file_id": "1DgmKOjVdy1DdTPyrL1DTRZRL9VDch5es",
        "reuse": "CODEX_MASTER_ONLY",
        "migrated_to": None,
        "notes": "Supplemental MASTER writer.",
    },
    {
        "name": "master_supplemental_tests.py",
        "folder": "MASTER/SCRIPTS",
        "folder_id": MASTER_SCRIPTS_FOLDER_ID,
        "drive_file_id": "14sT5pzBRoKjav2xSNU1upP4RiFr6meM3",
        "reuse": "DOCUMENT_ONLY",
        "migrated_to": None,
        "notes": "Supplemental tests for MASTER products.",
    },
    {
        "name": "chatgpt_consult_test.py",
        "folder": "MASTER/SCRIPTS",
        "folder_id": MASTER_SCRIPTS_FOLDER_ID,
        "drive_file_id": "1YmSiGNXeV0GvSS5QXQawBaT9cHZWbKA9",
        "reuse": "DOCUMENT_ONLY",
        "migrated_to": None,
        "notes": "Consultation harness; not part of the scientific library.",
    },
]


def reusable_scripts() -> list[dict[str, Any]]:
    return [s for s in DRIVE_SCRIPTS if s["reuse"] == "REUSABLE_PATTERN"]


def forbidden_master_writers() -> list[dict[str, Any]]:
    return [s for s in DRIVE_SCRIPTS if s["reuse"] in {"CODEX_MASTER_ONLY", "DAY_SPECIFIC"}]
