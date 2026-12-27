# NEXUS-AI-AEC – Deterministische Rechenkerne + Script-Bausteine für das Multi-LLM-Framework

Stand: 2026-10-27 · Status: **CANDIDATE v1.0** · Code: `ec2-mcp-bench/` · Messprotokoll: `ec2-mcp-bench/reports/run_linux_x64.md`

## TL;DR

- **Trennung**: LLM = Absicht → strukturierte Parameter (JSON/YAML). Rechenkern = kompilierte, versionierte Formeln. Kein LLM-Rechnen, kein LLM-generierter Host-Code.
- **Optimale Kombination (empfohlen)**: Rust-Kern (Crate) → 3 Auslieferungen aus *einer* Quelle: MCP-stdio-Binary · PyO3-Modul · WASM-Komponente. Darüber YAML-Pipelines (Daten), dazwischen Rhai (oder Starlark/CEL) für Regel-/Auswahllogik in Sandbox.
- **Gemessen** (nicht geschätzt): Rust-stdio-MCP ≈ 30–41 µs/Call, Python-stdio-MCP ≈ 39–60 µs/Call, Kaltstart 1,4 ms vs. 33 ms. LLM-Generierung des Tool-Calls liegt typ. im Bereich 10²–10³ ms → **Latenz ist kein Auswahlkriterium**; maßgeblich: Typsicherheit, Fail-closed, Versionierung, Verteilung.
- **Präzision**: f64 (IEEE 754) ist für EC2 ausreichend (rel. 10⁻¹⁶ vs. Eingangsdaten 10⁻²…10⁻³). Rust und Python liefern **bit-identische** Ergebnisse. „Arbitrary precision = keine Float-Fehler“ ist für √, ∛, ln nicht haltbar und für Bemessung irrelevant.
- **Vorlage**: 1 Rechenfehler (TC2: 94,28 statt 90,3 kN/m), 1 Rundungsartefakt (TC1: 594 nur mit z = 137 mm), 1 NDP-Thema (TC3: 0,5 vs. 0,4·ν·fcd), Runner misst `sleep()` statt Rechnung.

## 1  Audit der zu prüfenden Vorlage

| # | Stelle | Befund | Korrektur / Nachweis |
|---|---|---|---|
| A1 | TC1 z, As | z = 137 mm „mit z/d = 0,95“ falsch begründet: 0,95·144 = 136,8; K-Formel z = d/2·[1+√(1−3,53K)] = 136,36 mm (< 0,95d, Kappung inaktiv) | As = 35,4·10⁶/(434,78·136,36) = **597,1 mm²/m** (+0,5 %) |
| A2 | TC2 V_Rd | Arithmetik falsch: 0,24·2,0·(1,2+0,164)·144 = **94,28 kN/m** (nicht 90,3) | `testset/ec2_testset.json` TC2 |
| A3 | TC2 Normbasis | Formel τ_Rd·k·(1,2+40ρ₁) = **ENV 1992-1-1:1991 §4.3.2.3**, nicht EN 1992-1-1:2004. ENV-k = 1,6−d[m] = 1,456; k = 2,0 ist EN-Obergrenze → Vermischung | EN §6.2.2(1) Gl. 6.2a: V_Rd,c = **79,78 kN/m** (TC2-EN) |
| A4 | TC3 v_Rd,max | 0,5·ν·fcd = EN-2004-Erstausgabe/UK-NA; Empfehlung seit AC:2010: **0,4·ν·fcd** = 4,22 MPa; UK-NA zusätzlich αcc = 0,85 → 4,49 MPa; DE-NA: anderes Konzept (1,4·v_Rd,c am u1) | TC3, TC3-REC, TC3-UK → alle PASS (η = 0,66 / 0,82 / 0,77) |
| A5 | JSON-Format | `{"tool":…, "params":…}` ist kein MCP. MCP: JSON-RPC 2.0 `tools/call` mit `{"name":…, "arguments":…}` | `src/mcp.rs` |
| A6 | Runner | `call_mcp_server` = Mock (`sleep(5 ms)`, immer 594.0) → misst Sleep, TC2 FAIL by design; 1 Messung, kein Warm-up, keine Perzentile; Absoluttoleranz 0,1 mm² bei Rundung 594 vs. 597 → FAIL; `payload_1` ohne `gamma_s`; ungenutzte Imports | `src/bench.rs`: echte stdio-Clients, Warm-up, n = 2000, min/median/p95/p99, rel.+abs. Toleranz, Bit-Determinismus-Check |
| A7 | Bewertungsmatrix | Latenzen (2–5 / 5–10 / 50–100 ms) unbelegt; Python-Interpreterstart fällt bei persistentem MCP-Server **einmalig** an. „Python Rundungsfehler, Rust exakt“ widersprüchlich – beide f64 | Messung §3 |
| A8 | Quellen | „arithma“, „deterministic-compute-mcp“, „tpt-eng-structural“, „fers-calculations“ **nicht auffindbar** (Websuche 2026-10-27); Funktionsangaben (87/173 Tools, DECIMAL128) daher unbelegt | §5 Verifikationsstatus |

