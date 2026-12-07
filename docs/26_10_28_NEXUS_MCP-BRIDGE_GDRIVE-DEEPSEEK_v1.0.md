# NEXUS-AI-AEC – MCP-Bridge: Google-Drive-Mount + Rust-Rechenkern für DeepSeek

Stand: 2026-10-28 · Status: **CANDIDATE v1.1** · Code: `mcp-bridge/`, `ec2-mcp-bench/pipelines/hbv_typ01_from_drive.yaml`

## TL;DR
- Umgesetzt sind zwei Wege auf denselben Servern (`drive` = Filesystem-MCP-Server 2.0.1, gescoped + nur Lese-Tools; `ec2` = Rust-Rechenkern):
  - **A** ohne LLM: `ec2-pipeline` liest den Bestellschein vom Mount → Gates → Rechenkern → Bericht.
  - **B** mit LLM: `nexus_mcp_bridge.py` stellt die MCP-Tools DeepSeek per Function Calling bereit, mit Audit-Log und Zahlen-Gate.
- `.deepseek-code.json` liegt jetzt vor (v1.1) und wird von der NEXUS-Bridge gelesen. Das npm-Paket `deepseek-code` 1.0.3 kann laut Quellcode **kein MCP** und liest die Datei nicht. `@mcp-z/mcp-drive`, `@hasna/files` und `atheneum-mcp` sind nicht auffindbar und nicht verwendet.
- Gemini ↔ GitHub: Konfigurationen für Gemini CLI (Remote- bzw. Docker-GitHub-MCP, read-only, + drive + ec2), getestet mit Gemini CLI 0.66.0.
- **Befund zum Determinismus:** `serde_json` parst Fließkommazahlen standardmäßig nur näherungsweise (±1 ulp). Dadurch wichen Ergebnisse über stdio von in-process ab. Behoben mit dem Feature `float_roundtrip`; jetzt bit-identisch und per Test abgesichert.
- Tests: Rust 18/18, Python 8/8 (davon 3 Ende-zu-Ende mit echten Servern), ruff/mypy --strict ohne Befund. Den Live-Lauf gegen api.deepseek.com habe ich nicht getestet: Der Proxy dieser Umgebung blockiert die Verbindung (403).

## Ergebnisse

| Prüfung | Ergebnis |
|---|---|
| Filesystem-Server 2.0.1: Tools | 14, davon 10 mit `readOnlyHint = true` → Bridge blendet `write_file`, `edit_file`, `move_file`, `create_directory` aus |
| Scoping | Pfad außerhalb des Mounts (`/etc/passwd`) → „Access denied“ (Pipeline bricht ab, Bridge meldet ERROR) |
| Pfad mit Leerzeichen (`…/Meine Ablage/_INDEX`) | ✓ (Argumentliste statt String-Split) |
| Pipeline `hbv_typ01_from_drive` (Mock-Mount) | read_text_file 119 ms (Node-Start inkl.), Gates 0,3 ms, Rechenkern 0,4 ms; Ergebnis identisch zu lokal (w_inst = 9,51 mm, η = 1,108 → FAIL Kerve) |
| stdio-MCP vs. in-process (`hbv_tcc_beam`) | vor Fix: 10 Felder ±1 ulp; nach `float_roundtrip`: bit-identisch |
| Offline-Agent (gescriptetes LLM) | Drive lesen ✓, `ec2__hbv_tcc_beam` ✓, `drive__write_file` abgewiesen ✓, Zahlen-Gate PASS ✓ |
| Zahlen-Gate (Unit) | „η = 0.95“ ohne Quelle → FAIL |

## Nachtrag v1.1 – `.deepseek-code.json` und Gemini ↔ GitHub

| Prüfung | Ergebnis |
|---|---|
| npm `deepseek-code` 1.0.3 (Quellcode) | liest `~/.deepseek-code/config.json`, **kein MCP** → `.deepseek-code.json` wird von der NEXUS-Bridge gelesen (flaches Format) |
| `.deepseek-code.json` über die Bridge | npx → Filesystem 2.0.1: 10 Lese-Tools; ec2: 5 Tools; `ec2_shear_resistance_no_reinf` = 94,27968 kN/m; fehlender Key → Abbruch |
| `@modelcontextprotocol/server-github` | npm: **deprecated** → `github/github-mcp-server` (Remote `api.githubcopilot.com/mcp/` oder Docker `ghcr.io/github/github-mcp-server`) |
| Gemini CLI 0.66.0, `gemini mcp list` | drive + ec2 **Connected**; github im Container Disconnected (Proxy, Dummy-PAT) |
| Gemini-Konfigurationsschlüssel (Bundle) | `httpUrl`, `url`, `command`, `includeTools`/`excludeTools` (exakter Name), `headers`, `env`, `trust`, `timeout`; Variablen `$VAR`, `${VAR}`, `${VAR:-default}`; nicht gesetzt → bleibt wörtlich stehen |
| Trusted Folders | ohne Eintrag in `~/.gemini/trustedFolders.json` (`TRUST_FOLDER`) sind alle MCP-Server deaktiviert |

## Offene Punkte
1. Live-Lauf DeepSeek auf dem Zielrechner (aktuelle Modell-ID; Verhalten von `reasoning_content` bei Thinking-Modellen mit Tool-Calls laut Doku prüfen).
2. Windows-Lauf: Pfad `G:\Meine Ablage\_INDEX`, `_INDEX` offline verfügbar machen, Reports nach `reports/`.
3. GitHub-MCP mit echtem fine-grained PAT auf dem Zielrechner prüfen (Remote + Docker).
4. Optional: Remote-MCP von Google Drive (`drivemcp.googleapis.com`, OAuth) als Alternative ohne lokalen Mount.
5. `get_file_info` liefert Zeitstempel → `result_hash` ändert sich, sobald die Datei berührt wird. Das ist für den Audit gewollt; für reine Rechen-Reproduzierbarkeit den Schritt `quelle` weglassen.

## Quellen
- MCP-Spezifikation (Tool-Annotationen `readOnlyHint`): https://modelcontextprotocol.io/specification
- Filesystem-Server, Sicherheitshinweis < 2025.7.1: https://advisories.gitlab.com/pkg/npm/@modelcontextprotocol/server-filesystem/
- DeepSeek Function Calling (Sekundärquelle, Primärdoku nicht erreichbar): https://chat-deep.ai/docs/deepseek-tool-calls/
- serde_json `float_roundtrip`: Feature-Dokumentation des Crates (docs.rs/serde_json)
- Google Drive MCP Referenz: https://developers.google.com/workspace/drive/api/reference/mcp
