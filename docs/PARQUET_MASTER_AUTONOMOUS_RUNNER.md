# Isolated autonomous Parquet MASTER runner

Persistent Python supervisor for unattended isolated certification.
**Default and only currently authorized mode is isolated.** Productive
Codex writes stay blocked until Phase 2 is authorized
(`docs/PARQUET_MASTER_PHASE2_RUNBOOK.md`).

## Entry points

```bash
# Preferred persistent supervisor (isolated root required)
python scripts/run_parquet_master_autonomous.py \
  --work-dir /path/to/empty-work \
  --isolated-root-folder-id <ISOLATED_ROOT> \
  --workers 4

# Existing one-shot watchdog (still isolated by default)
scripts/parquet_master_resume_watchdog.sh
```

The supervisor wraps `ArchiveRunner`. It does **not** replace or reduce
the 10 MASTER gates (9 intra-file + `CROSS_FILE_RECONSTRUCTION_PASS` +
`DRIVE_RESTORE_PASS`). SHA-256 restore, lossless compression, and
MASTER LOSSLESS 100% normalization stay on the production path.

## Behaviour

- Persistent process with a pid file and a JSONL progress log
  (`AUTONOMOUS_PROGRESS.jsonl`): timestamp, speed (files/hour), RSS and
  available RAM, planned workers, errors, verified products,
  information loss, completed days, next file, day-1 recertify flag.
- Adaptive pool: target 4 workers, scaled down by RAM/disk; suspends
  rather than forcing an unsafe worker.
- Automatic Drive download of originals; chronological commit;
  auto-advance to the next file; auto-resume after an unclean exit
  from the isolated Drive checkpoint + local state.
- `2025-09-16.parquet` remains on the recertify queue (day-1).
- Official Codex reserved folder ids, official lock/checkpoint ids, and
  `--authorize-production` are refused.

## Isolated Drive demonstration

`scripts/run_isolated_autonomous_kill_resume_demo.py` crashes the
supervisor mid-run and resumes from the persisted state. Evidence is
recorded under an isolated folder, never under official Codex.


## Production-path binding (required whenever a handover is present)

```bash
python -m futodds.parquet_master run \
  --work-dir "$WORK" \
  --isolated-root-folder-id "$ISOLATED_ROOT" \
  --handover "$HANDOVER" \
  --successor-run-id "$FUTODDS_SUCCESSOR_RUN_ID" \
  --workers 4 \
  --resume
```

`FUTODDS_ISOLATED_LOCAL_STORE` may be used only in isolated mode (refused in
production). The watchdog wraps this exact CLI and restarts it after SIGKILL.
