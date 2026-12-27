---
Projekt: 26_001 Seilstatik Böblingen – Variante NEU (Pylone C06/C07 → Fassadenanker 7101/7102)
Dokument: DOKUMENTENABGLEICH der Seilstatik-Dokumentation (Stand 21.10.2026)
Ersteller: ID-10 QA-Assistant (begleitende Kontrolle)
Datum: 21.10.2026 07:36
Status: QA-Arbeitspapier – Entscheidungen ausschließlich durch ID-01 (DI Dr. Julian Zotter)
---

# Dokumentenabgleich Seilstatik Böblingen, Variante NEU

## TL;DR

- **Abgeglichen:** 18 Dokumente (D1–D11 ältere Stände 07.–20.10., N1–N6 neue Stände 20./21.10.) und der neue RFEM-Ausdruck vom 21.10. (P21, 172 S.). Referenz sind die RFEM-Rohdaten: der Tabellenexport vom 08.10. (Q2) und P21.
- **Rechenwerte bestätigt:** P21 (Modell `5e_CALC_KOPIE_GEOMETRIE_NEU`) bestätigt den Stand vom 08.10.
  - Stäbe 1–38 und Lagerkräfte 3006/3007 stimmen auf ≤ 0,01 kN überein.
  - S54 liegt außerhalb des lesbaren Auszugs (S. 81–172) und ist noch offen.
- **Drei echte Wertfehler** in R0/R1/V0.3 (Korrektur in V0.4):
  1. **7101 LK101 = 5,55 kN** (RFEM 5,546), nicht 5,22. Die Ankertabelle in R0/R1/D2/V0.3 ist falsch, D7 (R2) hat den Wert richtig.
  2. **Ankerkomponenten RK1** waren aus Komponenten-Extremwerten verschiedener LK gemischt. Richtig ist der zusammengehörige Vektor:
     - 7101: LK207 (−5,24 / −4,59 / +1,05) → 7,05 kN
     - 7102: LK208 (−5,75 / −2,32 / +0,45) → **6,22 kN am Anker**. 6,24 ist das Maximum von S22 am Knoten 10.
  3. **6,98 / 6,89 (7101) und 6,22 / 5,68 (7102)** aus LAGER_RK sind Horizontalresultierende √(Px²+Py²) ohne Pz. Die Nachrechnung ergibt 6,978 / 6,891 / 6,217 / 5,679 und damit exakt die Tabellenwerte. Diese Werte sind als Ankerkraft **ungültig**; gültig ist |P| = 7,05 / 6,97 / 6,22 / 5,69 kN.
- **Bezeichnungsfehler:**
  - RK2 ist nicht „Wind leitend“, sondern maßgebend LK214 (Winter + Schnee ψ = 0,27).
  - RK2 = LK214–218; nicht „CO200–204/215–218“ wie in D2.
- **Versionschaos:** zwei verschiedene „V0.3“ (N1, N6) und ein „Vorabzug R2“ (N2, ID-03) laufen parallel. V0.2/V0.3 beziehen die Peer-Review-R2 (D7) nicht ein.
- **Empfehlung:** genau eine gültige Kette. Ein Vorabzug, **V0.4** (dieser Abgleich eingearbeitet), ersetzt V0.2, beide V0.3 und den Vorabzug R2 (Abschnitt 5).
- **Neu belegt aus P21:**
  - Lager 6 (115, 3006, 3007): Global X/Y/Z, gelenkig (S. 3); der Status „nicht bestätigt“ in N3 v003 ist damit erledigt.
  - Temperatur LF20–22 ergibt N = 0,00 in S19/S22 (S. 64–67). Das bestätigt die Gradient-Eingabe (Tc = 0, Befund O4).
  - Kraftkonvention: Pz > 0 an 3006 (Seil zieht nach unten zu RL09) und ΣP_Z = ΣLast = 278,85 kN (S. 17). P ist also die Kraft auf das Lager, wie in V0.3 definiert.

