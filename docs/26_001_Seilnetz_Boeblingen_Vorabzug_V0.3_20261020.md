---
Projekt: 26_001 Seilnetz Böblingen – Straßenbeleuchtung Wilhelmstraße / Bahnhofstraße
Dokument: VORABZUG V0.3 – Statische Vorberechnung neue Seilgeometrie (Variante NEU)
Datum: 20.10.2026
Ersetzt: Vorabzug V0.2 vom 20.10.2026
Status: ABGELÖST durch Vorabzug V0.4 vom 21.10.2026 (docs/26_001_Seilnetz_Boeblingen_Vorabzug_V0.4_20261021.md) – ehem. VORABZUG zur Durchsicht – keine Ausführungs-, Fertigungs- oder Bestellfreigabe
Bauvorhaben: Boardinghouse Böblingen
Auftraggeber: LR Grundstücksgesellschaft mbH, München
Tragwerksplanung: DI Dr. techn. Julian Zotter, ZOTTERCONSULT e.U.
Freigabe: ________________________ (Tragwerksplaner)
---

# VORABZUG V0.3 – Statische Vorberechnung Seilnetz Böblingen, Variante NEU

## 1 · Zweck und Bearbeitungsstand

- Der Vorabzug fasst die Vorberechnung der neuen Seilgeometrie zusammen: Die Pylone C06/C07 entfallen und werden durch die Fassadenanker 7101/7102 am Neubau ersetzt.
- **Rechenstand:** RFEM 5.29, Theorie III. Ordnung, nichtlinear (Newton-Raphson), Laufzeit 124 s, 0 Meldungen. Die Ergebnisse stammen aus der technischen Kurzdokumentation v1.1 R1 vom 14.10.2026 [Q1] und wurden für diesen Vorabzug nicht neu gerechnet.
- **Lastkombinationen:** wie im Bestandsrechenmodell 5e vom 14.04.2015, also LK100/101 (SLS), LK200–218 und RK1/RK2 (ULS).
- **Kontrollen nach R1 (20.10.2026):**
  - Geometrie der neuen Anker im RF5-DXF-Export gegen die Koordinatenliste des Geometers geprüft
  - Seillängen S19/S22 nachgerechnet
  - Unabhängige Kontrollrechnung des Seilnetzes, kalibriert gegen die RFEM-Ergebnisse (Abweichung im Mittel +0,2…0,3 %)
  - Die Ergebnisse von R1 sind damit bestätigt (Abschnitt 7).
- **Schnee als Leiteinwirkung (LK220):** nicht Teil des Bestandsrechenmodells 5e. Diese Kombination ist **informativ** als Zusatzkontrolle angegeben (Abschnitt 6) und nicht Gegenstand des Regelnachweises.
- Offene Punkte vor der Freigabe stehen in Abschnitt 8.

## 2 · System und Änderung

- **Entfallen:** Pylone C06/C07 (Stäbe 1006/1007, Fußknoten 2006/2007)
- **Neu:** Fassadenanker 7101 (Knoten 3006) und 7102 (Knoten 3007), räumlich gelenkig gelagert (u_x = u_y = u_z = 0)
- Das übrige Seilnetz bleibt unverändert (82 Knoten, 68 Seile, 18 Maste, Lasten und Kombinationen wie im Modell 5e). 9 demontierte Seile werden wiederverwendet.
- Die Bemessung der Stahlkonsolen und ihrer Verankerung erfolgt bauseits (IEA GmbH Stuttgart) und ist nicht Gegenstand dieses Vorabzugs.

| Anker / Knoten | x [m] | y [m] | z [m] (Modell, Z nach unten) | Kote [m ü. NN] |
|---|---|---|---|---|
| 7101 / 3006 | 142,648 | 58,743 | +0,452 | 445,020 |
| 7102 / 3007 | 161,883 | 44,239 | +0,452 | 445,020 |

