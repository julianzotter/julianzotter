---
name: STATUS-QTCM-REFERENZ-ROADMAP_NEXUS-AEC
version: 1.0
timestamp: 2026-11-23T18:15+01:00
agent: ID06 Claude (Cloud-Session session_01J3izUDzwq29Ef4ZaMCX1xh, claude-sonnet-5-5)
status: VORABZUG / REGISTRATION_PENDING (Ledger-Schreiber ungeklaert, Finding F13)
pruefstatus: keine Berechnung in diesem Lauf; nur Bestandsaufnahme aus Drive-Metadaten + 3 gelesenen WORK-Dateien
---

# TL;DR
- **Chat-Datum:** diese Cloud-Session startete **23.11.2026 17:05 UTC (18:05 MEZ)**, ohne Vorverlauf im Kontext. Der "reiche Schatz" stammt aus den **Chats 17.–23.11.2026** (Runs 1–11, ID02/ID03/ID04/ID06). Chat-Verlauf selbst ist hier NICHT lesbar -> nur Drive-Artefakte belegbar.
- **Sicherung Drive/WORK:** weitgehend VORHANDEN (WOs, Skill-ZIP, Arbeitsplan, Dashboard v1.1, Fehlersuche-Bericht). **Luecken:** Ledger-Registrierung (alle `LEDGER-PENDING`), Skill-Kopie im Projektordner `05_STATIK/EXCEL/JULIAN/FT_CLaude_code`, GitHub (Repo `julianzotter/julianzotter` enthaelt nur Seilstatik-Boeblingen, **nichts** zu FT/EIBENGASSE/FAVO250/ezdxf-Skill).
- **Kein fehlerfreies Workbook** (Arbeitsplan 18:20): Vers-B=C=D=RC=RevE=jz wertgleich, 288 gespeicherte Fehler + ~1.490 MRd/VRd-Bezuege auf falschen Traegertyp; RevF Bezuege korrigiert, aber 2.179 Zellen ohne Wert (Rebuild noetig).
- **Dashboard (3D, Auslastung):** `26_11_23_FT_Traeger_Matrix_VersD-RevE_Dashboard_v1.1.html` (WORK, 1,35 MB) - Datenbasis RevE => eta mit falschen Bezuegen, **nicht verwenden fuer LV**.
- **CAD-Skill `ft-cad-plan` v0.1.0** (PILOT, 9/9 synthetische Tests) existiert in WORK. Naechster Schritt: CAD-1 Pilot 4OG-2 auf RevE.

# 1 QUICK-TASK-COMPLETION-MATRIX (QTCM)
Status: DONE = Beleg in Drive | PART = teilweise | OPEN | BLOCKED. Belege = Drive-ID (gekuerzt).