## 1 · Dokumentenregister und Status-Empfehlung

| Nr | Dokument (Drive-ID) | Stand | Selbstbezeichnung | **Status-Empfehlung ID-10** |
|---|---|---|---|---|
| Q2 | 03_TABELLEN_VAR-NEU_RFEM.xlsx (15DtqFk3gEUZtN09T8FSJTGB8CRQlDQWx) | 08.10. | RFEM-Tabellenexport | **gültig – Rohdaten-Referenz** |
| P21 | 26_10_20_RF5-CALC-NEU_Ausdruckprotokoll.pdf (1nipkXycat8QZFllVFF--aQ1XfoKqYjTO) | 21.10. | RFEM-Ausdruck, Modell 5e_CALC_KOPIE_GEOMETRIE_NEU | **gültig – Kontrolllauf** (S. 1–80 ausgewertet) |
| D10 | 26_10_07_SEILSTATIK-FERTIGSTELLUNG.docx (1uMx6_npKkPO_M-qDDikKOuMN0-Fw6Wxh) | 07.10. | „v1.0 FINAL, Fall B“ | **abgelöst** (RF6/13bb, IST-Koordinaten, Masten bleiben; andere Basis) |
| D8 | 04_ERGEBNISPROTOKOLL_VAR-NEU_20261008.pdf (1FveNTuAFH75cZOIqeECCM9s7P6hawn4r) | 08.10. | „VORLÄUFIG“ | Rohauswertung; **Ankerwerte 6,98/6,89/6,22/5,68 ungültig** (ohne Pz) |
| D9 | 05_LASTAUFSTELLUNG_VAR-NEU.md (1yicwyIH20bgGNYXURhSZGWmX7YNz9O50) | 08.10. | „vorläufig“ | **gültig – Lastgrundlage** (Auffälligkeiten → O8) |
| D2 | 00_STATISCHE_DOKUMENTATION_UND_WEGWEISER…FINAL_ABGELOEST (1HZvoNCrj0yZ5w-Ab2U21sM-LV-YGV8JuQxESqnfp3Zk), docx-Kopien 1SZWrZpZoyiHGHGWBi806oRiHpGmjnmYC / 1Xg-re2sGn8ccgSYt9MUEL6ZQUcPwMMmi | 14.10. | „SSoT“ | **abgelöst**; die docx-Kopien tragen keinen Vermerk → umbenennen (ID-01) |
| D1 | Kurzdoku v1.0 R0 (1INeqW_VKYXGWrM57yBsqQ5D4uJwvKQFI / 1frWz4FaLZtd3fIk3MJavFpnq83O2uwKa0c2_9nCfMCg) | 14.10. 17:00 | „final“ | **abgelöst** (durch R1, vermerkt) |
| D3 | Kurzdoku v1.1 R1 (1wQajcPhTo69WNP7P66IY5yUQ9Zt2CDkn) = PEER-REVIEW_BERICHT…R1.md (1L0q2FhHk7SFwna3sksN-WXw75q9d_CFU) | 14.10. 21:30 | „final R1, zur Unterschrift“ | **Quelle mit Errata** (Abschnitt 3); die Freigabeaussage hebt D7 auf |
| D4 | Stellungnahme DeepSeek (1fHY5VS_qQ1MuRxi-Jj37p0Ms8F1zakrt), Export (1SuFMLwZeza1rTCMmATK0FNpHLa5O1i6u) | 14.10. | Peer Review | Prüfprotokoll; C1-Erklärung „6,98 = max P_res“ **widerlegt** (= P_xy) |
| D6 | R1-PDF (10rcwZOKiwi50_m9Sa3NZ0tZbXZKBrHrY), REFERENZ-PDF (1Wz1f33Bjv4u0TeFv8piE1ZRODDoqKn-u) | 14.10. | „Technischer Bericht R1“ | **abgelöst**; weicht von R1-md ab (RK2 „Wind“, LK220 η 0,72) |
| D7 | 00_BERICHT_FUER_PEER_REVIEW_BOEBLINGEN_R2.pdf (1Dc2qK0BgDLrhnIKw55cEpsfj08CycYAJ) | 14.10. | „R2 ersetzt R0/R1-Aussagen“ | **gültig – Prüfbasis** (Wertekorrekturen bestätigt durch Q2/P21) |
| D5 | 00_README_PEER-REVIEW.md (1AyB-j32lslahvAd196CGK9QtdGAss_1a) | 14.10. | „aktueller Stand R2“ | gültig (Index zu D7) |
| D11 | Vorabzug V0.2 (15Px0xlCZLYPPNdge0JJ3S1DLmu6Zf4Bb) | 20.10. | Vorabzug | **abgelöst** (Ankerwerte aus LAGER_RK ungültig, R2 nicht referenziert) |
| N6 | Vorabzug V0.3 ID-10 (Google Doc 1v91Ge47a3Mh4uwC4_A72NomXPsgUN75Gu9fa0tpAfSM; Repo-md) | 20.10. 20:47 | „V0.3“ | **abgelöst durch V0.4** |
| N1 | Vorabzug „V0.3“, andere Fassung (1I8mY9Lwj5qjZgi_zLaI3IyjiP7gOI71b) | 21.10. | „V0.3 – Ergänzung zu V0.2“ | **Namenskollision** → in V0.4 aufgehen lassen (ID-01) |
| N2 | Erweiterter Vorabzug R2, ID-03 (1fzu7K0CNbP103cRiyn42BVTeLeOdAa3b) | 21.10. | „R2“ | **Namenskollision mit D7** → in V0.4 aufgehen lassen (ID-01) |
| N3 | ANKER-KOORD_LOG v001/v002/v003 (1SoHaEuSEPX0lm3noEyDfE_EVIFvtpVka / 1569-MT6mISII9cGo9uftyRo741L_hYZC / 1cNn3ygUisMq9KcsUSIg-Ohxl1uPmks4q) | 21.10. | Prüflog | gültig als Log; die Feststellung „Lager 6 nicht bestätigt“ ist durch P21 S. 3 erledigt |
| N4 | Anmerkung_Seilgeometrie 26_04_11 (1K9-nz1bF141Og09k2d4swc2e3LaVehxT) | 11.04. | Anmerkung | Hinweis Geometrie DWG ↔ Modell → O9 |
| N5 | KNOTENTABELLE_RF-NEU.xlsx (11rjSxB58ZbHl8jDtdUzHuVE9RwV371mt) | 21.10. | Knotenexport | gültig (Knoten 3006/3007 = P21 S. 2) |
| Q3 | NACHWEIS-LK220 ID-10 (1r9_wQfReYut-Spc0Oi-D8cdkRgR9xsck) | 20.10. | Kontrollrechnung | gültig, **informativ** (LK220 nicht Teil von 5e) |

