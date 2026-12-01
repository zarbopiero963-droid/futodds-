[CmdletBinding()]
param(
    [ValidateSet('DryRun', 'ValidatePlan', 'InitIsolated', 'Apply', 'Recover', 'Rollback', 'HardKillProbe')]
    [string]$Action = 'DryRun',
    [string]$Snapshot,
    [string]$Plan,
    [string]$CurrentPreconditions,
    [string]$InitialState,
    [string]$Workspace,
    [string]$Output,
    [string]$AsOfUtc,
    [string]$TimestampUtc,
    [int]$ClockSkewToleranceSeconds = 300,
    [int]$FencingToken = 0,
    [switch]$AuthorizeApply,
    [switch]$AuthorizedVps,
    [switch]$Pr16Approved,
    [switch]$ValidLock,
    [switch]$AuthorizeRollback
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

function Require-Value([string]$Name, [string]$Value) {
    if ([string]::IsNullOrWhiteSpace($Value)) {
        throw "Missing required parameter -$Name for action $Action"
    }
}

function Add-Output([System.Collections.Generic.List[string]]$Arguments) {
    if (-not [string]::IsNullOrWhiteSpace($Output)) {
        $Arguments.Add('--output')
        $Arguments.Add($Output)
    }
}

$Python = if ($env:FUTODDS_PYTHON) { $env:FUTODDS_PYTHON } else { 'python' }
$Arguments = [System.Collections.Generic.List[string]]::new()

if ($Action -eq 'HardKillProbe') {
    $Arguments.Add('scripts/run_consolidation_sigkill_probe.py')
} else {
    $Arguments.Add('-m')
    $Arguments.Add('futodds.parquet_master.consolidation_cli')
}

switch ($Action) {
    'DryRun' {
        Require-Value 'Snapshot' $Snapshot
        Require-Value 'AsOfUtc' $AsOfUtc
        $Arguments.Add('dry-run')
        $Arguments.Add('--snapshot'); $Arguments.Add($Snapshot)
        $Arguments.Add('--as-of-utc'); $Arguments.Add($AsOfUtc)
        $Arguments.Add('--clock-skew-tolerance-seconds')
        $Arguments.Add([string]$ClockSkewToleranceSeconds)
        Add-Output $Arguments
    }
    'ValidatePlan' {
        Require-Value 'Plan' $Plan
        $Arguments.Add('validate-plan')
        $Arguments.Add('--plan'); $Arguments.Add($Plan)
        if ($CurrentPreconditions) {
            $Arguments.Add('--current-preconditions')
            $Arguments.Add($CurrentPreconditions)
        }
        Add-Output $Arguments
    }
    'InitIsolated' {
        Require-Value 'Workspace' $Workspace
        Require-Value 'InitialState' $InitialState
        $Arguments.Add('init-isolated')
        $Arguments.Add('--workspace'); $Arguments.Add($Workspace)
        $Arguments.Add('--initial-state'); $Arguments.Add($InitialState)
        Add-Output $Arguments
    }
    'Apply' {
        Require-Value 'Plan' $Plan
        Require-Value 'Workspace' $Workspace
        Require-Value 'CurrentPreconditions' $CurrentPreconditions
        Require-Value 'TimestampUtc' $TimestampUtc
        if ($FencingToken -le 0) { throw 'Apply requires -FencingToken greater than zero' }
        if (-not ($AuthorizeApply -and $AuthorizedVps -and $Pr16Approved -and $ValidLock)) {
            throw 'Apply is fail-closed: all four authorization switches are required'
        }
        $Arguments.Add('apply')
        $Arguments.Add('--plan'); $Arguments.Add($Plan)
        $Arguments.Add('--workspace'); $Arguments.Add($Workspace)
        $Arguments.Add('--current-preconditions'); $Arguments.Add($CurrentPreconditions)
        $Arguments.Add('--fencing-token'); $Arguments.Add([string]$FencingToken)
        $Arguments.Add('--timestamp-utc'); $Arguments.Add($TimestampUtc)
        $Arguments.Add('--authorize-apply')
        $Arguments.Add('--authorized-vps')
        $Arguments.Add('--pr16-approved')
        $Arguments.Add('--valid-lock')
        Add-Output $Arguments
    }
    'Recover' {
        Require-Value 'Plan' $Plan
        Require-Value 'Workspace' $Workspace
        Require-Value 'TimestampUtc' $TimestampUtc
        if ($FencingToken -le 0) { throw 'Recover requires -FencingToken greater than zero' }
        $Arguments.Add('recover')
        $Arguments.Add('--plan'); $Arguments.Add($Plan)
        $Arguments.Add('--workspace'); $Arguments.Add($Workspace)
        $Arguments.Add('--fencing-token'); $Arguments.Add([string]$FencingToken)
        $Arguments.Add('--timestamp-utc'); $Arguments.Add($TimestampUtc)
        Add-Output $Arguments
    }
    'Rollback' {
        Require-Value 'Plan' $Plan
        Require-Value 'Workspace' $Workspace
        Require-Value 'TimestampUtc' $TimestampUtc
        if ($FencingToken -le 0) { throw 'Rollback requires -FencingToken greater than zero' }
        if (-not $AuthorizeRollback) { throw 'Rollback requires -AuthorizeRollback' }
        $Arguments.Add('rollback')
        $Arguments.Add('--plan'); $Arguments.Add($Plan)
        $Arguments.Add('--workspace'); $Arguments.Add($Workspace)
        $Arguments.Add('--fencing-token'); $Arguments.Add([string]$FencingToken)
        $Arguments.Add('--timestamp-utc'); $Arguments.Add($TimestampUtc)
        $Arguments.Add('--authorize-rollback')
        Add-Output $Arguments
    }
    'HardKillProbe' { }
}

Write-Host "FUTODDS consolidation action: $Action"
Write-Host 'Official MASTER writes: disabled by the Python backend'
if (Test-Path variable:PSNativeCommandUseErrorActionPreference) {
    $PSNativeCommandUseErrorActionPreference = $false
}
$PriorErrorActionPreference = $ErrorActionPreference
try {
    $ErrorActionPreference = 'Continue'
    & $Python @Arguments
    $NativeExitCode = $LASTEXITCODE
} finally {
    $ErrorActionPreference = $PriorErrorActionPreference
}
if ($NativeExitCode -ne 0) {
    throw "Consolidation command failed with exit code $NativeExitCode"
}
