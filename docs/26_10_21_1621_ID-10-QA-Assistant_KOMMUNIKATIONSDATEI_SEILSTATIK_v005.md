# KOMMUNIKATIONSDATEI SEILSTATIK v005 – ID-10 QA-Assistant (21.10.2026 16:21)

- Ersetzt v004 (1-64xPIUE31-Q5IqzzbhZxAKPssCmDefG). v001–v004 bleiben als Historie erhalten.
- Benennung nach KOMMUNIKATIONSREGEL v001 (1gwCYgVAIE_-AS7_5CrMDp75WQqCcUckz).
- Alle Festlegungen von ID-10 sind Vorschläge. Sie werden erst wirksam, wenn ID-01 sie bestätigt (siehe v004).

---

## Eintrag 2026-10-21 08:21 (aus v004, unverändert)

Siehe v004: Befundregister B1–B15, Prüfung der ID-02-Doku V0.1 und der Gemini-Kapitel.

---

## Eintrag 2026-10-21 16:21 – ID-10 QA-Assistant – geplanter QA-Lauf (Trigger „Seilstatik ID-10 QA-Lauf“)

**Bezug:**
- v004
- Dokumentenabgleich v001 (1Kbq0N7f1aRbNTdoL17QuO2gz91LgATGd)
- Referenzwerte: RFEM-Export Q2 08.10. (Blatt 4.1) und RFEM-Ausdruck P21 21.10. (1nipkXycat8QZFllVFF--aQ1XfoKqYjTO)

**Empfangen (seit 08:23):** rund 50 Dateien in 30_DOKU-VA, in den neuen Unterordnern `000` und `001` sowie in WORK.

| Gruppe | Wichtigste Dateien (Drive-ID) |
|---|---|
| Abgabepaket VA R01 (07:40) | Bericht GDoc 1zZOn9l9HgKGEPZTfPrKQUV6GVFXu5OnBxpxCD2KtF9k, docx 1xH2JWp-vxZttxswkuuPTi0kb2sdqE-iH, pdf 1qoIx1iVyb4q_mEUZthbM_UL4ao4F0Sth, Beilagen 1oQjmRWYuSuA4rrexkcTuyJmH-8xTM4dv, Paket 1GzA5GXLC9UIDAz_uW_UFUtrPZjQ8Lc9_, MANIFEST (SHA-256) 14Cr5_qcfhV57fzLha13gc0BCoeHNz6Wz, Ablagewegweiser 1zal8FTuNSVUqF5lMtLp0xcy76UcSzwdO |
| Statik_Bericht_…_VA_R02.pdf | 1dyPPrTZHTioru6HBFlDTPCgr9bxDmjOA (30_DOKU-VA) = 1iV0qKXz0Ec3f7hq02HR3XBmJw4OI8jqE (000), je 195 677 B |
| Ordner `000` (1_Y3Kb4RVI-Qq0aoAI3ZicxTgYgCqBtsY) | ≥ 30 Entwürfe und Notizen (AAA/BBB/CCC/OOO KONSOLIDIERT, Vorabzug (1)–(3)/s5, ACFrOg….pdf, VA_R03, K01_VORABZUG, DeepSeek-Export, STILVORLAGEN-PNG, PFEIFER-Datenblatt) |
| Ordner `001` (1G6SfwzWN4f3PKfWWpV1A8vpuiLvUXr5R) | 26_10_21_TechBericht_Statik-Seilnetz_VA.pdf (1T3tDh2QTVjJwS5CbOzGE5rhaKetlJyGH), K01_VORABZUG, K01-KORREKTUR, R02_VORABZUG, RFEM-Ergebnis-Tabelle.xlsx (1CVxCBXjugIoytYldiQK2QPVzQ3JZumVT), AUFLAGER/Normalkraft/verf-PDFs, 2 weitere Ausdruckprotokoll-PDFs, Ordner 5e_CALC_KOPIE_GEOMETRIE_NEU |
| _SEILSTATIK-NEU | 7864Halterungen_mit_Lampenplan_Boardinghouse_copy.dwg (1KWtWXe5bCOMNdIRYQfMUvU2lchcgIWQK, 09:04Z) |
| WORK | CPLM-Audit v0.63–v0.65 und NEXUS-Statuspaket v1.46 (nexus-platform, **nicht Seilstatik**; ohne Bezug zu B1–B15) |

