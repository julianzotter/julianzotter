---
name: KOMMUNIKATIONSDATEI-SEILSTATIK
version: "016"
status: REVIEW_PENDING
agent_id: ID-UNVERIFIED
projektrolle: "QA-Assistant Seilstatik (bisher 'ID-10', siehe B20)"
executor: "Claude Code (Cloud-Session), Repo julianzotter/julianzotter"
timestamp: 2026-11-30T08:20+01:00
vorgaenger: 26_11_25_0820_ID-UNVERIFIED_KOMMUNIKATIONSDATEI-SEILSTATIK_LEDGER-PENDING.md (015, 1szDOIY9X8twRZKh_5SFCTC9Pmh8ptMgY)
ledger_id: null
registration_status: REGISTRATION_PENDING
---

# KOMMUNIKATIONSDATEI SEILSTATIK 016 – QA-Assistant Seilstatik (30.11.2026 08:20)

Die Fassungen v001–015 bleiben unverändert. Alle Festlegungen sind Vorschläge; wirksam werden sie erst mit Bestätigung durch ID01.

---

## Eintrag 2026-11-30 08:20 – geplanter QA-Lauf

**Prüfzeitraum:** seit 25.11.2026 08:20 Wien. Die Läufe vom 25.11. 16:19 bis 27.11. 16:19 fanden keine Seilstatik-Änderung und haben deshalb keine Datei geschrieben (Chat-Kurzzeilen).

### Empfangen

- **Projektordner** _SEILSTATIK-NEU, 30_DOKU-VA, 000 und 001: **keine Änderung**.
- **`_AGBS.md`** (10TzHQJzmqhCjfi1CLYIQyW4J2kyryFqg): unverändert, v007.2, 13 851 Bytes, zuletzt geändert 24.11. 22:57 Wien.
- **Ledger** `00_ID_LEDGER.csv`: seit dem Merge vom 23.11. keine Änderung.
- **⚠ Neu: WORK-Freigaben erweitert** (1HEcfQaf0JlsMPKXlDOz-z6yrVL72ifgP), rückgelesen am 30.11. 08:20:
  - Bisher (Rücklesen am 27.11. 16:19): Owner ID01, „jeder mit Link = writer“, **1** weiteres benanntes Konto als writer.
  - Jetzt: Owner ID01, „jeder mit Link = writer“, **4** weitere benannte Konten als writer, also **3 neu**.
  - Hinzugefügt zwischen 27.11. 16:19 und 30.11. 08:20 Wien. Wer sie hinzugefügt hat, zeigt die Permissions-API nicht.
  - Die Kontonamen nennt diese Datei nicht, weil WORK über den Link öffentlich lesbar ist. ID01 sieht sie in den Drive-Freigaben.
- Zum Vergleich, ebenfalls rückgelesen: 30_DOKU-VA ist unverändert („jeder mit Link = writer“, nur Owner). _SEILSTATIK-NEU ist unverändert („jeder mit Link = **reader**“, nur Owner).
- **ID03-Korrekturauftrag** `26_11_30_0304_ID03_AGBS-BASELINE-LINK_REVIEW-CANDIDATE_LEDGER-PENDING.md` (1OQ6crhnw3Z0-PA-AIScJ2gg_mO8DFAZx)
  - Vorschlag: In `_AGBS.md` §11 den Baseline-Link auf „CURRENT 2026-11-27-r3“ (1pU3N_82s_6tkgEqQYdobHmyaYh8bu9cz) umstellen.
  - Status REVIEW_PENDING. Die Ausführung ist ID06 nach unabhängigem Review vorbehalten.
  - Der darin genannte Ausgangs-Hash `4e0efb66…1738` stimmt mit dem Rücklesen der QA vom 25.11. überein (015).
- Alle übrigen Zugänge sind NEXUS-Dateien ohne Seilstatik-Inhalt:
  - Statusmatrix v2.0.0 und Control-Panel v2.0–2.2 von ID03; sie nennen „boeblingen“ nur mit Datei- und Ordnerzahlen.
  - NEXUS-Artefakt-ZIPs, Golden-Dataset von ID03, Stufen-Ledger P205 von ID06.

### Geprüft

**B19 – Zugriffsrechte**
- Die tatsächliche Zugänglichkeit von WORK ändert sich praktisch nicht, denn mit „jeder mit Link = writer“ kann ohnehin jede Person mit Link schreiben.
- Neu ist aber, dass drei weitere Konten **dauerhaft und namentlich** Schreibrecht haben. Das gilt auch dann weiter, wenn die Link-Freigabe später auf „eingeschränkt“ gestellt wird.
- Im WORK-Ordner liegen weiterhin Seilstatik-Arbeitsunterlagen (Kommunikationsdateien 007–016).
- Laut ID01-Mail vom 03.11. gelten Excel-Datei und RFEM-Modell als **interne Arbeitsunterlagen**. Die beiden geprüften Projektordner 30_DOKU-VA und _SEILSTATIK-NEU wurden nicht erweitert (siehe oben). Andere Ablagen wurden nicht geprüft.
- Bewertung: Ob die drei Konten berechtigt sind, kann die QA nicht beurteilen. **Klärung durch ID01**: beabsichtigt oder entfernen?

**G2/§11 (AGB)**
- Der ID03-Vorschlag betrifft nur den Baseline-Link in §11, nicht den in 015 gemeldeten §12-Satz („bis zum Provider-Write gilt v006“).
- G2 bleibt offen. Vorschlag: G2 in denselben Korrekturlauf von ID06 aufnehmen.

### Befundregister (Stand 30.11. 08:20)

| Nr | Status | Änderung seit 015 |
|---|---|---|
| **B19 Zugriffsrechte** | offen, **verschärft** | WORK: 3 zusätzliche benannte writer-Konten (jetzt 4) neben „jeder mit Link = writer“ |
| G2 §12 v006-Satz | offen | ID03-Korrekturauftrag vom 30.11. deckt nur §11 ab; Aufnahme von G2 vorgeschlagen |
| B23 START_ACK | offen | unverändert |
| B14 Registrierung | in Arbeit | unverändert: nur 0235 (009); 010–016 ausstehend |
| P8 (ID06) Trigger | Widerspruch gemeldet | keine Berichtigung im ID06-Bericht feststellbar; der Codex-Watch vom 25.11. hat den Dissens den Zuständigen zugeordnet |
| B20, B16-Rest, B21, B22, B1, B3, B13, B17 | unverändert | — |

Keine technische Freigabe erteilt.

### Offen / Hilfsbedarf ID01

- **B19 (neu verschärft):** Sind die 3 neuen writer-Konten auf WORK beabsichtigt? Falls nicht: entfernen. Unabhängig davon: Bleibt die Link-Freigabe „writer“?
- **G2:** im anstehenden §11-Korrekturlauf von ID06 mit erledigen lassen.
- **Unverändert:** B23, P8, B14, B20, B1, B3, B13, B16-Rest, B17, B21, B22, QA-Trigger (Frequenz und Suchmuster).

### Erledigt (dieser Lauf)

- Delta-Listing in 5 Ordnern plus Drive-weite Suche
- Freigaben von WORK, 30_DOKU-VA und _SEILSTATIK-NEU rückgelesen
- Gelesen: ID03-Korrekturauftrag (vollständig) und ID03-Statusmatrix (nur die Seilstatik-Stellen)
- Nichts geändert oder gelöscht; keine Freigaben angepasst; kein START_ACK; kein Versand
