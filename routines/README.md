# Routinen W1–W4 — Betriebsmodell

## Stand 16.12.2026
- Betrieb als **Routinen mit frischer Session je Lauf** (Connectoren Google_Drive + Claude_Code_Remote). Damit entfällt der Zustellverzug der Session-Bindung (13./14.12.: bis 24 h).
- Jeder Lauf liest seinen Prompt-Block ab `---PROMPT---` aus der zugehörigen Datei auf `main` und holt die Vergleichsbasis (Vorindex, Vorlog, Vortags-DEVLOG) aus `_INDEX`.
- Der Drive-Connector darf fremd angelegte Dateien nicht umbenennen oder verschieben (`canEdit: false`, `canMoveItemWithinDrive: false`). W2 bleibt Vorschlagsmodus und liefert ein PowerShell-Skript für die lokale Ausführung auf `G:\Meine Ablage`.
- Sicherheitsregel (ID01, 16.12.): Entwicklungsumgebung, ein Nutzer, keine externen Endanwender. Sicherheitsfunde nur melden; keine Lösch- oder Key-Rotations-Empfehlungen. Zulässig: Hinweis auf lokales Verschieben ins Windows-Dateisystem.

| Routine | Inhalt | Cron (UTC) | Schreibt nach `_INDEX` |
|---|---|---|---|
| NACHTLAUF | W1 Drive-Indexer, W2 Inbox-Sorter, W3 Chat-Export-Ingest | `47 3 * * *` | `JJ_MM_TT_INDEX_<Wurzel>.md`, `JJ_MM_TT_SORTER_LOG.md`, `JJ_MM_TT_KB_EXPORTS_INDEX.md` |
| W4 DEV-LOG | Tagesprotokoll Drive, Routinen, Git | `47 19 * * *` | `JJ_MM_TT_DEVLOG.md` |

Maßgeblich ist jeweils der Prompt-Block ab der Zeile `---PROMPT---` in der zugehörigen Datei.

## Historie
- 07.12.–16.12.2026: Routinen feuerten in die Session „Google Drive Workflow Optimierung“ (Connector-Übergabe an neue Routinen war damals gesperrt). Abgelöst am 16.12.; die alten Routinen sind deaktiviert, nicht gelöscht.
