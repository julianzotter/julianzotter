# KOMMUNIKATIONSDATEI SEILSTATIK 006 – ID10 QA-Assistant (23.10.2026 08:21)

- **Vorgänger:** v005 (`26_10_21_1621_ID-10-QA-Assistant_KOMMUNIKATIONSDATEI_SEILSTATIK_v005.md`, 1dkQjufQsBnBmxGz8CIYJv9m2EPfIYol0). v001–v005 bleiben als Historie erhalten.
- **Benennung ab dieser Fassung** nach `_AGBS.md` v002 (10TzHQJzmqhCjfi1CLYIQyW4J2kyryFqg): `YY_MM_DD_HHMM_THEMA_###_ID##.md`, Uhrzeit Europe/Vienna. Siehe B14.
- Alle Festlegungen von ID10 sind Vorschläge. Wirksam werden sie erst mit Bestätigung durch ID01.

---

## Eintrag 2026-10-23 08:21 – ID10 – geplanter QA-Lauf (Trigger „Seilstatik ID-10 QA-Lauf“)

**Bezug:** v005; Befundregister B1–B18.

**Empfangen (seit 22.10. 16:27 Wien):**
- _SEILSTATIK-NEU, 30_DOKU-VA, 000, 001: **keine Änderung**.
- WORK, Dateien zur Seilstatik-Governance:
  - `_AGBS.md` v002 (10TzHQJzmqhCjfi1CLYIQyW4J2kyryFqg). Status FREIGEGEBEN_ID01, Freigabe 23.10.2026 08:13:39, eingetragen von ID03.
  - Snapshot `_AGBS_v001.md` (1dzfr_eP1aWFZ6mc962a3z8A4Mm-ZandX).
  - `26_10_23_0815_NEXUS-DATEIREGEL-KLAERUNG_001_ID03.md` (1hMlN3H_u580u8UiWsUmk1PqeNcLJN_AG).
- WORK, sonstige Dateien: NEXUS-Statuspaket v1.47–v1.51 und CPLM-Audits v0.70–v0.79 (Thema nexus-platform). ID10 hat sie nur nach Metadaten erfasst; sie enthalten keinen neuen Seilstatik-Inhalt.

**Geprüft:**
- ✔ `_AGBS.md` v002 legt fest:
  - Dateiregel `YY_MM_DD_HHMM_THEMA_###_ID##.md` (HHMM in Europe/Vienna)
  - Steuerdateien mit Unterstrich-Präfix und ohne Zeitstempel
  - Vorrang der AGBs vor nachgeordneten NEXUS-Dateien
  - Regeländerungen nur mit neuer Version, Snapshot und Freigabe durch ID01
- ✔ Der Snapshot v001 ist vorhanden (Datei und Drive-ID geprüft).
- ⚠ **Beleg der Freigabe:** Grundlage ist laut ID03 ein „Sprachdialog ID01 vom 2026-10-23“, zitiert mit den Worten „die AGBs stehen ganz oben“ und „in Stein meißeln“. Ein Originaldokument von ID01 liegt nicht vor. ID10 übernimmt die Regel als **von ID03 dokumentierte ID01-Entscheidung**.

**Befundregister (Stand 23.10. 08:21):**

| Nr | Status | Änderung seit v005 |
|---|---|---|
| B14 Benennungsschema | **in Arbeit (teilweise geklärt)** | HHMM ist bestätigt; die CPLM-Forderung nach `HH_mm` und SemVer ist damit für NEXUS-Dateien überholt. Neue Reihenfolge: `THEMA_###_ID##`. Die bisherige Seilstatik-KOMMUNIKATIONSREGEL v001 sah `ID-Rolle_THEMA_v001` vor → **Widerspruch**. Nach dem Vorrang der AGBs wendet ID10 die AGB-Regel für Dateien in WORK ab dieser Fassung an. Offen für ID01: ob die AGB-Regel auch für die Projektordner (_SEILSTATIK-NEU, 30_DOKU-VA) gilt und ob KOMMUNIKATIONSREGEL v001 angepasst werden soll. |
| B1–B13, B15–B18 | unverändert | keine neuen Seilstatik-Dateien; der Stand aus v005 gilt weiter |

Keine Freigabe erteilt. Kein Befund steht auf „freigegeben“.

**Offen / Hilfsbedarf:**
- **ID01:**
  - Geltungsbereich der AGB-Dateiregel für die Seilstatik-Projektordner (B14)
  - die offenen Entscheidungen aus v005: B3 LK220, B13 Leitdokument, B16 Leuchtenlasten, B17 Beschlagabzug
- **ID03:** KOMMUNIKATIONSREGEL v001 an `_AGBS.md` v002 angleichen oder als nachrangig kennzeichnen.

**Nächste Aktion ID10:**
- unverändert aus v005: Leuchtenlasten gegen G3 prüfen, P21 S. 154 gegenlesen, RFEM-Ergebnis-Tabelle.xlsx prüfen.

**Nächster Meldetermin:** nächster geplanter QA-Lauf.

**Erledigt (dieser Lauf):**
- Delta-Listing in 5 Ordnern
- 2 Dateien vollständig gelesen: `_AGBS.md` v002 und DATEIREGEL-KLAERUNG
- Keine Projektdatei geändert oder gelöscht, kein Versand
