# FUTODDS consolidation 16–18 — Windows VPS runbook

This runbook prepares the isolated consolidation software for independent
review. It does **not** authorize production, acquire `MASTER_LOCK`, or promote
anything into the official MASTER. `DryRun` is the PowerShell default.

## Preconditions

- Use a clean checkout of the approved PR #16 commit.
- Create a new, dedicated workspace. Never point `-Workspace` at an official
  Drive mount, `LOSSLESS_PRODUCTS`, checkpoint, SQLite, or manifest directory.
- Set `FUTODDS_PYTHON` only when the intended virtual-environment Python is not
  available as `python`.
- Inputs are reviewed local JSON snapshots. No secret belongs in a command,
  plan, log, or report.
- Keep `Apply` blocked until PR #16 is approved, the VPS is explicitly
  authorized, the future executor holds a valid lock, and the dry-run
  preconditions still match exactly.

```powershell
Set-Location C:\futodds
$env:FUTODDS_PYTHON = 'C:\futodds\.venv\Scripts\python.exe'
```

## 1. Dry-run (default, no official writes)

```powershell
.\scripts\Invoke-FutoddsConsolidation.ps1 `
  -Snapshot C:\futodds\inputs\snapshot-16-18.json `
  -AsOfUtc '2026-12-01T10:00:00Z' `
  -Output C:\futodds\plans\plan-16-18.json
```

Expected: deterministic machine-readable plan with `verdict`. A non-PASS
verdict blocks all later steps. Existing output files are never overwritten.

## 2. Validate the plan against current preconditions

```powershell
.\scripts\Invoke-FutoddsConsolidation.ps1 -Action ValidatePlan `
  -Plan C:\futodds\plans\plan-16-18.json `
  -CurrentPreconditions C:\futodds\inputs\current-preconditions.json `
  -Output C:\futodds\plans\validation-16-18.json
```

Expected: `PASS` only when plan hash and precondition hash recompute exactly.

## 3. Initialize an isolated workspace

```powershell
.\scripts\Invoke-FutoddsConsolidation.ps1 -Action InitIsolated `
  -Workspace C:\futodds\isolated\consolidation-16-18 `
  -InitialState C:\futodds\inputs\initial-state.json `
  -Output C:\futodds\plans\init-result.json
```

Initialization refuses a non-empty unmarked directory. The marker declares
`official=false` and the Python backend refuses official mode.

## 4. Windows forced-termination probe

```powershell
.\scripts\Invoke-FutoddsConsolidation.ps1 -Action HardKillProbe
```

On Windows, Python `Popen.kill()` uses `TerminateProcess`. Record the full git
SHA, Python version, JSON result, exit code, and UTC timestamps. Do not mark the Windows gate PASS until the result says `verdict=PASS`, `official_writes=false`,
`receipt_recovered=true`, `journal_entries_recovered=1`, and `errors=[]`.

## 4a. Native Windows qualification and reboot boundary

The qualification wrapper is pinned to the reviewed PR commit and uses only
temporary/local isolated backends. It runs the three-consecutive-day fixture,
forced termination/recovery and Handover V2 validation. It cannot apply a
migration or acquire the official lock.

During `PreReboot` it also leaves a deterministic consolidation transaction in
`STAGED` state inside an explicitly isolated persistent workspace. The reboot
marker binds the transaction descriptor with SHA-256. During `PostReboot` the
wrapper must reopen that same workspace, verify the descriptor hash, recover
the persisted stage and commit it atomically. It then verifies exactly three
manifests and 18 artifact commits. Creating a fresh transaction after reboot is
not accepted as cross-reboot evidence.

```powershell
.\scripts\Invoke-FutoddsWindowsQualification.ps1 -Phase PreReboot `
  -ExpectedGitSha '<APPROVED_PR16_FULL_SHA>' `
  -EvidenceDirectory C:\futodds\evidence\pr16-windows
```

After the controlled VPS restart, from the same checkout and evidence folder:

```powershell
.\scripts\Invoke-FutoddsWindowsQualification.ps1 -Phase PostReboot `
  -ExpectedGitSha '<APPROVED_PR16_FULL_SHA>' `
  -EvidenceDirectory C:\futodds\evidence\pr16-windows
```

Both JSON results must say `verdict=PASS`, `official_master_written=false`
and `master_lock_acquired=false`. This is a software qualification on isolated
fixtures; it is not permission to process, consolidate or certify real MASTER
Parquet files.

## 5. Recover after interruption

Use the same plan, workspace, fencing token and transaction timestamp that were
used by the interrupted isolated execution:

```powershell
.\scripts\Invoke-FutoddsConsolidation.ps1 -Action Recover `
  -Plan C:\futodds\plans\plan-16-18.json `
  -Workspace C:\futodds\isolated\consolidation-16-18 `
  -FencingToken 42 `
  -TimestampUtc '2026-12-01T10:10:00Z' `
  -Output C:\futodds\plans\recovery-result.json
```

`BLOCKED` requires investigation. `STAGED` means commit is the next possible
action; it is not permission to perform it.

## 6. Apply — documented but unauthorized here

The wrapper and Python CLI are fail-closed. Apply requires all four switches,
a positive fencing token, and exact precondition correspondence. Run this only
after a separate explicit owner authorization and independent review:

```powershell
.\scripts\Invoke-FutoddsConsolidation.ps1 -Action Apply `
  -Plan C:\futodds\plans\plan-16-18.json `
  -Workspace C:\futodds\isolated\consolidation-16-18 `
  -CurrentPreconditions C:\futodds\inputs\current-preconditions.json `
  -FencingToken 42 `
  -TimestampUtc '2026-12-01T10:10:00Z' `
  -AuthorizeApply -AuthorizedVps -Pr16Approved -ValidLock `
  -Output C:\futodds\plans\apply-result.json
```

These flags are necessary, not sufficient authorization. Current software still
operates only on the marked isolated filesystem backend and reports
`official_writes=false`.

## 7. Rollback

Rollback requires a separate explicit switch and a valid persisted receipt:

```powershell
.\scripts\Invoke-FutoddsConsolidation.ps1 -Action Rollback `
  -Plan C:\futodds\plans\plan-16-18.json `
  -Workspace C:\futodds\isolated\consolidation-16-18 `
  -FencingToken 42 `
  -TimestampUtc '2026-12-01T10:10:00Z' `
  -AuthorizeRollback `
  -Output C:\futodds\plans\rollback-result.json
```

## Evidence and stop conditions

Archive each command, exact git SHA, UTC timestamps, Python version, exit code,
stdout/stderr, plan/precondition hashes and output SHA-256. Stop and classify
`FAIL` or `BLOCKED` on any hash mismatch, schema incompatibility, missing file,
unreachable reference, clock skew, stale fencing token, partial journal line,
CAS conflict, or non-PASS verdict. File presence alone is never PASS.

The official migration, lock acquisition and Parquet processing are outside
this runbook and remain prohibited until separately authorized.
