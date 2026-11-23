---
name: KOMMUNIKATIONSDATEI-SEILSTATIK
version: "012"
status: REVIEW_PENDING
agent_id: ID-UNVERIFIED
projektrolle: "QA-Assistant Seilstatik (bisher 'ID-10', siehe B20)"
executor: "Claude Code (Cloud-Session), Repo julianzotter/julianzotter"
timestamp: 2026-11-23T08:41+01:00
vorgaenger: 26_11_18_1620_ID-UNVERIFIED_KOMMUNIKATIONSDATEI-SEILSTATIK_LEDGER-PENDING.md (011, 1VVCtFnhu_KRS45T7SM8JRYnuYv7W_3gz)
ledger_id: null
registration_status: REGISTRATION_PENDING
---

# KOMMUNIKATIONSDATEI SEILSTATIK 012 – QA-Assistant Seilstatik (23.11.2026 08:41)

Alle Festlegungen sind Vorschläge. Wirksam werden sie erst mit Bestätigung durch ID01. Die Fassungen v001–011 bleiben unverändert.

Anlass: ID01 hat am 23.11. „Continue“ geschrieben. ID10 hat daraufhin die drei Aktionen abgearbeitet, die seit v005 offen waren und keine Entscheidung brauchen. Alle Prüfungen lesen nur; nichts wurde geändert.

---

## Eintrag 2026-11-23 08:41 – Gegenprüfungen an Primärquellen

### Geprüfte Quellen (vollständig heruntergeladen, Hash lokal berechnet)

| Kürzel | Datei | Drive-ID | Größe | SHA-256 |
|---|---|---|---|---|
| P21 | `26_10_20_RF5-CALC-NEU_Ausdruckprotokoll.pdf` (172 S., Modell 5e_CALC_KOPIE_GEOMETRIE_NEU, 21.10.2026) | 1nipkXycat8QZFllVFF--aQ1XfoKqYjTO | 3 535 972 B | `bb7920dbc5a9d149d7f598d4f4a4b3b1b14c51006cede9ccf5f1ba16e4f3fdad` |
| G-E2 | `03-statik_leuchtenabspannung-ergänzung-2.pdf` (Bestand, bauchplan, 28.04.2015, 10 S.) | 1K-DoWaP0aX-5Fs2xW1tWc_h3uaqJh6iF | 2 350 985 B | `84130989e77c2dd4e1cbfb7ce2f59998510ad7e3b7e12e68e1019a93f796a52f` |
| XLS | `RFEM-Ergebnis-Tabelle.xlsx` (Ordner 001) | 1CVxCBXjugIoytYldiQK2QPVzQ3JZumVT | 630 852 B | `9b67912398518f0014cb91c6dfc8b57fd8996e9fff8d22f0c35e17b09c446b21` |

Methode: Text mit `pdftotext -layout` aus dem Original-PDF; xlsx mit openpyxl. Die Drive-Textumwandlung von P21 endet bei S. 80. Deshalb wurde jetzt das PDF selbst ausgewertet.

### A1 – P21 S. 154: S54 (offen seit v005, Dokumentenabgleich O1)

| Stab | EK | Knoten | x [m] | max N [kN] | maßg. LK | Quelle |
|---|---|---|---|---|---|---|
| S54 | EK1 | 3018 | 15,104 | **17,48** | LK 209 „temp −34 rd2 leitend wind −y“ | P21 S. 154, Tab. 4.12 |
| S54 | EK2 | 3018 | 15,104 | **16,69** | LK 214 „GZT (EQU) – Außergewöhnlich“ | P21 S. 154 |

- Ausnutzung: η = N_Ed / F_Rd = 17,48 / 27,9 = **0,63**.
- ✔ Werte, Lastfall und Ausnutzung stimmen mit V0.4 Tab. (Z. 81–82: 17,48 / 0,63 und 16,69 / 0,60) und VA R01 überein.
- ✔ „Eis leitend“ in V0.4 passt zu LK 209 (rd2 = Raueis leitend).
- Damit ist O1 für den Teil „S54 im RFEM-Kontrolllauf“ **erledigt**. Offen bleibt nur Hash/Identität der Modelldatei (B1).

### A2 – RFEM-Ergebnis-Tabelle.xlsx gegen Q2 (offen seit v005)

- ✘ **Die Datei enthält keine Ergebnisse.**
  - 658 Blätter: Modelldaten 1.x, Lasten 3.x je LF, Ergebnisse 4.x je LF/LK/EK.
  - Jedes Blatt hat nur die zwei Kopfzeilen. In der ganzen Mappe gibt es 0 numerische Zellen und 9 490 Textzellen, alles Überschriften.
  - Die Größe von 630 kB kommt allein von den 658 formatierten Blättern.
