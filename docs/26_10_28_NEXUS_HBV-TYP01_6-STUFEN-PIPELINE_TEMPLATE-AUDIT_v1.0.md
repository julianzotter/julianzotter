# NEXUS-AI-AEC – HBV_TYP01: Audit des 6-Stufen-Templates + lauffähige Referenzumsetzung

Stand: 2026-10-28 · Status: **CANDIDATE v1.0** · Code: `ec2-mcp-bench/` (Pipeline `pipelines/hbv_typ01.yaml`)

## TL;DR

- Die Rollenaufteilung LLM = Parser, YAML = Ablauf, Rhai = Hard Gates, Rust = Rechenkern ist **richtig**. Das Template verletzt sie aber an drei Stellen: Stufe 3 (LLM-Planer), Stufe 6 (LLM schreibt den Bericht mit Zahlen) und behauptete statt berechnete Kontrollen.
- **Das eigene Beispiel fällt durch die eigenen Gates**: l_V = 420 mm < 12,5·t_K = 437,5 mm (G2) → die Berechnung wird korrekt nicht gestartet.
- Mit l_V = 440 mm laufen die Gates durch. Der Kervennachweis ist im vereinfachten Modell dann **nicht erfüllt** (η = 1,108). Erst t_K = 40 / l_V = 500 / b_K = 180 mm ergibt η = 0,906 (Abschnitt 4).
- Umgesetzt: diskretes Kervenmodell (Zweischichtbalken-FE) + γ-Verfahren (EN 1995-1-1 Anh. B), Gleichgewichtsresiduen ≈ 10⁻⁸ kN, ein Hash bei 200 Wiederholungen, 15/15 Tests grün.
- Performance-Behauptungen korrigiert: Rhai < 1 ms bestätigt (≈ 0,15 ms). „Python braucht Sekunden für 1560×1560“ ist falsch: NumPy dicht 17 ms, Rust-Bandlöser 0,1 ms. Der Vorteil kommt aus der Bandstruktur, nicht aus der Sprache.

## 1 Audit des Templates

| # | Stelle | Befund | Umsetzung |
|---|---|---|---|
| T1 | Stufe 3 `llm_planner` (gpt-4o) | Nichtdeterministischer Schritt **im** deterministischen Pfad; die Zerlegung ändert sich von Lauf zu Lauf → nicht prüffähig | Zerlegung = fixe Schrittfolge in der YAML (versioniert) |
| T2 | Stufe 6 `llm_transformation` (deepseek-coder) | Das LLM schreibt den Bericht **mit Zahlen** → Halluzinationsrisiko genau beim Prüfdokument | `render()`: Platzhalter `{{ pfad \| .N }}` werden aus dem Kontext ersetzt, keine Logik, fehlende Werte als „— (nicht berechnet)“ |
| T3 | Berichtsvorlage | „Gleichgewicht ΣV = 0“, „Matrixkonditionierung OK“ = **statischer Text**, keine Kontrolle | ΣV, ΣH, ΣM als berechnete Residuen + Asserts (< 10⁻⁶) |
| T4 | `model:` hartcodiert | claude-3-5-sonnet / gpt-4o / deepseek-coder veraltet; Modellwahl gehört in die Konfiguration | Stufe 1 außerhalb des deterministischen Kerns, Modell per Router |
| T5 | `condition: "{{ … == true }}"` | Jinja-Interpolation **in** Bedingungen = Code aus Strings → Angriffsfläche, uneindeutige Typen | `$pfad`-Referenzen (nur Daten) + Rhai-`when` (Sandbox) |
| T6 | Stufen-IDs | „4_generate“ = Gates, „5_validate“ = Berechnung → Audit-Trail missverständlich | IDs `gates`, `tcc`, `tables` |
| T7 | Gate-Wirkung | Ein Gate-FAIL setzt die Pipeline nicht auf FAIL (gemessen: `passed: true` ohne Asserts) | `asserts`; Auswertungsfehler zählen als FAIL |
| T8 | Rhai-Skript | `input` ist ohne Host-Binding undefiniert (sonst Syntax gültig, getestet). Abstand gegen Achs- statt lichtes Maß geprüft. Es fehlen: null-Prüfung, Materialkatalog, Layout ≤ L/2, b_K ≤ b_Holz | `scripts/hbv_geometry_gates.rhai` G0–G6 |
| T9 | Regelwerte | t_K ≥ 20 mm, l_V und l_s ≥ 12,5·t_K stimmen mit einer **Sekundärquelle** zu TS 19103 überein; Primärtext nicht geprüft | im Skript als VERIFY markiert |
| T10 | Rust-Snippet | `solve_tcc_beam` existiert nicht (der Kern fehlt), `async` ohne I/O; `status` nur aus η der Kerve, es fehlen Holz Zug+Biegung, Beton, Schub, SLS, t0/t∞, kmod/γM/kh/kdef | `src/hbv.rs`, `src/fem2l.rs` |
| T11 | „1560×1560 in ms, Python Sekunden“ | Gemessen: NumPy dicht 17 ms; Rust-Band 0,098 ms (1572 DOF). Für einen HBV-Einfeldträger reicht ein Stabmodell mit 628 DOF | `examples/fem_timing.rs` |
| T12 | „Prüffähigkeit ONR 24008“ | Zuordnung nicht verifiziert: ONR 24008 betrifft nach meinem Kenntnisstand die Bewertung der Tragfähigkeit bestehender Hochbauten, nicht die Dokumentation von Rechenprozessen | konkrete Anforderung zitieren |
| T13 | Prompt Stufe 1 | „null bei fehlenden Werten“ ist gut. Es fehlen: Rechenverbot, Einheitenregeln, Belegzitate, Material-Enum | `prompts/extract_bestellschein.md` + `schemas/hbv_typ01.schema.json` (`_evidence` je Feld) |

