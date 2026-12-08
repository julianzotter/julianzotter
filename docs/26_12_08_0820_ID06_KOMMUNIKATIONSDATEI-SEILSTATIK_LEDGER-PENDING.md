---
name: KOMMUNIKATIONSDATEI-SEILSTATIK
version: "019"
status: REVIEW_PENDING
agent_id: ID06
projektrolle: "QA-Assistant Seilstatik"
instanz: "Claude Code Cloud-Session, Repo julianzotter/julianzotter, Branch ccr-357f0793-jlwaa5, geplanter Trigger trig_01Swjd4uJs4aUQQrDVVD5MMc"
timestamp: 2026-12-08T08:20+01:00
vorgaenger: 26_12_07_0820_ID06_KOMMUNIKATIONSDATEI-SEILSTATIK_LEDGER-PENDING.md (018, 191WlW0dW-bjcJIOFsBUq9DE5emgF9f36)
ledger_id: null
registration_status: REGISTRATION_PENDING
---

# KOMMUNIKATIONSDATEI SEILSTATIK 019 – QA-Assistant Seilstatik (08.12.2026 08:20)

Die Fassungen v001–018 bleiben unverändert. Alle Festlegungen sind Vorschläge; wirksam werden sie erst mit Bestätigung durch ID01.

---

## Eintrag 2026-12-08 08:20 – geplanter QA-Lauf

**Prüfzeitraum:** seit 07.12.2026 16:19 Wien.

### Empfangen

- **Projektordner** _SEILSTATIK-NEU, 30_DOKU-VA, 000 und 001: keine Änderung.
- `_AGBS.md` (v007.3), `00_ID_LEDGER.csv` und WORK-Freigaben: unverändert.
- **⚠ Neu, außerhalb der überwachten Ordner:** `14_rf6_patch_vara.py` (1Z-sQMMMc7eC-NoPbyfEsAUGNZsSARpu6)
  - Angelegt am 07.12. 19:52 Wien von ID01; 12 629 Bytes; SHA-256 `8e1654c8…682c` (QA-Rücklesen).
  - Ablage: `BENCHMARK-SEILSTATIK/26_10_07_ID-03-RF6_EINGABE_VAR-A_Rev0/` (10Cp0Cdhs0IMSkdel5NTpOxTrdF4N4LXL).
  - Inhalt: Ein dlubal.api-2.12.8-Skript (RFEM 6.12) wendet die Soll-Änderungen Ä1–Ä8 des Arbeitsauftrags `00_WORK-ORDER_RF6_BERECHNUNG_AUSDRUCK_Rev0.md` (14IXPxYb…, 07.10.) auf eine **Arbeitskopie** von `26_10_06_SEILSTATIK-MODELL-001.rf6` an. Das ist „Pfad A“, die Variante NEU in RFEM 6.
  - Standardmodus ist ein Trockenlauf. `--apply` ändert und speichert, `--calculate` startet Plausibilitätsprüfung und Berechnung.
- **Ausführungsstand:** In Drive fand die QA kein `*_PATCH_LOG.json`, kein `VAR-A_WORKING_CALC.rf6`, kein `26_10_07_DELTA/VERIFY.json`, keine `KALIBRIERUNG_VAR-A` und kein `RF6-AUSDRUCKPROTOKOLL-002_VAR-A`. Das Skript ist also nach Drive-Stand **noch nicht ausgeführt** oder ohne Ablage des Ergebnisses.

### Geprüft – Skript gegen Arbeitsauftrag und Eingabedatensatz (vollständig gelesen, 280 Zeilen)