- Folge: Die Datei ist ein **leerer RFEM-Excel-Export**, vermutlich wurde ohne Tabelleninhalt exportiert.
- Sie ist als Ergebnisbeleg **nicht verwendbar**. Ein Abgleich mit Q2 ist damit gegenstandslos.
- Beiläufig ablesbar ist nur die Gliederung der Lastfälle und Kombinationen: LF10–LF63, LK100/101, LK200–LK218, EK1/EK2. Das stimmt mit P21 überein. LK220 ist nicht enthalten (siehe B3).
- → neu **B22**

### A3 – B16 Leuchtenlasten: Modell (P21) gegen Original Ergänzung 2

**Ergänzung 2, wörtlich gelesen (S. 3–6), Rechenwerte von ID10 nachgerechnet**

| Größe | Herleitung G-E2 | G-E2 | nachgerechnet |
|---|---|---|---|
| Wind unvereist | Fw = Aref·cf·ψk·κ·wk = 0,42·0,75·0,74·1,12·0,50; Mittel aus 1×/2× | **0,195 kN** (0,13 / 0,26) | 0,1305 / 0,2611 → 0,196 ✔ |
| Wind vereist, Wind leitend | 0,47·0,75·0,74·1,12·0,50 | **0,219 kN** (0,146 / 0,292) | 0,1461 / 0,2922 → 0,219 ✔ |
| Wind vereist, RD2 leitend | in G-E2 ohne Herleitung angegeben | **0,101 kN** | nicht nachrechenbar |
| Schnee je Leuchte | Sk,o = 0,8·0,3 m·2,0 kN/m³ = 0,48 kN/m²; A = 1,82 m² | **0,87 kN** | 0,8736 ✔ |
| LK 220 | „1,35·LF 100 + 1,50·LF 43“ → max N = 20,16 kN | — | „LF 100“ im Original; gemeint ist offenbar das Eigengewicht (im Modell LF10) |

- G-E2 S. 4 legt außerdem fest: Die Windlast wird „als horizontale Windlast an den Knotenpunkten der Ringleuchten … in Lastrichtung x, −x, y, −y“ angesetzt.

**Modell P21 (S. 11–16, Tab. 3.1 Knotenlasten)**

| LF | Bezeichnung | Knoten | PX / PY / PZ [kN] |
|---|---|---|---|
| LF10 | Eigengewicht Ausbauzustand | 1–30 | PZ 1,000 |
| LF30 | Wind x | **1–30, 330** | PX +0,021 |
| LF31 | Wind −x | **1–11, 13, 14, 16–28, 30, 113** und zusätzlich Satz 2: **Knoten 1** | PX −0,021 (Knoten 1 damit doppelt) |
| LF32 | Wind y | **1–23, 25–28, 330, 3012** | ⚠ **PX +0,021, PY 0,000**: Last wirkt in +X, nicht in +Y |
| LF33 | Wind −y | **1–6, 8–10, 12–30, 330** | PY −0,021 |
| LF40 | Raueis rd2 | 1–30 | PZ 0,065 |
| LF41 | Raueis rd2 Wind leitend | **1–6, 8–30** | PZ 0,029 |
| LF43 | Schnee auf Leuchten | 1–30 | PZ **1,500** |
| LF50 / 51 / 53 | Wind auf Eis x / −x / −y | 1–30 | 0,023 / −0,024 / −0,024 |
| LF52 | Wind auf Eis y | **1, 3–30, 3002** | PY +0,024 |
| LF60–63 | Wind auf Eis rd2 leitend | 1–30 | ±0,011 |

- Die Knoten 113, 330, 3002 und 3012 sind **keine** Lagerknoten (P21 S. 3, Tab. 1.7: Lager an 101–106, 109, 111, 115, 3006, 3007, 2001–2021). Sie gehören auch nicht zu den Leuchtenknoten 1–30.

**Ergebnis A3**

1. ✔ **B16 am Original bestätigt.** Das Modell verwendet:
   - Wind 0,021 statt 0,195 kN (Faktor 9,3)
   - Wind auf Eis 0,023 bzw. 0,024 statt 0,219 kN (Faktor 9,1 bis 9,5)
   - rd2 leitend 0,011 statt 0,101 kN (Faktor 9,2)
   - Schnee 1,50 statt 0,87 kN (Faktor 0,58, konservativ)

   Die Windansätze im Modell liegen damit um etwa Faktor 9 auf der unsicheren Seite.
   - *Hypothese, nicht belegt:* Der nahezu gleiche Faktor (9,1 bis 9,5) passt zu einer Umrechnung kN → t bzw. Division durch g = 9,81. Klären kann das nur der Modellersteller.
   - Größenordnung (Abschätzung, keine Rechnung): 30 Leuchten × 0,195 kN ≈ 5,9 kN horizontale Gesamtlast statt ≈ 0,6 kN im Modell.
   - Ob das die Seil- und Ankerkräfte maßgebend erhöht, ist **nicht geprüft**. Das braucht einen RFEM-Lauf mit korrigierten LF30–33, LF50–53 und LF60–63.
