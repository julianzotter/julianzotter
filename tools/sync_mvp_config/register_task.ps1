# Registriert den Sync als geplanten Task (Admin-PowerShell). Laeuft auch ohne Anmeldung.
param([int]$EveryMinutes = 30, [string]$Repo = "D:\NEXUS\repo", [string]$EnvFile = "D:\NEXUS\sync.env.ps1")
$cmd = ". '$EnvFile'; python '$Repo\tools\sync_mvp.py' run"
$act = New-ScheduledTaskAction -Execute "powershell.exe" -Argument "-NoProfile -Command `"$cmd`""
$trg = New-ScheduledTaskTrigger -Once -At (Get-Date) -RepetitionInterval (New-TimeSpan -Minutes $EveryMinutes)
$set = New-ScheduledTaskSettingsSet -StartWhenAvailable -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Hours 2)
Register-ScheduledTask -TaskName "NEXUS-Sync-MVP" -Action $act -Trigger $trg -Settings $set -User $env:USERNAME -RunLevel Limited
