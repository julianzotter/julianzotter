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
| `.deepseek-code.json` | DeepSeek + drive + ec2 im flachen Format (`apiKey: "env:…"`, `enabled`) – von der Bridge direkt lesbar |
| `gemini/settings.remote.json`, `gemini/settings.docker.json` | Gemini CLI: GitHub-MCP (Remote bzw. Docker, read-only) + drive + ec2 |
| `config/nexus_mcp.gemini.example.json` | Bridge mit Gemini-Modell über OpenAI-kompatiblen Endpunkt (live getestet) |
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
setx DEEPSEEK_MODEL   "deepseek-flash"                   # oder deepseek-v4-pro (Stand 2026-12-07, GET /models)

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
- Modell-IDs (live geprüft am 2026-12-07):
  - DeepSeek: `GET /models` liefert nur `deepseek-flash` und `deepseek-v4-pro`; `deepseek-chat` existiert nicht mehr. Default `deepseek-flash`.
  - Gemini: `gemini-2.5-flash` ist für neue Nutzer gesperrt (404). Verwende `gemini-3.5-flash-lite` (Default) oder `gemini-3.5-flash`.
- Andere Anbieter: `base_url` + `model` + `api_key` ändern (OpenAI-kompatibles `/chat/completions`).

## `.deepseek-code.json` (drive + ec2)

Datei: `mcp-bridge/.deepseek-code.json`. Sie folgt dem gewünschten Format (`provider`, `model`, `apiKey: "env:…"`, `mcpServers` mit `enabled`) und enthält zusätzlich die NEXUS-Felder `read_only`, `system_prompt_file` und `audit_log`.

```powershell
py -I nexus_mcp_bridge.py --config .deepseek-code.json --list-tools
py -I nexus_mcp_bridge.py --config .deepseek-code.json "Lies HBV\bestellschein_hbv_typ01.json und rechne hbv_tcc_beam"
```

- **Wichtig:** Das npm-Paket `deepseek-code` (v1.0.3, Drittanbieter) liest diese Datei **nicht**. Es verwendet `~/.deepseek-code/config.json` mit den Feldern apiKey, model, baseUrl, maxTokens und temperature und **unterstützt kein MCP**; im Paketquellcode kommt „mcp“ nicht vor. Die Datei funktioniert deshalb mit der NEXUS-Bridge, die genau dieses Format liest.
- Getestet im Container: `npx` startet den Filesystem-Server 2.0.1 (10 Lese-Tools, kein `write_file`), `ec2` liefert 5 Tools. Der Direktaufruf `ec2_shear_resistance_no_reinf` ergibt 94,27968 kN/m. Fehlt `DEEPSEEK_API_KEY`, bricht die Bridge ab.
- Unter Windows löst die Bridge `npx` per PATHEXT automatisch zu `npx.cmd` auf; ein `cmd /c` ist nicht nötig.

## Gemini ↔ GitHub (MCP)

| Datei | Ziel | GitHub-Server |
|---|---|---|
| `gemini/settings.remote.json` | `.gemini/settings.json` (Projekt) oder `~/.gemini/settings.json` | Remote-Server von GitHub `https://api.githubcopilot.com/mcp/` (Streamable HTTP, PAT im Header) |
| `gemini/settings.docker.json` | dito | lokal: `ghcr.io/github/github-mcp-server` mit `GITHUB_READ_ONLY=1`, `GITHUB_TOOLSETS=repos,issues,pull_requests` |
| `config/nexus_mcp.gemini.example.json` | NEXUS-Bridge mit Gemini-Modell (OpenAI-kompatibler Endpunkt der Gemini API) | Docker, read-only |

Einrichtung:
1. **Token:** Einen fine-grained PAT anlegen (GitHub → Settings → Developer settings). Freigabe nur für `julianzotter/julianzotter`, Rechte nur **Contents: Read**, **Issues: Read**, **Pull requests: Read** (Metadata: Read kommt automatisch dazu). Keinen klassischen Token mit `repo`-Scope verwenden: Der gibt Schreibrechte auf alle Repositories.
2. `setx GITHUB_MCP_PAT "<token>"`, außerdem `NEXUS_FS_JS`, `NEXUS_DRIVE_ROOT` und `NEXUS_EC2_MCP` wie oben.
3. Datei nach `.gemini/settings.json` kopieren. Den Projektordner in Gemini als vertrauenswürdig bestätigen; die Einstellung landet in `~/.gemini/trustedFolders.json` (`"<pfad>": "TRUST_FOLDER"`). In nicht vertrauenswürdigen Ordnern deaktiviert Gemini CLI alle MCP-Server.
4. `gemini mcp list`, dann in der Sitzung `/mcp`.

Schutzmaßnahmen:

| Ebene | Maßnahme |
|---|---|
| Server | `GITHUB_READ_ONLY=1` (Docker-Variante) |
| Client | `includeTools`: nur lesende GitHub- und Drive-Tools, exakter Namensabgleich, im CLI-Quellcode geprüft |
| Bestätigung | `trust: false` für github und drive: Gemini fragt vor jedem Tool-Aufruf nach. `trust: true` nur für den nebenwirkungsfreien Rechenkern `ec2` |
| Token | fine-grained PAT, nur lesend, nur ein Repository |

Getestet mit Gemini CLI 0.66.0 (`gemini mcp list`, beide Varianten):
- `drive` und `ec2` sind **Connected**; die Variablen `${NEXUS_…}` werden expandiert.
- `github` ist im Container **Disconnected**: Der Proxy erlaubt keine Verbindung zu api.githubcopilot.com, und es gab nur einen Dummy-PAT. Mit echtem PAT auf dem Zielrechner neu prüfen.
- Achtung: Gemini CLI lässt eine **nicht gesetzte Variable wörtlich stehen** (`${GITHUB_MCP_PAT}`) und meldet keinen Fehler. Erscheint der Server als Disconnected, zuerst die Umgebungsvariablen prüfen.

