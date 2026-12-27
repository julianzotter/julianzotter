# Registriert den Sync als geplanten Task (Admin-PowerShell). Laeuft nur, solange der Nutzer angemeldet ist
# (ohne Anmeldung: in der Aufgabenplanung "Unabhaengig von der Benutzeranmeldung ausfuehren" + Kennwort).
param([int]$EveryMinutes = 30, [string]$Repo = "D:\NEXUS\repo", [string]$EnvFile = "D:\NEXUS\sync.env.ps1")
$cmd = ". '$EnvFile'; python '$Repo\tools\sync_mvp.py' run"
$act = New-ScheduledTaskAction -Execute "powershell.exe" -Argument "-NoProfile -ExecutionPolicy RemoteSigned -Command `"$cmd`""
$trg = New-ScheduledTaskTrigger -Once -At (Get-Date) -RepetitionInterval (New-TimeSpan -Minutes $EveryMinutes)
$set = New-ScheduledTaskSettingsSet -StartWhenAvailable -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Hours 2)
Register-ScheduledTask -TaskName "NEXUS-Sync-MVP" -Action $act -Trigger $trg -Settings $set -User $env:USERNAME -RunLevel Limited