- Modellnullpunkt z = 0 ≙ 445,472 m ü. NN, ermittelt als Mittel der Bestandsanker A05/A06/A13/A14 (Streuung ±0,02 m).
- Die Koordinaten stammen aus der Koordinatenliste des Geometers (Zizmann & Blessing, Messung 11./13.02.2026).
- Umrechnung Landeskoordinaten → Modell: x = X − 3 500 460,605 und y = 5 394 418,936 − Y. Das ist eine Spiegelung der Y-Achse ohne Drehung, bedingt durch das RFEM-System mit Z nach unten.
- **Vermerk:** Die Neuberechnung beruht nicht auf einer In-situ-Gesamtvermessung. Knoten und Seile bilden den SOLL-Zustand analog der Bestandsstatik (Modell 5e vom 14.04.2015) ab. Angepasst wurden ausschließlich die Ankerpunkte 7101 und 7102 gemäß Lageplan und Auftragsschreiben.

## 3 · Berechnungsgrundlagen

| Einwirkung | Ansatz (Modell 5e) |
|---|---|
| LF10 Eigengewicht | Seil 3,04 N/m (γ = 80 kN/m³, A = 38 mm²); Kabel 1,48 N/m; Leuchte 1,00 kN je Knoten 1–30 |
| LF20–22 Temperatur | +10 K / +57 K / −34 K (Eingabe im Modell als ΔT, siehe Abschnitt 8, Punkt O4) |
| LF30–33 Wind | q_p = 0,50 kN/m²; Seil ±4,8 N/m; Leuchte ±0,021 kN |
| LF40/41 Raueis R2 | Seil 9,0 / 4,5 N/m; Leuchte 0,065 / 0,029 kN |
| LF43 Schnee auf Leuchte | 1,50 kN je Leuchte; in LK214 mit ψ = 0,27 |
| LF50–63 Wind auf vereistes Seil | Seil ±30,3 / ±13,95 N/m; Leuchte ±0,024 / ±0,011 kN |

- **Kombinationen:**
  - SLS: LK100 (LF10 + LF20), LK101 (LF10 + LF22 + LF40)
  - ULS: LK200–218, RK1 = Umhüllende LK206–214 (Winter, Eis leitend), RK2 = Umhüllende LK214–218
  - In den ULS-Kombinationen sind die Steifigkeiten durch γM geteilt (Strukturmodifikation laut Modell).
- **Normen:** EN 1990, EN 1991-1-3, EN 1991-1-4, EN 1993-1-11, mit Ausgaben und NA wie in der Bestandsstatik 2015.
- **Seil:** PFEIFER PE5, offenes Spiralseil 1×19, Ø 8,1 mm, 1.4401, ETA-11/0160.
  - E = 130 GPa, EA = 4940 kN
  - F_Rk = 46,1 kN; **F_Rd = 46,1 / (1,5 · 1,1) = 27,9 kN** (Bestandsstatik §4.1.1)
  - Ausnutzung η = N_Ed / F_Rd

## 4 · Seilkräfte und Verformungen (Theorie III. Ordnung, RFEM)

### 4.1 Seilkräfte – maßgebende Kombinationen

| Nachweis | Komb. | Seil | Bestand 5e [kN] | NEU [kN] | Δ | η |
|---|---|---|---|---|---|---|
| max N Gesamtsystem, Eis leitend | RK1 | S54 | 17,47 | **17,48** | +0,1 % | **0,63** |
| max N Gesamtsystem | RK2 | S54 | 16,67 | 16,69 | +0,1 % | 0,60 |
| max N Gesamtsystem, Wind leitend | LK213 | S54 | 16,38 | 16,39 | +0,1 % | 0,59 |
| max N Umbaubereich, Eis | RK1 | S18 | 10,53 | **11,58** | +10 % | 0,42 |
| max N Umbaubereich | RK2 | S18 | 10,32 | 11,37 | +10 % | 0,41 |
| neues Seil S19 (→ 7101) | RK1 / LK100 | S19 | 6,48 | **7,05** / 4,62 | +9 % | 0,25 |
| neues Seil S22 (→ 7102) | RK1 / LK100 | S22 | 4,83 | **6,24** / 3,83 | +29 % | 0,22 |

**Alle Seilnachweise sind erfüllt: max η = 0,63 < 1,0.** Die Änderung wirkt lokal; im Gesamtsystem beträgt sie +0,1 %.

### 4.2 Tiefpunkte (SLS, LK100) und Höhe über GOK