2. ⚠ **Neu B21: Lastzuordnung der Leuchten-Windlasten ist uneinheitlich.**
   - LF32 „Wind y“ wirkt in +X (doppelt zu LF30). Wind in +Y auf die Leuchten fehlt im Modell.
   - Die Knotenlisten weichen zwischen den Windrichtungen ab:
     - Es fehlen Leuchtenknoten: 7, 11, 12, 15, 24, 29, 30 und 2, je nach LF.
     - Fremdknoten sind belastet: 113, 330, 3002, 3012.
     - Knoten 1 ist in LF31 doppelt belastet.
   - Bei den Modellwerten (0,021 kN) ist das zahlenmäßig vernachlässigbar.
   - Nach einer Korrektur gemäß B16 (≈ 0,2 kN je Leuchte) wird es relevant. Deshalb muss die Zuordnung **vor** einem Korrekturlauf bereinigt werden.
3. Hinweis LK 220: Ergänzung 2 schreibt „LF 100“ (Eigengewicht im Ausbauzustand). V0.4 hat das als LF10 übernommen. Das ist sinngemäß plausibel, im Original aber ein Schreibfehler oder eine Nummer aus der damaligen Modellversion. Keine Änderung der Bewertung B3.

### Befundregister (Stand 23.11. 08:41)

| Nr | Status | Änderung seit 011 |
|---|---|---|
| B16 Leuchtenlasten | **geprüft (Befund bestätigt), Entscheidung ID01 offen** | Am Original G-E2 S. 3–6 und an P21 Tab. 3.1 belegt: Wind ≈ Faktor 9 zu niedrig, Schnee konservativ. Vorschlag: maßgebenden Lastenstand festlegen. Danach Korrekturlauf (LF30–33, 50–53, 60–63) zusammen mit B21 und Nachweis S19/S22/S54 sowie der Anker 7101/7102. |
| **B21 Windlast-Zuordnung (neu)** | **offen** | LF32 in falscher Richtung (+X statt +Y). Knotenlisten LF30/31/32/33/41/52 uneinheitlich (fehlende Leuchtenknoten, Fremdknoten, Doppellast Knoten 1). Beleg P21 S. 11–16. Korrektur nur durch den Modellersteller; ID10 ändert kein Modell. |
| **B22 RFEM-Ergebnis-Tabelle.xlsx (neu)** | **offen** | Leerer Export (0 Zahlenwerte in 658 Blättern). Nicht als Beleg verwenden. Vorschlag: neu exportieren mit Tabelleninhalt oder als „leer“ kennzeichnen (ID01/Ersteller). |
| O1 / S54 | **geprüft** | P21 S. 154: 17,48 kN (LK 209), 16,69 kN (LK 214), η = 0,63. Stimmt mit V0.4 und VA R01 überein. |
| B1, B3, B13, B14, B17, B19, B20 | unverändert | — |

Keine Freigabe erteilt. Kein Befund steht auf „freigegeben“.

### Offen / Hilfsbedarf ID01

- **B16 + B21:** maßgebenden Leuchten-Lastenstand festlegen (Ergänzung 2 oder Modellwerte). Bei Ergänzung 2: Korrekturlauf beauftragen (Ersteller, G1-Arbeitskopie). ID10 prüft danach die Ergebnisse.
- **B22:** Ergebnis-Tabelle neu exportieren oder kennzeichnen.
- **Unverändert:**
  - B19 (Link-Freigaben, API-Schlüssel, Passwort)
  - B20 (Rollen-ID)
  - B1 (G0-Lesung Modell-Hash)
  - B3, B13, B14, B17
  - QA-Trigger

### Erledigt (dieser Lauf)

- 3 Primärquellen heruntergeladen, gehasht und ausgewertet: P21 S. 1–20, 154 sowie Tab. 3.1 vollständig; G-E2 S. 1–7; XLS alle 658 Blätter.
- Rechenwerte G-E2 nachgerechnet.
- Nichts geändert oder gelöscht, keine Modellbearbeitung, kein Versand.