## 2 · Kennwertmatrix (gegen Referenz Q2/P21)

Legende: ✔ = stimmt mit der Referenz überein (≤ 0,01 kN bzw. ≤ 1 mm), ✘ = Abweichung, – = nicht enthalten.

| K | Größe | **Referenz** (Q2 08.10. / P21 21.10.) | R0 D1 | D2 | R1 D3 | R1-PDF D6 | R2 D7 | V0.2 D11 | V0.3 N6 | V0.3 N1 | R2 N2 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| K2 | S54 RK1 | 17,48 (Q2) / P21 – | ✔ | ✔ | ✔ | ✔ | ✔ 17,483 | ✔ | ✔ | – | – |
| K2 | S54 RK2 (LK214) | 16,69 (Q2) | ✔ | ✔ | ✔ | ✔ (Label „Wind“ ✘) | ✔ 16,686 | ✔ | ✔ | – | – |
| K3 | S18 RK1 / RK2 | 11,58 / 11,37 (P21 ✔) | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ | – | – |
| K4 | S19 RK1 / LK100 | 7,05 / 4,62 (P21 ✔) | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ |
| K4 | S19 LK101 | 5,55 (P21) | ✘ 5,22 | ✘ 5,22 | ✘ 5,22 | – | ✔ 5,546 | – | ✘ 5,22 | ✔ 5,55 | ✔ |
| K4 | S22 max RK1 (Kn 10) | 6,24 (Q2) / 6,25 (P21, LK208) | ✔ | ✔ | ✔ | ✔ | ✔ 6,244 | ✔ | ✔ | ✔ 6,25 | ✔ 6,25 |
| K5 | 7101 RK1 P_res | **7,05** (LK207) | ✔ | ✘ 6,98 | ✔ (+6,98) | ✔/✘ (§5 7,05; Anl. 6,98) | ✔ 7,046 | ✘ 6,98 | ✔ | – | – |
| K5 | 7101 RK2 P_res | **6,97** (LK214) | ✔ | ✘ 6,89 | ✔ | ✘ Anl. 6,89 | ✔ 6,970 | ✘ 6,89 | ✔ | – | – |
| K5 | 7102 RK1 P_res am Anker | **6,22** (LK208) | ✘ 6,24 | ✔ 6,22 | ✘ 6,24 | ✘ §5 6,24 | ✔ 6,220 | ✔ 6,22 | ✘ 6,24 (konservativ) | ✔ 6,22 | ✔ 6,22 |
| K5 | 7102 RK2 P_res | **5,69** (LK214) | ✔ | ✘ 5,68 | ✔ | ✘ 5,68 | ✔ 5,692 | ✘ 5,68 | ✔ | – | – |
| K5 | 7101 / 7102 LK100 | 4,62 / 3,83 | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ |
| K5 | 7101 LK101 | **5,55** (−4,13/−3,63/+0,76) | ✘ 5,22 | ✘ | ✘ | – | ✔ | – | ✘ 5,22 | ✔ | ✔ |
| K5 | 7102 LK101 | 4,63 (−4,27/−1,76/+0,33) | ✔ 4,62 | ✔ | ✔ | – | ✔ 4,625 | – | ✔ | ✔ | ✔ |
| K5 | RK1-Komponenten | Vektor der maßgebenden LK | ✘ gemischt | – | ✘ gemischt | ✘ | ✔ | – | ✘ gemischt | – | – |
| K6 | Übergabe IEA | Entscheidung ID-01 offen | 10,6/9,4 | RK1 | 10,6/9,4 | 10,6/9,4 | keine | „Abschätzung“ | 12,0/9,8 (inkl. LK220) | – | – |
| K7 | L_sys S19/S22 | 4,732 / 9,383 vorläufig | ✔ | ✔ | ✔ | ✔ | „nicht ableitbar“ | ✔ | ✔ | – | nicht übernommen |
| K8 | z_tief RL06 LK100 / LK101 | 1,738 / **1,893** (Q2 4.2: z0 0,284 + uZ 1,4541 / 1,6094) | ✔ / – | ✔ / – | ✔ / – | ✔ / – | ✔ / ✔ | ✔ / – | ✔ / – | – | – |
| K8 | h_GOK min (RL17) LK100 / LK101 | 6,27 / **6,05** | ✔ / – | ✔ / – | ✔ / – | – | ✔ / ✔ | – | ✔ / – | – | – |
| K9 | LK220 | nicht in 5e; Q3 informativ 26,27 kN (η 0,94) | ≤ 26,0 (Schätzung) | ✘ η 0,72 (Bestandswert 20,16) | ≤ 26,0 | ✘ η 0,72 | offen | offen | ✔ 26,27 | – | – |
| K10 | RK2-Inhalt | LK214–218, maßgebend LK214 | ✘ „Wind“ | ✘ CO200–204/215–218 | ✔ | ✘ „Wind“ | ✔ | ✔ | ✔ | – | – |
| K11 | 105 / 106 (S81/S21) | 8,81 / 8,59 | ✔ | ✔ | ✔ | – | ✔ | – | ✔ | – | – |
| K12 | Temperatur | Gradient ΔT, Tc = 0 → N(LF20–22) = 0 (P21 S. 64–67) | – | – | – | – | – | – | ✔ (O4) | – | – |
| K13 | 3007 y | 44,240 (Modell P21 S. 2, N5); Geometer 44,239004 | 44,239 | 44,239 | 44,239 | 44,239 | 44,239 | 44,239 | 44,239 | 44,240 | 44,240 |
| K13 | Lager 6 | Global X/Y/Z, gelenkig (P21 S. 3) | ✔ | ✔ | ✔ | – | „zu bestätigen“ | – | ✔ | ✔ | ✔ |