| # | Task | Status | Beleg / Luecke | Naechster Schritt (binaer) |
|---|---|---|---|---|
| T01 | WO P205 FT-CAD Vertical Slice | DONE (angelegt) | `1vsVT-_k…` 17:46, OPEN | Golden Slice: 1 Traeger, Hash + Zellmap einfrieren |
| T02 | WO SQE-Eibengasse AICADFEM | DONE (angelegt) | `1-qT7jub…` | Quellen-Autoritaetsklassifikation |
| T03 | WO FAVO250 AICADFEM | DONE (angelegt) | `1YlrQ7eG…` P1, nur Discovery | Source-Authority + Gap-Matrix |
| T04 | Skill ft-cad-plan v0.1.0 | PART (PILOT) | ZIP `1GEXWvoT…`, 9/9 Tests synthetisch | Lauf gegen echte Mappe RevE (CAD-1) |
| T05 | Arbeitsplan CAD-1..8 | DONE | `19Xe3AcC…` | s. Roadmap §3 |
| T06 | Fehlerfreies Excel-Master | OPEN | RevF ungerechnet; Fixes D.1-D.6 offen | CAD-4/CAD-5 (Excel, ID01/ID03) |
| T07 | Dashboard 3D eta | PART | v1.1 auf RevE-Daten | v1.2 mit RevF-Export (CAD-7) |
| T08 | Fehlersuche-Bericht FT-Matrix | DONE | PDF/DOCX/PNG 23.11. 16:12-16:19 | Fixliste D.1-D.6 abarbeiten |
| T09 | Nachweislogik MRd/VRd/Konsole/DB | DONE (Doku) | `164y7see…` ID04 | Abgleich mit Excel-Formeln (Peer Review) |
| T10 | Rowmap EG..3OG | OPEN | nur Layout B (4OG) belegt | CAD-2 |
| T11 | Batch-Plaene alle Achsen ABC/765 | OPEN | - | CAD-3 (nach CAD-2) |
| T12 | PS/PDF Plansatz LV-Beilage | OPEN | Format-Entscheid Q3 | A3 je Achse vs A1 je Geschoss -> ID01 |
| T13 | Eibengasse Parametrik (DXF/IFC) | PART | `BMWL_EIBENGASSE_01/02.dxf/.ifc` (710-817 B = Stubs), Audit-Logs | Quelle/Parameter klassifizieren |
| T14 | FAVO250 Quellenregister | PART | Anbot PDF/DOCX 23.11., SearchIndex `1WZguTte…` | Gap-Matrix, UNKNOWN bleibt UNKNOWN |
| T15 | Ledger-Merge 0212-0244 | BLOCKED | Schreiberfrage F13/01-14 | ID01 benennt Single-Writer |
| T16 | GitHub-Sicherung FT/CAD | OPEN | Repo ohne FT-Inhalte | Skill-Code + Doku nach `usecases/P205-EISTEICHE-BT-WEST` bzw. Repo-Ordner |
| T17 | Projektordner-Kopie Skill | OPEN | kein Schreibzugriff (Arbeitsplan §5) | manuell ID01 |
| T18 | Klartext-API-Keys Drive (F1) | OPEN P0 | ID01 | widerrufen |

# 2 REFERENZLISTE (Quellen, Drive-IDs gekuerzt; Volltext-IDs im Drive-Suchtreffer)
**Excel / Matrix**
- R1 `26_11_22_FT_Traeger_Matrix_26.02_Vers-DRevE.xlsx` - gerechnet, Geometrie/Pos-Quelle (Pilot)
- R2 `26_11_23_FT_Träger_Matrix_26.02_Vers-DRevF.xlsx` (`1BPpKIEN…`, 5,8 MB) - Ziel-Master nach Rebuild
- R3 `…FT-Träger-Matrix-DesignGuide-V5.xlsx` (`1xq88yzb…`, V4a `1gR4BzD0…`) - Design-Guide-Linie 26-02/03 (Archiv ID03)
- R4 `2026-02-26__FT_Traeger_FIXED*.xlsx`, `…4OG2_FIXED*.xlsx` (Ordner `1htHfD91…`) - Historie
**Dashboard / Code**
- R5 Dashboard v1.1 HTML (`1eSOB7LU…` WORK; Archiv `1eAONGrp…`), aeltere `VersD_Dashboard.html` (`1_zor0g1a…`)
- R6 `RPT_FTM_DASHBOARD-EZDXF-OPTIMIERUNG_20261123.md` (`19Yp_2ZF…`), `RPT_FTM_GAP-ANALYSE_DASHBOARD-v1.1` (`1oQ3QhHm…`), `FTM_OPT_VORSCHLAG_VersDRevE_20261123.csv` (`1ujKTAZu…`)
- R7 `generate_ft_traeger_ezdxf.py`, `FT_ALL_224_RECOMMENDATIONS.json`, `ec2_designkit_at.py`, `dxf_parser.py` (lt. WO P205; `_INDEX/_FT-TRÄGER-MATRIX`)
- R8 Skill ZIP `ft-cad-plan_v0.1.0` (`1GEXWvoT…`, SHA256 353aa46e…)
**Dokumente**
- R9 Arbeitsplan P205-FT-CAD (`19Xe3AcC…`); WO P205 / SQE / FAVO250
- R10 `RPT_FTM_URSPRUNG_DESIGNGUIDE_v1.1`, `RPT_FTM_FORENSIK_DESIGNGUIDE_FEB2026`, `STATUS_FTM_*` (WORK, 22.11.)
- R11 `26_11_23_FT-TRÄGER-MATRIX_FEHLERSUCHE+Fertigstellung` PDF/DOCX/PNG (16:12-16:19)
- R12 `26_11_23_1450_ID04_FT-TRÄGER_NACHWEIS-LOGIK_MRd_VRd_KONSOLE_DB.md` (`164y7see…`)
- R13 `26_11_23_P205-EISTEICHE.docx-FT-TRÄGER.docx` (`1tO8BJKo…`)
- R14 Governance: AGBS v007.1 (`10TzHQJz…`), Dashboard-Snapshot Run 11 (`1xXzqqx_…`), NexusControlling Systemkonsolidierung (`15Lm3M2P…`)
**Projekte**
- R15 SQE-Eibengasse: Control-PDFs Bauplatz I/L1 (`1pMnpA2M…`, `14RBdguU…`), Ordner EIBENGASSE-PARAMETRIC-WORKBENCH (`16ywO5L1…`)
- R16 FAVO250: `26_11_23_Anbot_FAVO250_Zotter.pdf/.docx`; Planungsrichtlinien `1kPPk87x…`
**Normen (zu verifizieren, nicht erraten):** EC2-1-1 + OeNORM B 1992-1-1 (NAD), EC2-1-1 §6.2 (VRd), §6.1 (MRd), §6.5 Stuetzlinienmodell Konsole; CAD-Normen DIN/EN ISO 128, 5455 (Massstab), 3098 (Schrift) - Kapitel erst nach Quellenabgleich zitieren.

