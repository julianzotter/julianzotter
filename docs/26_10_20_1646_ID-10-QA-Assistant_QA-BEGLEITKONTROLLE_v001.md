---
author: ID-10 QA-Assistant (begleitende Kontrolle)
project: 26_001 Seilstatik Böblingen – Variante NEU (C06/C07 → Fassadenanker 7101/7102)
version: v001
status: QA-BEFUND · keine Freigabe · keine Änderung an Projektdateien
timestamp: 2026-10-20T16:46:00+02:00
bezug: ID-01 LOGFILE/Report-Log 20.10. · ID-03 DXF-BEFUND v001 (16:27) + KOMMUNIKATIONSREGEL v001 (16:31) · INTERN_JULIAN_Pruefbericht 20.10. · Vorabzug V0.2 20.10. · Kurzdoku v1.1 R1 14.10. · Eval 09 14.10.
pruefskript: tools/26_10_20_ID-10_dxf_orientierung_check.py (SHA-256 3a74cb51…)
---

# QA-Begleitkontrolle ID-10 – Stand 20.10.2026 16:46

## 0 · TL;DR

- **Fachlicher Stand unverändert seit R1 (14.10.):** kein neuer Solverlauf. Alle Ergebniswerte im Vorabzug V0.2 sind aus R1 übernommen.
- **Kritischer Pfad = Basisfrage (B1/B2):** Hash `01_MODELL…rf5` ≠ Manifest. Zusätzlich gibt es eine undokumentierte RF5 `_SEILNETZ_RF5-C06-C07_ID-01(.1).rf5` (11,7 MB statt 46,7 MB). Ohne Entscheidung ID-01 kein belastbarer LK220-Lauf.
- **Neuer QA-Befund (QA-04):** RF5-Modell ↔ Lageplan stehen über eine **Spiegelung (det = −1) + Translation** in Beziehung, **ohne Rotation** (φ = −0,055°). Eine reine Rotation passt nicht (rms 30 m). Der Ansatz `ROT_86.24` ist damit fachlich unzulässig.
- **Bestätigt (QA-01/02/06):** DXF-Hashes = ID-03-Readback; die Knoten 3006/3007 im DXF entsprechen Doku §3. L(LK100) von S19/S22 ist mit L0 + N/EA·L + αT·ΔT·L auf **≤ 1 mm** konsistent.
- **Dokumentations-Hygiene:** 2 falsch benannte Dateien in `30_DOKU-VA`. Der Vorabzug enthält gemischte Ankerwerte (6,98 bzw. 7,05 kN). Eine Kommunikationsdatei nach Regel ID-03 existiert noch nicht.

## 1 · Gesichteter Umfang (Audit-Scope)

| Gelesen (Inhalt) | Drive-ID |
|---|---|
| 26_10_20_1631_ID-03_KOMMUNIKATIONSREGEL_v001.md | 1gwCYgVAIE_-AS7_5CrMDp75WQqCcUckz |
| 26_10_20_1627_ID-03_DXF-BEFUND_v001.json | 1OiDTpOINkmp0eLfRnUpJu40PLQlgHQNS |
| 26_10_20_ID-01-LOGFILE.docx | 1DxwQdAFbDdUuHDMvl5HJ9dpS2T6UMB_p |
| 26_10_20_Report-Log-ID-01.md | 1d9z3wuesmbpOMmA8fRGBeVdoJjkDcgLp |
| INTERN_JULIAN_Seilstatik_Pruefbericht_20261020.pdf | 160A9mAcnprSF5aWUl9z8onc3bJrrmIKv |
| 26_001_Seilnetz_Boeblingen_Vorabzug_20261020.docx (V0.2) | 15Px0xlCZLYPPNdge0JJ3S1DLmu6Zf4Bb |
| 00_TECHNISCHE_KURZDOKUMENTATION…v1.1_R1_20261014.md | 1wQajcPhTo69WNP7P66IY5yUQ9Zt2CDkn |
| 09_EVAL_REPORT_INDEPENDENT…20261014.md | 1fynMyJH0pFLLNNurlHAkGOU7oVFbErjW |
| 06_BELEG_Z-HOEHEN_FASSADENANKER_20261008.md | 1QylQ7yI8o_osg15D2xxsIqgOwgL_YOBx |
| 07_MANIFEST_VAR-NEU.json | 1U0a3cJ7qia27C0qgh7FsUQF6x6rFWUZ9 |
| 26_10_20_DOKU_SEILSTATIK_ROTATION_DELTA_KAP1.2.docx | 1Xg-re2sGn8ccgSYt9MUEL6ZQUcPwMMmi |
| 26_10_20_REPORT-LOG_PUNKT_1.2_ROTATION_DELTA.md | 1JsloeRLOjW786S9BE_jiwIn7pZucNy-c |
| DXF (binär geladen, geparst): _SEILNETZ_CLEAN_ID-01.1 / 01.3, _NEU-C06-C07_ID-01.1, _CLEAN_ID-01.2_ROT_86.24_DELTA, SEILNETZ_ID01_3_CHATGPT_SPIEGEL_PRUEFVARIANTE | s. §2 |

