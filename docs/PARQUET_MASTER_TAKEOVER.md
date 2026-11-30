# Parquet MASTER takeover

This document describes the self-contained 10-gate adaptive Parquet MASTER
pipeline (`src/futodds/parquet_master/`) and the exact checklist that must
complete before Codex is suspended and before Grok acquires
`MASTER_LOCK.json`.

The package has **zero dependency** on `/workspace` or other box-only paths.
All directories are supplied by the caller. Default mode is **isolated**:
Codex `MASTER_LOCK.json`, `MASTER_CHECKPOINT.json` and `LOSSLESS_PRODUCTS`
cannot be written accidentally.

Entry point:

```bash
python -m futodds.parquet_master --help
python -m futodds.parquet_master inspect-lock --lock /path/to/MASTER_LOCK.json
python -m futodds.parquet_master resume --checkpoint /path/to/ISOLATED_CHECKPOINT.json --seed-codex-history
python -m futodds.parquet_master plan-workers --workers 4 --size 23910916
python -m futodds.parquet_master process --source 2025-09-27.parquet --work-dir ./work/2025-09-27
python -m futodds.parquet_master acquire-lock --lock /path/to/MASTER_LOCK.json --mode takeover --authorize-takeover
```

The last command is fail-closed. Isolated mode refuses the reserved
`MASTER_LOCK.json` name. Takeover mode still refuses an *active
non-expired* Codex lock, even with `--authorize-takeover`.

## 7-day isolated benchmark (PL-11)

Report artifacts (SHA-256 verified on restore) live in the isolated Drive
folder `CSV_MASTER/AUDIT/PL11_BENCH_ISOLATED`
(`1sDnPXkAvitk6MIkIDeHw4O_v3XucdHPK`):

| File | SHA-256 |
| --- | --- |
| `benchmark_report.json` | `207d0235aa0eb5dbed71d1e12615c3c77cc119925343db2c9e177ce19d0bc437` |
| `benchmark_report.md` (raw markdown, not a Google Doc) | `d4d34fe5a856d859888527b1ca2ba93ce6983dabdef347c3d521e3be00007e92` |

Host used for the benchmark: 8 vCPU, 15.6 GiB RAM, no swap.

### Compute throughput (same 5-file scaling set)

| Workers | Files / hour (compute only) | Speedup vs 1 worker | Notes |
| --- | --- | --- | --- |
| 1 | 16.57 | 1.00× | One core saturated |
| 2 | 32.54 | 1.96× | |
| **4 (recommended)** | **42.56** | **2.57×** | Peak RSS of the pipeline stayed safe |
| 8 | 43.15 | 2.60× | No meaningful gain; contention; not RAM-safe for 8 weekend files |

A mixed 7-file sequential run (including weekend-sized days) ran at
**10.22 files/hour**, expansion ratio **6.76×**. Ingest/normalize is
~60–65% of per-file time; official gate certification ~33–38%. The
bottleneck is the CPU-bound JSON walk plus the canonical SHA-256 of
`NESTED_COMPLETE_PASS`.

The planner in `workers.py` therefore *targets 4 workers* and
automatically scales down to 2 or 1 when available RAM or a large
weekend file would push peak RSS unsafely close to 15.6 GiB.

### 70 GB Drive I/O analysis

Independent review of the remaining archive, using the measured 6.76×
expansion:

| Operation | Estimated volume |
| --- | --- |
| Original archive (all 437 days) | 10.6 GB |
| Normalized lossless products (all days) | 71.7 GB |
| Products still to process (~426 days) | **~70 GB** |

Indicative *single-stream* times at the measured isolated Drive rates:

| Operation | Indicative time |
| --- | --- |
| Download originals | 1.5 h |
| Mathematical normalize + 10-gate certification | 16.3 h |
| Upload products | 12.9 h |
| Re-download for SHA-256 restore | 15.1 h |

These stages can overlap (prefetch the next original, upload and
re-download-verify the previous day's products while CPU workers
certify the current day). A wall-clock figure near **20 hours** is
only reachable with that overlapped I/O pipeline. It has been designed
and unit-tested here; it has **not** yet been demonstrated by a full
end-to-end run of the remaining 426 files. Chronological transactional
commits to the checkpoint remain strictly in calendar order regardless
of worker completion order. A SHA-256 restore mismatch is fail-closed
and blocks later days.

Planning ETAs from the 7-day report (compute, assuming overlapped I/O):

* optimistic: ~16 h at 4 workers
* realistic: ~20 h at 4 workers with slack
* conservative: ~28 h if often limited to 2 workers

## Official MASTER LOSSLESS gates

Intra-file (must all PASS before a day is eligible to commit):

1. `READ_PASS`
2. `PRESERVATION_PASS`
3. `ROUNDTRIP_PASS`
4. `TRACEABILITY_PASS`
5. `NESTED_COMPLETE_PASS`
6. `QUERY_PASS`
7. `TEMPORAL_PASS`
8. `PARTITION_SIZE_PASS`
9. `ANTI_LEAKAGE_PASS`

Cross-file, applied at chronological commit:

10. `CROSS_FILE_RECONSTRUCTION_PASS`

Specialized coverage (recorded alongside, never a substitute): SHA-256
of source and products, BACK/LAY odds, Opta items, pressure indices,
5/10/15/20 minute windows, dynamic JSON fields, `DRIVE_RESTORE_PASS`.

## Resume point

Codex checkpoint (independent verification, 11/437 claimed
`MASTER_PASS`):

* last certified file: `2025-09-26.parquet`
* next file: `2025-09-27.parquet`

`--resume` / `CheckpointStore.seed_codex_history()` preserves those 11
days and starts at `2025-09-27.parquet`. They are not re-processed from
scratch.

## Takeover checklist

Do **not** acquire `MASTER_LOCK.json` until every item below is true.

1. **Version the worker on GitHub.** This package, its tests, and this
   document are merged (or at least opened as a PR) on
   `zarbopiero963-droid/futodds-`.
2. **Suspend Codex FUTODDS automation** and confirm that no Codex
   Parquet MASTER execution is still running. The BETWATCH automation
   stays unchanged and is out of scope.
3. **Inspect the live Codex lock (read-only):**
   `python -m futodds.parquet_master inspect-lock --lock <MASTER_LOCK.json>`.
   If `active_non_expired` is true, **stop**. Do not write the lock.
4. **Acquire the exclusive lock** only with both
   `--mode takeover` and `--authorize-takeover`, and only after step 3
   shows the Codex lease is absent or expired. Target file:
   `2025-09-27.parquet`. `master_pass_files_before=11`.
5. **Process with the adaptive 4-worker pool.** The planner scales
   down automatically on memory pressure. Overlap prefetch, upload and
   remote SHA-256 restore with CPU work. Keep commits chronological
   and transactional.
6. **Certify and remotely verify every product.** A restore mismatch
   or a failed official gate is fail-closed: that day is not committed
   and later days cannot jump the queue.
7. **Do not rewrite the 11 already-certified Codex days.**

Until steps 2–4 are explicitly authorized and executed, this package
must be run in isolated mode only. Codex MASTER remains untouched.
