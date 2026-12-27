# Registriert den Kalender-Spiegel (Phase 2) als Task. Admin-PowerShell nicht noetig.
param([int]$EveryMinutes = 15, [string]$Repo = "D:\NEXUS\repo", [string]$EnvFile = "D:\NEXUS\sync.env.ps1")
$cmd = ". '$EnvFile'; python '$Repo\tools\cal_mirror.py' run"
$act = New-ScheduledTaskAction -Execute "powershell.exe" -Argument "-NoProfile -ExecutionPolicy RemoteSigned -Command `"$cmd`""
$trg = New-ScheduledTaskTrigger -Once -At (Get-Date) -RepetitionInterval (New-TimeSpan -Minutes $EveryMinutes)
$set = New-ScheduledTaskSettingsSet -StartWhenAvailable -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Minutes 20)
Register-ScheduledTask -TaskName "NEXUS-Cal-Mirror" -Action $act -Trigger $trg -Settings $set -User $env:USERNAME -RunLevel Limited