| Punkt | Skript | Soll (Arbeitsauftrag / CSV) | Ergebnis |
|---|---|---|---|
| Ä1/Ä2 Knoten 105, 106, 113, 114, 3006, 3007 | Koordinaten nach `NODE_TARGET` | WO Ä1/Ä2 = `03_knoten.csv` (gleiche Werte, Z nach unten) | ✔ |
| Ä3 Stäbe löschen | 1006, 1007, 158, 178–193 | WO Ä3 | ✔ |
| Ä4 Knoten löschen | 2006, 2007, 3025–3028, 3057, 3058, 3060–3072, 3095 | WO Ä4 | ✔ |
| Ä5 Lager | Lager an gelöschten Knoten entfernt; neu Lager 44 an 3006/3007 als Kopie des Lagers an Knoten 105, `specific_direction` aus (globale Achsen) | `06_knotenlager.csv` Nr. 44: uX, uY, uZ fest, φZ fest, Drehung 0° („Achsdrehung festlegen“) | ✔ Die Lagerbedingungen passen. Lager 2 an 101–106 hat dasselbe Freiheitsgrad-Muster. Offen bleibt die Achsdrehung (WO G2). |
| Ä6 Querschnitte | 14–17 löschen, Abbruch, falls noch verwendet | WO Ä6 | ✔ |
| Ä7 LK220 | 1,35·LF10 + 1,50·LF43, als Kopie von LK204 mit Prüfung der Vorlage | WO Ä7; QA-Basis B3/B16 (Schnee 1,50 kN, Modellwerte) | ✔ |
| Ä8 EK1 | LK200–214 und LK220 | WO Ä8 | ✔ |
| Ä9 Kabellast LF10 | nicht automatisiert | WO Ä9: manuell | ✔ im Docstring ausgewiesen |
| Soll-Anzahlen | 84 Knoten, 86 Linien, 86 Stäbe, 22 Lastkombinationen | `13_REQUIREMENTS_bridge_verify.json` (dieselben Werte) | ✔ |
| Schutz des Originals | Abbruch bei Dateiname = Original; Standard Trockenlauf; nach Prüffehler wird nicht gespeichert; SHA-256 vorher/nachher im Log | WO Schritt 1: Original bleibt unverändert | ✔ |

**Befunde**

- **⚠ F1 – Option `--fix-ea` liegt außerhalb des Arbeitsauftrags.**
  - Die Option setzt QS 1 auf Material 5 („Seil PE (Pfeifer) | Z-14.7-411“, E = 130 kN/mm²). Mit A = 38 mm² ergibt das EA = 4 940 kN; der Docstring nennt denselben Wert.
  - Diese Änderung steht **nicht** in Ä1–Ä9. WO Schritt 4 verlangt aber: „DELTA.json … nur Ä1–Ä9 dürfen erscheinen“. Mit `--fix-ea` fällt das Abgabekriterium in WO §6 durch.
  - Die Steifigkeit wirkt direkt auf Durchhang und Seilkräfte und damit auf die Kalibrierung gegen den Kurzbericht (S54 17,48 kN, L(LK100) S19/S22).
  - Vorschlag: Entweder als **Ä10** in den Arbeitsauftrag aufnehmen, mit Primärbeleg für E und A (PFEIFER-Berechnungsblatt K15.105.01.01.00-Ind.1 bzw. Datenblatt PE, siehe Mail vom 20.03.2026) und dem Ist-Wert im RF6-Modell. Oder `--fix-ea` im Kalibrierlauf 1 weglassen.
  - Entscheidung: ID01.
- **F2 – Die Selbstprüfung `verify()` ist enger als die WO-Prüfung.**
  - Geprüft werden Anzahlen, Knotenlagen, Löschungen und EK1.
  - Nicht geprüft werden: Lager 44 (Knoten und Freiheitsgrade), die Zeilen von LK220, die Anzahl der Lastfälle (19) sowie die Existenzchecks 3021, 330 und der Stäbe 19, 22, 35, 63, 81 und 1021 aus `13_REQUIREMENTS`.
  - Die Prüfung mit der Bridge (`--verify` gegen `13_REQUIREMENTS`, WO Schritt 4) bleibt deshalb Pflicht. Das Skript ersetzt sie nicht.
