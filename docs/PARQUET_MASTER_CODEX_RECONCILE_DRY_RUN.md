# Official Codex state — read-only reconcile (dry-run)

Captured: **2026-11-30 19:23–19:24 Europe/Rome** (source timestamps are UTC;
converted below). **No writes** were made to official Codex
`MASTER_CHECKPOINT.json`, `MASTER_LOCK.json`, `LOSSLESS_PRODUCTS`,
originals, or any reserved Codex folder.

## Official live state (read-only)

| Item | Value |
|---|---|
| CHECKPOINTS folder | `1NTC4t1tBHVl7zju91gj5fSCB9ZLM6PiF` (parent official MASTER `1YY48NyTQhXCWFpwNHZ8U3VsDfCzNvFKV`) |
| `MASTER_CHECKPOINT.json` | file id `1JRelOhLpSM1OjXWRkUITATvji6ktypa4`, size 934, modified **2026-11-30 19:23:57 Europe/Rome** (`2026-11-30T18:23:57.015Z`) |
| Checkpoint `updated_at` | **2026-11-30 19:23:40 Europe/Rome** (`2026-11-30T18:23:40Z`) |
| `status` | `ACTIVE_HOURLY` |
| `last_master_pass` | **`2025-09-28.parquet`** |
| `master_pass_files` / `total_files` | **13 / 437** |
| `next_file` | `2025-09-29.parquet` |
| `drive_restore_test` / `chatgpt_consult_test` | PASS / PASS |
| Last official manifest | `MASTER_MANIFEST__2025-09-28.json` (`1WwmrcE3r-k6nwAunPngxbHEIBn7DKOlu`) |
| Official `MASTER_LOCK.json` | file id `1XcXnUKby9ohsCcVN97s3plB9IxY7ofa7`, **RELEASED** at **2026-11-30 19:24:10 Europe/Rome** (`2026-11-30T18:24:10Z`), owner `CODEX_FUTODDS_MASTER`, result `MASTER_PASS` on `2025-09-28.parquet`, `master_pass_files_after=13` |

Official LOSSLESS (`19iKUW-bLjDar09JNoyhOht0BS_mzcx2X`) day folders present:
**2025-09-17 through 2025-09-28** (12 folders). No `2025-09-16` folder
was found in LOSSLESS (16 remains the explicit recertify / PARTIAL day;
a reference manifest `MASTER_REFERENCE_MANIFEST_2025-09-16.json` exists
in the MANIFEST folder).

The ChatGPT review of PR #16 at `4762d94` cited **MASTER PASS 2025-09-27**
and a claimed **12/437**. Those days are still present. Official Codex
has since advanced by one certified day, on its own, to **2025-09-28**
and **13/437**. This workstream did not write that state and must not
overwrite it.

## Dry-run import

Command (local snapshots of the official files only):

```bash
python -m futodds.parquet_master reconcile-codex \
  --checkpoint-json docs/codex_reconcile_snapshots/OFFICIAL_MASTER_CHECKPOINT.json \
  --lossless-listing docs/codex_reconcile_snapshots/OFFICIAL_LOSSLESS_LISTING.json \
  --report docs/codex_reconcile_snapshots/DRY_RUN_IMPORT_REPORT.json
```

`import_codex_state(..., dry_run=True)` **does not persist** a checkpoint
(confirmed: the output path was not created).

Result (see `docs/codex_reconcile_snapshots/DRY_RUN_IMPORT_REPORT.json`):

- `lost_certified`: **[]** — no previously certified official day would
  be dropped or overwritten.
- `preserved` (12): `2025-09-17.parquet` … `2025-09-28.parquet`,
  including **2025-09-27** (the cited MASTER PASS) and **2025-09-28**
  (the current official last pass).
- `recertify_queue`: `2025-09-16.parquet` only (PARTIAL, as designed).
- `resume_from`: `2025-09-16.parquet`.
- Every official checkpoint field is listed in `codex_fields_preserved`
  (verbatim copy is kept on the isolated checkpoint when not dry-run).
- `listing_incomplete_days`: `2025-09-18.parquet`. The official
  LOSSLESS folder `1UGJFmKObFknoFmpsFlghDVOBwdzmdDpB` currently lists
  only two `nested_fields__2025-09-18.part-*` files (confirmed with both
  `list_folder` and `search_files` on that parent). Import **still
  preserves** 2025-09-18 because official `last_master_pass` already
  covers it. This fail-safe is tested in
  `test_incomplete_official_listing_is_still_preserved`.
- Count note: official `master_pass_files=13` versus 12 STANDARD
  LOSSLESS day folders (17–28). The 13th count may include the 16
  consult/index day, which this importer correctly leaves on the
  recertify queue rather than treating it as a standard preserved
  MASTER_PASS. No standard certified day in 17–28 is lost.

Isolated 7-day E2E products (16–22 in `PL11_E2E_ISOLATED_7DAYS`) are a
separate tree and were not written over official LOSSLESS. A future
authorized takeover must import the official checkpoint with this
dry-run-proven path before any isolated recertification of day 16.

## Snapshots in this PR (read-only copies)

- `docs/codex_reconcile_snapshots/OFFICIAL_MASTER_CHECKPOINT.json`
- `docs/codex_reconcile_snapshots/OFFICIAL_MASTER_LOCK.released.snapshot.json`
  (lock body only; unused by import)
- `docs/codex_reconcile_snapshots/OFFICIAL_LOSSLESS_LISTING.json`
- `docs/codex_reconcile_snapshots/DRY_RUN_IMPORT_REPORT.json`