| Leuchte | z_tief [m] unter Nullpunkt | Δ zu Bestand | Kote [m ü. NN] | GOK-Bezug [m ü. NN] | h_GOK [m] |
|---|---|---|---|---|---|
| RL06 (Kn 6) – Maximum | 1,738 | −0,054 | 443,734 | 436,943 (Mast 2003) | 6,79 |
| RL09 (Kn 9) – an 7101 | 1,067 | +0,353 | 444,405 | 436,810 (ex 2006) | 7,60 |
| RL10 (Kn 10) – an 7102 | 0,963 | +0,036 | 444,509 | 436,586 (ex 2007) | 7,92 |
| RL17 (Kn 17) – max u_Z | 1,480 | −0,005 | 443,992 | 437,725 (Mast 2011) | 6,27 |

- z_tief = z_0 + u_Z, Kote = 445,472 − z_tief.
- Grenzwert laut Bestandsstatik: z_tief ≤ 2,50 m → erfüllt (max 1,738 m; Quellenzitat noch offen, Punkt O6).
- Lichte Höhe ≥ 6,27 m abzüglich Leuchte ≈ 0,8 m ergibt > 5,4 m, also mehr als 4,50 m Lichtraum über der Straße. Der GOK-Bezug ist der SOLL-Mastfuß; die reale Straßenkote am Neubau ist noch zu bestätigen (Punkt O5).

### 4.3 Systemlängen (Einbau LK100, Beschlagabzug 0,193 m)

| Seil | Knoten | L(LK100) NEU [m] | L_sys Bestand [m] | L_sys NEU [m] | Maßnahme |
|---|---|---|---|---|---|
| **S19** | 3006–9 | 4,925 | 3,565 | **4,732** | neu, **vorläufig** |
| **S22** | 10–3007 | 9,576 | 7,685 | **9,383** | neu, **vorläufig** |
| S18, S20, S21, S60–S64, S81 | – | ΔL ≤ 2 mm | wie Bestand | wie Bestand | wiederverwenden (9 Seile) |

- Kontrolle: Unverformte Sehnenlänge laut RF5-DXF zuzüglich elastischer und thermischer Dehnung ergibt 4,9256 / 9,5768 m. Das stimmt mit L(LK100) auf ≤ 1 mm überein.
- **Keine Bestellmaße.** Vor der PFEIFER-Bestellung ist das Maß Fassade/Lochmitte bis Bolzenauge der Konsolen 7101/7102 abzugleichen (±2,5 cm, Punkt O7).

## 5 · Ankerkräfte und Bestandsanker

### 5.1 Neue Fassadenanker 7101 / 7102

**Konvention:** Kraft auf die Konsole (= RFEM-Lagerkraft P), globales System X/Y laut Modell, **Z positiv nach unten**. An jedem Anker greift genau ein Seil an; die resultierende Ankerkraft wirkt in Seilachse.

| Anker | Niveau | Komb. | Fx [kN] | Fy [kN] | Fz [kN] | F_res [kN] |
|---|---|---|---|---|---|---|
| 7101 (Kn 3006, S19) | Ek | LK100 Einbau | −3,45 | −3,03 | +0,59 | 4,62 |
| | Ek | LK101 Winter/Eis | −3,88 | −3,41 | +0,79 | 5,22 |
| | Ed | RK1 Eis | −5,24 | −4,60 | +1,07 | **7,05** |
| | Ed | RK2 | −5,17 | −4,56 | +1,05 | 6,97 |
| 7102 (Kn 3007, S22) | Ek | LK100 Einbau | −3,54 | −1,45 | +0,23 | 3,83 |
| | Ek | LK101 Winter/Eis | −4,26 | −1,75 | +0,34 | 4,62 |
| | Ed | RK1 Eis | −5,75 | −2,36 | +0,46 | **6,24** |
| | Ed | RK2 | −5,25 | −2,17 | +0,39 | 5,69 |

- Bei RK1/RK2 entspricht F_res der maximalen Seilkraft S19/S22 (Umhüllende).
- Die größte Resultierende einer einzelnen Kombination laut Ergebnistabelle (Blatt LAGER_RK) beträgt 6,98 / 6,89 kN (7101) und 6,22 / 5,68 kN (7102). Für die Übergabe gilt der jeweils höhere Wert (sichere Seite).

**Übergabewerte an IEA (Bemessung Konsole und Verankerung):**

