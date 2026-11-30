# Removes ONLY the FUTODDS-Orchestrator scheduled task. No other task is touched.
$ErrorActionPreference = 'Stop'
$taskName = 'FUTODDS-Orchestrator'
$existing = Get-ScheduledTask -TaskName $taskName -ErrorAction SilentlyContinue
if ($null -eq $existing) {
  Write-Output "no task $taskName"
  exit 0
}
Unregister-ScheduledTask -TaskName $taskName -Confirm:$false
Write-Output "removed $taskName"
