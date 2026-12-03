# Parquet MASTER distributed lock, immutability, and residual risk

This document states honestly what the protocol **guarantees** and what
**residual risk remains** after the second independent review of PR #16
at `523dc44`. That review correctly identified three defects: a weak
connector CAS with a TOCTOU window, a `create_exclusive` name check that
is not exclusive on Google Drive, and `upload_and_verify(...,
overwrite=True)` which could let a stale owner clobber certified
products.

The definitive design is: **immutable content-addressed products**,
an **authoritative conditionally published manifest**, **ticket
election instead of name-exclusivity**, **weak backends confined to
isolated mode** unless a verified single-writer handover exists, and a
**single production writer** after an explicit Codex handover (documented,
not performed).

## What is guaranteed

### Identity

A holder is identified only by `run_id` (`{uuid4.hex}:{hostname}:{boot_id}`).
PID is never identity. A missing remote `run_id` is never “same owner.”
On Windows, `boot_id` uses the OS-reported CIM `LastBootUpTime` as UTC
FILETIME, stable across processes in one boot. If the provider is unavailable
the value is `boot-unknown`, not evidence of a restart; the independent
run UUID still determines ownership.

### Ticket election (lock acquire)

Acquire does **not** treat a pre-create name check as exclusive (Google
Drive allows duplicate display names). Every acquirer **creates** a
uniquely named ticket `MASTER_LOCK_ACQUIRE__{uuid4.hex}.json` (`files.create`
always yields a new file id). The ticket basename is portable and contains
no caller-controlled text; the exact `run_id` remains in its JSON body.
Earlier tickets with the same prefix still participate in election. The winner is `min(createdTime, id)` among
tickets of the current lock generation. After create, and again after
writing `MASTER_LOCK.json`, the writer re-lists; if an earlier same-
generation ticket is now visible, it fails closed. A missing `createdTime`
on a peer is fail-closed (the writer cannot elect).

`InMemoryDriveBackend` is mutex-serialized and is linearizable for this
election. That is what the barrier tests assert over many iterations.

### Immutable products

Production `GoogleDriveStore.upload` **refuses** `overwrite=True`. Product
uploads always `files.create` a **new** object whose name is

```
{logical_stem}__run_{run_id}__sha256_{sha256}{suffix}
```

Verification is a re-download SHA-256, not a metadata hint. A previous
owner cannot overwrite a certified object: they do not hold its file id
for an in-place update, `overwrite=True` is rejected, and a late upload
under a different `run_id` creates a *different* object that readers
will not trust unless it is in the elected manifest.

### Authoritative manifest

Readers **must not** infer the certified package from loose files in
the product folder. They elect a `PRODUCTS_MANIFEST__...json`:

- highest `fencing_token` wins;
- equal top tokens with **different** `run_id`s are rejected;
- equal token + same `run_id` elects `min(createdTime, id)`;
- the elected manifest’s token and `run_id` must match the elected lock,
  or the reader fails closed.

Publication creates a **new** uniquely named manifest (never an
in-place overwrite). It is conditional on the expected prior manifest
revision / token. A stale token cannot publish. A concurrent or
interrupted second publish at the same token is elected deterministically;
the later writer fails closed if it is not the elected object.

### Backends without real atomicity

`ConnectorBridgeBackend` has **no** HTTP `If-Match`. `LocalDirBackend`
and `InMemoryDriveBackend` are test/isolated fakes. Production mode
(`isolated=False`) **refuses** every backend unless a verified Codex
single-writer handover record is present (`FUTODDS_CODEX_HANDOVER_PATH`).
This process **does not perform** that handover. See
`docs/PARQUET_MASTER_CODEX_HANDOVER.md`.

`GoogleApiBackend` sends real `If-Match` on updates (HTTP 412 →
`PreconditionFailed`). That closes lost updates of *mutable* objects
(the lock body, the checkpoint) **when the official API is used**. It
does not make a name check exclusive, which is why products and
manifests no longer rely on name exclusivity.

## Residual risk (stated honestly)

1. **Drive `files.list` is not a linearizable register.** A stale
   listing may omit an earlier ticket or manifest. Mitigations: unique
   create-only tickets, post-create and post-write re-list, fail-closed
   election, immutable products, manifest election. Residual window: if
   a later writer’s *every* list, including the post-write re-list,
   still omits an earlier same-generation ticket, that writer may
   believe it won the lock. Fencing + immutability limits the damage
   (see below).

2. **Connector-bridge TOCTOU.** `update_file_content` has no `If-Match`.
   A weak etag check (mtime/size) then overwrite still has a window.
   This backend is **isolated-only** unless a verified single-writer
   handover exists. Isolated E2E does not write official Codex.

3. **Duplicate `MASTER_LOCK.json` display names.** Two first-creates can
   produce two files of that name. Inspect / `require_unique` fail-closes
   on duplicates. Post-create election also fail-closes the loser. A
   leftover losing replica may remain in the folder; it is never treated
   as authoritative.

4. **Equal fencing tokens from different run_ids** (should not occur
   under a correctly incremented token, but is tested). Readers and
   publishers reject the ambiguity.

These windows are **not** claimed to be linearizable on live Drive.

## Why single-writer + immutability neutralises the residual window

Once an explicit, verified Codex handover is in force (mandatory live read of the official lock and checkpoint — refused if unavailable; lock RELEASED,
checkpoint SHA-256 match, a single-use nonce bound to the successor run_id, and SHA-256 integrity checksums that are not authenticated signatures), there is
**one** authorized production writer. A residual stale list cannot
empower a second authorized writer because none exists. Any
unauthorized late write:

- cannot overwrite a certified product (immutable, content-addressed,
  `overwrite=True` removed);
- cannot become the package readers trust unless it publishes a manifest
  that wins election against the prior token **and** matches the
  elected lock (a stale token / other `run_id` is rejected);
- cannot CAS-update the official checkpoint on the official API path
  without a current etag.

The residual Drive listing window therefore cannot silently replace a
certified package. The worst remaining isolated-mode failure (two
writers, one list never converges) is fail-closed inspect or a rejected
manifest, not a silent clobber of certified bytes.

Until handover is authorized by the owner, the pipeline stays in
**isolated** mode and must not write official Codex MASTER, lock,
checkpoint, LOSSLESS products, originals, or BETWATCH.
