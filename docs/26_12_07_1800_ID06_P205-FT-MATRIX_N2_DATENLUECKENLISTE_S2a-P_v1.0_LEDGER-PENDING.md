---
name: P205-FT-MATRIX_N2_DATENLUECKENLISTE_S2a-P
version: 1.0
timestamp: 2026-12-07T18:00+01:00
agent_id: ID06 (Claude Cloud-Session, claude-sonnet-5-5)
bezug: MoE-Router N2 (E=36, P0); WO nexus-platform#191
quelle: 26_12_07_0040_FT_Träger_Matrix_26.02_Vers-D-S2a_ID06.xlsx (Drive 1QJzUeu0…), SHA256 931d4ed0281b311c76f72034f7a044f2b1e38dc990f1b31a03179306836d7a6d (= S2a-P laut Stufen-Ledger, verifiziert)
ergebnis_pruefstatus: Zählung per openpyxl (read-only, data_only + Formeltext); KEINE Rechen-/Tragwerksaussage; Mappe nicht verändert
registration_status: REGISTRATION_PENDING
---
> Hinweis: ersetzt Teile des Status v001 (23.11.); Stand CAD siehe STATUS_P205-FT-CAD v1.1 (24.11.) und MoE-Router 07.12.

# TL;DR
- 27 von 100+ Blättern betroffen. Summen: **986 Formeln ohne gespeicherten Wert** (erwartet: S2a-P nie in Excel neu gerechnet, R3 offen), **288 Fehlerzellen** (#DIV/0! 145, #VALUE! 109, #REF! 34; = die 288 gespeicherten Fehler aus RevE-Befund, d.h. durch S2a unverändert), **172 „?“-Platzhalter** (130 Text + 42 Formelergebnis).
- Deckt sich mit Router-Eintrag N2: 172 „?“ ✓. Davon **32 in `Eingabe_RFEM_765`** (AL316… = RFEM-Werte, E5) ✓.
- 81 Kopierzeilen: in diesem Lauf NICHT geprüft (eigene Heuristik nötig, kein Datenbeleg).
- Fehlerzellen sind nur belastbar nach R3 (Excel-Vollrecalc, ID01-PC): Fehler in nicht gerechneten Mappen ≠ endgültige Fehler.

# Summen nach Typ
| Typ | Zellen |
|---|---|
| formel_ohne_wert | 986 |
| fehler_#DIV/0! | 145 |
| fragezeichen | 130 |
| fehler_#VALUE! | 109 |
| fragezeichen_formel | 42 |
| fehler_#REF! | 34 |
| **Summe** | 1446 |

# Blätter (absteigend)
| Blatt | Typ: Anzahl | Beispielzellen |
|---|---|---|
| EG-2 | formel_ohne_wert: 680; fehler_#DIV/0!: 54 | formel_ohne_wert: N32,O32,P32; fehler_#DIV/0!: N55,O55,P55 |
| EG-4 | fehler_#DIV/0!: 8; fehler_#VALUE!: 48; fragezeichen: 98; fragezeichen_formel: 10 | fehler_#DIV/0!: BC55,BD55,BE55; fehler_#VALUE!: H56,I56,J56; fragezeichen: H64,I64,J64; fragezeichen_formel: I107,J107,K107 |
| EG-3 | formel_ohne_wert: 102; fehler_#DIV/0!: 25 | formel_ohne_wert: T32,U32,V32; fehler_#DIV/0!: T55,U55,V55 |
| 1OG-3 | formel_ohne_wert: 85 | formel_ohne_wert: AV32,AW32,AX32 |
| EG-6 | formel_ohne_wert: 68 | formel_ohne_wert: Z32,AA32,AB32 |
| 2OG-J | fragezeichen_formel: 16; fehler_#VALUE!: 29 | fragezeichen_formel: AH22,AI22,AJ22; fehler_#VALUE!: AH33,AI33,AJ33 |
| 1OG-J | fragezeichen_formel: 16; fehler_#VALUE!: 20 | fragezeichen_formel: AH22,AI22,AJ22; fehler_#VALUE!: AH33,AI33,AJ33 |
| 2OG-2 | formel_ohne_wert: 34 | formel_ohne_wert: BF32,BG32,BF37 |
| Eingabe_RFEM_765 | fragezeichen: 32 | fragezeichen: AL316,AM316,AN316 |
| Übersicht | fehler_#REF!: 24 | fehler_#REF!: N9,Q9,S9 |
| _MasterIndex | formel_ohne_wert: 17 | formel_ohne_wert: N6,N9,N12 |
| 4OG-I | fehler_#DIV/0!: 15 | fehler_#DIV/0!: BD166,BD168,BD174 |
| 4OG-D | fehler_#DIV/0!: 15 | fehler_#DIV/0!: BD166,BD168,BD174 |
| 2OG-I | fehler_#DIV/0!: 12 | fehler_#DIV/0!: AA55,AB55,AC55 |
| 2OG-3 | fehler_#DIV/0!: 6; fehler_#REF!: 5 | fehler_#DIV/0!: BF55,BG55,BF233; fehler_#REF!: BC110,BC112,BC114 |
| 2OG-4 | fehler_#REF!: 5 | fehler_#REF!: BC110,BC112,BC114 |
| EG-HI | fehler_#VALUE!: 4 | fehler_#VALUE!: AD57,AE57,AD118 |
| 1OG-HI | fehler_#VALUE!: 4 | fehler_#VALUE!: AD57,AE57,AD118 |
| 1OG-G | fehler_#DIV/0!: 2 | fehler_#DIV/0!: Z55,AA55 |
| 1OG-F | fehler_#DIV/0!: 2 | fehler_#DIV/0!: Z55,AA55 |
| 1OG-5 | fehler_#DIV/0!: 2 | fehler_#DIV/0!: AP55,AQ55 |
| 2OG-G | fehler_#DIV/0!: 2 | fehler_#DIV/0!: Z55,AA55 |
| 2OG-F | fehler_#DIV/0!: 2 | fehler_#DIV/0!: Z55,AA55 |
| EG-56 | fehler_#VALUE!: 1 | fehler_#VALUE!: H118 |
| EG-34 | fehler_#VALUE!: 1 | fehler_#VALUE!: AV57 |
| 1OG-34 | fehler_#VALUE!: 1 | fehler_#VALUE!: AV57 |
| 2OG-C | fehler_#VALUE!: 1 | fehler_#VALUE!: AK118 |

# Befunde / Einordnung
- **B1** EG-2 (680), EG-3 (102), 1OG-3 (85), EG-6 (68), 2OG-2 (34): Formeln ohne Wert = durch S2a/K-F1 geänderte Zellen, warten auf R3. Kein Datenfehler an sich.
- **B2** #DIV/0! in Zeile 55 (EG-2/EG-3/EG-4/2OG-3 …) und BD166–BD182 (4OG-D/I identisch): wiederkehrendes Zeilenmuster -> Formelpfad prüfen (N7), vermutlich leere Divisoren in Spalten ohne Station.
- **B3** `Übersicht` N9…: 24 #REF! -> GESAMT-Übersicht (CAD-8 Massenauszug) nicht verwendbar bis Fix (Arbeitsplan CAD-4 D.x).
- **B4** EG-4: 98 „?“ + 48 #VALUE! (H56…, H64…) -> eigener Datenerfassungsblock unvollständig; Quelle klären.
- **B5** 1OG-J/2OG-J: identische Muster (AH22.., AH33..) -> Kopier-/Vorlagenfehler, einmal beheben, zweimal anwenden.
- **B6** `_MasterIndex` 17 ohne Wert -> Index nach Recalc neu bewerten.

# Nächste Schritte (binär)
1. R3 Excel-Vollrecalc (ID01-PC) -> Skript erneut laufen lassen (`gap_scan.py`, im Repo `tools/`) -> Delta (erwartet: 986 -> ~0; Fehler/„?“ bleiben).
2. ID01 E5: 32 RFEM-Werte `Eingabe_RFEM_765!AL316…` liefern oder als UNKNOWN markieren (nicht schätzen).
3. N7 Ursachenanalyse für #DIV/0!-Zeilenmuster (Z55/Z166-182) anschließen.

LOG 2026-12-07T18:00+01:00 | ID06 Cloud | N2 Lückenliste S2a-P | REGISTRATION_PENDING
