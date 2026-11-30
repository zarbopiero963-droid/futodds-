# Parquet MASTER distributed lock: linearizability and residual windows

This document is the specification for the acquire/heartbeat/commit protocol
introduced to close the residual P0 findings in PR #16 (ChatGPT review of
`4762d94`). It describes the atomic primitives actually used, why the
InMemory backend is linearizable, and exactly which residual window remains
on live Google Drive — plus how fencing tokens close that window at the
write itself.

## Identity (PID is never identity)

A holder is identified only by `run_id`. The generator is:

```
{uuid4.hex}:{hostname}:{boot_id}
```

`boot_id` is read from `/proc/sys/kernel/random/boot_id` (fallback:
`/etc/machine-id`). Two processes on different hosts can share a PID;
therefore PID, hostname, or boot id alone is never treated as the same
owner. Official Codex locks may omit `run_id`; a missing remote `run_id`
is never "same owner". `REQUIRED_LOCK_FIELDS` stays
`(status, owner, expires_at, acquired_at)` so Codex inspect remains
compatible (active vs corrupt).

## Atomic acquire on Drive

Read-modify-write of `MASTER_LOCK.json` followed by a post-write
read-back is **not** treated as atomic acquisition.

The acquire protocol is:

1. **Create-only ticket.** Each acquirer calls `files.create` /
   `create_exclusive` for a uniquely named file
   `MASTER_LOCK_ACQUIRE__{run_id}.json` in the lock folder. Google Drive
   assigns a new file id; the name contains a globally unique `run_id`,
   so two acquirers never collide on the same object. This is the
   atomic primitive the Drive API (and the connector's `create_file`)
   actually provides. Drive allows duplicate *display* names, which is
   why the canonical lock name alone is not an exclusive create.
2. **Deterministic election.** The winner is
   `min(createdTime, file_id)` among tickets of the *current lock
   generation* (tickets whose `createdTime` is strictly after the
   canonical lock file's last write, or all tickets if no lock exists
   yet). Earlier-generation tickets from an expired or released holder
   cannot beat a new acquirer.
3. **Conditional write of `MASTER_LOCK.json`.**
   - If the canonical file exists, update it with `If-Match` / etag
     (`update_if_match`). HTTP 412 or an etag mismatch becomes
     `PreconditionFailed` → `TakeoverRefused`.
   - If it does not exist, `create_exclusive` the name
     `MASTER_LOCK.json`. A concurrent first-create is refused.
4. **Stable re-list** after create and after write (configurable
   `ticket_settle_sec` / `ticket_list_attempts`). If an earlier ticket
   of this generation becomes visible, the writer fails closed.

Heartbeat and release also require a matching `run_id` and use
If-Match CAS. Unconditional Drive overwrite of an existing
`MASTER_LOCK.json` without an etag is refused.

Local (non-Drive) acquire uses `fcntl.flock` on a sidecar, then
re-inspects.

## Linearizability of the InMemory fake

`InMemoryDriveBackend` is mutex-serialized. `create_exclusive` and
`update_if_match` run under that mutex. `createdTime` is a monotonic
fake timestamp, and etag is `rev-{n}-{md5[:12]}`. Under this fake,
ticket election + If-Match is linearizable: two concurrent acquires of
a free lock produce exactly one winner. This is what the barrier tests
in `tests/unit/test_parquet_master_lock_cas.py` assert over many
iterations.

## Residual window on live Google Drive

Google Drive folder listings are not a single-machine linearizable
register:

- A stale `files.list` may omit a ticket that was created earlier
  (the residual listing window).
- The authenticated Cursor/Grok Drive connector's
  `update_file_content` does **not** accept an `If-Match` header, and
  `get_file_metadata` does not currently return `etag` /
  `headRevisionId`. On the connector-bridge path, `update_if_match` is
  implemented as a *weak* compare: re-read `modifiedTime`+size (or
  content hash) and refuse on mismatch, then overwrite. There is a
  TOCTOU between that check and the write.
- Two `create_file` calls can also produce two files both named
  `MASTER_LOCK.json` (Drive permits duplicate names). Duplicate
  detection inherited from the earlier P0 work still fail-closes
  inspect/acquire when that happens.

Mitigations for the listing window: unique create-only tickets,
deterministic `createdTime+id` election, a settle/re-list after
create and after write, exclusive create or If-Match of the canonical
lock, and **fencing CAS on every checkpoint and product commit**.

The official API backend (`GoogleApiBackend`) sends `If-Match` and
maps HTTP 412 to `PreconditionFailed`. That path is linearizable up
to Drive's own documented etag semantics (a lost update is rejected).

## Fencing at the write itself

A separate `assert_fence()` before a write is not sufficient. Every
checkpoint `persist()` / `commit_day(..., fencing_token, run_id,
expected_etag)` and every product `commit_product_fence()`:

- carry the writer's fencing token and `run_id` in the written body;
- reject when the stored token is **greater than** the writer's token
  (`FenceError`: stale owner cannot persist);
- require etag If-Match (or exclusive create) when a Drive store is
  attached. A missing token on a Drive persist is `FenceError`.

A previous owner whose lock has been taken over therefore cannot
commit a checkpoint or a product package: the compare-and-swap happens
on the write, not only as a pre-check. Local commits without a Drive
store still allow optional fencing for unit tests.

## What the concurrency tests cover

Against the faithful InMemory fake:

- two threads synchronized by a barrier, both acquiring a free lock
  (exactly one wins, many iterations);
- identical PID + different `run_id` (not the same owner);
- concurrent heartbeats (only the holder succeeds);
- expired leases (takeover increments the fencing token);
- commit attempts by a previous owner (checkpoint and product fence
  rejected);
- etag mismatch → `PreconditionFailed`.

A live double-acquire is run by
`scripts/run_isolated_lock_cas_e2e.py` in the isolated Drive subfolder
`PL16_LOCK_CAS_E2E` (`1ubH6n7PEqUEnIKVGKtlAt9JCeVGczH4U`), never
against official Codex folders and never against the released 7-day
E2E lock/checkpoint in `PL11_E2E_ISOLATED_7DAYS`.
