# SYNC-MVP Phase 1 — Dateien (Hub-and-Spoke, rclone) — Runbook v1.0
Status: CANDIDATE (lokal getestet gegen rclone v1.68.2 mit Local-Remotes; **nicht** gegen echte Clouds/Windows)
Basis: Peer-Review 2026-11-23 (Urteil MODIFY). Phase 2 (Kalender/Mail) ist bewusst NICHT Teil dieses Stands.

## TL;DR
- Hub = lokaler, nicht synchronisierter Ordner (`NEXUS_SSOT_ROOT`, z. B. `D:\SSOT`) — **nicht** `G:\Meine Ablage\...` (Drive-for-Desktop = zweite Sync-Schicht).
- Genau **ein** `bisync`-Paar (Hub <-> Google Drive); alle weiteren Clouds nur `sync` einseitig (Backup).
- SQLite (`NEXUS_INDEX_DB`) nur lokal, nie in Cloud-Pfaden.
- Sicherungen: `--check-access`, `--max-delete`, `--backup-dir`, Single-Instance-Lock, Guard gegen leeren Hub, Heartbeat.

## Dateien
| Datei | Zweck |
|---|---|
| `tools/sync_mvp.py` | Orchestrator (`preflight` / `init` / `run`), stdlib only |
| `tools/sync_mvp_config/jobs.example.json` | Job-Liste (nach `NEXUS_SYNC_JOBS` kopieren) |
| `tools/sync_mvp_config/sync.env.example.ps1` | Env-Variablen (Kopie `sync.env.ps1`, nicht committen) |
| `tools/sync_mvp_config/register_task.ps1` | Task Scheduler (Intervall, keine Parallelstarts) |
| `tests/test_sync_mvp.py` | Unit + E2E (E2E nur mit rclone im PATH) |

## Einrichtung (Windows-Zweitrechner)
1. rclone installieren; `rclone config` -> Remotes `gdrive` (**eigene** OAuth-Client-ID), optional `sharepoint`, `dropbox`. Config nach `RCLONE_CONFIG` (Tokens: Zugriff einschraenken, Backup).
2. Hub anlegen (`D:\SSOT\WORK`), vorhandene Daten aus Drive einmalig dorthin kopieren (`rclone copy gdrive:<pfad> D:\SSOT\WORK`).
3. Env + Jobs kopieren/anpassen; `. .\sync.env.ps1`.
4. `python tools\sync_mvp.py preflight` -> muss `PREFLIGHT OK` melden.
5. `python tools\sync_mvp.py init --dry-run` (schreibt nichts), dann `init` (legt `RCLONE_TEST` an, `bisync --resync`).
6. `python tools\sync_mvp.py run --dry-run`, danach `run`.
7. `register_task.ps1` ausfuehren (Task laeuft nur bei angemeldetem Nutzer, siehe Kommentar im Skript); Energiesparmodus/Auto-Neustart pruefen.

## Verhalten / Grenzen
- Konflikte: `--conflict-resolve newer --conflict-loser num` (Verlierer bleibt als `.conflictN` erhalten).
- Geloeschte/ueberschriebene Dateien: `<remote>:_SYNC_BACKUP/<job>/<stempel>` bzw. `NEXUS_WORK_DIR\backup\<job>\<stempel>`. Aufraeumen ist manuell (keine Auto-Loeschung im MVP).
- `bisync` ist in rclone v1.68.2 noch als BETA markiert (Log-Hinweis) -> Dry-Runs + Restore-Test vor Produktivbetrieb.
- Google-native Dateien (gdoc/gsheet) werden mit `--drive-skip-gdocs` uebersprungen (nicht als Dateien syncbar).
- SharePoint aendert Office-Dateien serverseitig: im Beispiel `--ignore-size --ignore-checksum` (nur fuer einseitiges Backup; Integritaet dort nur ueber Modtime).
- Exit-Codes: 0 ok, 1 Job-Fehler, 2 Config/Preflight, 3 Lauf aktiv.

## Human-Gate vor Produktivbetrieb (aus Review)
- [ ] Quelle der Wahrheit je Datenklasse festgelegt
- [ ] Drive-for-Desktop auf dem Zweitrechner: aus oder nicht auf den Hub gerichtet
- [ ] Dry-Run + Tests: Loeschen, Umbenennen, Konflikt, Office-Datei auf SharePoint, gdoc
- [ ] Restore aus `_SYNC_BACKUP` und Cloud-Papierkorb einmal real durchgespielt
- [ ] Heartbeat-Alarm bewusst ausgeloest (Fehlerfall) und empfangen
- [ ] `rclone.conf` gesichert/zugriffsbeschraenkt; Ablaufdaten von Secrets notiert
- [ ] World4You-Protokolle (WebDAV/SFTP/…) verifiziert, bevor ein Job angelegt wird

## Phase 2
Kalender-Spiegel: siehe `docs/26_12_07_SYNC-MVP_RUNBOOK_Phase2_Kalender_v1.0.md`. Grundsatz aus dem Review: Kalender: ein Master (M365 Business), kein bidirektionaler ICS-Sync; optional einseitige Busy-Block-Spiegelung via Graph-Delta + Mapping-Tabelle. Mail: kein Sync. Start erst nach stabiler Phase 1.
