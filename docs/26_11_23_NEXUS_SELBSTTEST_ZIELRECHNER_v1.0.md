# NEXUS-AI-AEC – Selbsttest Zielrechner (DeepSeek/Gemini/GitHub/Drive/EC2-Kern)

Stand: 2026-11-23 · Status: **CANDIDATE v1.0** · Skript: `tools/nexus_selfcheck.py` (+ `tools/nexus_selfcheck.cmd`)

## TL;DR
- Prüfung direkt auf dem Rechner **nicht möglich**: In dieser Sitzung war kein Computer über Remote Control verbunden (keine freigegebenen Ordner).
- Stattdessen gibt es einen Selbsttest mit 17 Schritten, der **nie abbricht**. Jede Abweichung wird als Vermerk V-xx in `reports/selfcheck/selfcheck_<host>_<zeit>.md` (+ `.json`) protokolliert.
- Im Container vollständig ausgeführt: **PASS 12 · WARN 3 · FAIL 0 · SKIP 2**. Referenzbericht: `reports/selfcheck/selfcheck_vm_*.md`.
- Start unter Windows: `tools\nexus_selfcheck.cmd` per Doppelklick oder `py -3 -I tools\nexus_selfcheck.py`.

## Schritte

| ID | Prüfung | Kriterium |
|---|---|---|
| S01 | Werkzeuge | node, npm, cargo Pflicht; docker, gemini optional |
| S02 | Umgebungsvariablen | NEXUS_* Pflicht; Secrets nur „gesetzt (n Zeichen)“ |
| S03 | Drive-Mount | `NEXUS_DRIVE_ROOT` lesbar; Windows: Prozess GoogleDriveFS.exe; fehlt der Mount → Mock-Ordner, Folgetests laufen weiter |
| S04 | Filesystem-MCP-Server | vorhanden (sonst `npm install` nach `%USERPROFILE%\nexus-mcp`), Version ≥ 2025.7.1 / 2.x |
| S05 | Rust-Build | ec2-mcp, ec2-pipeline, ec2-bench |
| S06 | cargo test | ≥ 19 bestanden |
| S07 | Bridge-Tests | 8 Tests, keine übersprungenen |
| S08 | ec2-bench | 48 Läufe, 0 FAIL; Kaltstart Rust/Python |
| S09 | MCP ec2 | 5 Tools; V_Rd1 = 94,27968 kN/m |
| S10 | MCP drive | 10 Lese-Tools, Schreib-Tools ausgeblendet, Pfad außerhalb abgewiesen |
| S11 | `.deepseek-code.json` | npx-Start: drive 10 / ec2 5 Tools |
| S12 | Pipelines lokal | Gates G2/G0, w_inst = 9,506722730110793 mm; `result_hash` gegen Linux-Referenz |
| S13 | Pipeline vom Drive | `mcp:drive/read_text_file` → Gates → Rechenkern (Drive bleibt unverändert, Testkopie im Temp-Ordner) |
| S14 | DeepSeek live | Agent ruft `ec2__…` auf, Antwort 94,28, Zahlen-Gate PASS |
| S15 | Gemini-API live | wie S14, über den OpenAI-kompatiblen Endpunkt |
| S16 | Gemini CLI | `gemini mcp list` (remote + docker) mit temporärem HOME und Trusted-Folders-Datei (eigene Gemini-Konfiguration bleibt unberührt) |
| S17 | GitHub | REST-Zugriff Repo, Remote-MCP `initialize`, Docker-MCP: Tools nur lesend |

## Container-Lauf (2026-11-23)

| Ergebnis | Schritte |
|---|---|
| PASS | S01, S03–S13 |
| WARN | S02 (Keys fehlen), S16 (github Disconnected), S17 (Remote/Docker blockiert) |
| SKIP | S14, S15 (keine API-Keys) |

Messwerte: cargo test 19/19 · Bridge 8/8 · ec2-bench 48/0 · Kaltstart Rust 1,4 ms / Python 23,5 ms · Referenz-Hashes 0/4 Abweichungen.

## Vermerke (zur späteren Auswertung)

- **V-01** Kein Rechner verbunden (Remote Control ohne freigegebene Ordner). Die Prüfung auf dem Zielrechner ist offen; Selbsttest bereitgestellt.
- **V-02** Die PowerShell-Variante ließ sich nicht testen: Heruntergeladene Binärdateien (pwsh) dürfen im Container nicht ausgeführt werden. Deshalb ist der Selbsttest in Python umgesetzt. Den `.cmd`-Starter habe ich nicht ausgeführt (Windows-Syntax, 8 Zeilen).
- **V-03** S17 meldet im Container `REST repo: 200` trotz Dummy-Token. Ursache ist der Container-Proxy, der GitHub-Anfragen authentifiziert. Auf dem Zielrechner ist der Wert aussagekräftig (Dummy-Token → 401).
- **V-04** api.deepseek.com, api.githubcopilot.com und die Gemini API sind im Container gesperrt. S14, S15 und der Remote-Teil von S17 sind nur auf dem Zielrechner aussagekräftig.
- **V-05** Der Docker-GitHub-MCP beendet sich beim `initialize` (Image-Pull von ghcr.io im Container nicht möglich). Auf dem Zielrechner mit Docker Desktop prüfen.
- **V-06** Die Referenz-Hashes stammen aus Linux/glibc. Unter Windows (MSVC-CRT) können `powf`/`cbrt` in der letzten Binärstelle abweichen. S12 meldet das als WARN, nicht als FAIL. Auszuwerten ist, ob nur der Hash oder auch die gerundeten Berichtswerte betroffen sind.
- **V-07** Behoben: `ec2-bench --target "stdio:…"` trennte bisher am Leerzeichen, sodass Windows-Pfade wie `C:\Program Files\…` nicht funktionierten. Jetzt werden Anführungszeichen unterstützt; Test `split_cmd_handles_quoted_windows_paths` ergänzt.
- **V-08** Der Status FAIL des Rechenkerns in S13 (Kerve η = 1,108) ist fachlich erwartet und kein Testfehler.
- **V-09** Gemini CLI legt Dateien im HOME-Verzeichnis an (`projects.json`, `history`). Der Selbsttest verwendet deshalb ein temporäres HOME/USERPROFILE und `GEMINI_CLI_TRUSTED_FOLDERS_PATH`.

## Ablauf auf dem Zielrechner
1. `git pull` auf Branch `ccr-7fdf15f0-k4fr5h`.
2. Umgebungsvariablen nach `mcp-bridge/README.md` setzen (Keys optional; fehlende Keys → SKIP).
3. `tools\nexus_selfcheck.cmd` starten.
4. Den Bericht aus `reports\selfcheck\` zurückgeben; die Vermerke werden ausgewertet.
