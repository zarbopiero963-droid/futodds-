# Parquet MASTER permanent auto-resume routine

Versioned specification so any future session (Grok, Codex, Claude Code, or
another authorized agent) can resume the lossless Parquet pipeline from
**GitHub + Google Drive only**, with zero reliance on a previous machine's
`/workspace` scratch, `parquet_master_bench/`, or other temporary files.

Wrapper script (in this repository):

```bash
scripts/parquet_master_resume_watchdog.sh
scripts/run_parquet_master_autonomous.py   # persistent isolated supervisor
```

## Contract

1. Clone or pull `https://github.com/zarbopiero963-droid/futodds-.git` at the
   approved ref (usually `main` after this PR merges, or the working branch
   during review).
2. Create a **fresh empty work directory**. Do not copy products, locks, or
   checkpoints from another host.
3. Configure a production Drive backend:
   * official API: `GOOGLE_APPLICATION_CREDENTIALS` or
     `FUTODDS_DRIVE_CREDENTIALS_PATH` (service-account / OAuth file **outside
     git**), or
   * host connector: `FUTODDS_DRIVE_BRIDGE_DIR` pointing at the spool used by
     the already-authenticated Cursor/Grok Google Drive connector.
4. Set `FUTODDS_ISOLATED_ROOT_FOLDER_ID` to the isolated Drive root (E2E or
   pre-takeover). Do **not** point this at a Codex MASTER folder.
5. `FUTODDS_AUTHORIZE_TAKEOVER` stays unset until the owner explicitly
   authorizes Codex lock acquisition. The CLI still refuses an active
   non-expired *or corrupt* lock.
6. Run `scripts/parquet_master_resume_watchdog.sh` (or
   `python -m futodds.parquet_master run --isolated-root-folder-id … --resume`).
7. The runner:
   * discovers originals on Drive (437 daily Parquets),
   * imports the Codex checkpoint + LOSSLESS listing **read-only**,
   * queues `2025-09-16.parquet` for full recertification,
   * preserves genuinely certified standard days,
   * acquires the distributed Drive lock (run_id + fencing_token),
   * processes with the adaptive 4-worker pool (suspends if RAM/disk is unsafe),
   * uploads every product and re-downloads it for SHA-256 restore,
   * requires all 9 intra-file gates, `CROSS_FILE_RECONSTRUCTION_PASS` and
     `DRIVE_RESTORE_PASS` before recording `MASTER_PASS`,
   * commits chronologically to `MASTER_CHECKPOINT.json` in the isolated root,
   * resumes after SIGKILL / a new checkout from that remote checkpoint alone.

## Idempotency

Re-running the watchdog against the same isolated root skips days that already
have a `MASTER_PASS` (or a preserved Codex standard package) and continues at
the next work item. A second instance started while the lock is active and
non-expired is rejected fail-closed.

## What this routine never does

* Write Codex `MASTER_LOCK.json`, `MASTER_CHECKPOINT.json`, or
  `LOSSLESS_PRODUCTS`.
* Skip `2025-09-16` just because it precedes `2025-09-27`.
* Record `MASTER_PASS` when remote restore or cross-file evidence is missing.
* Force a worker when RAM or free disk is below the safe minimum.

For the long-running supervisor and the Phase 2 (not yet authorized) runbook, see
`docs/PARQUET_MASTER_AUTONOMOUS_RUNNER.md` and `docs/PARQUET_MASTER_PHASE2_RUNBOOK.md`.
