---
name: KOMMUNIKATIONSDATEI-SEILSTATIK
version: "022"
status: REVIEW_PENDING
agent_id: ID06
projektrolle: "QA-Assistant Seilstatik"
instanz: "Claude Code Cloud-Session, Repo julianzotter/julianzotter, Branch ccr-357f0793-jlwaa5, geplanter Trigger trig_01Swjd4uJs4aUQQrDVVD5MMc"
timestamp: 2026-12-15T16:20+01:00
vorgaenger: 26_12_14_1620_ID06_KOMMUNIKATIONSDATEI-SEILSTATIK.md (021, 1r24Nef6LwraWGY2oJXysBQzPlzqiMTvM)
ledger_id: null
registration_status: REGISTRATION_PENDING
---

# KOMMUNIKATIONSDATEI SEILSTATIK 022 – QA-Assistant Seilstatik (15.12.2026 16:20)

Die Fassungen v001–021 bleiben inhaltlich unverändert. Alle Festlegungen sind Vorschläge; wirksam werden sie erst mit Bestätigung durch ID01.

---

## Eintrag 2026-12-15 16:20 – geplante QA-Läufe 15.12. 08:19 und 16:19

**Prüfzeitraum:** seit 14.12.2026 16:20 Wien.

### Empfangen

- **Projektordner** _SEILSTATIK-NEU, 30_DOKU-VA, 000, 001 und `BENCHMARK-SEILSTATIK`: keine Dateiänderung. Für den RF6-Patch (B24) gibt es kein Lauf-Ergebnis.
- `_AGBS.md` (v007.4) und `00_ID_LEDGER.csv`: unverändert. Es gab keine weitere Umbenennung.
- **⚠ Freigaben von WORK geändert** (1HEcfQaf0JlsMPKXlDOz-z6yrVL72ifgP); Rücklesen am 15.12. 16:20 gegenüber 08:19:

| Freigabe | bis 15.12. 08:19 | ab 15.12. 16:20 |
|---|---|---|
| jeder mit Link | **writer** | **reader** |
| benannte Konten | Owner + 4 × writer | unverändert: Owner + 4 × writer |

- `26_12_15_0305_ID02_OPERATIONS-CONTROL-LIST_…` (1EYjsHi8…, Google Doc, Stand 15.12. 03:21 Wien) enthält eine Seilstatik-Aufgabe:
  - „T16 | P2 | Seilstatik Böblingen | Reconfirm report acceptance, remaining queries and invoicing … Status: NOT VERIFIED“.

### Geprüft

**1. B19 Zugriffsrechte – teilweise behoben**
- ✔ WORK ist über den Link nicht mehr für jeden beschreibbar. Der Zeitpunkt der Änderung liegt zwischen dem QA-Rücklesen am 15.12. um 08:19 und um 16:20. Wer sie vorgenommen hat, zeigt die Permissions-API nicht.
- Weiterhin offen:
  - 4 benannte writer-Konten auf WORK (3 davon neu seit 016);
  - **30_DOKU-VA** (1qsbe8O3…): „jeder mit Link = writer“, unverändert;
  - **`BENCHMARK-SEILSTATIK`** (1ZpE9ym5…, erstmals rückgelesen): „jeder mit Link = writer“. Darin liegen der RF6-Eingabedatensatz VAR-A, der Arbeitsauftrag und das Patch-Skript `14_rf6_patch_vara.py`. Jeder mit Link könnte Skript oder Datensatz ändern, bevor ID01 sie ausführt. Vor einem `--apply`-Lauf empfiehlt die QA, den SHA-256 des Skripts gegen den QA-Wert `8e1654c8…682c` aus 019 zu prüfen.
  - _SEILSTATIK-NEU: „jeder mit Link = reader“, unverändert.

**2. ID02-Aufgabe T16 – Abgleich mit dem Schriftverkehr**
- ID02 schreibt: „Outlook contains 03.11.2026 email forwarding preliminary report and cover note“.
- Laut QA-Auswertung des Schriftverkehrs (Chat vom 24.11.) gilt dagegen:
  - Die Outlook-Mail vom 03.11. (Julian → Tina, Peter; `hasAttachments: false`) enthält nur den **Begleittext**.
  - Sie bestätigt, dass bauteiler.at den Vorabzug bereits erhalten hatte. Excel und RFEM-Modell werden ausdrücklich **nicht** weitergegeben.
  - Den Versand des Vorabzugs selbst und eine Rückmeldung von LR (Weiß) hat die QA in Gmail und Outlook nicht gefunden.
- Vorschlag: T16 präzisieren auf „Vorabzug an bauteiler.at übergeben (Bestätigung vor 03.11.); Weiterleitung an LR und Rückmeldung LR nicht belegt“. Die Prüfung von Abnahme und Abrechnung bleibt bei ID01.

### Befundregister (Stand 15.12. 16:20)

| Nr | Status | Änderung seit 021 |
|---|---|---|
| **B19 Zugriffsrechte** | **in Arbeit** | WORK: Link writer → reader ✔. Offen: 4 benannte writer-Konten auf WORK; 30_DOKU-VA und `BENCHMARK-SEILSTATIK` weiter „Link = writer“ |
| B24 RF6-Patch VAR-A | offen | Ergänzung: Skript liegt in einem Ordner, den jeder mit Link beschreiben kann; Hash vor Ausführung prüfen |
| B14, G2, B20, B23, P8/T14 | unverändert | — |
| B1, B3, B13, B16-Rest, B17, B21, B22 | unverändert | — |

Keine technische Freigabe erteilt.

### Offen / Hilfsbedarf ID01

- **B19:**
  - 30_DOKU-VA und `BENCHMARK-SEILSTATIK` ebenfalls auf „Link = reader“ oder „eingeschränkt“ setzen?
  - Die 4 benannten writer-Konten auf WORK bestätigen oder entfernen?
- **T16 (ID02):** Stand Abnahme und Abrechnung Seilstatik bei LR bzw. bauteiler.at klären. Die QA stellt nur den Mail-Stand fest.
- **Unverändert:** B14, G2, B24, B20, B23, P8/T14.

### Erledigt (diese Läufe)

- Delta-Listing in 6 Ordnern plus Drive-weite Suche
- Freigaben von WORK, 30_DOKU-VA, _SEILSTATIK-NEU und `BENCHMARK-SEILSTATIK` rückgelesen
- ID02-Operations-Control-List vollständig gelesen
- Nichts geändert oder gelöscht; keine Freigaben angepasst; kein Versand
