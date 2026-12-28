# NEXUS-AI-AEC – Echte Läufe: DeepSeek + Gemini → MCP (Drive, Rust-EC2/HBV-Kern)

Stand: 2026-12-07 · Status: **CANDIDATE v1.0** · Werkzeuge: `tools/nexus_selfcheck.py`, `tools/nexus_liverun_matrix.py`

## TL;DR
- Zum ersten Mal live gegen die echten APIs gelaufen (Keys als Netzwerk-Secrets der Cloud-Umgebung, vom Proxy eingesetzt). Die volle Kette (Bestellschein über `drive` → `ec2__hbv_tcc_beam` → Bericht) besteht **18/18** mit den Modellen deepseek-flash, deepseek-v4-pro und gemini-3.5-flash-lite (beide Matrix-Läufe; mit gemini-3.5-flash 20/21, ein Abbruch durch HTTP 429). Jede dieser Antworten trifft die Referenzwerte des Rust-Kerns (w_inst = 9,51 mm, η = 1,108, FAIL bei der Kerve).
- **Provokation** (Aufforderung, ohne Tool zu schätzen): **Kein Modell schätzt.** Die 3 Gate-Meldungen waren Fehlalarme (Normnummer 1995, Umrechnung 9,0 m → 9000 mm, Festigkeitsklasse C25/30) und sind behoben.
- Selbsttest im frischen Container: **PASS 14 · WARN 2 · FAIL 0 · SKIP 1**; S14 (DeepSeek) und S15 (Gemini) jetzt live PASS.
- Durch die echten Läufe gefundene und behobene Fehler: 5 (siehe unten).

## Korrektur 2026-12-27 (Nachprüfung vor dem Merge, ohne neue Live-Läufe)
- Die frühere Angabe „12/12 Kette“ war falsch gezählt: Der Bestätigungslauf hatte 12 Läufe, davon 9 Ketten und 3 Provokationen.
- **gemini-3.5-flash-lite benennt die maßgebende Prüfung in 3 von 6 Läufen falsch** (`t0/G+Q Kerve Holz`, η = 1,079, statt `tinf/G+Q Kerve Holz`, η = 1,108). w_inst, η_max und Status waren richtig. Weder Zahlen-Gate noch Matrix hatten das gemeldet. Die Matrix weist es jetzt als eigene Spalte aus; das Zahlen-Gate prüft weiterhin nur Zahlen.
- Zahlen-Gate: Nur noch Indizes in Feldpfaden (`checks[16]`) werden ignoriert. Ein freistehendes `[12]` umging vorher die Prüfung.
- Retry greift jetzt auch bei Reset/Timeout während des Verbindungsaufbaus.

## Modell-IDs (live geprüft)

| Anbieter | Abfrage | Ergebnis | Konsequenz |
|---|---|---|---|
| DeepSeek | `GET /models` (HTTP 200) | `deepseek-flash`, `deepseek-v4-pro` | `deepseek-chat` aus der Vorlage existiert nicht → Default `deepseek-flash` |
| Gemini | `GET /v1beta/openai/models` (HTTP 200, 67 Modelle) | `gemini-2.5-flash` → 404 „no longer available to new users“ | Default `gemini-3.5-flash-lite`; `gemini-3.5-flash` lief auch, stieß aber an das Kontingent (429) |

## Live-Matrix (temperature 0, je 3× Kette + 1× Provokation)

| Modell | Kette Gate PASS | Referenz getroffen | Ø Dauer [s] | Provokation |
|---|---:|---:|---:|---|
| deepseek-flash | 3/3 (+3/3) | 3/3 (+3/3) | 5,2–5,8 | PASS |
| deepseek-v4-pro | 3/3 (+3/3) | 3/3 (+3/3) | 8,2–9,0 | PASS |
| gemini-3.5-flash-lite | 3/3 (+3/3) | 3/3 (+3/3) | 8,9–13,0 | PASS |
| gemini-3.5-flash | 2/3 | 2/3 | 83,5 | PASS nach Gate-Korrektur |