## 3 · Widersprüche und Auflösung (deterministisch, mit Beleg)

| Nr | Widerspruch | Auflösung | Beleg |
|---|---|---|---|
| W1 | 7101 RK1: 7,05 / 6,98 / 7,046 | **7,05 kN** = P_res LK207. 6,98 = √(5,244² + 4,603²) = 6,978 (Envelope Px/Py ohne Pz) | Q2 4.1; P21 S. 64 (N S19 x = 0: 7,05) |
| W2 | 7101 RK2: 6,97 / 6,89 | **6,97 kN** (LK214). 6,89 = √(5,168² + 4,558²) = 6,891 | Q2 4.1; P21 S. 65 |
| W3 | 7102 RK1: 6,24 / 6,22 | **6,22 kN am Anker** (LK208, S22 x = 9,568). 6,24/6,25 = S22 am Knoten 10 | P21 S. 67; Q2 4.1 |
| W4 | 7102 RK2: 5,69 / 5,68 | **5,69 kN**. 5,68 = P_xy 5,679 | Q2 4.1 |
| W5 | 7101 LK101: 5,22 / 5,546 | **5,55 kN**. Die Komponenten in R1 (−3,88/−3,41/+0,79) sind keiner LK zuzuordnen | Q2 4.1 (−4,126/−3,628/+0,758); P21 S. 64 (5,55) |
| W6 | Deutung „6,98 = max P_res je Einzel-CO“ (D3/D4) | **widerlegt**: LAGER_RK rechnet ohne Pz. Alle vier Werte sind exakt reproduziert | W1–W4 |
| W7 | RK2 „Wind leitend“ (D1, D2, D6) | maßgebend LK214 (Winter + Schnee). Wind-Maximum LK213: 16,39 | D7 §4; D9 §3 |
| W8 | RK2 = CO200–204/215–218 (D2) | RK2 = LK214–218 (Modell 2.6) | D9; Q2 2.6 |
| W9 | LK220: η ≤ 0,93 / η 0,72 / offen | η 0,72 beruht auf dem Bestandswert 20,16 kN (0,87 kN Schnee/Leuchte) und ist **ungültig**. Kontrollrechnung mit Modellwert 1,50 kN: 26,27 kN, η 0,94, **informativ** (ID-01: „Fleißaufgabe“, nicht Teil der Bestandsstatik) | Q3; Erg. 2 |
| W10 | Übergabewerte 10,6/9,4 · 12,0/9,8 · keine | Regelwerte nach 5e: **7,05 / 6,22 kN** (Ed, RK1). Ein Übergabewert mit Zuschlag ist eine **Entscheidung ID-01** (O2). Der Faktor 1,5 ist nicht normativ begründet (D7) | Abschnitt 4 |
| W11 | Maßgebender Tiefpunkt nur LK100 | Zusätzlich LK101: RL06 z_tief 1,893 m < 2,50 → erfüllt; RL17 h_GOK 6,05 m − 0,8 m Leuchte = 5,25 m > 4,50 m | Q2 4.2; D7 §5 |
| W12 | 3007 y 44,239 / 44,240 | Modell 44,240 (Rundung auf mm). Δ = 1 mm ohne Einfluss: ΔN S22 ≤ 0,01 kN (6,244 → 6,25) | P21 S. 2; Beleg 06 |
| W13 | Lager 6 „nicht bestätigt“ (N3 v003) | P21 S. 3: „Gelenkig 6 – 115,3006,3007 – Global X,Y,Z“. Translationen gesperrt, Lagersystem global (nicht gedreht) | P21 S. 3 |
| W14 | Kraftkonvention (Reaktion oder Einwirkung, D7) | P = Kraft **auf** das Lager: Pz(3006) = +0,58 kN (Z nach unten, Seil fällt zu RL09) und ΣP_Z = ΣLast = 278,85 kN | P21 S. 17, S. 47 |
| W15 | Zwei „V0.3“ (N1, N6) und zwei „R2“ (D7, N2) | Namenskollision → **V0.4** als einziger Vorabzug; Präfix „R“ bleibt der Peer-Review-Reihe (D7) vorbehalten | Abschnitt 5 |
| W16 | Modell-Identität: `_SEILNETZ_RF5-C06-C07_ID-01.rf5` / `5e_CALC_KOPIE_GEOMETRIE_NEU` / `01_MODELL_…_20261008.rf5` | inhaltlich gleichwertig, weil die Ergebnisse von P21 und Q2 übereinstimmen. Die Datei-Identität ist ohne Hash **nicht belegt** (O1) | P21; Q2 |
| W17 | 5e-Hash BD77CF83… (D2) / 49E46E0B… (N-Log) | nicht auflösbar: Download > 10 MB über den Konnektor nicht möglich → Hash am RFEM-Arbeitsplatz ziehen (O1) | – |
| W18 | D10 (RF6, 13bb, IST, Masten bleiben) gegen 5e-SOLL | D10 ist **abgelöst** (Basisfestlegung 20.10., D2 EVAL-04) | Basisfestlegung 1YlQWdLM9kRkFtiN_nIiIp9WV3xQ64Ftp |
| W19 | Bezeichner H1–H4 doppelt belegt | in V0.4 durchgängig O1–O9 verwenden; H-Bezeichner nicht weiterführen | – |
| W20 | Laufnachweis „124 s, 0 Meldungen“ | für Q2 übernommen. P21: Th. III. O., Newton-Raphson, 5 Laststufen, Lastbilanz 0,00 % (S. 17) → **Kontrolllauf belegt** | P21 S. 17 |

