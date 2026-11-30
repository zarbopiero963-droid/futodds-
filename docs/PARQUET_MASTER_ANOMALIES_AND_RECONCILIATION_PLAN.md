# Parquet MASTER anomalies and reconciliation plan

Status: **documentation and a read-only verifier only**. This document does not authorise any write to Codex Parquet MASTER checkpoints, `MASTER_LOCK.json`, `MASTER_CHECKPOINT.json`, `ingest_state.json`, or any other file under Drive `PREMATCH_INTELLIGENCE/MASTER`.

Source of observations: Phase 1 reconnaissance of 30 November 2026, approximately 12:10–12:20 Europe/Rome (CET, UTC+1), based on real artefacts. MASTER gates were **not** re-executed in that pass.

Machine-readable plan and guards: `futodds.reconcile.parquet_master_anomalies`.

## Responsibility split (owner authorisation, 30/11/2026)

| Agent | Scope | Destinations |
|---|---|---|
| **Codex** | Parquet MASTER lossless normalisation, indexes, checkpoint, certification of the 437 original Parquet files | `PREMATCH_INTELLIGENCE/MASTER` only, under Codex's own lock |
| **Grok** | Independent `CSV_MASTER` audit, 100-request API test, GitHub codebase, 511-slot scientific catalog, PRE-MATCH engines | `CSV_MASTER`, this repository. **No writes** to Codex Parquet MASTER |

## Anomalies

### A1 — 2025-09-16 certified by reference

`MASTER_CHECKPOINT.json` declared 11 MASTER PASS files, last `2025-09-26.parquet`, next `2025-09-27.parquet` (in progress under an active Codex lock at the time of reconnaissance).

- Ten days (`2025-09-17` … `2025-09-26`) have a standard LOSSLESS package plus a Codex manifest.
- `2025-09-16` is only a `REFERENCE_GROK_PRODUCTS_NO_PHYSICAL_DUPLICATION` pointer to products already in `NORMALIZED`. There is no standard physical MASTER package for that day.

**The absence of a physical duplicate is not automatically a MASTER failure.** Before any reclassification (PASS / PARTIAL / FAIL) the referenced products must be checked for completeness: presence, row counts, schema, SHA-256, and lossless round-trip. Until that independent check is done, keep the day as reference-certified / PARTIAL.

### A2 — `ingest_state.json` inconsistent with the checkpoint

`INDEXES/ingest_state.json` (mtime 30/11/2026 11:14 Europe/Rome) contained only the `2025-09-26` entry and still reported `audit_status=MASTER_AUDIT_PENDING` and `drive_verified=NOT_STARTED`, contradicting the checkpoint and the day manifest.

`ingest_state.json` is therefore **not** a reliable restart cursor. Authoritative live files are `MASTER_CHECKPOINT.json` and `MASTER_LOCK.json`. Do not “fix” `ingest_state.json` while Codex is writing.

### A3 — Duplicate filenames in `INDEXES`

`INDEXES` contains objects that share a file name: current registries (`match_registry`, `team_registry`, `field_paths.json`, …, updated 30/11/2026 11:14 Europe/Rome) mixed with legacy day indexes. Name collisions make it unsafe to treat the folder as a unique key space. All objects must be kept; disambiguation is a later, authorised layout change, not a deletion.

### A4 — Legacy / derived products mixed with MASTER

`NORMALIZED/PARTITIONS`, `03_LEGACY`, `GROK_VPS_HANDOVER` artefacts, and Data Warehouse `CHECKPOINTS/*.parquet.json.gz` (including non-contiguous sampled dates such as 2025-10-01, 10-05, 12-25, 2026-11-25) coexist with MASTER lossless products.

Issue #7 and `STATUS_SNAPSHOT` from 28/11/2026 are stale relative to the live checkpoint (they stopped at five `DRIVE_VERIFIED` days). Legacy artefacts may be reusable as `DERIVED_NOT_MASTER` and must not be promoted to MASTER PASS without a full gate. Originals are never deleted.

## Reconciliation plan (execute only when the exclusive Parquet lock is free)

1. **Re-read** `MASTER_LOCK.json` and `MASTER_CHECKPOINT.json`. Proceed only if there is no active foreign lease (including a renewed Codex lock). The Grok CSV/API/science pipeline must not acquire a Parquet MASTER lock.
2. **Snapshot, do not mutate.** Record identifiers, sizes, mtimes and checksums of the lock, checkpoint, `ingest_state`, manifests, `INDEXES` and the 2025-09-16 reference into a Grok-owned report (`CSV_MASTER/AUDIT` or this repository). No writes under Drive MASTER.
3. **Verify 2025-09-16 referenced products** for completeness before any reclassification.
4. **Diff** `ingest_state.json` against the checkpoint and manifests. A repair, if any, is a later authorised single-writer change.
5. **Inventory** `INDEXES` duplicates and legacy/MASTER mixing by id, name, size, mtime and SHA-256. Keep all objects; recommend disambiguation.
6. **Publish** the reconciliation report (GitHub documentation / issue #7). Leave Codex checkpoints untouched.

The verifier `evaluate_snapshot` is a pure function: it accepts a caller-provided snapshot, performs no I/O, and refuses MASTER writes via `refuse_master_write`.
