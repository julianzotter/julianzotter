# Kopieren nach sync.env.ps1 (NICHT committen) und anpassen. Einlesen: . .\sync.env.ps1
$env:PYTHONUTF8        = "1"
$env:NEXUS_SSOT_ROOT   = "D:\SSOT"                    # Hub: lokal, NICHT in G:\ / OneDrive / Dropbox
$env:NEXUS_WORK_DIR    = "D:\NEXUS\work"              # Logs, Lock, lokale Backups
$env:NEXUS_INDEX_DB    = "D:\NEXUS\index.db"          # SQLite: nur lokal
$env:NEXUS_SYNC_JOBS   = "D:\NEXUS\jobs.json"
$env:RCLONE_CONFIG     = "D:\NEXUS\rclone.conf"       # enthaelt Tokens -> Zugriff beschraenken, sichern
# $env:RCLONE_CONFIG_PASS = "..."                     # besser: Windows Credential Manager
# $env:NEXUS_HEARTBEAT_URL = "https://hc.example/ping/<uuid>"   # optional

# --- Phase 2: Kalender-Spiegel (tools\cal_mirror.py) ---
$env:NEXUS_CAL_DB          = "D:\NEXUS\cal_mirror.db"        # SQLite nur lokal
$env:GRAPH_CLIENT_ID       = "<App-Registrierung, oeffentlicher Client, delegiert: Calendars.Read>"
$env:GRAPH_TENANT          = "<Tenant-ID oder organizations>"
$env:GRAPH_TOKEN_CACHE     = "D:\NEXUS\graph_token_cache.json"
$env:GOOGLE_TOKEN_FILE     = "D:\NEXUS\google_token.json"
$env:GOOGLE_CALENDAR_ID    = "<ID des eigenen Ziel-Kalenders 'NEXUS Busy', NICHT primary>"
$env:NEXUS_CAL_TZ          = "Europe/Vienna"
