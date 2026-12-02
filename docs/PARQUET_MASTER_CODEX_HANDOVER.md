# Official Codex → Grok single-writer handover

**This procedure is documented only. It must not be performed by this
process, and it has not been performed.** Takeover remains unauthorized
until the owner explicitly approves it after review.

The production pipeline requires exactly one writer. Official Codex
must first **release** its lock. A handover record then binds the
released lock and the official checkpoint hash to the successor
`run_id`. Production mode (`isolated=False`) refuses to start without a
verified copy of that record (`FUTODDS_CODEX_HANDOVER_PATH`), a process
`FUTODDS_SUCCESSOR_RUN_ID` that matches the record, a single-use ledger (`FUTODDS_HANDOVER_LEDGER_PATH`), and a shared
receipts folder (`FUTODDS_HANDOVER_RECEIPTS_FOLDER_ID`).

The operational steps (verified stop, final checkpoint, full
reconciliation, start of exactly one writer, controlled rollback) are
in `docs/PARQUET_MASTER_TRANSFER_PROCEDURE.md`.

## Preconditions (all must hold)

1. Official `MASTER_LOCK.json` in `CHECKPOINTS`
   (`1NTC4t1tBHVl7zju91gj5fSCB9ZLM6PiF`) is **RELEASED**. Record
   `released_at`, `owner`, and `execution_id`.
2. Official `MASTER_CHECKPOINT.json` SHA-256 is computed over the exact
   bytes just read, and matches the hash written in the record.
3. `last_master_pass` and `master_pass_files` in the checkpoint are
   copied verbatim into the record (so a later import cannot “lose”
   certified days by using a stale snapshot).
4. The successor `run_id` is generated with `make_run_id()` on the
   machine that will be the single writer, and is not reused.
5. No second agent is authorized to write official Codex folders.
6. The record is V2: it has a fresh `nonce`, a short `expires_at`, and
   is bound to that `successor_run_id`, the live checkpoint hash, and
   the live lock state. V1 records are refused.

## Live verification is mandatory

`verify_handover` / `verify_handover_live` **always** fetch the live
lock and the live checkpoint (read-only) and recompute the checkpoint
SHA-256. The file ids that are fetched come from a **pinned allowlist
in trusted config**, not from the handover record:

- Production: `OFFICIAL_MASTER_LOCK_FILE_ID` and
  `OFFICIAL_MASTER_CHECKPOINT_FILE_ID` in
  `futodds.parquet_master.config` (git).
- Isolated simulations: a create-only
  `AUTHORIZED_HANDOVER_OBJECTS.json` pin, written independently of the
  handover record.

If the record’s lock or checkpoint file id does not match the
allowlist, verification **refuses**. If either authorized object is
unavailable, unreadable, or the live hash / lock state does not match
the record, verification **refuses**. There is no optional path that
accepts a handover from the file alone, and there is no path that
trusts ids printed in the record without the allowlist.

Verification never writes to official Codex folders.

## Used-nonce registry (shared store, mandatory)

A local ledger is not sufficient: two environments would not share it.
Acceptance **requires** a shared Drive store of create-only receipts
named `HANDOVER_CONSUMED__nonce_{nonce}__run_{run_id}.json`. A missing
store is a refusal. A completely empty environment (new process, empty
local ledger) must still refuse replay by listing those receipts.
Receipts are never written into official Codex reserved folders
(`FUTODDS_HANDOVER_RECEIPTS_FOLDER_ID` in production).

## Record schema

`schema`: `PARQUET_MASTER_CODEX_HANDOVER_V2`

Required fields (see `futodds.parquet_master.handover.REQUIRED_FIELDS`):

- `official_lock_file_id`, `official_lock_status` (`RELEASED`),
  `official_lock_released_at`, `official_lock_owner`,
  `official_lock_execution_id`
- `official_checkpoint_file_id`, `official_checkpoint_sha256`
- `official_last_master_pass`, `official_master_pass_files`
- `codex_run_id` (Codex execution id or declared run_id)
- `successor_run_id`, `successor_holder`, `issued_at`
- `nonce` (32 lowercase hex characters, unique)
- `expires_at` (strictly after `issued_at`; the record is refused once expired)

### Integrity checksums are not authenticated signatures

The record carries `integrity_checksums`:

```
sha256(canonical_payload + "\n" + ROLE + "\n" + run_id)
```

`ROLE` is `CODEX` or `SUCCESSOR`. These values are **SHA-256 integrity
checksums only**. They are **not** authenticated signatures, **not**
PKI, and **not** proof of possession of a private key. Anyone who
knows the canonical payload and the declared run_ids can recompute
them. They only show that the record is internally consistent with the
run_ids it prints.

Authorization of a transfer depends on:

- mandatory live lock + live checkpoint verification (read-only),
- the nonce, expiry, and successor `run_id` binding,
- single-use consumption (local ledger plus, when configured, an
  immutable `HANDOVER_CONSUMED__{nonce}.json` receipt in a non-Codex
  folder).

An old record, an expired record, a record already consumed, or a
record whose `successor_run_id` is not this process is refused. No
additional infrastructure is purchased.

## What this process will not do

- It will not write official Codex `MASTER_LOCK.json`,
  `MASTER_CHECKPOINT.json`, `LOSSLESS_PRODUCTS`, originals, or BETWATCH.
- It will not suspend Codex.
- It will not upload, complete, or “sign” a handover record onto an
  official folder. This process does not apply authenticated signatures
  to handover records.
- It will not set `isolated=False` or honour `--authorize-takeover`
  against a live Codex lock, or without a verified, unconsumed
  handover file and a successful live fetch.

When the owner later authorizes takeover, a human review must confirm
the live RELEASED lock, the live checkpoint hash, the unconsumed
nonce, and the operational transfer checklist before any production
writer is started.
