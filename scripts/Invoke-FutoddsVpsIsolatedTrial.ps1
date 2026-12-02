[CmdletBinding()]
param(
    [ValidateSet('Validate', 'RunTrial', 'VerifyAfterReboot')]
    [string]$Phase = 'Validate',
    [Parameter(Mandatory = $true)]
    [ValidatePattern('^[0-9a-f]{40}$')]
    [string]$ExpectedGitSha,
    [Parameter(Mandatory = $true)]
    [string]$IsolatedRootFolderId,
    [string]$WorkDirectory = 'C:\FUTODDS-ISOLATED-QUALIFICATION',
    [string]$EvidenceDirectory = 'C:\FUTODDS-ISOLATED-EVIDENCE',
    [string]$Days = '2025-09-29.parquet,2025-09-30.parquet,2025-10-01.parquet',
    [ValidateRange(5, 3600)]
    [int]$InterruptAfterSeconds = 30
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$Python = if ($env:FUTODDS_PYTHON) { $env:FUTODDS_PYTHON } else { 'python' }
$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
Set-Location $RepoRoot

$ActualGitSha = (& git rev-parse HEAD).Trim()
if ($LASTEXITCODE -ne 0 -or $ActualGitSha -ne $ExpectedGitSha) {
    throw "Expected HEAD $ExpectedGitSha, actual $ActualGitSha"
}
if ((& git status --porcelain)) { throw 'Qualification requires a clean checkout' }
if ([string]::IsNullOrWhiteSpace($IsolatedRootFolderId)) { throw 'Isolated root ID is required' }

$Reserved = @(
    '1XcXnUKby9ohsCcVN97s3plB9IxY7ofa7',
    '1JRelOhLpSM1OjXWRkUITATvji6ktypa4'
)
if ($Reserved -contains $IsolatedRootFolderId) { throw 'Refusing official MASTER lock/checkpoint ID' }

New-Item -ItemType Directory -Force -Path $EvidenceDirectory | Out-Null
$PreMarker = Join-Path $EvidenceDirectory 'real-three-day-pre-reboot.json'
$PostReport = Join-Path $EvidenceDirectory 'real-three-day-post-reboot.json'

if ($Phase -eq 'Validate') {
    & $Python -m futodds.parquet_master plan-workers --workers 1
    if ($LASTEXITCODE -ne 0) { throw 'Worker planning failed' }
    Write-Host 'PASS: clean pinned HEAD, isolated root, one-worker plan. No Parquet processed.'
    exit 0
}

if ($Phase -eq 'RunTrial') {
    $TrialArgs = @(
        'scripts/run_parquet_master_autonomous.py',
        '--work-dir', $WorkDirectory,
        '--isolated-root-folder-id', $IsolatedRootFolderId,
        '--workers', '1',
        '--max-files', '3',
        '--days', $Days
    )
    $Probe = Start-Process -FilePath $Python -ArgumentList $TrialArgs -PassThru -NoNewWindow
    Start-Sleep -Seconds $InterruptAfterSeconds
    if ($Probe.HasExited) {
        throw 'Trial process exited before the forced-interruption boundary; interruption gate NOT TESTED'
    }
    Stop-Process -Id $Probe.Id -Force
    $Probe.WaitForExit()
    $InterruptedExitCode = $Probe.ExitCode

    # Resume with exactly the same isolated root, days and workspace.
    & $Python @TrialArgs
    if ($LASTEXITCODE -ne 0) { throw 'Isolated three-day trial failed' }
    [ordered]@{
        schema = 'FUTODDS_VPS_ISOLATED_REAL_TRIAL/v1'
        git_sha = $ActualGitSha
        days = $Days.Split(',')
        workers = 1
        forced_interruption_observed = $true
        interrupted_exit_code = $InterruptedExitCode
        interrupt_after_seconds = $InterruptAfterSeconds
        resumed_same_workspace = $true
        isolated_root_folder_id = $IsolatedRootFolderId
        completed_at_utc = [DateTime]::UtcNow.ToString('o')
        official_master_written = $false
        master_lock_acquired = $false
    } | ConvertTo-Json -Depth 4 | Set-Content -Path $PreMarker -Encoding utf8NoBOM
    Write-Host "Trial completed. Preserve $WorkDirectory and reboot the VPS, then run VerifyAfterReboot."
    exit 0
}

if (-not (Test-Path $PreMarker -PathType Leaf)) { throw 'Missing pre-reboot trial marker' }
$Before = Get-Content $PreMarker -Raw | ConvertFrom-Json
if ($Before.git_sha -ne $ActualGitSha -or $Before.official_master_written -ne $false) {
    throw 'Pre-reboot evidence does not match the isolated contract'
}
& $Python scripts/run_parquet_master_autonomous.py `
    --work-dir $WorkDirectory `
    --isolated-root-folder-id $IsolatedRootFolderId `
    --workers 1 `
    --max-files 3 `
    --days $Days
if ($LASTEXITCODE -ne 0) { throw 'Post-reboot resume/readback failed' }
[ordered]@{
    schema = 'FUTODDS_VPS_ISOLATED_REAL_TRIAL_POST_REBOOT/v1'
    verdict = 'PASS'
    git_sha = $ActualGitSha
    verified_at_utc = [DateTime]::UtcNow.ToString('o')
    official_master_written = $false
    master_lock_acquired = $false
} | ConvertTo-Json | Set-Content -Path $PostReport -Encoding utf8NoBOM
Write-Host "Post-reboot verification PASS: $PostReport"