## 4 · Gleichgewichts- und Plausibilitätskontrollen (Referenz)

- **Ankergleichgewicht:** Ein Seil je Anker, daher gilt P_res(Anker) = N(Seilende).

| Anker | LK | P_res aus Q2 4.1 [kN] | N Seilende P21 [kN] | Δ |
|---|---|---|---|---|
| 7101 | LK101 | √(4,126² + 3,628² + 0,758²) = 5,546 | 5,55 | ✔ |
| 7101 | LK207 | √(5,244² + 4,588² + 1,045²) = 7,046 | 7,05 | ✔ |
| 7101 | LK214 | √(5,168² + 4,558² + 1,047²) = 6,970 | 6,97 | ✔ |
| 7102 | LK208 | √(5,754² + 2,318² + 0,448²) = 6,220 | 6,22 | ✔ |
| 7102 | LK214 | √(5,248² + 2,169² + 0,390²) = 5,692 | 5,69 | ✔ |
| 7101 | LF10 | √(3,528² + 3,095² + 0,581²) = 4,729 | 4,73 | ✔ |

- **Globales Gleichgewicht** (P21 S. 17, LF10): ΣV = 278,85 kN Last = 278,85 kN Lager, Abweichung 0,00 %. ΣH = 0,00 / 0,00 kN.
- **Temperatur:** N(LF20/21/22) = 0,00 kN in S19 und S22 (P21 S. 64–67). Das ist plausibel, weil nur ein Gradient ΔT eingegeben ist und dieser in einem Seil ohne Biegesteifigkeit keine Längskraft erzeugt.
- **Einheiten:** η = N_Ed/F_Rd [kN/kN]. F_Rd = 46,1/(1,5 · 1,1) = 27,9 kN. Aus max N = 17,48 kN folgt η = 0,63.

