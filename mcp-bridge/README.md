# mcp-bridge – Google-Drive-Mount + Rust-Rechenkern für DeepSeek (und jedes OpenAI-kompatible LLM)

Status: **CANDIDATE v0.1** · Nur Python-Standardbibliothek · getestet: Linux-Container, Filesystem-MCP-Server 2.0.1

```
DeepSeek API (Function Calling)  ◄──►  nexus_mcp_bridge.py  ──stdio──►  drive: @modelcontextprotocol/server-filesystem
        (Dirigent, temp 0)               │  Allowlist / read_only       (gescoped auf G:\Meine Ablage\_INDEX, nur Lese-Tools)
                                         │  Audit-JSONL, Zahlen-Gate ──stdio──►  ec2:   ec2-mcp(.exe) (EC2/HBV-Rechenkern)
YAML ohne LLM:  ec2-pipeline hbv_typ01_from_drive.yaml ──stdio──► drive + in-process Rechenkern
```

## Dateien

| Pfad | Zweck |
|---|---|
| `nexus_mcp_bridge.py` | MCP-Client (stdio) → `tools` für OpenAI-kompatibles Function Calling; Agentenschleife, Audit-Log, Zahlen-Gate |
| `config/nexus_mcp.windows.example.json` | Bridge-Konfiguration Windows (DeepSeek + drive + ec2) |
| `config/nexus_mcp.linux.example.json` | dito Linux/macOS |
| `config/claude_desktop_config.windows.example.json` | gleiche Server für Claude Desktop |
| `prompts/system_nexus_deepseek.md` | Systemprompt „Dirigent, nicht Rechner“ |
| `tests/test_bridge.py`, `tests/fake_llm_hbv.json` | Unit- + Ende-zu-Ende-Tests (Offline-LLM-Skript, echter Filesystem-Server, echter ec2-mcp) |
| `../ec2-mcp-bench/pipelines/hbv_typ01_from_drive.yaml` | deterministische Pipeline: Bestellschein vom Drive lesen → Gates → Rechenkern → Bericht |

## Einrichtung Windows (PowerShell)

```powershell
# 1  Node.js LTS installieren (nodejs.org), dann Filesystem-Server lokal + gepinnt (>= 2025.7.1: Path-Bypass-Fix)
mkdir $env:USERPROFILE\nexus-mcp; cd $env:USERPROFILE\nexus-mcp
npm install @modelcontextprotocol/server-filesystem@2.0.1

# 2  Rust-Rechenkern bauen (rustup.rs) und ablegen
cd <repo>\ec2-mcp-bench; cargo build --release
mkdir $env:USERPROFILE\nexus-mcp\bin; copy target\release\ec2-mcp.exe, target\release\ec2-pipeline.exe $env:USERPROFILE\nexus-mcp\bin\

# 3  Umgebungsvariablen (dauerhaft; neues Terminal öffnen)
setx NEXUS_FS_JS      "$env:USERPROFILE\nexus-mcp\node_modules\@modelcontextprotocol\server-filesystem\dist\index.js"
setx NEXUS_DRIVE_ROOT "G:\Meine Ablage\_INDEX"          # Laufwerk/Ordner von Google Drive for desktop prüfen
setx NEXUS_EC2_MCP    "$env:USERPROFILE\nexus-mcp\bin\ec2-mcp.exe"
setx DEEPSEEK_API_KEY "<key>"                            # nie in Dateien/Repo
setx DEEPSEEK_MODEL   "<aktuelle Modell-ID lt. api-docs.deepseek.com>"

# 4  Konfiguration
cd <repo>\mcp-bridge; copy config\nexus_mcp.windows.example.json config\nexus_mcp.json

# 5  Prüfen (ohne LLM) → dann mit LLM
py -I nexus_mcp_bridge.py --config config\nexus_mcp.json --list-tools
py -I nexus_mcp_bridge.py --config config\nexus_mcp.json --call drive list_allowed_directories "{}"
py -I nexus_mcp_bridge.py --config config\nexus_mcp.json "Lies HBV\bestellschein_hbv_typ01.json und rechne hbv_tcc_beam"
```

