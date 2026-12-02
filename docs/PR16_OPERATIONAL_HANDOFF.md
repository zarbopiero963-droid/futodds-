# PR #16 — operational handoff package

This package prepares the remaining qualification work. It does not merge the
PR, write the official MASTER, acquire `MASTER_LOCK`, or authorize production.

## 1. Rebuild PL-10 from authorized PL-9

Official lineage:

1. `CSV_MASTER` lossless partitions produced PL-9.
2. PL-9 `QUERY/PL9/FEATURE_STORE` contains 25 monthly Parquet parts and
   272,119 rows in total.
3. `matches_compact.parquet` is their deterministic, lossless concatenation.
4. `futodds.profiles.incremental.build_prematch_profiles` produces
   `matches_prepared.parquet`, team profiles, league profiles and the filter
   report from that compact extract.

Verified Drive locations used to materialize the input on the VPS:

| Input | Drive ID / URL | Expected contract |
|---|---|---|
| PL-9 FEATURE_STORE | [1y_xv9sviwiHiUkzaRqx6sSx8xqftcuXq](https://drive.google.com/drive/folders/1y_xv9sviwiHiUkzaRqx6sSx8xqftcuXq) | 25 monthly parts, 272,119 total rows |
| PL-9 manifest | [1boDnR4yjCUAwQBVj8B0I9FhUisOHHUhd](https://drive.google.com/file/d/1boDnR4yjCUAwQBVj8B0I9FhUisOHHUhd/view) | names, sizes, rows, SHA-256 |
| PL-9 restore evidence | [10iNfFvKg-Vik6T0ecj9h5qEw6EhxuLve](https://drive.google.com/file/d/10iNfFvKg-Vik6T0ecj9h5qEw6EhxuLve/view) | prior bit-exact restore evidence |
| PL-10 QUERY | [1ijXVZqRrpfFAIzLVhCYgPD_D4886XykQ](https://drive.google.com/drive/folders/1ijXVZqRrpfFAIzLVhCYgPD_D4886XykQ) | reference profiles and split manifest |

The rebuild requires Python 3.12 and the pinned packages in
`requirements.lock` (`pandas`, `pyarrow`, `numpy` and the project package).
It does not require the Futodds API or any Parquet MASTER input.

The rebuild refuses an unexpected part count, row count, schema mismatch,
missing required column, empty part or existing target directory. Dry-run is
the default.

```powershell
python scripts/build_pl10_from_pl9.py `
  --feature-store 'D:\FUTODDS\PL9\FEATURE_STORE' `
  --output-dir 'D:\FUTODDS\PL10-CANDIDATE' `
  --plan 'D:\FUTODDS\evidence\pl10-dry-run.json'

# Only after reviewing the plan:
python scripts/build_pl10_from_pl9.py `
  --feature-store 'D:\FUTODDS\PL9\FEATURE_STORE' `
  --output-dir 'D:\FUTODDS\PL10-CANDIDATE' `
  --apply `
  --plan 'D:\FUTODDS\evidence\pl10-apply.json'
```

The resulting `pl10_rebuild_manifest.json` records every source SHA-256 and
every generated artifact SHA-256, byte size and row count. The candidate must
still pass `FUTODDS_STRICT_DATA=1` FULL tests before certification.

## 2. Install GitHub Actions

Required permission for the identity pushing workflow files:

- classic PAT: `workflow` scope;
- fine-grained PAT: **Workflows — Read and write**;
- GitHub App: `workflows: write`.

Never paste the token into a command, file, log or PR. Preview and install:

```powershell
.\scripts\Install-FutoddsWorkflows.ps1
.\scripts\Install-FutoddsWorkflows.ps1 -Apply
git diff -- .github/workflows
```

The script only copies reviewed templates into the working tree. It never
pushes, opens a PR or merges. FULL remains manual and fail-closed when real
datasets are unavailable.

FAST and HARD templates use a Linux/Windows matrix. FULL stays a manual
Linux job because authorized real datasets must be staged explicitly and
must never be copied into an untrusted runner by default.

## 3. Native Windows isolated trial

Use a clean clone of the reviewed HEAD and a new Drive folder that is not an
official MASTER folder. The command forces one worker and exactly three days.

```powershell
$Sha = (git rev-parse HEAD).Trim()
.\scripts\Invoke-FutoddsVpsIsolatedTrial.ps1 -Phase Validate `
  -ExpectedGitSha $Sha -IsolatedRootFolderId '<NEW_ISOLATED_FOLDER_ID>'

.\scripts\Invoke-FutoddsVpsIsolatedTrial.ps1 -Phase RunTrial `
  -ExpectedGitSha $Sha -IsolatedRootFolderId '<NEW_ISOLATED_FOLDER_ID>' `
  -InterruptAfterSeconds 30

Restart-Computer -Force

# after automatic startup / reconnect solely for evidence collection
.\scripts\Invoke-FutoddsVpsIsolatedTrial.ps1 -Phase VerifyAfterReboot `
  -ExpectedGitSha $Sha -IsolatedRootFolderId '<NEW_ISOLATED_FOLDER_ID>'
```

`RunTrial` force-kills the real isolated process, requires that it was still
running at the interruption boundary, and resumes with the same workspace.
`RunTrial` and `VerifyAfterReboot` refuse a dirty checkout or mismatched SHA.
They never pass `--authorize-production` or `--authorize-takeover` and never
acquire the official lock.

## 4. Independent review checklist

- [ ] Remote HEAD equals the SHA recorded in every evidence file.
- [ ] PL-9 has exactly 25 parts, 272,119 rows and one compatible schema.
- [ ] Source and generated SHA-256 values were independently recomputed.
- [ ] `matches_compact` retains every PL-9 row and lineage field.
- [ ] `matches_prepared` has stable UTC ordering and primary-duplicate flags.
- [ ] Team rows equal `matches * 2 * 8 windows * 3 venue splits`.
- [ ] FULL has zero FAIL, zero ERROR and no skipped REAL_DATA tests.
- [ ] Linux and Windows CI checks are attached to the reviewed SHA.
- [ ] Native Windows evidence proves one worker and an isolated root.
- [ ] The same workspace resumes after an actual VPS reboot.
- [ ] Three original consecutive days have no duplicate commits or loss.
- [ ] Handover V2 has a nonempty, linked `successor_run_id`.
- [ ] No official MASTER, checkpoint, SQLite, manifest or lock was written.
- [ ] No production merge or takeover occurred without later authorization.
