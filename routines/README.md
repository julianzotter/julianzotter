# Routinen W1–W4 — Betriebsmodell

## Stand 07.12.2026
- Aus einer Claude-Code-Session lassen sich in dieser Organisation keine Connector-Rechte an neue Routinen übergeben (`connectors`-Parameter gesperrt; ohne Parameter speichert die Routine keine Connectoren).
- Betrieb daher als **Routinen, die in die Session „Google Drive Workflow Optimierung“ feuern**. Diese Session hält den Google-Drive- und Claude-Code-Remote-Connector. Muster wie bei der Seilstatik-QA-Routine.
- Der Drive-Connector darf fremd angelegte Dateien nicht umbenennen oder verschieben (`canEdit: false`, `canMoveItemWithinDrive: false`). W2 bleibt Vorschlagsmodus und liefert ein PowerShell-Skript für die lokale Ausführung auf `G:\Meine Ablage`.

| Routine | Inhalt | Cron (UTC) | Schreibt nach `_INDEX` |
|---|---|---|---|
| NACHTLAUF | W1 Drive-Indexer, W2 Inbox-Sorter, W3 Chat-Export-Ingest | `0 4 * * *` | `JJ_MM_TT_INDEX_<Wurzel>.md`, `JJ_MM_TT_SORTER_LOG.md`, `JJ_MM_TT_KB_EXPORTS_INDEX.md` |
| W4 DEV-LOG | Tagesprotokoll Drive, Routinen, Git | `0 20 * * *` | `JJ_MM_TT_DEVLOG.md` |

Maßgeblich ist jeweils der Prompt-Block ab der Zeile `---PROMPT---` in der zugehörigen Datei.

## Alternative mit frischer Session je Lauf
claude.ai → Code → Routinen → „Neue Routine“, Prompt-Block einfügen, Connector Google_Drive aktivieren (W4 zusätzlich Claude_Code_Remote), „Neue Session je Lauf“. Danach die Session-gebundene Routine löschen, damit nichts doppelt läuft.