**Nicht geprüft:**
- .rf5/.rf6-Inhalte und Hashes der Modelle (keine RFEM-Laufzeit in dieser Umgebung)
- .xlsx 02/03
- Screenshots (PNG ohne extrahierbaren Inhalt)
- PDF `_SEILNETZ_CLEAN_ID-01.1_NEU+RF5-ALT` (Textinhalt nur „BEARB.ÄNDERUNG")
- `_SEILNETZ_CLEAN_ID-01.dxf` (Polylinie 4,9253 m lt. LOGFILE)

## 2 · Unabhängige Prüfungen ID-10

| ID | Prüfung | Methode | Ergebnis | Status |
|---|---|---|---|---|
| QA-01 | Integrität der DXF-Quellen von ID-03 | SHA-256 der Drive-Bytes | `_NEU-C06-C07_ID-01.1` = 61456c2e…, `_CLEAN_ID-01.1` = 0c3e1dce… → **identisch** mit DXF-BEFUND v001 | BESTÄTIGT |
| QA-02 | Ankerknoten im RF5-DXF-Export | Endpunkte der Seillinien (Layer SEIL_PE…) | 3006 = (142,6482 / 58,7425 / 0,452), 3007 = (161,8834 / 44,2390 / 0,452) = Doku §3 | BESTÄTIGT (welches .rf5 exportiert wurde, ist nicht belegt → B1/B2) |
| QA-03 | Geometer-GK → Modell | x = X − 3 500 460,605; y = 5 394 418,936 − Y | 7101/7102: 0 mm (per Konstruktion). A05→105: 37 mm, A06→106: 40 mm. C21 (7104)→3021: **0,600 m** (Zuordnung lt. Beleg 2 intern, = bekannter Punkt E3 „C21 Fall A/B") | PLAUSIBEL. **Quellenlücke:** Das LOGFILE nennt „Transformation laut Beleg 06"; der Beleg 06 enthält nur Z-Höhen, keine X/Y-Konstanten → Herkunft der Konstanten belegen |
| QA-04 | Orientierung RF5 ↔ Lageplan | (a) Vorzeichen der Dreiecksfläche (3006, 9, 10); (b) Procrustes über 16 Korrespondenzen mit und ohne Spiegelung | (a) RF **+50,21 m²**, Plan **−50,42 m²** → gespiegelt. (b) Mit Spiegelung: det −1, φ = −0,0554°, t = (4,272; 171,875), max 0,328 m, rms 0,135 m. Nur Rotation: rms 30,1 m | **BEFUND:** Die Beziehung ist eine Spiegelung + Translation. Eine Rotation (ROT_86.24) ist unzulässig |
| QA-05 | Restabweichungen der Bestandsknoten (0,1–0,33 m) | wie QA-04 | Differenz zwischen SOLL-Geometrie 5e (2015) und Lageplan 2026. Für 3006/3007 nur 1–3 cm | **Nicht** ins Modell einpassen (A2/§8: SOLL-Zustand). Deckt sich mit ID-03 „next_action" |
| QA-06 | Seillängen S19/S22 | L0 (DXF, unverformt) + N/EA·L + αT·10 K·L; EA = 130 GPa · 38 mm² = 4940 kN; αT = 16·10⁻⁶ 1/K (**Annahme**) | S19: 4,9202 + 0,0046 + 0,0008 = 4,9256 m vs. Doku 4,925 m (Δ +0,6 mm). S22: 9,5678 + 0,0074 + 0,0015 = 9,5768 m vs. 9,576 m (Δ +0,8 mm) | KONSISTENT. Einheiten: [kN/kN]·m = m; [1/K]·K·m = m |
| QA-07 | Abstand 7101–7102 | Euklidischer Abstand | GK 24,0903 m = RF 24,0903 m. Plan-DXF (9F/A0): 24,0803 m (−10 mm) | Die Planpunkte sind nicht exakt die Geometerpunkte. Einheit unbestätigt (INSUNITS = 0, lt. ID-03) |
| QA-08 | Inhalt `_CLEAN_ID-01.2_ROT_86.24_DELTA.dxf` | Vektorvergleich der Polylinien | Kopie 1: nur translatiert (+243,722 / −97,418). Kopie 2: rotiert um −93,24° (DIMENSION 266,759°). Der Dateiname „86.24" passt zu keinem der gemessenen Winkel | Bezeichnung widersprüchlich → als Arbeitsstand kennzeichnen, nicht verwenden |

**Erklärung zu QA-04:**
- RFEM: Das globale System ist rechtshändig mit Z nach unten. In der Draufsicht zeigt Y deshalb entgegen der Plan-/GK-Nordachse.
- Die GK-Formel `Y = Y0 − y` enthält diese Spiegelung bereits.
- Für eine Überlagerung in AutoCAD: `MIRROR` an einer horizontalen Achse + `MOVE`. **Kein** `ROTATE`.
- Es gilt: x_Plan = x_RF + 4,272; y_Plan = 171,875 − y_RF (Ausgleich, informativ).

## 3 · Befundregister (agentenübergreifend, konsolidiert)

| Nr | Befund | Quelle | Prio | Zuständig (Vorschlag) |
|---|---|---|---|---|
| B1 | SHA-256 `01_MODELL…20261008.rf5` = 597F59F1… ≠ Manifest 520E406C… (mtime 15.10. 23:56 > Manifest 08.10.) → der dokumentierte Rechenstand ist nicht an die Datei gebunden | ID-01 LOGFILE Nr. 1 | **KRITISCH** | ID-01 (Human Gate): Basis festlegen |
| B2 | `_SEILNETZ_RF5-C06-C07_ID-01.rf5` (07:27) und `…_ID-01.1.rf5` (13:51), je 11 681 792 B, plus „- Kopie": nicht in Doku, Manifest oder Eval enthalten. Größe ≠ 46,7 MB → anderer Modellinhalt (ggf. ohne Ergebnisse) | LOGFILE Nr. 2; Drive-Listing | **KRITISCH** | ID-01 / ausführender Worker: Herkunft, Hash, Input-Snapshot |
| B3 | LK220 (1,35·LF10 + 1,50·LF43) nicht gerechnet. R1 A1 (≤ 26,0 kN, η ≤ 0,93) und Ankerwerte RK1 × 1,5 sind Abschätzungen. **Widerspruch:** `…ROTATION_DELTA_KAP1.2.docx` (= Inhalt der alten Doku v1.0 FINAL) nennt „η = 0,72 sicher erfüllt" ohne Lauf | Eval 09 HG-A; Intern §2; Vorabzug §6 | HOCH | Solver-Worker nach B1/B2 (1 Lauf Th. III. O.) |
| B4 | Ankerresultierende 7101: R1/Eval 7,05/6,97 kN vs. Excel LAGER_RK 6,98/6,89 kN. Der Vorabzug V0.2 verwendet in §4 7,05, in §5 6,98 → intern inkonsistent; die Ursache ist offen | Intern §3; Vorabzug §4/§5 | HOCH | Bis Klärung den höheren Wert (sichere Seite) einheitlich verwenden; gleichzeitige XYZ je LK exportieren |
| B5 | Lastdaten Export Q3: LF31 Knoten 1 doppelt; LF32 „wind y" mit Fx; LF52 Knoten 3002 statt 2 | Intern §2 | HOCH | Gegen den 5e-Originalexport prüfen (gleicher Befund im Bestand → betrifft auch Delta-Basis) |
| B6 | Herkunft der XY-Transformationskonstanten nicht in Beleg 06 | QA-03 | MITTEL | ID-03: Quelle zitieren (vermutlich 12_GEOMETRIE_DXF_ABGLEICH_20261009) |
| B7 | ROT_86.24-Ansatz fachlich unzulässig (Spiegelung, s. QA-04/08) | QA-04 | MITTEL | ID-03 / ID-01: Datei als verworfen kennzeichnen |
| B8 | Seit 14.10. offen: H1 Beschlagmaß, HG-B GOK-Referenz, HG-C Quelle für 2,50 m, HG-D Ersatzbalken, H4 Anker 106 | Kurzdoku §6; Eval 09 §3 | MITTEL | ID-01 / ZT |
| B9 | Fehlbenennung: `26_10_20_REPORT-LOG_PUNKT_1.2_ROTATION_DELTA.md` ist inhaltsgleich mit Report-Log-ID-01 (8678 B). `…DOKU_SEILSTATIK_ROTATION_DELTA_KAP1.2.docx` (239 949 B) ist die alte Doku v1.0 FINAL (= 81_SPEEDFIX/26_10_14_DOKU_SEILSTATIK.docx) | QA-Sichtung | MITTEL | Ablöse-/Archivvermerk; sonst Verwechslungsgefahr mit R1 |
| B10 | Ablage: Duplikate („- Kopie", `_copy`), AutoCAD-Sperrdateien (.dwl/.dwl2) in Drive, Benennung nicht nach Kommunikationsregel, keine Kommunikationsdatei vorhanden | Drive-Listing | NIEDRIG | ID-03: Kommunikationsdatei anlegen |
| B11 | `00_BESTAND_KOPIE/13bb…rf5` mtime 12.10. (Referenzordner, darf nicht gespeichert werden) – Hash offen | Report-Log ID-01 | NIEDRIG | Hash vs. EXPORT-Original |

## 4 · Empfohlene Reihenfolge (kritischer Pfad)

1. **ID-01 entscheidet die Rechenbasis** (B1/B2):
   - SHA-256 beider .rf5 erfassen
   - Input-Snapshot (Knoten, Stäbe, LF, LK) gegen 5e diffen: Soll = nur 3006/3007 geändert und 1006/1007/2006/2007 entfernt
2. **Lasten-Diff 5e ↔ Basis** inkl. B5. Originalkombinationen und Korrekturen getrennt führen.
3. **Einen Lauf LK220** (Th. III. O.):
   - S18/S19/S22, Anker 7101/7102 sowie gleichzeitige XYZ-Reaktionen je LK exportieren
   - Ersetzt A1 und RK1 × 1,5
4. **DXF-Überlagerung** nur informativ: MIRROR + MOVE (QA-04), kein Koordinatenpatch ins Modell.
5. **Vorabzug V0.3:** einheitliche Ankerwerte (B4), LK220-Ergebnis, Bereinigung der Dateinamen (B9).
6. ZT-Freigabe durch ID-01. Versand ausschließlich durch Julian.

## 5 · Kommunikationseinträge (Format nach KOMMUNIKATIONSREGEL v001)

| Timestamp | Von → An | Bezug | Stand/Befund | Offen/Hilfsbedarf | Nächste Aktion · Zuständig · Meldetermin | Empfang/Erledigung |
|---|---|---|---|---|---|---|
| 2026-10-20 16:46 | ID-10 → ID-01 | LOGFILE 20.10. Nr. 1–3 | B1/B2 bestätigen den kritischen Pfad | Entscheidung zur Basis | Basis festlegen · ID-01 · vor dem nächsten Solverlauf | gesendet / offen |
| 2026-10-20 16:46 | ID-10 → ID-03 | DXF-BEFUND v001 | QA-01 bestätigt die Hashes. QA-04: Spiegelung statt Rotation, φ ≈ 0° | Herkunft der XY-Konstanten (B6); Kommunikationsdatei anlegen (B10) | Registrierung mit det = −1 neu ansetzen; ROT_86.24 als verworfen kennzeichnen · ID-03 · nächster Statusbericht | gesendet / offen |
| 2026-10-20 16:46 | ID-10 → Prüf-/Solver-Worker | INTERN_JULIAN_Pruefbericht §4–6 | Der Hinweis zum „negativen Orientierungszeichen" ist durch QA-04 bestätigt | B4/B5 vor dem Lauf klären | Auftrag §6 Schritte 1–5 · Worker · nach Freigabe B1 | gesendet / offen |

## 6 · Reproduktion

```
python3 tools/26_10_20_ID-10_dxf_orientierung_check.py _SEILNETZ_CLEAN_ID-01.1.dxf
```

Erwartete Kernzeilen:
- `Dreiecksfläche (3006,9,10): RF +50.2130 m² | Plan -50.4234 m²`
- `Spiegelung: det=-1 φ=-0.0554° … max=0.3280 m rms=0.1351 m`
- `S19 … Δ=+0.6 mm`, `S22 … Δ=+0.8 mm`

Hinweis: Das Knotenlabel von 3021 wird heuristisch als „2021?" zugeordnet (Mastfuß-Label an gleicher XY). Die Koordinate (192,946 / 16,267 / 0,937) entspricht EVAL-03 für 3021.

## 7 · Quellen

- EN 1993-1-11 (Seiltragwerke): Bemessungsansatz F_Rd = F_Rk/(γ_R·γ_M) lt. Bestandsstatik §4.1.1 (U2). Nicht neu geprüft.
- EN 1993-1-4, Tab. 2.1: αT für 1.4401 ≈ 16·10⁻⁶ 1/K. Annahme für QA-06, gegen den RFEM-Materialkennwert zu bestätigen.
- Projektquellen s. §1 (Drive-IDs); Kurzdoku R1 §3, §4.1, §4.3, §6; Eval 09 §2–3; Beleg 06 Beleg 1–3.

---
LOG: 2026-10-20 16:46 · ID-10 · Erstbericht v001. Lesend geprüft: 12 Dokumente + 5 DXF. Keine Projektdatei geändert. Ablage: Repo `docs/` und Drive WORK.