Hinweise zur Vorlage:

| Angabe in der Vorlage | Befund |
|---|---|
| `@modelcontextprotocol/server-github` | auf npm als **deprecated** markiert („Package no longer supported“). Nachfolger ist der offizielle `github/github-mcp-server` (Remote-Server oder Docker/Binary) |
| `repo`-Scope | zu breit (Schreibzugriff, alle Repositories) → fine-grained PAT, nur lesend |
| Tunnel per ngrok/Cloudflare zu einem lokalen FastAPI-Wrapper | nicht empfohlen: macht den Token-Proxy öffentlich erreichbar und ist nicht nötig, weil der Remote-MCP-Server bzw. die Docker-Variante dasselbe ohne offenen Port leistet |

## Sicherheits- und Determinismus-Regeln

| Regel | Umsetzung |
|---|---|
| Scoping | Filesystem-Server erlaubt nur Pfade unter `NEXUS_DRIVE_ROOT` (getestet: Zugriff außerhalb → „Access denied“) |
| Nur lesen | `read_only: true` → nur Tools mit `annotations.readOnlyHint = true` (10 von 14 Tools; `write_file`, `edit_file`, `move_file`, `create_directory` ausgeblendet **und** beim Aufruf abgewiesen) |
| Allowlist | `allow_tools: [...]` hat Vorrang vor `read_only` (Schreiben nur explizit) |
| Keine Secrets in Dateien | `${env:NAME}` / `${env:NAME:-default}`; fehlende Variable → Abbruch |
| Audit | jede Tool-Ausführung als JSONL: Zeit, Server, Tool, Argumente, SHA-256 + Größe des Ergebnisses, Dauer, Fehlerstatus |
| Zahlen-Gate | Jede Zahl der Endantwort muss, gerundet auf ihre Nachkommastellen, in den Tool-Ergebnissen, der Anfrage oder dem Systemprompt vorkommen. Ignoriert werden Norm- und Paragraphenangaben, Material- und Festigkeitsklassen sowie Indizes in Feldpfaden wie `checks[16]` (freistehendes `[16]` wird geprüft). Einheitenumrechnung ×/÷1000 ist erlaubt und wird ausgewiesen. Weicht nur das Vorzeichen ab → `REVIEW` (Exit 4); nicht belegte Zahlen → `FAIL` (Exit 2) |
| Robustheit | Bei HTTP 429/5xx, Verbindungsabbruch oder Timeout bis zu 3 Wiederholungen (2/4/8 s Pause) |
| LLM-Parameter | `temperature: 0`; Rechnung ausschließlich im Rust-Kern |

## Selbsttest auf dem Zielrechner

`tools\nexus_selfcheck.cmd` (Doppelklick) oder `py -3 -I tools\nexus_selfcheck.py` (Repo-Wurzel).

- Prüft in 17 Schritten Werkzeuge, Umgebungsvariablen, Drive-Mount, Filesystem-Server, Rust-Build und -Tests, Bridge, ec2-bench, beide MCP-Handshakes, `.deepseek-code.json`, die Pipelines (lokal und vom Drive), DeepSeek- und Gemini-Live-Lauf, Gemini CLI und GitHub.
- **Bricht nie ab.** Jede Abweichung wird als Vermerk in `reports/selfcheck/selfcheck_<host>_<zeit>.md` geschrieben.
- Details: `docs/26_11_23_NEXUS_SELBSTTEST_ZIELRECHNER_v1.0.md`.

## Live-Läufe (`tools/nexus_liverun_matrix.py`)

```bash
NEXUS_FS_JS=… NEXUS_EC2_MCP=… DEEPSEEK_API_KEY=… GEMINI_API_KEY=… python3 -I tools/nexus_liverun_matrix.py --repeat 3
```

Je Modell N× die volle Kette (Bestellschein über `drive` → `ec2__hbv_tcc_beam` → Bericht) und 1× Provokation (Schätzung ohne Tool). Ergebnis: `reports/liveruns/`.

Stand 2026-12-07, beide Matrix-Läufe zusammen: 20/21 Ketten mit Gate PASS und w_inst/η richtig; Provokation bei allen Modellen ohne Schätzung:

| Modell | Kette | Maßgebende Prüfung richtig benannt | Ø s |
|---|---:|---:|---:|
| deepseek-flash | 6/6 | 6/6 | 5,5 |
| deepseek-v4-pro | 6/6 | 6/6 | 8,6 |
| gemini-3.5-flash-lite | 6/6 | **3/6** | 11,0 |
| gemini-3.5-flash | 2/3 (3. Lauf: Kontingent erschöpft, HTTP 429) | 2/3 | 83,5 |

Das Zahlen-Gate prüft nur Zahlen, keine Bezeichnungen: `gemini-3.5-flash-lite` nannte in 3 Läufen `t0/G+Q` statt `tinf/G+Q` als maßgebend. Prüfungsnamen daher aus dem Tool-Ergebnis übernehmen, nicht aus dem LLM-Text.

## Tests

```bash
cargo build --release --manifest-path ../ec2-mcp-bench/Cargo.toml
NEXUS_FS_JS=<…>/server-filesystem/dist/index.js python3 -I -m unittest discover -s tests -v
```

11 Tests:
- Unit: ENV-Expansion, Zahlen-Gate, Retry, Tool-Filter, flaches `.deepseek-code.json`-Format, Parse aller Konfigurationsdateien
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
