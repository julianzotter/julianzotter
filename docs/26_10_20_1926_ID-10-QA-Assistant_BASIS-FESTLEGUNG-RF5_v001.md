---
author: ID-10 QA-Assistant
project: 26_001 Seilstatik Böblingen – Variante NEU
version: v001
status: ID01_ENTSCHEIDUNG_DOKUMENTIERT · Hash/Inhalt noch nicht verifiziert
timestamp: 2026-10-20T19:26:59+02:00
source: Anweisung ID-01 im laufenden Gespräch (20.10.2026, ~19:25): „beide valide RF5 in den Ordner _SEILSTATIK-NEU kopiert. Bitte diese jetzt verwenden."
bezug: 26_10_20_1646_ID-10-QA-Assistant_QA-BEGLEITKONTROLLE_v001.md, Befunde B1/B2
---

# Basisfestlegung RF5 – Seilstatik Böblingen (ID-01-Entscheidung zu B1/B2)

## 1 · Festgelegte Dateien (Ordner `_SEILSTATIK-NEU`, Drive 1BqnTLGyDFoiyVx4zxxxg1E-3nnijdtoE)

| Rolle | Datei | Drive-ID | Bytes | Upload (UTC) | Herkunft lt. Drive |
|---|---|---|---|---|---|
| **REF-BESTAND** (Delta-Referenz) | `BOEB_BESTAND-5e_NEUBERECHNET_RFEM529_20260923_1437.rf5` | 1iJuUNvSDlwgsHpFHA6k4ZAFLnOTfNwGc | 45 146 112 | 2026-10-20 17:17:12 | Gleiche Größe wie die Sandbox-Datei 1Ll-9-Je21ctez7P24KCxkKt5x3HZMM9L (erstellt 23.09., geändert 08.10.) |
| **BASIS-NEU** (Rechenmodell Variante NEU) | `_SEILNETZ_RF5-C06-C07_ID-01.rf5` | 1QNt1YiGMFXMaBrCrUTQZmW24oUIVuFq7 | 11 681 792 | 2026-10-20 17:17:13 | Neueste Kopie; drei weitere Dateien gleicher Größe s. §3 |

## 2 · Rollen im Rechenablauf

- REF-BESTAND = 5e, in RFEM 5.29 neu gerechnet. Das ist die Delta-Referenz mit **derselben Solver-Version** wie Variante NEU.
- BASIS-NEU = das Modell für alle neuen Läufe, d. h. LK100–LK218, RK1/RK2 und **LK220**.
- `01_MODELL…20261008.rf5` (Hash 597F… ≠ Manifest 520E…) wird **nicht mehr als Basis verwendet**, bleibt aber als Beleg für R1 erhalten.

## 3 · Hinweise der QA (ohne Wertung der Entscheidung)

| # | Hinweis | Folge |
|---|---|---|
| H-B1 | Im Projektordner liegen **4 Dateien mit 11 681 792 B**: `…ID-01.rf5` (1w2KZ…, 07:27Z), `…ID-01 - Kopie.rf5` (1tEcv…), `…ID-01.1.rf5` (1GLdy…, 13:51Z) und die neue 1QNt… (17:17Z). Zwei davon heißen gleich. | Verbindlich ist nur die Drive-ID **1QNt1YiG…**. Die übrigen in `99_ARCHIV` verschieben. Gleiche Größe belegt keine Identität. |
| H-B2 | 11,7 MB entspricht ungefähr der Größe `VAR-NEU_20261008.rf5bak` (11 575 296 B), gerechnete Modelle haben 45–47 MB. | **Vermutung:** BASIS-NEU ist ohne Ergebnisse gespeichert und muss vor jeder Auswertung gerechnet werden. In RFEM prüfen. |
| H-B3 | SHA-256 nicht ermittelbar (Drive-Download über 10 MB in dieser Umgebung gesperrt). | Hash lokal erfassen (§4) und hier nachtragen. |
| H-B4 | Die Ergebnisse von R1 (14.10.) stammen aus `01_MODELL…`, nicht aus BASIS-NEU. | Ergebnisse aus R1 und dem Vorabzug V0.2 gelten bis zum Neulauf als **vorläufig**. |

## 4 · Pflichtschritte vor dem Rechnen (Gate „Basis verifiziert")

1. **Hash** (PowerShell, lokal):
   ```powershell
   Get-FileHash "G:\Meine Ablage\_SEILSTATIK-NEU\BOEB_BESTAND-5e_NEUBERECHNET_RFEM529_20260923_1437.rf5","G:\Meine Ablage\_SEILSTATIK-NEU\_SEILNETZ_RF5-C06-C07_ID-01.rf5" -Algorithm SHA256 | Format-List Path,Hash
   ```
2. **Input-Diff BASIS-NEU ↔ REF-BESTAND**, Soll:
   - Knoten 3006 = 142,648 / 58,743 / +0,452 und 3007 = 161,883 / 44,239 / +0,452
   - 1006/1007 und 2006/2007 entfernt, 3006/3007 gelenkig gelagert
   - Alle übrigen Knoten, Stäbe, Querschnitte, 19 LF, 21 LK und 2 RK identisch
   - Befunde B5 (LF31/LF32/LF52) in **beiden** Dateien prüfen
3. **Lauf** Th. III. Ordnung (RFEM 5.29). Konvergenz, Meldungen und Laufzeit protokollieren.
4. **LK220** = 1,35·LF10 + 1,50·LF43 als dokumentierte Ergänzung (Ergänzung 2, 28.04.2015), getrennt von den Originalkombinationen.
5. **Export:**
   - Seil-N (S18–S22, S54, S60–S64, S81), Tiefpunkte (LK100)
   - **gleichzeitige** XYZ-Reaktionen 7101/7102 sowie 105/106/113/114 je LK
   - Ablage: `30_DOKU-VA`, Benennung nach Kommunikationsregel v001

## 5 · Status Befundregister (Update zu v001)

| Nr | alt | neu |
|---|---|---|
| B1 | KRITISCH – Basis unklar | **ENTSCHIEDEN durch ID-01** (BASIS-NEU / REF-BESTAND); Hash offen (H-B3) |
| B2 | KRITISCH – RF5 undokumentiert | **ENTSCHIEDEN**: Datei ist BASIS-NEU. Dokumentation hiermit begonnen; Herkunft/Erstellungsweg noch nachzutragen |
| B3 | LK220 fehlt | unverändert offen → Lauf auf BASIS-NEU |
| B4 | Ankerwerte uneinheitlich | wird durch den Neulauf ersetzt |

---
LOG: 2026-10-20 19:26 · ID-10 · ID-01-Entscheidung dokumentiert. Drive-Metadaten geprüft; Inhalt und Hash nicht geprüft (Größenlimit). Keine Projektdatei geändert.