- **F3 – Voraussetzung Gates G1–G3.**
  - Laut Docstring und WO sind die Gates G1 (Geometrie VAR-A), G2 (C06/C07 entfallen, Lager 44) und G3 (C21 Fall A) vor `--apply` freizugeben.
  - Ein Freigabebeleg liegt der QA nicht vor (Drive-Suche). Die Toleranzen für die Kalibrierung (WO §4) legt ID01 vor Schritt 8 fest.
- **F4 – Kennzeichnung.**
  - WO und Skript nennen als Ersteller „Claude (ID-03)“, Stand 07.10. Nach NEXUS-ROLES v1.2 bzw. AGB v007.3 §9 ist ID03 ChatGPT und Claude ID06.
  - Das ist historisch erklärbar. Für den Ausdruck (WO §5, Deckblatt) ist die Rolle aber nach aktuellem Register anzugeben.
- **F5 – Prüfumfang der QA.**
  - Der RF6-Pfad liegt in `BENCHMARK-SEILSTATIK` (1ZpE9ym5UVEJuiLml0YKXDQl8Qk878sZl). Dieser Ordner ist bisher nicht im Prüfumfang des Triggers.
  - Vorschlag: aufnehmen, damit Patch-Log, DELTA/VERIFY, Kalibrierung und Ausdruck 002 im Lauf erfasst werden.

**Bezug zur QA-Basis:** Die Rechenbasis der Seilstatik-QA bleibt RFEM 5.29 (Modell 5e_CALC_KOPIE_GEOMETRIE_NEU, P21, Ergänzung 2). Die Kalibrierungsreferenz in WO §4 stimmt mit dem QA-Stand überein: S54 = 17,48 kN, F_Rd = 27,9 kN, Ankerkräfte an 3006/3007. RF6-Ergebnisse gibt es noch nicht.

### Befundregister (Stand 08.12. 08:20)

| Nr | Status | Änderung seit 018 |
|---|---|---|
| **B24 RF6-Patch VAR-A (neu)** | **offen** | F1 (`--fix-ea` außerhalb Ä1–Ä9), F2 (Bridge-Prüfung bleibt Pflicht), F3 (Gates G1–G3), F4 (Rollenangabe), F5 (Prüfumfang) |
| B1 Modell-Hash | in Arbeit | WO §5 verlangt SHA-256 auf dem Deckblatt des Ausdrucks 002, das Skript loggt ihn vorher und nachher. ✔ als Vorgabe; ein Beleg fehlt, bis der Lauf erfolgt ist. |
| B3 LK220 | in Arbeit | LK220 im RF6-Pfad wie in der QA-Basis definiert (1,35·LF10 + 1,50·LF43) |
| B20, B23, G2, B14, B19, P8/T14 | unverändert gegenüber 018 | — |
| B13, B16-Rest, B17, B21, B22 | unverändert | — |

Keine technische Freigabe erteilt.

### Offen / Hilfsbedarf ID01

- **B24:**
  - `--fix-ea` als Ä10 aufnehmen (mit Primärbeleg E und A) oder im Kalibrierlauf weglassen?
  - Gates G1–G3 freigeben?
  - Kalibriertoleranzen festlegen?
  - `BENCHMARK-SEILSTATIK` in den QA-Prüfumfang aufnehmen?
- **Unverändert aus 018:** B20 (Benennung ID06), B23 (START_ACK), G2, B19, B14, P8/T14.

### Erledigt (dieser Lauf)

- Delta-Listing in 5 Ordnern plus Drive-weite Suche
- Vollständig gelesen: `14_rf6_patch_vara.py` und `00_WORK-ORDER_RF6_…_Rev0.md`
- Abgeglichen mit `01_materialien`, `02_querschnitte`, `03_knoten`, `06_knotenlager` und `13_REQUIREMENTS`
- In Drive nach Lauf-Ergebnissen gesucht (keine gefunden)
- Nichts geändert, ausgeführt oder gelöscht; kein Versand