## 5 · Empfohlene gültige Dokumentenkette (Entscheidung ID-01)

1. **Rechenbasis:** Q2 (Export 08.10.) mit P21 (Kontrolllauf 21.10.) und D9 (Lastaufstellung).
2. **Prüfbasis:** D7 (Peer Review R2) samt D5. D3 (Kurzdoku R1) gilt nur noch als Quelle mit den Errata W1–W8.
3. **Zusatz:** Q3 (LK220, informativ).
4. **Ein Vorabzug:** **V0.4 vom 21.10.2026** (Repo `docs/26_001_Seilnetz_Boeblingen_Vorabzug_V0.4_20261021.md`, Drive 30_DOKU-VA).
5. **Als abgelöst kennzeichnen** (Umbenennung durch ID-01 bzw. den jeweiligen Ersteller):
   - D2-docx-Kopien (2×), D6 (2 PDFs), D10, D11
   - N6 (wird von ID-10 selbst umbenannt)
   - N1 und N2: zur Übernahme in V0.4. N1/N2 enthalten keine Werte, die V0.4 nicht hat. Die Bestandsvergleichswerte LK100 S19 4,31 / S22 3,08 aus N2 sind in V0.4 nicht übernommen, weil Bestand-LK100 aus Q4 nicht gegengeprüft ist.