## 2  Zielarchitektur (Schichten)

```
 LLM (Claude / GPT / Gemini / DeepSeek …)            probabilistisch
   │  wählt Pipeline + füllt inputs (JSON-Schema-validiert)
   ▼
 [S1] YAML-Pipeline  (Daten, versioniert, git)        deklarativ, kein Code
   │  steps: tool | rhai | when ; asserts
   ▼
 [S2] Regel-Bausteine: Rhai / Starlark / CEL           sandboxed, Op-Limit, kein FS/Netz
   │  Auswahl, Fallunterscheidung, Tabellen
   ▼
 [S3] Rechenkern: Rust-Crate (ec2, ec5, ec3 …)          deterministisch, typisiert, fail-closed
   │  Auslieferung: MCP-stdio | PyO3 | WASM-Komponente
   ▼
 [S4] Audit: Trace je Schritt + result_hash + Norm/NDP-Stand → KO-Registry (ko/*.jsonl) / W4-Dev-Log
```

Grundsätze:
- `deny_unknown_fields` auf allen Eingaben → halluzinierte Parameternamen werden abgewiesen (ERR-2), nie still ignoriert.
- Fehler = `isError: true` mit Klartext; kein Default-Wert für Pflichtgrößen.
- NDP (γc, αcc, C_Rd,c, k1, v_Rd,max-Beiwert, K′) als **explizite Parameter** mit empfohlenem Default + Ausweis im Output.
- Jedes Ergebnis enthält Gleichgewichts-/Plausibilitätsresiduum (z. B. ΣM: As·fyd·z − M_Ed).

## 3  Messergebnisse (Linux x64, Cloud-Container, n = 2000, warm-up 50)

| Ebene | Inhalt | Median/Call | p95 | Kaltstart |
|---|---|---:|---:|---:|
| L0 | Rust fn + serde | 0,04–0,36 µs | ≤ 0,38 µs | – |
| L1 | + JSON-RPC (ohne IPC) | 2,8–8,1 µs | ≤ 8,7 µs | – |
| L2 | Rust MCP stdio | 30–41 µs | ≤ 45 µs | 1,4 ms |
| L3 | Python MCP stdio | 39–60 µs | ≤ 66 µs | 33 ms |
| P | YAML-Pipeline 5 Schritte (2 Tools + 3 Rhai) | 63 µs | 88 µs | – |

Interpretation:
- IPC-Overhead (L2 − L1 ≈ 30 µs) dominiert die Rechenzeit um Faktor ~10²; Rust vs. Python warm ≈ Faktor 1,4–1,5 (nicht 20–35).
- Determinismus: 0 abweichende Ausgaben über 2000 Wiederholungen je Case/Target; Pipeline: 1 eindeutiger `result_hash` über 2000 Läufe.
- Absolutwerte containerabhängig → auf Windows-Zielrechner mit `ec2-bench` wiederholen.

## 4  Kombinationsmatrix (Empfehlung)

| Aufgabe | Rechenkern (S3) | Script-/Regelbaustein (S2) | Orchestrierung (S1) | Begründung |
|---|---|---|---|---|
| EC2/EC5/EC3-Querschnittsnachweise | eigene Rust-Crate, MCP via `rmcp` (offizielles Rust-SDK) oder minimal-stdio (`src/mcp.rs`) | Rhai: Stab-/Profilwahl, Fallunterscheidungen | YAML-Pipeline je Nachweisart | volle Kontrolle über Formeln, NDP, Einheiten, Versionen |
| Prototyp / neue Formel | Python (stdlib/NumPy) als MCP oder PyO3-Modul | – | gleiche YAML | schnelle Iteration; **Pflicht**: Kreuztest gegen Rust (bit-identisch, s. Test `rust_python_bit_identical`) |
| Normenlogik „gilt Regel X?“ (Anwendungsgrenzen, NDP-Auswahl je Land) | Lookup-Tabellen in Rust/JSON | **CEL** (nicht Turing-vollständig, nur Ausdrücke) oder Starlark | YAML `when:` | Ausdrücke statt Programme → prüfbar, terminiert garantiert |
| Komplexe Abläufe (Lastkombinationen, Iterationen) | Rust | **Starlark** (hermetisch, deterministisch per Design, Rust-Impl. von Meta) | YAML | deterministische Semantik stärker garantiert als bei Rhai |
| Stabwerk/FEM | FERS (Rust-FEM mit Python-Interface, PyPI), alternativ OpenSees(Py) | Python-Modellaufbau | YAML-Agent „structural_analysis“ | etablierte Solver; LLM erzeugt nur Modell-Parameter |
| Multi-Sprache, Plugin-Kerne, Browser/Edge | Rust → **WASM-Komponente** (wasmtime; NaN-Kanonisierung aktivierbar) | – | YAML | eine Binärdatei für Windows/Linux/Browser, sandboxed, reproduzierbar |
| Entscheidungs-/Wissensdokumentation | Markdown-KO + Registry (`ko/*.jsonl`); AsDecided (gelistet, unvalidiert) als Option | – | YAML-Skill `norm_lookup` | versionierte, reproduzierbare Antworten ohne Embeddings |
| Exakte Arithmetik (Summen, Mengen, Kosten) | `rust_decimal` / `num-rational`; toRustCalcMCP (exakt rational) | – | – | nur dort, wo Dezimalexaktheit fachlich nötig ist |
| Einheitensicherheit | `uom`-Crate (Typen für kN, mm, MPa) | – | Einheitensuffix in Parameternamen | Einheitenfehler zur Compile-Zeit |
| Regression/Qualität | `proptest` (Eigenschaften: ΣM = 0, Monotonie), Golden-Files (Testset-JSON) | – | CI-Job `cargo test` | Formeländerung ohne Testset-Update ⇒ CI rot |