Hinweise:
- `command: "node"` + Pfad zur `index.js` statt `npx`: kein Download zur Laufzeit, Version fix, kein `cmd /c`-Umweg (Windows-GUI-Clients erben PATH oft nicht → dann vollen Pfad zu `node.exe` eintragen).
- Google Drive for desktop im Modus „Streamen“: Dateien werden beim ersten Lesen geladen. Für `_INDEX` „Offline verfügbar machen“ → reproduzierbare Latenz, Lesen auch ohne Netz.
- `DEEPSEEK_MODEL`: Modell-IDs wurden laut Sekundärquellen umgestellt (V4; `deepseek-chat`/`deepseek-reasoner` als Legacy) → aktuelle ID in der offiziellen Doku prüfen. Bei Thinking-Modellen mit Tool-Calls ggf. `keep_reasoning_content: true` (Doku prüfen).
- Andere Anbieter: `base_url` + `model` + `api_key` ändern (OpenAI-kompatibles `/chat/completions`).

## Sicherheits- und Determinismus-Regeln

| Regel | Umsetzung |
|---|---|
| Scoping | Filesystem-Server erlaubt nur Pfade unter `NEXUS_DRIVE_ROOT` (getestet: Zugriff außerhalb → „Access denied“) |
| Nur lesen | `read_only: true` → nur Tools mit `annotations.readOnlyHint = true` (10 von 14 Tools; `write_file`, `edit_file`, `move_file`, `create_directory` ausgeblendet **und** beim Aufruf abgewiesen) |
| Allowlist | `allow_tools: [...]` hat Vorrang vor `read_only` (Schreiben nur explizit) |
| Keine Secrets in Dateien | `${env:NAME}` / `${env:NAME:-default}`; fehlende Variable → Abbruch |
| Audit | jede Tool-Ausführung als JSONL: Zeit, Server, Tool, Argumente, SHA-256 + Größe des Ergebnisses, Dauer, Fehlerstatus |
| Zahlen-Gate | jede Zahl der Endantwort muss (auf ihre Nachkommastellen gerundet) in Tool-Ergebnissen, Anfrage oder Systemprompt vorkommen → sonst `number_gate: FAIL`, Exit 2 |
| LLM-Parameter | `temperature: 0`; Rechnung ausschließlich im Rust-Kern |

## Tests

```bash
cargo build --release --manifest-path ../ec2-mcp-bench/Cargo.toml
NEXUS_FS_JS=<…>/server-filesystem/dist/index.js python3 -I -m unittest discover -s tests -v
```

6 Tests:
- Unit: ENV-Expansion, Zahlen-Gate, Tool-Filter
- Ende-zu-Ende:
  - Read-only-Filter
  - Scoping
  - Offline-Agent: liest den Bestellschein vom Drive-Mount, rechnet `hbv_tcc_beam`, `write_file` wird abgewiesen, Zahlen-Gate PASS

Ohne Server-Binärdateien werden die Ende-zu-Ende-Tests übersprungen.

## Prüfung der Vorlage (Stand 2026-10-28)

| Angabe in der Vorlage | Befund |
|---|---|
| `.deepseek-code.json` / „DeepSeek-Code“ mit `mcpServers` | **nicht auffindbar** → nicht verwendet; stattdessen eigene Bridge über die belegte DeepSeek-Function-Calling-API |
| `@modelcontextprotocol/server-filesystem` | ✅ existiert (v2.0.1, 14 Tools, readOnlyHint-Annotationen); getestet |
| `npx -y …` in der Konfiguration | funktioniert, aber Laufzeit-Download + ungepinnte Version; Windows-GUI-Clients benötigen `cmd /c npx` → hier `node` + lokale Installation |
| `@mcp-z/mcp-drive`, `@hasna/files`, `atheneum-mcp` | **nicht auffindbar** |
| `dsh-mcp-bridge` (DeepSeek Harness) | existiert (npm, v0.1.x lt. Sekundärquelle); Richtung (MCP-Client vs. -Server) uneinheitlich beschrieben → nicht verwendet |
| `deepseek-engineer`, `deepseek-swe` | nicht geprüft |
| YAML-Beispiel `type: mcp_tool, server: filesystem` | umgesetzt als `server:` + `allow_tools` in `ec2-pipeline` (Pfad-Variablen über `${env:…}`) |
| „LLM entscheidet nur, welcher Tool-Aufruf als Nächstes“ | in der YAML-Pipeline entscheidet **kein** LLM (feste Schrittfolge); nur der Bridge-Modus ist LLM-gesteuert, abgesichert durch Allowlist + Zahlen-Gate |
| Alternative: Google Drive MCP (`drivemcp.googleapis.com`) | offizielle Google-Referenz vorhanden (Remote-Server, OAuth) – Option für Zugriff ohne lokalen Mount, nicht getestet |
