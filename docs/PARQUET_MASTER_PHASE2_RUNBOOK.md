# Phase 2 — Controlled Codex → Grok transfer runbook

**Do not execute this runbook against official Codex until all of the
following are true:**

1. PR #16 has final approval.
2. An independent review of PR #16 is positive.
3. The owner gives an explicit, later authorization to start the
   productive transfer.

This process has **not** started Phase 2. It has **not** suspended
Codex, **not** disabled the official FUTODDS MASTER scheduler, **not**
written official MASTER / lock / checkpoint / LOSSLESS / originals, and
**not** started a production writer.

Until then, the autonomous runner may run **only** against an isolated
Drive root. See `docs/PARQUET_MASTER_AUTONOMOUS_RUNNER.md`.

## Goal

Hand write authority to exactly one Grok writer, preserve every
already-certified `MASTER_PASS`, then let the isolated-proven
autonomous runner complete the remaining Parquet days through 437/437,
including recertification of `2025-09-16.parquet`, with no reduction of
the 10 MASTER gates.

## Coordinated steps (after authorization only)

### 1. Coordinated stop of the Codex FUTODDS MASTER scheduler

- Ask Codex / the operator to disable cron, timer, and any trigger for
  the official writer.
- Verify the stop with `verify_writer_scheduler_stopped` (status
  `DISABLED`, triggers not armed, `auto_reactivation=forbidden`).
- Do **not** force-disable official Codex infrastructure from this
  process if the stop cannot be verified. Fail closed.

### 2. Wait for in-flight official work

- Inspect the official lock (read-only, pinned official file id
  `OFFICIAL_MASTER_LOCK_FILE_ID`).
- If `ACTIVE`, wait until the current day finishes or the lease ends
  naturally. Do not steal an active non-expired official lock.

### 3. Verify official lock release

- Live official `MASTER_LOCK.json` must be `RELEASED`.
- The file id must match the pinned allowlist in
  `futodds.parquet_master.config`. A mismatch is a refusal.

### 4. Fetch the latest official checkpoint (read-only)

- Read `OFFICIAL_MASTER_CHECKPOINT_FILE_ID` (pinned allowlist, not an
  id taken from a handover record).
- Compute SHA-256 over the exact bytes.
- Record `last_master_pass` and `master_pass_files` verbatim.

### 5. Preserve every certified MASTER PASS

- Run `reconcile-codex --dry-run` against the live official checkpoint
  and LOSSLESS listing.
- `lost_certified` must be empty.
- Queue `2025-09-16.parquet` for full recertification. Do not skip it.

### 6. Start exactly one Grok writer

- Issue / verify a V2 single-use handover (live lock + live checkpoint,
  pinned ids, shared nonce receipt). Consume the nonce.
- Start one autonomous supervisor with the official root **only after**
  the handover verifies. Never start a second writer.

The supervisor (`scripts/run_parquet_master_autonomous.py`) then:

- uses adaptive parallelism (target 4 workers, reduced by RAM/disk,
  suspends if even one worker is unsafe),
- downloads originals from Drive automatically,
- applies MASTER LOSSLESS 100% normalization, lossless compression,
  SHA-256 restore of every product, and mandatory
  `CROSS_FILE_RECONSTRUCTION_PASS`,
- writes persistent checkpoints and auto-resumes / auto-advances,
- logs speed, memory, errors, verified products, and information loss,
- continues until 437/437, including day-1 recertification,
- without reducing any MASTER control.

## Rollback

If the successor must stop after a new certified commit, follow
`docs/PARQUET_MASTER_TRANSFER_PROCEDURE.md`: immutable products of both
writers are kept; a consumed nonce is not reused.

## What this process will not do now

- Suspend or stop official Codex.
- Write official MASTER, lock, checkpoint, LOSSLESS, or originals.
- Interfere with BETWATCH or enable LIVE.
- Purchase infrastructure or spend OpenRouter budget.


## Production CLI (after authorization only)

The writer is started with the same command used in isolated tests:

```bash
python -m futodds.parquet_master run \
  --work-dir "$WORK" \
  --root-folder-id "$OFFICIAL_ROOT" \
  --authorize-takeover \
  --handover "$FUTODDS_CODEX_HANDOVER_PATH" \
  --successor-run-id "$FUTODDS_SUCCESSOR_RUN_ID" \
  --workers 4 \
  --resume
```

Until Phase 2 is authorized, this command must be pointed at an
`--isolated-root-folder-id` instead of `--root-folder-id --authorize-takeover`.

Startup on this path (no bypass flag):

1. Verify the V2 handover against the pinned official lock/checkpoint ids.
2. Bind `MasterLock` to exactly the handover `successor_run_id` (the runner
   will not invent a new run_id).
3. Require a verified previous-writer scheduler stop
   (`DISABLED`, triggers not armed, `auto_reactivation=forbidden`).
4. Consume the shared nonce receipt **before** `lock.acquire` or any other
   writer write.
5. A watchdog restart of the *same* successor sees that receipt and resumes
   without consuming the nonce again.

Detached persistence: `scripts/parquet_master_autonomous_watchdog.sh` or the
systemd --user template `scripts/futodds-parquet-master-isolated.service`.