## 2 Umgesetzte Architektur

| Stufe | Typ | Deterministisch | Artefakt |
|---|---|:-:|---|
| 1 parse | LLM → JSON (Structured Output) | ✗ | `prompts/…`, `schemas/hbv_typ01.schema.json` |
| 2 match | Rust-Typen `deny_unknown_fields` + Gate G0 (null → Rückfrage) | ✓ | `src/hbv.rs`, Rhai G0 |
| 3 decompose | **entfällt als LLM-Schritt**: fixe Schrittfolge | ✓ | `pipelines/hbv_typ01.yaml` |
| 4 gates | Rhai Hard Gates G0–G6 | ✓ | `scripts/hbv_geometry_gates.rhai` |
| 5 compute | Rust-Tool `hbv_tcc_beam` (MCP + in-process) | ✓ | `src/hbv.rs`, `src/fem2l.rs` |
| 6 assemble | Template-Renderer (ohne LLM) | ✓ | `templates/bericht_hbv_typ01.md` |

LLM-Prosa im Bericht (optional) nur in einem eigenen, gekennzeichneten Abschnitt. Jede Zahl darin muss gegen den Kontext geprüft werden (noch offen).

## 3 Rechenkern hbv_tcc_beam

| Verfahren | Modell | Norm/Quelle |
|---|---|---|
| A γ-Verfahren | γ1 = [1 + π²·E1A1·s/(K·L²)]⁻¹, γ2 = 1, EI_ef nach Gl. B.1 | EN 1995-1-1 Anh. B |
| B diskret | Beton + Holz als Bernoulli-Stäbe, gemeinsames w/θ, Kerven als Einzelfedern K (Schlupf s = u_t − u_c + a·θ), Band-Cholesky | Stabwerkmodell (Kerven diskret, maßgebend) |

| Faktor | Wert (Default) | Quelle |
|---|---|---|
| γG / γQ / ψ2 | 1,35 / 1,5 / 0,3 | EN 1990 Gl. 6.10, Tab. A1.1 (Kat. A) |
| kmod ständig / mittel | 0,6 / 0,8 (BSH, NKL 1) | EC5 Tab. 3.1 |
| kdef | 0,6 (BSH, NKL 1) | EC5 Tab. 3.2 |
| γM | 1,25 (BSH) | EC5 Tab. 2.3 (ÖNORM B 1995-1-1 prüfen) |
| kh | min((600/h)^0,1; 1,1) = 1,052 | EC5 §3.3(3) |
| kcr | 0,67 | EC5 §6.1.7(2) |
| γc / αcc | 1,5 / 1,0 | EC2 Tab. 2.1N, §3.1.6 |
| φ∞ | 2,5 (Annahme, projektspezifisch) | EC2 Anh. B |
| K_ser | 1500 kN/mm je m Breite (t_K ≥ 30) → 240 kN/mm | TS 19103 lt. Sekundärquelle (VERIFY) |
| K_u | 2/3·K_ser | EC5 §2.2.2(2) |
| Langzeit | E/(1+ψ·kdef), E_c/(1+ψ·φ), K/(1+ψ·kdef) | analog EC5 §2.3.2.2 |
| Kerve F_Rd | min(b_K·t_K·f_c,0,d; b_K·min(l_V; 8·t_K)·f_v,d) | vereinfacht, **VERIFY TS 19103** |

Nicht enthalten: Betonnachweis an der Kerve, Schwinden, Querschnittsschwächung durch die Kerve, Schwingungen (EC5 §7.3), Brand.

## 4 Ergebnisse HBV_TYP01_REV1 (l_V = 440 mm), q_d = 1,35·4,39 + 1,5·4,05 = 12,00 kN/m

