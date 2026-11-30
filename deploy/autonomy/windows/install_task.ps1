# Registers ONLY the FUTODDS-Orchestrator scheduled task.
# Does not list, disable, enable, or modify any other task, service, or pfbots app.
# The logon password, if required, is read from the environment variable
# named VPS_WINDOWS_PASSWORD at install time and is never written to disk by this script.
$ErrorActionPreference = 'Stop'
$taskName = 'FUTODDS-Orchestrator'
$repo = 'C:\pfbots\futodds'
$python = Join-Path $repo '.venv\Scripts\python.exe'
$work = Join-Path $repo 'var\autonomy'
if (-not (Test-Path $python)) { throw "Missing venv python: $python" }
New-Item -ItemType Directory -Force -Path (Join-Path $work 'logs') | Out-Null

$arg = "-m futodds.autonomy --work-dir $work --repo-root $repo --host-profile dedicated-vps --workers 1 --no-heavy supervise"
$action = New-ScheduledTaskAction -Execute $python -Argument $arg -WorkingDirectory $repo
$trigger = New-ScheduledTaskTrigger -AtStartup
$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -RestartCount 3 -RestartInterval (New-TimeSpan -Minutes 1) -ExecutionTimeLimit ([TimeSpan]::Zero) -MultipleInstances IgnoreNew -StartWhenAvailable -Priority 7
$principalEnvName = 'VPS_WINDOWS_PASSWORD'
# Register without embedding a secret in the repository or a file.
if (Get-ScheduledTask -TaskName $taskName -ErrorAction SilentlyContinue) {
  Unregister-ScheduledTask -TaskName $taskName -Confirm:$false
}
# Use the current user if no explicit logon secret is provided in the environment.
# When the named environment variable is set, Register-ScheduledTask can run
# whether the user is logged on or not. The value is not logged.
$envHasLogon = [string]::IsNullOrEmpty([Environment]::GetEnvironmentVariable($principalEnvName)) -eq $false
if ($envHasLogon) {
  $sec = ConvertTo-SecureString ([Environment]::GetEnvironmentVariable($principalEnvName)) -AsPlainText -Force
  $cred = New-Object System.Management.Automation.PSCredential ('Administrator', $sec)
  Register-ScheduledTask -TaskName $taskName -Action $action -Trigger $trigger -Settings $settings -User 'Administrator' -Password $cred.GetNetworkCredential().Password | Out-Null
} else {
  $principal = New-ScheduledTaskPrincipal -UserId 'Administrator' -LogonType Interactive -RunLevel Limited
  Register-ScheduledTask -TaskName $taskName -Action $action -Trigger $trigger -Settings $settings -Principal $principal | Out-Null
}
Write-Output "registered $taskName"
Get-ScheduledTask -TaskName $taskName | Format-List TaskName, State