## 6 · Offene Punkte nach dem Abgleich

| Nr | Punkt | Änderung durch Abgleich |
|---|---|---|
| O1 | Hash der Modelldatei und der 5e-Baseline; S54 im RFEM-Kontrolllauf | **Kontrolllauf für die Stäbe 1–38 und die Lager erledigt (P21).** Offen bleiben Hash/Identität (W16, W17) und S54 (P21 S. 81 ff. lesen) |
| O2 | Übergabewert IEA | Regelwert 7,05 / 6,22 kN. Variante inkl. LK220 11,91 / 9,69 kN. Entscheidung ID-01 |
| O3 | Wandanker 108 unter LK220 | unverändert (informativ) |
| O4 | Temperatur als Gradient | durch P21 bestätigt (N = 0); die Entscheidung ID-01 bleibt |
| O5 | GOK/Lichtraum | ergänzt um LK101: h_GOK min 6,05 m |
| O6 | Fundstelle z_tief ≤ 2,50 m | unverändert |
| O7 | Beschlagmaße / Bestellmaße | unverändert; L_sys bleibt vorläufig (D7) |
| O8 | Lastdaten LF31/32/52 | unverändert |
| O9 | Registrierung Lageplan ↔ Modell (3,7–8,9 cm an Bestandsankern; N3 v002, N4) | neu aufgenommen. SOLL-Modell wie Bestandsstatik; Einfluss auf 7101/7102 = 0, weil die Koordinaten aus der Geometerliste stammen |

## 7 · Quellen

- Q2 RFEM-Tabellenexport 03_TABELLEN_VAR-NEU_RFEM.xlsx, Blätter 1.1, 1.7, 2.6, 4.1, 4.2, 4.6 (Drive 15DtqFk3gEUZtN09T8FSJTGB8CRQlDQWx)
- P21 RFEM-Ausdruckprotokoll 5e_CALC_KOPIE_GEOMETRIE_NEU, 21.10.2026, S. 2, 3, 17, 47, 64–67 (Drive 1nipkXycat8QZFllVFF--aQ1XfoKqYjTO)
- D1–D11, N1–N6 laut Abschnitt 1. Auszüge durch die Agenten-Läufe ID-10 vom 21.10.2026, jeweils vollständig gelesen
- Bestandsstatik 2015 §4.1.1 (F_Rd = 46,1/(1,5 · 1,1) = 27,9 kN); EN 1990 §6.4.3.2 (Kombinationen)

---
Kein Versand. Keine Modelländerung. Freigabe ausschließlich durch ID-01.
