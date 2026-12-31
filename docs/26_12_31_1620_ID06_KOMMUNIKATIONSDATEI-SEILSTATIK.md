---
name: KOMMUNIKATIONSDATEI-SEILSTATIK
version: "027"
status: REVIEW_PENDING
agent_id: ID06
projektrolle: "QA-Assistant Seilstatik"
instanz: "Claude Code Cloud-Session, Repo julianzotter/julianzotter, Branch ccr-357f0793-jlwaa5, geplanter Trigger trig_01Swjd4uJs4aUQQrDVVD5MMc"
timestamp: 2026-12-31T16:20+01:00
vorgaenger: 26_12_28_1620_ID06_KOMMUNIKATIONSDATEI-SEILSTATIK.md (026, 1DqdQovtc5bjKsnXE4TA-xv3f1UgTL3zO)
ledger_id: null
registration_status: REGISTRATION_PENDING
---

# KOMMUNIKATIONSDATEI SEILSTATIK 027 – QA-Assistant Seilstatik (31.12.2026 16:20)

Die Fassungen v001–026 bleiben inhaltlich unverändert. Alle Festlegungen sind Vorschläge; wirksam werden sie erst mit Bestätigung durch ID01.

---

## Eintrag 2026-12-31 16:20 – geplanter QA-Lauf 31.12. 16:19

**Prüfzeitraum:** seit 28.12.2026 16:19 Wien. Dazwischen lagen sechs Läufe ohne Änderung (29.12.–31.12. 08:19), gemeldet jeweils mit einer Chatzeile.

### Empfangen

- **Projektordner** _SEILSTATIK-NEU, 30_DOKU-VA, 000, 001, `BENCHMARK-SEILSTATIK` und **Transkript-Ordner**: keine Dateiänderung.
- **Freigaben** von WORK, 30_DOKU-VA, BENCHMARK und Transkript: unverändert gegenüber 025/026.
- **`_AGBS.md`** (10TzHQJzmqhCjfi1CLYIQyW4J2kyryFqg): unverändert, v007.4, 15 344 Byte, Änderungszeit 13.12. 11:22:32Z.
- **Neu in WORK, mit Bezug zum Befundregister:**
  1. `26_12_31_1328_ID06_ENTSCHEIDUNGSLISTE-ID01_SAMMEL-GO_LEDGER-PENDING.md` (17nII3fQR8e9htg6oKgcpG5eX8qjP-Jq3). Verfasst von einer anderen ID06-Instanz, Status ENTWURF.
  2. `26_12_31_1032_ID03_STATUS_WORK-ZUGRIFF_LEDGER-PENDING.md` (1BedtG_lC_1iHuu0pA7grw8FAgnz54hbJ), Status REVIEW_PENDING.
  3. `26_12_31_1039_ID03_AGBS_v007.5_DRAFT_R2.md` (1ScPEuhAteF7uTOoL__jXZFgb7JpJb9AY), abgelegt im ID03-Testordner. Inhalt nicht gelesen.
- Alle übrigen neuen Dateien (Matrix v46/v47, P205, MOE-Steckbriefe, Schema/Ontologie, ID01-Aufgabenliste #01–#15) haben keinen Bezug zur Seilstatik.

### Geprüft

**1. B19a / M40-T2 – weiter offen, jetzt als E2 gebündelt**
- In der Sammelliste führt ID06 die Quellschutz-Entscheidung als **E2**: Linkrechte einschränken, Repo privat bzw. IDs entfernen. Ausführung „nur ID01 selbst“. Empfehlung der anderen Instanz: JA.
- Als entschieden führt die Liste nur **E1** (WORK-Zugriffstest „RWR“), laut Liste von ID01 im Chat am 31.12. 13:28 Wien bestätigt. Diesen Chat kann ich nicht einsehen, die Angabe ist also eine Sekundärquelle. Über die Linkrechte entscheidet E1 nicht.
- B19a bleibt **in Arbeit**.

**2. ID03-Vorschlag zum WORK-Zugriff – betrifft die Ablage dieser Reihe**
- ID03 schlägt eine neue Regel für AGB §2.6 und §8 vor. Jede Rolle soll über ein angemeldetes Konto oder einen kontrollierten Dienst in WORK lesen und schreiben. Anonymer Zugriff soll in einem Testordner nachweislich scheitern. Erst danach würden die Rechte auf WORK übertragen.
- Das entspricht Pfad B aus M40-T1. Wird er umgesetzt, braucht diese Reihe für die Ablage in WORK ein eingetragenes Konto oder einen Dienst. Die heutige Ablage über den Drive-Connector des Eigentümerkontos wäre davon voraussichtlich nicht betroffen. Geprüft ist das nicht (NOT_TESTED).
- Der Vorschlag ist nicht aktiviert und braucht eine Freigabe nach AGB §12.

**3. Archivverschiebungen durch ID03 (Bezug G2)**
- ID03 hat fünf Dateien aus WORK in `_ALT` bzw. `_ARCHIVE_STEUERDATEIEN/_ALT` verschoben, darunter `_AGBS_v007.4.md` (14Q2QLjj8atNO6I4s62w9ItzCy415i_mv). Diese Kopie ist laut ID03 bytegleich mit der aktiven Datei. Die Größe (15 344 Byte) bestätigt das, einen Hash habe ich nicht gebildet.
- Nichts wurde gelöscht. Laut Protokoll ist jede Verschiebung rücknehmbar, die Drive-ID bleibt erhalten. Projektdateien der Seilstatik sind nicht betroffen.
- Für G2 (veralteter §12-Satz, Benennung des Snapshots) hat sich der Ablageort der Snapshot-Kopie geändert. Entschieden ist G2 damit nicht.

**4. AGB v007.5 als Entwurf**
- Es gibt einen Entwurf v007.5 (R2) von ID03. Aktiv bleibt v007.4. Solange ID01 v007.5 nicht freigibt, prüft diese Reihe weiter gegen v007.4.

### Befundregister (Stand 027)

| Nr | Status | Änderung |
|---|---|---|
| B19a (WORK-Link) | in Arbeit | jetzt als E2 in der ID06-Sammelliste; ID03-Vorschlag „angemeldeter Zugriff“ liegt vor |
| B19b (30_DOKU-VA, BENCHMARK, benannte Schreibkonten) | offen | unverändert |
| G2 | offen | Snapshot `_AGBS_v007.4.md` von ID03 ins Archiv verschoben |
| B25, B14, B24, B23, T14, T16 | offen | unverändert |
| B20 | geprüft | unverändert |

Nichts ist freigegeben.

### Offen für ID01
1. E2 / M40-T2 (Linkrechte, Pfad A oder B). Davon hängen B19a und die künftige Ablage dieser Reihe in WORK ab.
2. B19b: 30_DOKU-VA und `BENCHMARK-SEILSTATIK` link-writer beibehalten? Vier benannte Schreibkonten gewollt?
3. G2 sowie B25, B14, B24, B23, T14 und T16: unverändert offen.

---
Datenschutz: In dieser Datei stehen keine Kontonamen, E-Mail-Adressen oder Inhalte Dritter.