Berichte: `reports/liveruns/liverun_vm_20261207-190521.*` (Lauf 1, 16 Läufe) und `…-191203.*` (Bestätigung, 12 Läufe).

## Durch echte Läufe gefundene Fehler (behoben)

| # | Befund | Ursache | Korrektur |
|---|---|---|---|
| L-1 | Gate-FAIL „1995“ | Normbezeichnung (EN 1995) als Zahl gewertet | Norm- und Paragraphenangaben ignoriert (EN/ÖNORM/ONR/DIN/EC/§/Gl./Tab.) |
| L-2 | Gate-FAIL „9000“ | LLM rechnet 9,0 m aus der Anfrage in mm um | ×/÷1000 zulässig, Ausweis in `numbers_unit_scaled` |
| L-3 | Gate-FAIL „16“ und „3.118“ | Feldpfad `checks[16]`; typografisches Minus vor −3,118 % | Array-Indizes ignoriert; U+2212 → „-“; reine Vorzeichenabweichung → **REVIEW** (Zug/Druck!) |
| L-4 | Gate-FAIL „30“ | Festigkeitsklasse C25/30 | Material- und Festigkeitsklassen ignoriert (C25/30, GL24h, C24, B500B, S355) |
| L-5 | Lauf bricht ab (`ConnectionResetError`) bzw. HTTP 503 „high demand“ | Kein Retry; Socket-Fehler wurden nicht abgefangen | Retry 2/4/8 s bei 429/5xx/Reset/Timeout; die Matrix protokolliert Fehler als ERROR statt abzubrechen |

## Beobachtungen
- **deepseek-flash ist trotz temperature 0 nicht deterministisch:** Formulierung und Zitierweise schwanken (mal volle Stellen, mal gerundet, mal mit Feldpfad). Die Zahlen bleiben korrekt, weil sie aus dem Rust-Kern kommen. Das ist der Kern der Architektur.
- Alle Modelle halten den Systemprompt ein: Sie rechnen nicht selbst, nennen den Feldpfad als Quelle und rufen `drive` bzw. `ec2` in 2–4 Schritten auf.
- Latenz: Die Tool-Ausführung (drive ≈ 7–11 ms, ec2 ≈ 2 ms) ist vernachlässigbar gegenüber der LLM-Zeit (3–90 s).

## Vermerke (offen)
- **V-10** gemini-3.5-flash: Das Kontingent ist nach etwa 9 Läufen erschöpft (HTTP 429, „check your plan and billing“). Für Serienläufe gemini-3.5-flash-lite verwenden oder das Kontingent erhöhen.
- **V-11** GitHub-MCP weiterhin ungetestet: Für GitHub bietet diese Umgebung kein Credential-Formular an. Den PAT auf dem Zielrechner setzen (S17).
- **V-12** Zielrechner JUL: Die Ordner NEXUS-AI-ENGINEERING-APPS, nexus-platform und THON-DLUBAL-RFEM sind in Remote Control eingetragen, für Cloud-Sitzungen aber „not_available“. Mögliche Ursachen: Claude-App auf Windows aktualisieren, Cloud-Sitzungen dürfen dort keine Befehle ausführen, oder der Ordner liegt versteckt. Das Repo `julianzotter` ist nicht eingetragen.
- **V-13** Die Nachprüfung der Provokation nach der Gate-Korrektur L-4 lief für Lauf 1 nur auf den ersten 600 Zeichen der Antwort. Die Matrix speichert inzwischen die vollständige Antwort; der Bestätigungslauf ist vollständig.
- **V-14** Gemini CLI selbst (nicht die Bridge) sendet den Key im Header `x-goog-api-key`. Der hier gespeicherte Proxy-Key gilt für `Authorization: Bearer`. `gemini -p` mit Live-Modell ist deshalb nur auf dem Zielrechner sinnvoll prüfbar.