| Anker | Regelkombinationen Modell 5e (RK1) | inkl. Zusatzkontrolle Schnee leitend (LK220, Abschnitt 6) | **Vorschlag Übergabe Ed** |
|---|---|---|---|
| 7101 | 7,05 kN | 11,91 kN | **12,0 kN** |
| 7102 | 6,24 kN | 9,69 kN | **9,8 kN** |

- Der Vorschlag deckt beide Fälle ab (sichere Seite). Er ersetzt die Abschätzung aus R1 (10,6 / 9,4 kN = RK1 × 1,5), die für 7101 zu niedrig lag.
- **Die Entscheidung über den Übergabewert trifft der Tragwerksplaner.**
- Gleichzeitige Komponenten für LK220: 7101 (−8,77 / −7,76 / +2,15) kN, 7102 (−8,92 / −3,72 / +0,76) kN.

### 5.2 Bestandsanker im Umbaubereich (ein Seil je Anker)

| Anker | Seil | max N Bestand [kN] | max N NEU [kN] | Δ | Richtwert Wandanker N_d [kN] | η |
|---|---|---|---|---|---|---|
| 105 | S81 | 8,11 | **8,81** | +9 % | 20,45 | 0,43 |
| 106 | S21 | 7,26 | **8,59** | +18 % | 20,45 | 0,42 |
| 113 | S60 | 3,69 | 3,63 | −2 % | 20,45 | 0,18 |
| 114 | S64 | 7,01 | 6,82 | −3 % | 20,45 | 0,33 |

Bei allen übrigen Lagern beträgt die Änderung ≤ ±0,1 %. Die Bestandsanker sind damit für die Regelkombinationen nachgewiesen.

## 6 · Zusatzkontrolle Schnee als Leiteinwirkung (LK220) – informativ

- **LK220 = 1,35·LF10 + 1,50·LF43** laut Bestandsstatik Ergänzung 2 vom 28.04.2015. Diese Kombination ist im Rechenmodell 5e nicht enthalten.
- **Kontrollrechnung:** eigener nichtlinearer Seilnetz-Solver (Th. III. O.), Modell 1:1 aus dem RFEM-Tabellenexport.
  - Kalibriert gegen die RFEM-Ergebnisse LF10, LK100, LK205, LK214 und LF43: Seilkräfte im Mittel +0,2…0,3 %, Ankerreaktionen ±0,2 %.
  - Bestandsmodell gegen den Original-5e-Export: +0,3…0,5 %.

| Größe | NEU | Bestand | η (NEU) |
|---|---|---|---|
| max N (S54) | 26,27 kN | 26,26 kN | 0,94 |
| S18 / S19 / S22 | 19,25 / 11,90 / 9,69 kN | 17,36 / 10,92 / 7,38 kN | ≤ 0,69 |
| Anker 7101 / 7102 | 11,91 / 9,69 kN | – | – |
| Bestandsanker 105 / 106 | 14,48 / 13,60 kN | 13,19 / 11,39 kN | ≤ 0,71 (gegen 20,45) |
| Wandanker 108 (außerhalb Umbau) | 20,85 kN | 20,64 kN | 1,02 (gegen Richtwert 20,45) |

- Seile: auch unter LK220 erfüllt (η ≤ 0,94).
- Wandanker 108 liegt nur unter LK220 knapp über dem Ausschreibungs-Richtwert. Das gilt schon im Bestand und wird nicht durch den Umbau verursacht (+1 %). Zur Kenntnis (Punkt O3).
- Der Wert aus Ergänzung 2 (max N = 20,16 kN) wurde vermutlich mit der dort hergeleiteten Schneelast von 0,87 kN je Leuchte gerechnet. Die Kontrollrechnung mit 0,87 kN ergibt 21,3–22,0 kN, mit dem Modellwert 1,50 kN 26,3 kN.

## 7 · Plausibilität und Kontrollen

- **Gleichgewicht:** Ankerreaktion = Seilkraft am Einzelseil (7101 = S19, 7102 = S22). Globale Last- und Lagersumme stimmen überein (RFEM, Kontrollrechnung).
- **Delta Bestand → NEU:** Die Anker 7101/7102 liegen 0,49 bzw. 0,27 m tiefer und weiter außen als die alten Pylonköpfe. Daraus folgen:
  - S19/S22 sind 1,1 bzw. 1,6 m länger
  - Leuchte 9 sinkt um 0,35 m
  - Seilkräfte S18–S22 steigen um 9–29 %
  - Richtung und Größe sind konsistent mit der Geometrieänderung; das Gesamtsystem bleibt unverändert (±0,1 %).
