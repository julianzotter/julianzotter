---
author: ID-10 QA-Assistant (Nachrechnung im Auftrag ID-01, 20.10.2026: „Blocker umgehen, LK220 fertigstellen")
project: 26_001 Seilstatik Böblingen – Variante NEU (C06/C07 → Fassadenanker 7101/7102)
version: v001
status: VORABZUG · unabhängige Nachrechnung (kein RFEM-Lauf) · Freigabe nur durch ID-01 (ZT)
timestamp: 2026-10-20T20:36:36+02:00
schliesst: Befund B3 / HG-A (LK220 fehlte) – ersetzt Abschätzung A1 der Kurzdoku R1 (≤ 26,0 kN; Anker RK1 × 1,5)
werkzeug: tools/26_10_20_ID-10_seilnetz_solver_LK220.py (Repo julianzotter/julianzotter, Branch ccr-357f0793-jlwaa5)
---

# Nachweis LK220 (Schnee leitend) – Seilnetz Böblingen, Variante NEU

## 0 · TL;DR

- **LK220 = 1,35·LF10 + 1,50·LF43 wurde gerechnet** (Theorie III. Ordnung, eigener Solver). Das Modell wurde 1:1 aus dem RFEM-Export übernommen und gegen RFEM kalibriert: LF10, LK100, LK205, LK214 und LF43 stimmen im Mittel auf +0,2…0,3 % überein, auf der sicheren Seite.
- **Seile:** max N = **26,27 kN (S54)**, η = 26,27 / 27,9 = **0,94 < 1,0 → erfüllt**. Mit E/γM wie in RFEM-LK 200–218: 25,51 kN, η = 0,91. Die Abschätzung in R1 A1 (≤ 26,0 kN) wird bestätigt (Abweichung +1 %).
- **Umbaubereich:**
  - S18 = 19,25 kN (η = 0,69), S19 = 11,90 kN (0,43), S22 = 9,69 kN (0,35)
  - Gegenüber Bestand: +9…31 % (lokal), Gesamtsystem ±0 %
- **Ankerkräfte für IEA (Ed, LK220, gleichzeitige Komponenten):**
  - **7101: 11,9 kN** (Fx −8,77 / Fy −7,76 / Fz +2,15)
  - **7102: 9,7 kN** (Fx −8,92 / Fy −3,72 / Fz +0,76)
  - ⚠ Die Übergabewerte in R1 (10,6 / 9,4 kN) liegen **zu niedrig** (−11 % / −3 %). Bitte korrigieren.
- **Bestandsanker:**
  - 105: 14,5 kN, 106: 13,6 kN → η ≤ 0,71 gegen den Richtwert 20,45 kN → erfüllt
  - ⚠ **Wandanker 108: 20,85 kN > 20,45 kN** (η = 1,02). Das Defizit besteht schon im Bestand (20,64 kN) und ist nicht durch die Variante NEU verursacht (+1 %). Der ZT muss es gegen die tatsächliche Ankertragfähigkeit klären.
- **Ergänzung 2 (20,16 kN) ist mit Modell 5e nicht reproduzierbar.**
  - Bestand LK220 mit 1,50 kN Schnee ergibt 26,26 kN.
  - Mit der in Ergänzung 2, S. 5 hergeleiteten Schneelast von 0,87 kN ergeben sich 21,3–22,0 kN.
  - Vermutlich wurde 2015 mit 0,87 kN gerechnet. Maßgebend ist hier der Modellwert 1,50 kN (sichere Seite).
- **Neuer Modellbefund B12:** Die Temperatur LF20–22 ist im Modell 5e und in VAR-NEU als **Gradient** ΔT eingegeben (Tc = 0). Damit wirkt keine Temperaturdehnung auf die Seile. LK220 ist davon nicht betroffen; die Winter-Lastkombinationen (RK1) schon.

## 1 · Aufgabe und Ausgangslage

- **LK220 = 1,35·LF10 + 1,50·LF43** laut Bestandsstatik Ergänzung 2 vom 28.04.2015, S. 6 (Drive 1K-DoWaP0aX-5Fs2xW1tWc_h3uaqJh6iF). LF43 ist Schnee mit 1,50 kN je Leuchte an den Knoten 1–30.
- Belegter Bestandswert: **max N = 20,16 kN**.
  - Ergänzung 2 sagt nicht, welches Seil das ist.
  - Weitere Werte zu LK220 gibt es dort nicht (Drive-Recherche ID-10 vom 20.10.).
- In keinem vorhandenen Modell und keinem Export ist LK220 enthalten: 5e, 13bb, VAR-NEU und RF6-Teilmodell geprüft. In dieser Umgebung gibt es keinen RFEM-Solver.
- **Umgehung:** Ich habe einen eigenen nichtlinearen Seilnetz-Solver (Th. III. O.) geschrieben.
  - Er liest das Modell **1:1 aus dem RFEM-COM-Export** `03_TABELLEN_VAR-NEU_RFEM.xlsx`.
  - Er ist gegen die dort enthaltenen RFEM-Ergebnisse kalibriert.
  - Gerechnet wurde LK220 für **NEU** und zur Gegenprobe für **BESTAND**.

## 2 · Quellen

| Q | Datei | Drive-ID | Verwendung |
|---|---|---|---|
| Q1 | 03_TABELLEN_VAR-NEU_RFEM.xlsx (COM-Export RFEM 5.29.01 aus BOEB_SEILSTATIK_VAR-NEU_…_20261008.rf5, gelesen 08.10.2026), SHA-256 c40fa98c… | 15DtqFk3gEUZtN09T8FSJTGB8CRQlDQWx | Knoten, Linien, Stäbe, Querschnitte, Materialien, Lager, Lasten; RFEM-Ergebnisse aller LF/LK |
| Q2 | 03-statik_leuchtenabspannung-ergänzung-2.pdf, S. 5–6 | 1K-DoWaP0aX-5Fs2xW1tWc_h3uaqJh6iF | Definition LK220; max N = 20,16 kN; F_sk,RL = 0,87 kN |
| Q3 | 26_10_07_RF6-AUSDRUCKPROTOKOLL-002.pdf | 1E6cT09EU-KqDAhkHht6JcNT_d9aP5uOU | Temperatur „Tc 0,0 °C / ΔT 10,0 °C"; Strukturmodifikation „Teilsicherheitsbeiwert γM" für LK 100, 101, 200–218 |
| Q4 | 5e-Export „LF43 – 4.6 Stäbe – Schnittgrößen.csv" | 10aD82uKyRPHNnma-n6u_LRz5V3yjBHRn | Bestand LF43: S54 14,85 · S18 9,05 · S19 5,60 · S20 7,02 · S21 5,84 · S22 3,91 · S81 6,81 kN |
| Q5 | 06_BELEG_Z-HOEHEN_FASSADENANKER_20261008.md (Beleg 1) | 1QylQ7yI8o_osg15D2xxsIqgOwgL_YOBx | Bestand: Pylonkopf/-fuß 3006/2006 und 3007/2007 |
| Q6 | 00_TECHNISCHE_KURZDOKUMENTATION…v1.1_R1 | 1wQajcPhTo69WNP7P66IY5yUQ9Zt2CDkn | F_Rd = 27,9 kN; Konventionen; Vergleichswerte R1 |
| Q7 | Bestandsstatik Teil I, S. 10 und S. 27 | (Text-Extrakt 1sufMK-2jmELfXvxDcXWVQW16ieRTiDJD) | Th. III. O. nach Newton-Raphson; E = 130 000 MPa; A_m = 38 mm² |

## 3 · Rechenmodell (Solver ID-10)

| Baustein | Umsetzung | Quelle |
|---|---|---|
| Seile (68, Stabtyp 9) | Fachwerkstab, nur Zug, große Verschiebungen (totale Lagrange-Formulierung, Newton-Raphson, 10 Laststufen), 4 Teilstücke je Seil, spannungslose Länge = Modelllänge (keine Vorspannung im Modell) | Q1 1.17/1.2 |
| Seilkennwerte | E = 130 GPa, A = 38,0 mm², EA = 4940 kN; γ = 80 kN/m³, g = 3,04 N/m | Q1 1.3/1.13 |
| Maste (18, Stabtyp 1) | 3D-Biegebalken mit 6 Teilelementen; konischer Querschnitt (D linear, A/I/It ∝ D^p, p aus beiden Endquerschnitten); lineare Steifigkeit + geometrische Steifigkeit aus N (P-Δ); Fuß starr eingespannt | Q1 1.13/1.7 |
| Lager | Wandanker 101–115 und 3006/3007 gelenkig (u = 0); Mastfüße starr | Q1 1.7 |
| LF10 | Eigengewicht (Seile + Maste) + 1,48 N/m auf 29 Seilen + 1,00 kN an den Knoten 1–30 | Q1 2.1/3.1/3.2 |
| LF43 | 1,50 kN an den Knoten 1–30 | Q1 3.1 |
| Temperatur LF20–22 | als Gradient ΔT eingegeben (Tc = 0), daher ohne Längswirkung auf die Seile (wie RFEM) | Q1 3.2, Q3 |
| Steifigkeit in LK | Strukturmodifikation „γM": E/γM (Seil 1,1; Maste 1,1 bzw. 1,0); Variante ohne γM als obere Schranke | Q3 |
| Bestandsvariante | 3006/3007 als Pylonköpfe (141,809/58,051/−0,038 bzw. 160,376/43,764/+0,186), Stäbe 1006/1007 KR 200/82 → KR 405/185, Fuß 2006/2007 eingespannt | Q5, Q1 1.13 |
| Einheiten | kN, m; Z positiv nach unten (wie RFEM) | – |

## 4 · Kalibrierung gegen RFEM (Q1, dasselbe Modell)

Verglichen wurden alle 68 Seilkräfte (jeweils das Maximum über die Stablänge), alle Knotenverschiebungen und die Lagerkräfte 3006, 3007, 105 und 106.

| LF/LK | E/γM | N: Mittel | N: min | N: max | Anker 3006/3007/105/106 max. rel. | Δu max / Mittel [mm] | S54 RFEM / ID-10 [kN] | S19 RFEM / ID-10 | S22 RFEM / ID-10 |
|---|---|---|---|---|---|---|---|---|---|
| LF10 | nein | +0,24 % | −1,18 % | +0,51 % | 0,20 % | 7,3 / 1,5 | 12,120 / 12,158 | 4,729 / 4,737 | 3,929 / 3,931 |
| LK100 | ja | +0,24 % | −1,02 % | +0,52 % | 0,20 % | 7,2 / 1,6 | 11,801 / 11,838 | 4,624 / 4,632 | 3,829 / 3,830 |
| LK205 | ja | +0,21 % | −0,54 % | +0,52 % | 0,19 % | 8,9 / 2,0 | 16,733 / 16,780 | 6,954 / 6,963 | 5,767 / 5,763 |
| LK214 | ja | +0,27 % | −0,56 % | +0,55 % | 0,21 % | 8,8 / 2,0 | 16,686 / 16,741 | 6,970 / 6,982 | 5,692 / 5,691 |

**Zusätzliche Kontrollen:**
- **LF43 allein** (NEU, ohne γM) gegen RFEM:
  - S54 14,867 / 14,918 kN (+0,3 %)
  - S18 9,857 / 9,876, S19 6,023 / 6,034, S22 4,916 / 4,918 kN
  - Kn 6 uZ 1553 / 1548 mm
- **Bestandsmodell** (Pylone) mit LF43 gegen den 5e-Originalexport Q4:
  - S54 14,85 / 14,90, S18 9,05 / 9,08, S19 5,60 / 5,62, S20 7,02 / 7,04, S21 5,84 / 5,86, S22 3,91 / 3,93, S81 6,81 / 6,83 kN
  - Abweichung durchgehend +0,3 bis +0,5 %
- **Bestand LK214** (E/γM) gegen R1 „Bestand 5e RK2 (maßgebend LK214)": S54 16,67 / 16,73 kN (+0,35 %).

**Bewertung:**
- Die Seilkräfte liegen im Mittel +0,2…0,3 % über RFEM, Einzelwerte zwischen −1,2 und +0,6 %. Die größten relativen Abweichungen treten bei kleinen Seilkräften auf.
- Die Ankerreaktionen weichen um ≤ 0,2 % ab, die Verschiebungen um ≤ 9 mm bei Verschiebungen bis 2,5 m.
- LK214 hat denselben Aufbau wie LK220 (1,35·LF10 + Faktor·LF43).
- Der Solver liegt systematisch knapp auf der sicheren Seite.

## 5 · Ergebnisse LK220 – Variante NEU

Gleichgewicht: ΣPZ Lasten = ΣPZ Lager = 443,11 kN (Restkraft < 5·10⁻⁶ kN).

### 5.1 Seilkräfte (Th. III. O.), F_Rd = 27,9 kN

| Seil | N, ohne γM [kN] (maßgebend) | η | N, E/γM [kN] | η | Bestand LK220 ohne γM [kN] | Δ NEU/Bestand |
|---|---|---|---|---|---|---|
| **S54 (max)** | **26,27** | **0,942** | 25,51 | 0,914 | 26,26 | +0,0 % |
| S29 | 25,51 | 0,914 | 24,65 | 0,884 | 25,27 | +1,0 % |
| S52 | 25,27 | 0,906 | 24,45 | 0,876 | 25,26 | +0,0 % |
| S27 | 25,17 | 0,902 | 24,33 | 0,872 | 24,91 | +1,1 % |
| S18 | 19,25 | 0,690 | 18,74 | 0,672 | 17,36 | +10,9 % |
| **S19 (→ 7101)** | **11,90** | 0,427 | 11,61 | 0,416 | 10,92 | +9,0 % |
| S20 | 14,87 | 0,533 | 14,48 | 0,519 | 13,50 | +10,2 % |
| S21 | 13,60 | 0,487 | 13,30 | 0,477 | 11,39 | +19,4 % |
| **S22 (→ 7102)** | **9,69** | 0,347 | 9,47 | 0,339 | 7,38 | +31,3 % |
| S60 / S61 / S62 | 6,52 / 7,25 / 8,62 | ≤ 0,31 | 6,43 / 7,05 / 8,41 | ≤ 0,30 | 6,64 / 7,53 / 8,85 | −2…−4 % |
| S63 / S64 | 13,88 / 11,48 | ≤ 0,50 | 13,53 / 11,22 | ≤ 0,49 | 14,19 / 11,71 | −2 % |
| S81 | 14,48 | 0,519 | 14,12 | 0,506 | 13,19 | +9,8 % |

**Nachweis:**
- max η = 26,27 / 27,9 = **0,94 ≤ 1,0 → erfüllt** (S54, außerhalb des Umbaubereichs)
- Im Umbaubereich max η = 0,69 (S18)

### 5.2 Ankerkräfte (Kraft auf Konsole = RFEM-Lagerkraft P, Z nach unten; gleichzeitige Komponenten aus LK220)

| Anker | Variante | Fx [kN] | Fy [kN] | Fz [kN] | F_res [kN] | R1-Übergabe (A1) | Δ |
|---|---|---|---|---|---|---|---|
| **7101 (Kn 3006, S19)** | ohne γM | −8,77 | −7,76 | +2,15 | **11,91** | 10,6 | **+12 %** |
| | E/γM | −8,54 | −7,57 | +2,16 | 11,61 | | |
| **7102 (Kn 3007, S22)** | ohne γM | −8,92 | −3,72 | +0,76 | **9,69** | 9,4 | **+3 %** |
| | E/γM | −8,71 | −3,64 | +0,76 | 9,47 | | |

**Kontrollen:**
- **Gleichgewicht am Anker:** F_res(7101) = 11,905 kN = N(S19) = 11,904 kN; F_res(7102) = 9,691 kN = N(S22) = 9,691 kN.
- **Übergabevorschlag an IEA (Ed):**
  - **7101: 12,0 kN**, **7102: 9,8 kN** (aufgerundet, rund +0,5 % Modellunsicherheit enthalten)
  - Richtung entlang der Seilachse Anker → Leuchte, Komponenten wie in der Tabelle
  - Damit sind die Werte 10,6 und 9,4 kN aus R1 §4.4 überholt.

### 5.3 Bestandsanker (ein Seil je Anker; Richtwert Wandanker N_d = 20,45 kN laut Bestandsstatik, R1 §4.5)

| Anker | NEU ohne γM [kN] | η | Bestand [kN] | Δ |
|---|---|---|---|---|
| 105 (S81) | 14,48 | 0,71 | 13,19 | +9,8 % |
| 106 (S21) | 13,60 | 0,66 | 11,39 | +19,4 % |
| 113 (S60) | 6,52 | 0,32 | 6,64 | −1,8 % |
| 114 (S64) | 11,48 | 0,56 | 11,71 | −1,9 % |
| 107 | 17,81 | 0,87 | 17,69 | +0,7 % |
| **108** | **20,85** | **1,02** | **20,64** | +1,0 % |
| übrige 101–104, 109–112, 115 | ≤ 14,62 | ≤ 0,72 | – | ≤ ±1 % |

### 5.4 Tiefpunkte

- **ULS LK220** (informativ): z_tief Kn 6 = 2,41 m, Kn 17 = 2,42 m, Kn 9 = 1,34 m, Kn 10 = 1,18 m (ohne γM).
- **Charakteristisch LF10 + LF43** (SLS-Schnee, informativ für den Lichtraum):
  - Kn 17 z_tief = 2,08 m → 445,472 − 2,078 = 443,39 m ü. NN. Bezug GOK 437,725 (Mast 2011): **h = 5,67 m**, abzüglich Leuchte ≈ 0,8 m → ≈ 4,9 m > 4,50 m.
  - Kn 9: 1,24 m → h = 7,42 m.
  - Mit E/γM: Kn 17 = 2,16 m → h = 5,59 m.
  - Die Grenze „z_tief ≤ 2,50 m" (Quelle offen, HG-C) wird eingehalten (max 2,22 m).

## 6 · Abgleich mit Ergänzung 2 (max N = 20,16 kN)

| Rechnung (Bestandssystem) | Schnee je Leuchte | max N (S54) |
|---|---|---|
| ID-10, ohne γM | 1,50 kN (LF43 Modell 5e) | 26,26 kN |
| ID-10, E/γM | 1,50 kN | 25,50 kN |
| ID-10, ohne γM | 0,87 kN (Erg. 2, S. 5: 0,48 kN/m² × 1,82 m²) | 21,96 kN |
| ID-10, E/γM | 0,87 kN | 21,34 kN |
| Ergänzung 2, S. 6 | unklar | 20,16 kN |

**Bewertung:**
- Mit dem LF43-Wert des Modells 5e (1,50 kN) ist der Wert 20,16 kN **nicht reproduzierbar** (+26…30 %).
- Mit 0,87 kN liegt das Ergebnis bei +6…9 %. Ergänzung 2 wurde daher vermutlich mit 0,87 kN und einem älteren Modellstand gerechnet.
- Für diesen Nachweis ist **1,50 kN maßgebend** (Modell 5e, sichere Seite). Damit ist auch der Ansatz in R1 A1 (20,16 × 1,29 = 26,0 kN) bestätigt.
- Der rechnerische Wert 26,27 kN liegt um +1 % darüber.

## 7 · Plausibilität (Einheiten-, Gleichgewichts- und Größenordnungskontrolle)

- **Einheiten:** EA = 130·10⁶ kN/m² × 38·10⁻⁶ m² = 4940 kN; g = 80 kN/m³ × 38·10⁻⁶ m² = 3,04·10⁻³ kN/m; η = kN/kN [–].
- **Global:** ΣPZ Lasten = ΣPZ Lager (NEU 443,11 kN; Bestand 479,75 kN inklusive Masteigengewicht C06/C07); ΣPX = ΣPY = 0.
- **Lokal:** Ankerreaktion = Seilkraft am Einzelseil (7101 ↔ S19, 7102 ↔ S22, 105 ↔ S81, 106 ↔ S21) bis auf 0,001 kN.
- **Laststeigerung:** Leuchtenlast LK220 = 1,35·1,00 + 1,50·1,50 = 3,60 kN je Knoten gegenüber rund 1,44 kN in RK1 (1,35·1,00 + 1,35·0,065 kN, dazu Eis auf den Seilen). Die Seilkraft steigt von 17,5 auf 26,3 kN, also um den Faktor 1,5 bei etwa 2,5-facher Leuchtenlast. Ein vorspannungsfreies Seilnetz reagiert unterproportional, weil seine Steifigkeit mit dem Durchhang zunimmt; das Ergebnis ist damit plausibel.
- **Variante NEU gegenüber Bestand:** Das Muster entspricht R1 (lokal S18 +11 %, S22 +31 %, Anker 106 +19 %; global ±0 %), die Änderung wirkt also nur lokal.

## 8 · Anmerkungen und Unklarheiten (laut Auftrag dokumentiert, Fertigstellung trotzdem)

| # | Punkt | Behandlung |
|---|---|---|
| U1 | Gerechnet wurde mit dem **Export des Modells VAR-NEU_20261008** (Q1), nicht direkt mit BASIS-NEU `_SEILNETZ_RF5-C06-C07_ID-01.rf5` (1QNt1YiG…). Diese Datei ist binär und größer als 10 MB und hier nicht lesbar. | Geometrie 3006/3007 sowie die Längen S19/S22 stimmen mit dem DXF-Export ID-01.1 aus RF5 überein (QA v001, QA-02/06). **RFEM-Bestätigungslauf LK220 auf BASIS-NEU empfohlen** (1 Lauf, Vergleich gegen §5). |
| U2 | Unklar ist, ob LK220 in RFEM mit der Strukturmodifikation γM gerechnet würde (LK 200–218 ja, LK220 nicht definiert). | Beide Varianten gerechnet; maßgebend ist der höhere Wert (ohne γM). |
| U3 | Ergänzung 2 nicht reproduzierbar (§6). | Modellwert 1,50 kN verwendet (sichere Seite). |
| U4 | **B12 (neu):** Temperatur LF20/21/22 ist in 5e und VAR-NEU als **Gradient ΔT** eingegeben (Tc = 0, Q1 3.2 und Q3), daher **ohne Wirkung auf die Seile**. Die Bestandsstatik (Teil I, S. 22) geht von T0 = 10 °C und ΔT = +57/−34 °C aus, also von einer gleichmäßigen Temperaturänderung. | LK220 ist nicht betroffen. Betroffen sind RK1/RK2 (Winter, −34 K). Eine Kontrollrechnung ID-10 mit gleichmäßigem ΔT ergibt bei LK214 eine um rund 6 % höhere Seilkraft. Das bleibt unter LK220 (maßgebend), muss aber vom ZT entschieden werden (HG). |
| U5 | Wandanker 108 bei η = 1,02 gegen den Richtwert 20,45 kN; das ist ein Bestandsthema. | Gegen die tatsächliche Ankertragfähigkeit (Bestandsstatik U2) prüfen. |
| U6 | Konsolensteifigkeit 7101/7102 als starres Lager (wie R1 A3). | Unverändert, Einfluss < 0,5 mm. |
| U7 | Die Beschlagmaße H1 für die Bestellung von S19/S22 sind nicht Teil dieses Nachweises. | offen (R1 H1) |

## 9 · Ergebnis

- **LK220 ist rechnerisch nachgewiesen.** Seile η ≤ 0,94; Umbaubereich η ≤ 0,69; neue Anker 7101/7102 **Ed = 12,0 / 9,8 kN** (Übergabe IEA, ersetzt 10,6 / 9,4 kN aus R1); Bestandsanker 105/106 η ≤ 0,71.
- Damit ist **B3 / HG-A rechnerisch geschlossen**, unter dem Vorbehalt des RFEM-Bestätigungslaufs (U1) und der ZT-Freigabe.
- **Neue Punkte für den ZT:** B12 (Temperatur als Gradient) und Wandanker 108 (Bestand, η = 1,02).

---
LOG: 2026-10-20 20:36 · ID-10 · Nachrechnung LK220. Solver gegen RFEM kalibriert (LF10/LK100/LK205/LK214/LF43; Bestand LF43 gegen 5e-Export). Rechenläufe: NEU und Bestand × (E, E/γM) × (LK220, LK220 mit 0,87 kN, SLS-Schnee). Keine Projektdatei geändert.
