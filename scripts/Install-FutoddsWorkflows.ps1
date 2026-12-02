[CmdletBinding(SupportsShouldProcess = $true, ConfirmImpact = 'High')]
param(
    [switch]$Apply
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$Source = Join-Path $RepoRoot 'docs\ci-workflows'
$Destination = Join-Path $RepoRoot '.github\workflows'
$Names = @('ci-fast.yml', 'ci-hard.yml', 'ci-full.yml')

if (-not $Apply) {
    Write-Host 'DRY-RUN: no files written.'
    Write-Host 'Required GitHub permission: Workflows Read and write (fine-grained PAT), workflow scope (classic PAT), or workflows:write (GitHub App).'
    foreach ($Name in $Names) {
        Write-Host ("PLAN copy {0} -> {1}" -f (Join-Path $Source $Name), (Join-Path $Destination $Name))
    }
    exit 0
}

foreach ($Name in $Names) {
    if (-not (Test-Path (Join-Path $Source $Name) -PathType Leaf)) {
        throw "Missing workflow template: $Name"
    }
}
New-Item -ItemType Directory -Force -Path $Destination | Out-Null
foreach ($Name in $Names) {
    $Target = Join-Path $Destination $Name
    if (Test-Path $Target) { throw "Refusing to overwrite installed workflow: $Target" }
    Copy-Item -LiteralPath (Join-Path $Source $Name) -Destination $Target
}
Write-Host 'Workflow files installed in the working tree. Review and commit them on a branch; this script never pushes or merges.'