# 3 ROADMAP (Token-Runs, jeweils 1 Gate; Router = Modell nach Aufgabe)
MoE-Router-Regel: Haiku/Sonnet = Dump/Parsing/Batch/Doku; Opus/Fable = Formel-Review, Rowmap-Entscheide, Gate-Bericht; **Excel-Rebuild = lokal (COM), nicht Cloud**.

| Run | WP | Inhalt | Router | Gate |
|---|---|---|---|---|
| 1 | CAD-1 | Pilot 4OG-2 auf RevE -> DXF/PDF/PS | Sonnet | Readback PASS, Zahl=Zelle |
| 2 | CAD-2 | Rowmap EG/1OG/2OG/3OG verifizieren | Sonnet | Label 12/12 je Geschoss |
| 3 | CAD-3 | Batch alle Blaetter RevE = Vorabzug-Satz (ABC/765) | Haiku | 0 Readback-FAIL, Datenbefundliste |
| 4 | CAD-4/5 | Excel-Fixes D.1-D.6 + Rebuild RevF (lokal) | ID01/ID03 | 0 #REF!, Delta-eta-Liste |
| 5 | CAD-6 | Batch RevF = Planfassung LV | Sonnet | alle eta<=1,05 oder dokumentierte Ausnahme |
| 6 | CAD-7 | Dashboard v1.2 + Button "Plan" (Pyodide) | Sonnet | Dashboard-DXF = Batch-DXF |
| 7 | CAD-8 | LV-Beilage + Massenauszug + Peer Review ID02 | Opus | ID01 `--approved-by` |
| 8 | SQE | Eibengasse: Quellenklassifikation, Parameterschema, DXF/IFC-Adapter (Stub -> real) | Sonnet | UNKNOWN bleibt UNKNOWN |
| 9 | FAVO | Gap-Matrix, Parameterschema, kein Solver vor Freeze | Sonnet | Human Gate |
| 10 | SAVE | GitHub-Ablage, Ledger-Delta, Projektordner-Kopie | Haiku | Hash-Paritaet Drive=GitHub |

# 4 OFFENE ENTSCHEIDUNGEN (ID01)
- Q1 Master: RevF nach Rebuild? | Q2 Pos-Semantik je Layout L1-L3 | Q3 Planformat LV (A3/Achse vs A1/Geschoss) | Q4 Ledger-Schreiber | Q5 Aussage "ABC/765 = Buchstaben/Ziffern-Achsen" aus Blattnamen = **Annahme**, gegen `Eingabe_RFEM_ABC/_765` pruefen.

LOG 2026-11-23T18:15+01:00 | ID06 Claude Cloud | Status/QTCM/Referenz/Roadmap erstellt | REGISTRATION_PENDING
