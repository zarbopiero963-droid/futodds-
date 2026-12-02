# Operational single-writer transfer procedure

**This procedure is documented for review. It must not be performed
against official Codex by this process, and it has not been performed.**
Takeover of official MASTER remains unauthorized. The only permitted
execution of these steps is a complete simulation in an isolated Drive
folder with a fake “Codex” writer (see
`scripts/run_isolated_handover_transfer_sim.py`).

Do not keep rewriting the distributed lock. Immutable products plus
exactly one production writer, transferred operationally, is the
accepted direction.

## Goal

Transfer write authority from a previous writer (officially Codex; in
simulation, a fake Codex process) to exactly one successor, with a
verified stop, a final checkpoint, a full reconciliation, and a
controlled rollback path. SHA-256 integrity checksums on the handover
record are **not** authenticated signatures.

## Steps

### 1. Verified stop of the previous writer

1. The previous writer finishes in-flight work and does not start a new
   certification day.
2. It writes its **final checkpoint** (step 2) and then **RELEASES** its
   `MASTER_LOCK.json`.
3. Inspect the live lock (read-only). All of the following must hold:
   - `status=RELEASED`
   - `execution_id` is the previous writer’s final execution
   - no new same-generation acquire ticket has won a later election
4. **Verified stop of the previous writer’s scheduler.** Cron, timer,
   and any trigger must be `DISABLED`, not armed, with
   `auto_reactivation=forbidden`. This is a recorded status object
   (see `verify_writer_scheduler_stopped`). If the scheduler is still
   `ARMED` or could auto-reactivate, **stop**. Do not issue a handover
   record. Official Codex schedulers are not disabled by this process;
   the check is mandatory during a future authorized transfer and is
   exercised against a fake Codex writer in the isolated simulation.
5. If the live lock is `ACTIVE`, corrupt, or unreadable, **stop**. Do
   not issue a handover record.

### 2. Final checkpoint

1. Read the live checkpoint bytes (read-only) and compute SHA-256 over
   those exact bytes.
2. Record `last_master_pass` and `master_pass_files` verbatim.
3. This hash and these counts are bound into the handover record. A
   later live mismatch refuses the transfer.

### 3. Full reconciliation

1. Run a read-only reconcile of certified days against the final
   checkpoint and the product / LOSSLESS listing (`reconcile-codex
   --dry-run` on official data; the isolated simulation does the
   analogous dry-run against the fake Codex folder).
2. The transfer must not proceed if any previously certified day would
   be lost (`lost_certified` must be empty) or if the listing cannot be
   reconciled with `master_pass_files`.
3. Keep an explicit recertify queue (for official history: 2025-09-16)
   separate from preserved standard days.

### 4. Issue a single-use handover record (V2)

The record (`PARQUET_MASTER_CODEX_HANDOVER_V2`) binds:

- a fresh `nonce` (32 hex characters)
- a short `expires_at` window
- `successor_run_id` of the one intended writer
- the live checkpoint SHA-256
- the live lock `status` + `execution_id`

`integrity_checksums` are SHA-256 self-consistency bindings over the
canonical payload and the declared run_ids. **They are not
authenticated signatures.** Anyone who knows the payload and the
declared run_ids can recompute them. They do not authenticate the
previous owner.

V1 records (no nonce / expiry / single-use) are refused.

This process does **not** issue an official Codex handover.

### 5. Start exactly one successor

1. The successor fetches the **live** official (or isolated-fake)
   lock and checkpoint again (read-only), using file ids from the
   **pinned trusted allowlist**, not from the handover record. A
   mismatch, or an unavailable fetch, **refuses**.
2. `verify_handover` requires that live state, the bound
   `successor_run_id`, a non-expired nonce, and a single-use ledger
   that has not already consumed the nonce. A record for another
   `run_id` is refused.
3. On success, **consume** the nonce immediately (local ledger, and an
   immutable `HANDOVER_CONSUMED__{nonce}.json` receipt in a
   **non-Codex** folder). A second start with the same record fails.
4. Only then may the successor acquire the lock and write. After the
   lock is ACTIVE for the successor, a reused record also fails the
   live-lock `RELEASED` check.
5. New products remain immutable and content-addressed. Readers trust
   only the elected manifest / the checkpoint named in the handover
   until the successor commits a later fenced checkpoint.

### 6. Controlled rollback

Rollback is tested **after** a new certified commit by the successor,
not only before it. Results must not be lost:

1. The successor’s new products are immutable and content-addressed.
   The previous writer’s products remain immutable. Neither set is
   deleted or overwritten.
2. The previous writer’s final checkpoint is kept as an immutable
   snapshot. The successor’s new checkpoint is a distinct object.
   After the successor RELEASES the lock, both snapshots and both
   product sets are still readable; `lost_certified` stays empty.
3. Returning write authority to the previous writer (or to a different
   successor) requires a **new** V2 record (new nonce), a verified
   stop of the current writer *and* of its scheduler, and a new live
   hash against the pinned allowlist. The consumed nonce must not be
   reused or un-consumed.
4. Never write official Codex MASTER, lock, checkpoint, LOSSLESS
   originals, or BETWATCH as part of an unauthorized rollback.

## What this process will not do

- It will not suspend Codex.
- It will not write official Codex folders.
- It will not start a production writer without an explicit later
  owner authorization.
- It will not treat SHA-256 integrity checksums as signatures.