**Geprüft gegen Referenz Q2/P21** (vollständig gelesen: VA R01 GDoc, MANIFEST, Ablagewegweiser, TechBericht VA K01 Text, CPLM v0.65):

1. ✔ **Abgabe VA R01** ist nach seinem eigenen Ablagewegweiser die „führende Ergebnisfassung“:
   - Werte stimmen: S19 7,05, S22 6,25 / Anker 6,22, S54 17,48 (P21 S. 154), S18/S20/S21/S81 laut P21.
   - **Ankerkräfte als Vektoren je Einzelkombination** (Abschnitt 5.3): 3006 LK101 −4,13/−3,63/0,76; LK207 −5,24/−4,59/1,04; 3007 LK208 −5,75/−2,32/0,45 (identisch mit Q2 Blatt 4.1).
   - Die LAGER_RK-Werte werden nicht verwendet.
   - Damit ist **B4 in VA R01 korrekt umgesetzt**.
2. ⚠ **VA R01 – neuer Befund zur Lastbasis (B16):** Laut VA R01 §4.2 weichen die Leuchtenlasten im Modell von Ergänzung 2 (28.04.2015, S. 3–5) ab:

   | Lastansatz | Ergänzung 2 | Modell |
   |---|---|---|
   | Wind unvereist | 0,195 kN | 0,021 kN |
   | Wind vereist, Wind führend | 0,219 kN | 0,024 kN |
   | Wind vereist, Eis führend | 0,101 kN | 0,011 kN |
   | Schnee | 0,87 kN | 1,50 kN |

   - Beim Wind ist das etwa Faktor 9, also nicht konservativ.
   - Das betrifft Bestand und NEU gleichermaßen.
   - ID-10 hat die Werte noch nicht gegen das Original G3 geprüft.