- **Unabhängige Prüfung:** Eval-Run vom 14.10.2026 und Peer Review vom 14.10.2026 [Q1, Anlagen A6/A6b]; Kontrollrechnung des Seilnetzes vom 20.10.2026 [Q3].
- **Einheiten:** EA = 130·10⁶ kN/m² × 38·10⁻⁶ m² = 4940 kN; η dimensionslos (kN/kN).

## 8 · Offene Punkte vor der Freigabe (Vorbehalte dieses Vorabzugs)

| Nr | Punkt | Erforderlicher Abschluss |
|---|---|---|
| O1 | Modelldatei | SHA-256 der festgelegten Rechenbasis (`_SEILNETZ_RF5-C06-C07_ID-01.rf5`, Drive-ID 1QNt1YiG…) und der Bestandsreferenz erfassen; Eingabevergleich gegen 5e (nur 3006/3007 geändert); Kontrolllauf RFEM 5.29 auf dieser Datei durch einen autorisierten RFEM-Arbeitsplatz. |
| O2 | Übergabewerte IEA | Entscheidung Tragwerksplaner (Abschnitt 5.1): Vorschlag 12,0 / 9,8 kN. |
| O3 | Wandanker 108 | nur unter LK220 (informativ) η = 1,02 gegen den Richtwert; Bestandsthema, ggf. gegen die tatsächliche Ankertragfähigkeit prüfen. |
| O4 | Temperatur im Modell | LF20–22 sind im Modell 5e als Temperaturgradient ΔT eingegeben (gleichmäßiger Anteil 0), damit ohne Längswirkung auf die Seile. Die Bestandsstatik 2015 rechnet mit demselben Modell. Mit gleichmäßiger Temperaturänderung lägen die Winterkombinationen rund 6 % höher (η ≈ 0,67 statt 0,63). Entscheidung Tragwerksplaner. |
| O5 | GOK / Lichtraum | reale Straßen- und Gehsteigkote am Neubau laut Lageplan bestätigen; Lichtraumprofil benennen. |
| O6 | Grenzwert z_tief ≤ 2,50 m | Fundstelle in der Bestandsstatik zitieren. |
| O7 | Beschlagmaße S19/S22 | Ausführungsdetail der Konsolen abgleichen, danach Bestellmaße festlegen. |
| O8 | Lastdaten LF31/LF32/LF52 | Auffälligkeiten im Tabellenexport (doppelte Knotenzuordnung, Richtung, Knotenliste) gegen die Originalgrundlage prüfen. LK220 und RK1 sind nicht betroffen (LF31/32 nur in Windkombinationen). |

## 9 · Quellen

- [Q1] 00_TECHNISCHE_KURZDOKUMENTATION_SEILSTATIK_BOEBLINGEN_VAR-NEU_v1.1_R1_20261014.md (Drive 1wQajcPhTo69WNP7P66IY5yUQ9Zt2CDkn), §§1–7, Anlagen A1–A7
- [Q2] 03_TABELLEN_VAR-NEU_RFEM.xlsx (RFEM-Tabellenexport, Drive 15DtqFk3gEUZtN09T8FSJTGB8CRQlDQWx); 02_ERGEBNISSE_VAR-NEU.xlsx (Blatt LAGER_RK)
- [Q3] Kontrollrechnung Seilnetz / LK220 vom 20.10.2026 (Drive 1r9_wQfReYut-Spc0Oi-D8cdkRgR9xsck)
- [Q4] Bestandsstatik 2015 Teil 1–3 und Ergänzung 2 vom 28.04.2015 (Drive 1K-DoWaP0aX-5Fs2xW1tWc_h3uaqJh6iF)
- [Q5] Koordinatenliste Geometer 7864Halterungen (Beleg 06, Drive 1QylQ7yI8o_osg15D2xxsIqgOwgL_YOBx)

---

**VORABZUG – zur Durchsicht durch den Tragwerksplaner.** Kein Versand, keine Bestell- oder Ausführungsfreigabe. Empfängerin nach Freigabe: Tina Wintersteiger (Auftraggeberseite). Der Versand erfolgt ausschließlich durch DI Dr. Julian Zotter.
