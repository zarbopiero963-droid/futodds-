# FUTODDS PR #16: isolated Windows qualification handoff

For Grok / the Windows operator and Codex. The current review branch is
`dot/windows-full-qualification-20261203`. It extends the existing isolated
candidate `ab43ee419f5539f2d0e4f2164126ec0eb2c35619`; it does not change the
PR #16 head or the production branch. Use the exact candidate SHA whose
Windows Actions run and JUnit report were reviewed. Do not select the
moving branch tip without pinning its 40-character SHA.

## What this package covers

- D1: tracked paths fixed in the tree. Checkout the **whole** tree; no sparse
  checkout, exclusions, archive extraction, or copying around path failures.
- D3: isolated lock tickets have portable basenames; identity/fencing remains
  in their JSON. Native Windows tests verify the OS boot stamp in two fresh
  processes. That is not equivalent to rebooting the project VPS.
- D2: the native backend supports explicit refreshable Google credentials.
  Read [the Drive authentication runbook](PARQUET_MASTER_WINDOWS_DRIVE_AUTH.md).
  The tester has no authority to enroll new apps, change Drive permissions,
  change approvals, or share secrets. Do not confuse an authenticated
  connector or a successful metadata probe with recovery on the native API.

## Isolated procedure, one worker

1. Confirm that no other FUTODDS worker owns this isolated namespace. Use a
   fresh isolated output folder, a new local work directory, and a separate
   evidence directory. Originals are strictly read-only. Keep all existing
   projects and scheduled tasks untouched. Do not supply official IDs, a
   productive handover, or takeover flags.
2. On the existing Windows host, full-clone into a separate checkout and pin
   the reviewed SHA. Use Python 3.12 and PowerShell 7; use a short local path.
   Keep the credential JSON outside the repo, under the intended task
   identity with narrowly scoped ACL. These commands do not configure Drive
   or register a scheduled task:

   ```powershell
   git clone https://github.com/zarbopiero963-droid/futodds-.git C:\FUTODDS-QA
   Set-Location C:\FUTODDS-QA
   git checkout --detach '<reviewed-40-character-sha>'
   if ($LASTEXITCODE -ne 0) { throw 'Pinned SHA checkout failed' }
   py -3.12 -m venv C:\FUTODDS-QA-VENV
   $env:FUTODDS_PYTHON = 'C:\FUTODDS-QA-VENV\Scripts\python.exe'
   & $env:FUTODDS_PYTHON -m pip install -r requirements.lock
   if ($LASTEXITCODE -ne 0) { throw 'Dependency install failed' }
   & $env:FUTODDS_PYTHON -m pip install --no-build-isolation -e '.[drive]'
   if ($LASTEXITCODE -ne 0) { throw 'Drive dependency install failed' }
   & $env:FUTODDS_PYTHON scripts/check_windows_checkout_paths.py
   if ($LASTEXITCODE -ne 0) { throw 'Full checkout portability gate failed' }
   ```

3. Run the preflight under the exact intended Windows task identity. If it
   fails, stop and retain only sanitized reason codes. Never paste passwords,
   client secret JSON, tokens, private data, or full credential paths to GitHub
   or a chat. A successful preflight only proves refresh and folder metadata.
4. Use `scripts/Invoke-FutoddsVpsIsolatedTrial.ps1` with `-Phase Validate`
   then `-Phase RunTrial`, specifying the exact SHA and nonofficial Drive
   folder ID. Reuse its exact local work directory for recovery. Verify all
   three source hashes and every product redownload against checkpoint
   evidence. The script's controlled process-tree interruption is only a
   recovery PASS when an actual interruption is observed and valid durable
   state is verified. Record output in the private evidence directory.
5. The host reboot is a separate operation. **Do not reboot a shared VPS**
   unless the owner has coordinated the maintenance window and confirmed the
   other projects won't be affected. Only after a true reboot run
   `-Phase VerifyAfterReboot` from the same host/work directory and credential
   context. Capture the effective task identity, the two distinct boot
   timestamps, process and manifest/checkpoint hashes, and resume/re-read
   behavior. Do not register or restart a production task.
6. Compare native results with the hosted Actions run and Linux isolated
   evidence, keeping their workloads and authentication models distinct.
   Return only sanitized results: commit SHA, checks and counts, elapsed
   time, process interruption plus recovery, post-reboot proof, information
   loss or duplicates, and paths/IDs of private evidence to the owner.

## Remaining production gates

- Native credentials refreshed under the Windows task identity without
  interactive login, real source access, and real isolated upload/readback.
- Provider conditional-write capability must be demonstrated by a real
  isolated stale-token refusal before relying on it; a fake or a connector
  smoke test does not qualify the Google Drive API.
- Full first-three-day reconciliation, independent review of the final code
  and data evidence, real Handover V2 with nonce/receipt, explicit owner
  authorization, and established single-writer operation. PR #16 must not
  be merged or changed as part of this qualification branch.
- Hosted runner testing does not verify a shared VPS reboot, Drive login,
  live 24/7 scheduled-task behavior, or 437/437 production certification.