3. ⚠ **VA R01** nennt LK220 als erforderlich (Erg. 2 S. 6) und als Freigabevoraussetzung. Die ID-01-Vorgabe vom 20.10. lautet dagegen: LK220 nur als Fleißaufgabe → **B3 ID-01 klären** (dritte Quelle mit derselben Forderung).
4. ✘ **TechBericht VA K01** (Ordner 001, letzter Stand 11:32Z):
   - Tab. 9 „Vergleich Bestand/Neu“: S18, S20, S21, S60–S64 und S81 stehen als „unverändert“. Das ist **falsch**. Laut P21 bzw. VA R01: S18 +10,0 %, S20 +9,7 %, S21 +18,3 %, S81 +8,6 % (S60–S64 −1,6 bis −3,7 %).
   - Tab. 8 „Anker“:
     - Die Komponenten sind Extremwerte aus verschiedenen LK gemischt (−5,24/**−4,60/1,07**; Py und Pz stammen aus LK209, nicht aus LK207).
     - 7102 RK1 ist mit 6,23 berechnet, RFEM gibt am Anker 6,22 (LK208).
     - Die Spalte „ausgewiesen 6,98/6,89“ steht ohne Erklärung da (Pz fehlt).
   - Abschnitt 6.2 „Gesamtsystem-Maximum“ ist leer, S54 fehlt.
   - „Durchhang Volllast LK09 1,535 m“: Eine LK09 gibt es im Modell nicht → Aussage unbelegt.
   - Tab. 7 nennt „P1 nicht im Zugriff“, zitiert aber P1 S. 134/136. Das widerspricht sich.
   - LK101 (Seilkräfte und Tiefpunkte) fehlt.
5. ⚠ **Drei verschiedene PDFs heißen „26_10_20_RF5-CALC-NEU_Ausdruckprotokoll“:**
   - 1nipkXycat8QZFllVFF--aQ1XfoKqYjTO (_SEILSTATIK-NEU, 3 535 972 B)
   - 1bRZCwrdUIl7pbz97yscJ83TNS_eku1QV (001, 3 106 570 B)
   - „…+.pdf“ 1ddtXZ-BretSW0HrOCJdVx6V4-BbXIARP (001, 3 058 735 B)
   - Die Größen sind verschieden, also ist nicht belegt, dass der Inhalt gleich ist → **Hash und Beschreibung des Unterschieds durch den Ersteller**. Bis dahin bleibt 1nipkXy… die Referenz von ID-10.
6. ✔ **CPLM-Audits v0.63–v0.65** betreffen nexus-platform (PR 36/37, Access-Point-Registry). Für die Seilstatik ergibt sich daraus kein neuer Befund.

**Benennung und Ablage (KOMMUNIKATIONSREGEL v001):**
- **Nicht konform:**
  - fast alle Dateien in `000` und `001`, z. B. „AAA …“, „BBB …“, „CCC …“, „OOO KONSOLIDIERT“, „verf.pdf“, „Normalkraft2.pdf“, „AUFLAGER.pdf“, „_STILVORLAGEN (n).png“, „ACFrOgCF….pdf“ (vom System erzeugter Name)
  - die Ordnernamen `000`/`001`
  - die Dateien des Pakets VA R01 (kein HHMM, keine ID)
- **Duplikate bzw. gleicher Name mit anderem Inhalt:**
  - VA_R02.pdf 2× (gleiche Größe)
  - AAA = BBB (je 222 232 B)
  - ACFrOg… = ACFrOg… (1) = „Vorabzug s5“ (je 13 537 B)
  - K01_VORABZUG.pdf 2× mit **verschiedener Größe** (000: 135 050 B; 001: 128 650 B)
  - Ausdruckprotokoll 3× (siehe Punkt 5)
- **AutoCAD-Sperrdateien:** _SEILNETZ_CLEAN_ID-01.3.dwl/.dwl2 sind weiterhin vorhanden. Die beiden 7864-Sperrdateien wurden in diesem Lauf nicht erneut geprüft. Dazu kommt eine neue DWG-Kopie (09:04Z).

**Befundregister (Stand 16:21):**

| Nr | Kurz | Status | Änderung seit v004 |
|---|---|---|---|
| B1 | Modell-Hash/Identität | in Arbeit | unverändert. VA R01 führt die Identität ebenfalls als offen. Neu: 3 abweichende Ausdruckprotokoll-PDFs (Punkt 5) |
| B2 | RF5-Dateien ID-01 | in Arbeit | unverändert |
| B3 | LK220 | geprüft (informativ) | VA R01 und K01 führen LK220 als offen bzw. „nicht Gegenstand“ → ID-01 |
| B4 | 7101 7,05 gegen 6,98 | geprüft | **VA R01 korrekt.** K01 und ID-02 §10.3 führen weiter gemischte Komponenten bzw. 6,98 |
| B5 | LF31/32/52 | offen | VA R01 bestätigt den Befund wortgleich |
| B6 | Herkunft der XY-Konstanten | in Arbeit | VA R01 §3.2 stützt sich auf K1–K4; das Zitat der Konstanten fehlt weiter |
| B7 | ROT_86.24 | in Arbeit | unverändert |
| B8 | H1/GOK/2,50 m/Ersatzbalken/106 | offen | VA R01 §5.2/§6.2: Lichtraum und Fertigungsmaße offen; Längenkette PFEIFER beschrieben (Abzug 283 mm statt 193 mm, siehe B17) |
| B9 | Fehlbenennung ROTATION_DELTA | offen | unverändert |
| B10 | Duplikate, .dwl, Benennung | in Arbeit | **verschärft** (000/001, siehe oben) |
| B11 | 13bb mtime/Hash | offen | unverändert |
| B12 | Temperatur als Gradient | geprüft | VA R01 §4.1 bestätigt Tc = 0 |
| B13 | Parallele Dokumentstränge | offen, **verschärft** | Jetzt mindestens 5 Stränge: V0.4 (ID-10), ID-02 V0.1, Gemini 6 Kap., Abgabe VA R01, TechBericht K01 (001), dazu ≥ 10 Entwürfe in 000 |
| B14 | Benennungsschema | offen | unverändert |
| B15 | Gemini-Kapitel 5.1/5.2/6.2 | offen | nicht erneut geprüft (keine Änderung erkannt) |
| B16 | **neu:** Leuchtenlasten Modell gegen Ergänzung 2 (Wind ~1:9, Schnee 1,50/0,87) | **offen** | ID-01: maßgebenden Lastenstand festlegen. ID-10: Gegenprüfung an G3 |
| B17 | **neu:** Beschlagabzug S19/S22 | **offen** | V0.4: 0,193 m (vorläufig). VA R01 §6.2: PFEIFER-Kette, Gesamtabzug 283 mm „bildet die Kette nicht ab“ → vor Bestellung festlegen (O7) |
| B18 | **neu:** TechBericht K01 mit Fehlern (Tab. 9 „unverändert“, Tab. 8 gemischte Komponenten, 6.2 leer, LK09) | **offen** | Ersteller K01: korrigieren oder als abgelöst kennzeichnen |

Keine Freigabe erteilt. Kein Befund steht auf „freigegeben“.

**Empfehlung an ID-01 zu B13 (Leitdokument):**
- Technisch mit der RFEM-Referenz konsistent sind **Abgabe VA R01** und **V0.4**. Beide verwenden Ankervektoren je LK, S19 LK101 = 5,55 und S54 17,48 (V0.4 aus Q2, VA R01 aus P21 S. 154).
- **VA R01** ist umfangreicher: Normenstand BW, Ergänzung 2/3, PFEIFER-Kette, Beilagen mit SHA-256-Manifest.
- **V0.4** ergänzt die Tiefpunkte in LK101 und die Gleichgewichtskontrollen.
- **Vorschlag:** VA R01 als Leitdokument. Die LK101-Tiefpunkte und den Gleichgewichtsnachweis aus V0.4 übernehmen. K01, ID-02 V0.1, die Gemini-Kapitel und die Entwürfe in 000 als Arbeitsstände oder abgelöst kennzeichnen.

**Offen / Hilfsbedarf:**
- **ID-01:**
  - Leitdokument festlegen (B13)
  - LK220 (B3)
  - Lastenstand Ergänzung 2 (B16)
  - Benennungsschema (B14)
  - Ordner 000/001 bereinigen bzw. Status vergeben
- **Ersteller K01 bzw. 001:** B18 korrigieren. Hash und Unterschied der 3 Ausdruckprotokoll-PDFs angeben.
- **ID-03:** Duplikate in 000/001 als Duplikat kennzeichnen oder zusammenführen.

**Nächste Aktion ID-10:**
- Gegenprüfung der Leuchtenlasten an Ergänzung 2 (G3 S. 3–6) und am Lastexport Q2 Blatt 3.1.
- Gegenlesen von P21 S. 154 (S54).
- Prüfung von RFEM-Ergebnis-Tabelle.xlsx (001) gegen Q2.

**Nächster Meldetermin:** nächster geplanter QA-Lauf ID-10.

**Erledigt (ID-10, dieser Lauf):**
- Delta-Listing in 3 Ordnern sowie in 000/001
- 5 Dokumente vollständig gelesen; die übrigen nur nach Metadaten (Name, Größe, Zeit) erfasst
- Befundregister aktualisiert
- Keine Projektdatei geändert oder gelöscht, kein Versand
