# ec2-mcp-bench – deterministische EC2-Rechenkerne über MCP + Testset + Zeitmessung

Status: **CANDIDATE v0.1** · Norm: EN 1992-1-1:2004 + AC:2010 (empfohlene Werte) · Einheiten: kN, kNm, mm, MPa

## Inhalt

| Pfad | Zweck |
|---|---|
| `src/ec2.rs` | EC2-Nachweise als reine Funktionen (Biegung §6.1, Querkraft §6.2.2, Durchstanzen §6.4.5(3), Legacy ENV-V_Rd1) |
| `src/mcp.rs`, `src/bin/ec2-mcp.rs` | MCP-Server (stdio, JSON-RPC 2.0: `initialize`, `tools/list`, `tools/call`) |
| `src/bench.rs`, `src/bin/ec2-bench.rs` | Runner: Validierung Soll/Ist, Determinismus, Latenz L0–L3, Kaltstart, Audit der Vorlage |
| `src/pipeline.rs`, `src/bin/ec2-pipeline.rs` | YAML-Pipeline (deklarativ) → Rust-Tools + Rhai-Regelbausteine (Sandbox) |
| `python/ec2_mcp_ref.py` | Python-Referenzserver (stdlib) – Vergleich Rust↔Python, Kreuzvalidierung |
| `testset/ec2_testset.json` | 12 Cases (9 numerisch, 3 Robustheit) inkl. `original_claim` + `audit` |
| `pipelines/ec2_slab_check.yaml` | Beispiel: Biegung → Stabwahl (Rhai) → ρl → Querkraft → bedingter Schritt → Asserts |
| `src/hbv.rs`, `src/fem2l.rs` | Tool `hbv_tcc_beam`: HBV-Träger mit Kerven – γ-Verfahren (EC5 Anh. B) + diskretes Kervenmodell (Zweischichtbalken-FE, Band-Cholesky), ULS t0/t∞, SLS |
| `pipelines/hbv_typ01.yaml` | 6-Stufen-Prozess HBV_TYP01: Gates (Rhai) → Rechenkern → deterministischer Bericht |
| `prompts/`, `schemas/` | Stufe 1 (LLM-Parser): Prompt + JSON-Schema mit `_evidence` je Feld |
| `scripts/hbv_geometry_gates.rhai` | Hard Gates G0–G6 (null, Kerventiefe, Vorholz, Abstand, Layout, Plausibilität, Material) |
| `inputs/`, `templates/` | Bestellschein-Varianten (Original, REV1 l_V = 440, null-Fall) · Berichtsvorlage |
| `pipelines/hbv_typ01_from_drive.yaml` | wie `hbv_typ01`, Bestellschein aber über Filesystem-MCP-Server vom Google-Drive-Mount (`servers:` + `allow_tools`, `${env:…}`) – siehe `../mcp-bridge/README.md` |
| `examples/fem_timing.rs` | Zeitmessung FE (628 / 1572 / 6228 DOF) |
| `reports/` | Messprotokolle + gerenderte Berichte (Linux x64, Cloud-Container) |

## Messebenen

| Ebene | Was wird gemessen |
|---|---|
| L0 `inproc` | Rust-Funktion + serde (`Value` rein/raus) |
| L1 `jsonrpc` | + vollständige JSON-RPC-(De)Serialisierung, ohne IPC |
| L2 `stdio:<rust>` | + Prozessgrenze (Pipes), persistenter MCP-Server |
| L3 `stdio:<python>` | dito, Python-Referenzserver |

## Bedienung

```bash
cargo build --release
cargo test --release                       # 18 Integrationstests (Testset, ΣM=0, Rust≡Python, Sandbox, HBV-FE, Gates, MCP-stdio ≡ in-process)
./target/release/ec2-bench --iters 2000 \
  --target inproc --target jsonrpc \
  --target "stdio:$PWD/target/release/ec2-mcp" \
  --target "stdio:python3 -I $PWD/python/ec2_mcp_ref.py" \
  --json-out reports/run.json
./target/release/ec2-pipeline pipelines/ec2_slab_check.yaml --repeat 2000
./target/release/ec2-pipeline pipelines/hbv_typ01.yaml \
  --inputs inputs/hbv_typ01_rev1_lV440.json --report-out reports/bericht_hbv_typ01_rev1_lV440.md
cargo run --release --example fem_timing
```

HBV-Audit und Ergebnisse: `docs/26_10_28_NEXUS_HBV-TYP01_6-STUFEN-PIPELINE_TEMPLATE-AUDIT_v1.0.md`.

Windows (PowerShell): `cargo build --release` erzeugt `target\release\ec2-mcp.exe` (statisches Single-Binary,
keine Laufzeit nötig). Target-Kommando: `--target "stdio:C:\pfad\ec2-mcp.exe"`; Python: `--target "stdio:py -I python\ec2_mcp_ref.py"`.
Hinweis: Das Target-Kommando wird an Leerzeichen getrennt – Pfade ohne Leerzeichen verwenden.

Fremde MCP-Server lassen sich als `stdio:<cmd>` einhängen, sofern sie dieselben Tool-Namen/Argumente
anbieten (sonst: Adapter-Testset mit eigenen `tool`/`arguments` je Case anlegen).

### Einbindung in Claude Desktop / Claude Code

```json
{ "mcpServers": { "ec2": { "command": "C:\\tools\\ec2-mcp.exe" } } }
```

## Ergebnis (reports/run_linux_x64.md, iters = 2000)

| Ebene | Median je Call | Kaltstart |
|---|---:|---:|
| L0 Rust fn | 0,04–0,36 µs | – |
| L1 JSON-RPC (ohne IPC) | 2,8–8,1 µs | – |
| L2 Rust stdio | 30–41 µs | 1,4 ms |
| L3 Python stdio | 39–60 µs | 33 ms |
| YAML-Pipeline (5 Schritte, inkl. 3× Rhai) | 63 µs (p95 88 µs) | – |

- 48/48 Läufe PASS, alle Ausgaben über 2000 Wiederholungen bit-identisch; Rust ≡ Python bit-identisch (f64, IEEE 754).
- Messumgebung: Linux-Cloud-Container, nicht isoliert → Absolutwerte nur Größenordnung; auf Zielrechner wiederholen.

## Bekannte Grenzen

- NDP (γc, αcc, C_Rd,c, v_Rd,max-Beiwert, K') = empfohlene Werte bzw. explizit parametrierbar → ÖNORM B 1992-1-1 prüfen.
- Durchstanzen: nur Nachweis am Stützenanschnitt u0 (Gl. 6.53); u1-Nachweis/β-Ermittlung nicht enthalten.
- Concrete-Centre-Seitenangaben der Vorlage nicht gegen Original-PDF verifiziert.
