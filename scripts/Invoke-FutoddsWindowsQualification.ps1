[CmdletBinding()]
param(
    [ValidateSet('PreReboot', 'PostReboot')]
    [string]$Phase = 'PreReboot',
    [string]$EvidenceDirectory = '.\windows-qualification-evidence',
    [Parameter(Mandatory = $true)]
    [ValidatePattern('^[0-9a-f]{40}$')]
    [string]$ExpectedGitSha
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$Python = if ($env:FUTODDS_PYTHON) { $env:FUTODDS_PYTHON } else { 'python' }
$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$EvidenceDirectory = [System.IO.Path]::GetFullPath($EvidenceDirectory)
$Marker = Join-Path $EvidenceDirectory 'pre-reboot.json'
$Result = Join-Path $EvidenceDirectory ("qualification-{0}.json" -f $Phase.ToLowerInvariant())
$RebootProbeDirectory = Join-Path $EvidenceDirectory 'reboot-probe-workspace'
$RebootProbeDescriptor = Join-Path $EvidenceDirectory 'reboot-probe.json'

New-Item -ItemType Directory -Force -Path $EvidenceDirectory | Out-Null
Set-Location $RepoRoot

function Invoke-Native([string[]]$Arguments) {
    & $Python @Arguments
    $Code = $LASTEXITCODE
    if ($Code -ne 0) { throw "Python command failed with exit code ${Code}: $Arguments" }
}

$ActualGitSha = (& git rev-parse HEAD).Trim()
if ($LASTEXITCODE -ne 0 -or $ActualGitSha -ne $ExpectedGitSha) {
    throw "Refusing qualification: expected git SHA $ExpectedGitSha, actual $ActualGitSha"
}

$BootTime = (Get-CimInstance -ClassName Win32_OperatingSystem -ErrorAction Stop).LastBootUpTime
$BootUtc = $BootTime.ToUniversalTime().ToString('o')
$BootFileTime = $BootTime.ToFileTimeUtc()
$StartedUtc = [DateTime]::UtcNow.ToString('o')
$Checks = [ordered]@{}

if ($Phase -eq 'PreReboot') {
    if (Test-Path $Marker) { throw 'Pre-reboot marker already exists; preserve evidence' }
    Invoke-Native @('-m', 'pytest', '-q',
        'tests/hard/test_consolidation_sigkill_probe.py',
        'tests/unit/test_parquet_master_authorized_startup.py::test_production_cli_processes_consecutive_days_with_four_workers',
        'tests/unit/test_parquet_master_autonomous.py::test_autonomous_kill_resume_from_fresh_process',
        'tests/unit/test_parquet_master_handover_transfer.py')
    $Checks['isolated_three_days_and_recovery'] = 'PASS'

    Invoke-Native @('scripts/run_consolidation_sigkill_probe.py')
    $Checks['terminate_process_persistence'] = 'PASS'

    Invoke-Native @('scripts/run_isolated_handover_transfer_sim.py',
        '--work-dir', (Join-Path $EvidenceDirectory 'handover-v2'),
        '--report', (Join-Path $EvidenceDirectory 'handover-v2.json'))
    $Handover = Get-Content (Join-Path $EvidenceDirectory 'handover-v2.json') -Raw | ConvertFrom-Json
    if (-not $Handover.successor_run_id) { throw 'Handover V2 successor_run_id is empty' }
    $Checks['handover_v2_successor_run_id'] = 'PASS'

    Invoke-Native @('scripts/run_consolidation_reboot_probe.py', 'prepare',
        '--workspace', $RebootProbeDirectory,
        '--descriptor', $RebootProbeDescriptor,
        '--report', (Join-Path $EvidenceDirectory 'reboot-probe-prepare.json'))
    $ProbeHash = (Get-FileHash -Algorithm SHA256 $RebootProbeDescriptor).Hash.ToLowerInvariant()
    $Checks['persistent_transaction_staged_for_reboot'] = 'PASS'

    [ordered]@{
        schema = 'FUTODDS_WINDOWS_QUALIFICATION_REBOOT_MARKER_V1'
        git_sha = $ActualGitSha
        created_at_utc = [DateTime]::UtcNow.ToString('o')
        computer_name = $env:COMPUTERNAME
        boot_time_utc = $BootUtc
        boot_filetime = $BootFileTime
        reboot_probe_descriptor_sha256 = $ProbeHash
        official_master_written = $false
    } | ConvertTo-Json | Set-Content -Path $Marker -Encoding utf8NoBOM
} else {
    if (-not (Test-Path $Marker -PathType Leaf)) { throw 'Missing pre-reboot marker' }
    $Before = Get-Content $Marker -Raw | ConvertFrom-Json
    if ($Before.git_sha -ne $ActualGitSha -or $Before.official_master_written -ne $false) {
        throw 'Pre-reboot marker does not match the isolated qualification contract'
    }
    if ($Before.computer_name -ne $env:COMPUTERNAME -or
        [int64]$Before.boot_filetime -le 0 -or $BootFileTime -le [int64]$Before.boot_filetime) {
        throw 'Same Windows host and a newer boot required; reboot gate NOT TESTED'
    }
    if (-not (Test-Path $RebootProbeDescriptor -PathType Leaf)) {
        throw 'Missing persistent reboot probe descriptor'
    }
    $ProbeHash = (Get-FileHash -Algorithm SHA256 $RebootProbeDescriptor).Hash.ToLowerInvariant()
    if ($ProbeHash -ne $Before.reboot_probe_descriptor_sha256) {
        throw 'Persistent reboot probe descriptor hash mismatch'
    }
    Invoke-Native @('scripts/run_consolidation_reboot_probe.py', 'verify',
        '--workspace', $RebootProbeDirectory,
        '--descriptor', $RebootProbeDescriptor,
        '--report', (Join-Path $EvidenceDirectory 'reboot-probe-verify.json'))
    $Checks['persistent_transaction_recovered_after_reboot'] = 'PASS'
    Invoke-Native @('-m', 'pytest', '-q',
        'tests/unit/test_parquet_master_authorized_startup.py::test_same_successor_resumes_without_reusing_nonce',
        'tests/unit/test_parquet_master_autonomous.py::test_autonomous_kill_resume_from_fresh_process')
    $Checks['post_reboot_resume_and_nonce_safety'] = 'PASS'
}

[ordered]@{
    schema = 'FUTODDS_WINDOWS_QUALIFICATION_RESULT_V1'
    phase = $Phase
    verdict = 'PASS'
    git_sha = $ActualGitSha
    started_at_utc = $StartedUtc
    finished_at_utc = [DateTime]::UtcNow.ToString('o')
    platform = [System.Environment]::OSVersion.ToString()
    boot_time_utc = $BootUtc
    checks = $Checks
    official_master_written = $false
    master_lock_acquired = $false
} | ConvertTo-Json -Depth 5 | Set-Content -Path $Result -Encoding utf8NoBOM

Write-Host "Qualification phase $Phase PASS. Evidence: $Result"