| Größe | γ-Verfahren | diskret |
|---|---:|---:|
| EI_ef (t0, K_ser) | 43 715 kNm² | – |
| γ1 (t0) | 0,357 | – |
| w_inst / w_fin | 9,21 / 14,90 mm | 9,51 / 15,39 mm |
| F_Kerve,max (t∞, G+Q) | 105,5 kN | 95,3 kN |
| η Holz Zug+Biegung / Beton / Schub | – | 0,575 / 0,387 / 0,648 |
| η SLS w_inst (L/300) / w_fin (L/250) | – | 0,367 / 0,494 |
| **η Kerve** | 1,226 | **1,108 → FAIL** |

**Handrechnung γ-Verfahren:**
- E1A1 = 33 000·94 500 = 3,1185·10⁹ N
- γ1 = 1/(1 + 9,8696·3,1185·10⁹·850/(240 000·7780²)) = 0,357
- a2 = 143,4 mm, a1 = 106,6 mm
- EI_ef = (5,094 + 8,942 + 12,653 + 17,027)·10¹² = 43,716·10¹² Nmm²
- w = 5·8,44·7780⁴/(384·EI_ef) = 9,21 mm ✓

**Einheitencheck:** q [kN/m] = [N/mm], K [N/mm], E [N/mm²] → w [mm] ✓

**Gleichgewicht (diskret):**

| Kontrolle | Residuum |
|---|---:|
| ΣV | 1,7·10⁻⁸ kN |
| ΣH | ≈ 0 |
| ΣM | 2,2·10⁻⁸ kNm |

**Plausibilität:**
- Die Kervenkräfte nehmen zur Mitte ab: 95,3 → 73,3 → 48,8 → 23,4 kN.
- Sie sind symmetrisch.
- Das γ-Verfahren mit s = 850 mm überschätzt F (V am Auflager angesetzt).

**Validierung FE:**

| Fall | Abweichung |
|---|---:|
| K → ∞ (Steiner) | < 0,5 % |
| K → 0 (ΣEI) | < 0,5 % |
| verschmiert vs. γ-Verfahren | < 2 % |
| Netz 100 → 25 mm | < 0,1 % |

**Variantenstudie (diskret, Kervenmodell vereinfacht):**

| Variante | G2/G3 | F_max [kN] | F_Rd [kN] | η_max | w_fin [mm] | Status |
|---|:-:|---:|---:|---:|---:|---|
| t_K 35, l_V 440, b_K 160, n 8 | ✓ | 95,3 | 86,0 | 1,108 | 15,39 | FAIL |
| t_K 40, l_V 500 | ✓ | 98,3 | 98,3 | 1,000 | 15,51 | FAIL (Grenze) |
| b_K 180 | ✓ | 97,1 | 96,8 | 1,003 | 15,10 | FAIL |
| n 10, l_s 700 | ✓ | 86,5 | 86,0 | 1,005 | 14,95 | FAIL |
| **t_K 40, l_V 500, b_K 180** | ✓ | 100,2 | 110,6 | **0,906** | 15,22 | **PASS** |

## 5 Messwerte (Linux-Container)

| Schritt | Median |
|---|---:|
| Rhai Gates (inkl. Kompilierung) | 0,14–0,17 ms |
| Rust `hbv_tcc_beam` (γ + 7 FE-Lösungen) | 0,30 ms |
| Pipeline gesamt (REV1) | 0,85 ms |
| FE 628 / 1572 / 6228 DOF | 48 / 98 / 387 µs |
| NumPy dicht 1560 DOF (Vergleich) | 17 ms |

## 6 Offene Punkte

1. TS-19103-Primärtext: Gates G1–G3, K_ser, Kervenwiderstand (Holz + Beton), Kriech-/Schwindansatz.
2. NA-Werte: ÖNORM B 1995-1-1 (γM, kcr, Durchbiegungsgrenzen), ÖNORM B 1992-1-1, φ∞ projektspezifisch.
3. Querschnittsschwächung durch die Kerve (h_Holz − t_K) im Holznachweis an der Kerve.
4. LLM-Prosa-Abschnitt mit automatischer Zahlenprüfung gegen den Kontext.
5. Bestellschein-Originaltext → echter Lauf der Stufe 1 mit Schema-Validierung.

## Quellen

- EN 1995-1-1:2004+A2:2014 Anh. B, §2.2.2, §2.3.2.2, §3.3, §6.1.7, §6.2.3, §7.2, Tab. 2.3/3.1/3.2
- EN 14080:2013 Tab. 5 (GL24h) · EN 1992-1-1 Tab. 3.1 · EN 1990 Gl. 6.10, Tab. A1.1
- ONR CEN/TS 19103 (Primärtext nicht eingesehen); Sekundärquelle: Shear Tests on Notch Connections for TCC Floor Beams, MDPI Buildings 16(5):923, https://doi.org/10.3390/buildings16050923
- Rhai: https://rhai.rs/book/safety/max-operations.html