Auswahlregel Script-Baustein: **CEL** (reine Ausdrücke) < **Starlark** (Abläufe, deterministisch) < **Rhai** (volle Skriptsprache, Rust-nahe Einbettung; Limits manuell setzen – Default unbegrenzt).

## 5  Verifikationsstatus der genannten Lösungen (Websuche 2026-10-27)

| Lösung | Status | Quelle |
|---|---|---|
| MCP-Spezifikation (stdio, tools/call) | ✅ verifiziert | modelcontextprotocol.io/specification |
| `rmcp` (offizielles Rust-SDK, modelcontextprotocol/rust-sdk) | ✅ verifiziert (v3.x) | docs.rs/crate/rmcp |
| Rhai, `set_max_operations` (Default unbegrenzt) | ✅ verifiziert | rhai.rs/book/safety/max-operations.html |
| FERS (Rust-FEM + Python) | ✅ PyPI-Paket vorhanden; Reifegrad offen | pypi.org/project/FERS |
| AsDecided (Rust-MCP, Markdown-Entscheidungen) | ⚠️ gelistet, „unvalidiert“ | lobehub.com MCP-Verzeichnis |
| toRustCalcMCP (exakt rational) | ✅ gelistet | mcp.so/servers/torustcalcmcp |
| Text2BIM (Multi-Agent-LLM → BIM, regelbasierter Checker) | ✅ arXiv:2408.08054 | arxiv.org/abs/2408.08054 |
| MASSE (Multi-Agent, FEM + Normprüfung) | ✅ arXiv:2510.11004 | arxiv.org/abs/2510.11004 |
| DUCTILE (Tool-Calling → deterministische Engineering-Software) | ✅ arXiv:2603.10249 | arxiv.org/abs/2603.10249 |
| arithma, deterministic-compute-mcp, tpt-eng-structural, fers-calculations | ❌ nicht auffindbar | – |
| MOOLLM, aiorch, swarm-tree, Nexus Forge, Graph-DT-GPT, Archi-Agents; „95–100 % Antwortqualität“ | ❓ nicht verifiziert (nicht geprüft bzw. keine Quelle) | – |

## 6  Nächste Schritte

1. NDP-Profil `AT` (ÖNORM B 1992-1-1) als YAML-Datei; Pipeline referenziert Profil statt Einzelwerte.
2. Testset um Original-Werte aus Concrete-Centre-PDF (Seiten prüfen) und TU-Wien/TU-Graz-Beispiele ergänzen.
3. EC5-Kern (kmod, kh, ksys, γM, NKL; HBV γ-Verfahren EC5 Anh. B) nach gleichem Muster.
4. `ec2-mcp` um Tool `run_pipeline` erweitern → LLM ruft nur noch Pipeline-ID + inputs auf.
5. Benchmark auf Windows-Zielrechner wiederholen; Report in `reports/` + W4-Dev-Log.

## Quellen

- EN 1992-1-1:2004 + AC:2010, §3.1.6, §6.1, §6.2.2(1), §6.4.5(3), §9.2.1.1(1), Tab. 2.1N, Tab. 3.1
- ENV 1992-1-1:1991 §4.3.2.3 (V_Rd1)
- The Concrete Centre: Worked Examples to Eurocode 2 Vol. 1; How to design concrete structures using Eurocode 2
- v_Rd,max-Änderung AC:2010: https://eurocodeapplied.com/design/en1992/punching-shear-circular-internal-column ; DE-NA: https://www.dlubal.com/de/support-und-schulungen/support/knowledge-base/001389
- MCP: https://modelcontextprotocol.io/specification ; rmcp: https://docs.rs/crate/rmcp/3.1.0/source/README.md
- Rhai: https://rhai.rs/book/safety/max-operations.html
- FERS: https://pypi.org/project/FERS/ ; toRustCalcMCP: https://mcp.so/servers/torustcalcmcp
- Du et al. (2024) Text2BIM, arXiv:2408.08054 ; MASSE arXiv:2510.11004 ; DUCTILE arXiv:2603.10249
