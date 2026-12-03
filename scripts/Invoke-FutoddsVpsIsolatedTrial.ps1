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
$ExpectedDays = @($Days.Split(',') | ForEach-Object { $_.Trim() })
if ($ExpectedDays.Count -ne 3) { throw 'Exactly three consecutive originals are required' }
for ($i = 0; $i -lt 3; $i++) {
    if ($ExpectedDays[$i] -cnotmatch '^\d{4}-\d{2}-\d{2}\.parquet$') { throw 'Invalid original filename' }
    $dateInName = [datetime]::ParseExact($ExpectedDays[$i].Substring(0,10), 'yyyy-MM-dd', [cultureinfo]::InvariantCulture)
    if ($i -gt 0 -and $dateInName -ne $previousDate.AddDays(1)) { throw 'Days are not consecutive' }
    $previousDate = $dateInName
}
$Days = $ExpectedDays -join ','
if ($env:FUTODDS_ISOLATED_LOCAL_STORE -or $env:FUTODDS_DRIVE_BRIDGE_DIR) {
    throw 'Native VPS trial requires the Google Drive API, not a local store or bridge'
}
function Get-FutoddsBootTime {
    $boot = (Get-CimInstance -ClassName Win32_OperatingSystem).LastBootUpTime
    return $boot
}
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

& $Python -m futodds.parquet_master.drive_auth_probe --isolated-root-folder-id $IsolatedRootFolderId
if ($LASTEXITCODE -ne 0) { throw 'Native Drive preflight failed; no isolated workload started' }

if ($Phase -eq 'RunTrial') {
    if (Test-Path $PreMarker) { throw 'Trial already has a pre-reboot marker; preserve it and verify after reboot' }
    $TrialArgs = @(
        'scripts/run_parquet_master_autonomous.py',
        '--work-dir', $WorkDirectory,
        '--isolated-root-folder-id', $IsolatedRootFolderId,
        '--workers', '1',
        '--isolated-lease-seconds', '180',
        '--max-files', '3',
        '--days', $Days
    )
    # Start-Process joins arguments into one command line. Quote the path
    # arguments explicitly and reject ambiguous path input.
    if ($WorkDirectory.Contains('"') -or $WorkDirectory.EndsWith('\')) {
        throw 'Use an absolute trial work directory without a trailing separator or quote'
    }
    $QuotedTrialArgs = $TrialArgs.Clone()
    $QuotedTrialArgs[2] = '"' + $WorkDirectory + '"'
    $Probe = Start-Process -FilePath $Python -ArgumentList $QuotedTrialArgs -PassThru -NoNewWindow
    Start-Sleep -Seconds $InterruptAfterSeconds
    if ($Probe.HasExited) {
        throw 'Trial process exited before the forced-interruption boundary; interruption gate NOT TESTED'
    }
    # Stop-Process on the supervisor alone could leave the worker alive.
    & taskkill.exe /PID $Probe.Id /T /F | Out-Null
    if ($LASTEXITCODE -ne 0) { throw 'The worker process tree was not force-terminated' }
    $Probe.WaitForExit()
    $TerminatedBy = 'taskkill_tree'
    $InterruptedExitCode = $Probe.ExitCode

    # Resume with exactly the same isolated root, days and workspace.
    & $Python @TrialArgs
    if ($LASTEXITCODE -ne 0) { throw 'Isolated three-day trial failed' }
    $BootTime = Get-FutoddsBootTime
    [ordered]@{
        schema = 'FUTODDS_VPS_ISOLATED_REAL_TRIAL/v1'
        git_sha = $ActualGitSha
        days = $Days.Split(',')
        workers = 1
        forced_interruption_observed = $true
        termination_method = $TerminatedBy
        boot_time_utc = $BootTime.ToUniversalTime().ToString('o')
        boot_filetime = $BootTime.ToFileTimeUtc()
        computer_name = $env:COMPUTERNAME
        work_directory = [System.IO.Path]::GetFullPath($WorkDirectory)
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
if ($Before.git_sha -ne $ActualGitSha -or $Before.official_master_written -ne $false -or
    $Before.isolated_root_folder_id -ne $IsolatedRootFolderId -or
    $Before.computer_name -ne $env:COMPUTERNAME -or
    $Before.work_directory -ne [System.IO.Path]::GetFullPath($WorkDirectory) -or
    ($Before.days -join ',') -ne $Days -or
    $Before.forced_interruption_observed -ne $true) {
    throw 'Pre-reboot evidence does not match the isolated contract'
}
$CurrentBootTime = Get-FutoddsBootTime
if ([int64]$Before.boot_filetime -le 0 -or $CurrentBootTime.ToFileTimeUtc() -le [int64]$Before.boot_filetime) {
    throw 'No newer Windows boot was observed; reboot gate NOT TESTED'
}
& $Python scripts/run_parquet_master_autonomous.py `
    --work-dir $WorkDirectory `
    --isolated-root-folder-id $IsolatedRootFolderId `
    --workers 1 `
    --isolated-lease-seconds 180 `
    --max-files 3 `
    --days $Days
if ($LASTEXITCODE -ne 0) { throw 'Post-reboot resume/readback failed' }
[ordered]@{
    schema = 'FUTODDS_VPS_ISOLATED_REAL_TRIAL_POST_REBOOT/v1'
    verdict = 'PASS'
    git_sha = $ActualGitSha
    verified_at_utc = [DateTime]::UtcNow.ToString('o')
    previous_boot_time_utc = $Before.boot_time_utc
    current_boot_time_utc = $CurrentBootTime.ToUniversalTime().ToString('o')
    official_master_written = $false
    master_lock_acquired = $false
} | ConvertTo-Json | Set-Content -Path $PostReport -Encoding utf8NoBOM
Write-Host "Post-reboot verification PASS: $PostReport"
