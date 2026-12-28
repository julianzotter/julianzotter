#!/usr/bin/env python3
"""NEXUS MCP-Bridge: beliebige MCP-stdio-Server → OpenAI-kompatibles Function Calling (DeepSeek u. a.).

Rolle im NEXUS-AI-AEC-Modell: Das LLM ist nur Dirigent. Dateien liest der Filesystem-MCP-Server
(gescoped auf den Google-Drive-Mount, nur lesende Tools), Zahlen rechnet der Rust-Server ec2-mcp.
Die Bridge protokolliert jeden Tool-Aufruf (JSONL) und prüft, ob Zahlen der Endantwort aus
Tool-Ergebnissen stammen (Zahlen-Gate gegen Halluzination).

Nur Python-Standardbibliothek. Konfiguration: Claude-Desktop-kompatibles `mcpServers`-Objekt
+ NEXUS-Erweiterungen (`allow_tools`, `read_only`), siehe config/*.example.json.

Aufruf:
  python -I nexus_mcp_bridge.py --config config/nexus_mcp.json --list-tools
  python -I nexus_mcp_bridge.py --config config/nexus_mcp.json --call drive read_text_file '{"path": "..."}'
  python -I nexus_mcp_bridge.py --config config/nexus_mcp.json "Prüfe den Bestellschein HBV/bestellschein.json"
  python -I nexus_mcp_bridge.py --config ... --llm-script tests/fake_llm_hbv.json "..."   # offline, ohne API
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

PROTOCOL_VERSION = "2025-06-18"
Json = dict[str, Any]
ENV_RE = re.compile(r"\$\{env:([A-Za-z_][A-Za-z0-9_]*)(?::-([^}]*))?\}")
NUM_RE = re.compile(r"(?<![\w.])[-+]?\d+(?:[.,]\d+)?(?:[eE][-+]?\d+)?")
# Normbezeichner (keine Messwerte): EN 1995-1-1, ÖNORM B 1992-1-1, ONR CEN/TS 19103, DIN 1052, EC5 §6.2.3, Gl. 6.17
NORM_RE = re.compile(r"(?:\b(?:EN|ENV|ÖNORM|OENORM|ONR|DIN|ISO|CEN/TS|TS|EC|Eurocode)\s*[A-Z]?\s*\d+(?:[-./]\d+)*"
                     r"|§\s*\d+(?:\.\d+)*(?:\(\d+\))?|\b(?:Gl|Tab|Abs|Anh)\.\s*[A-Z]?\d+(?:\.\d+)*[A-Z]?"
                     # Material-/Festigkeitsklassen: C25/30, LC30/33, GL24h, C24, D40, B500B, S355
                     r"|\b(?:L?C\d{2,3}/\d{2,3}|GL\d{2}[hc]|[CDT]\d{2}|B\d{3}[A-C]?|S\d{3}(?:[A-Z]+\d?)?)\b)")
UNIT_SCALES = (1e3, 1e-3)  # zulässige Einheitenumrechnung: m↔mm, kN↔N, kNm↔Nm
INDEX_RE = re.compile(r"(?<=\w)\[\d+\]")  # nur Feldpfade wie checks[16]; freistehendes [16] bleibt prüfpflichtig
RETRY_STATUS = (429, 500, 502, 503, 504)


class BridgeError(RuntimeError):
    """Konfigurations-, Protokoll- oder Tool-Fehler (fail-closed)."""


# --------------------------------------------------------------------------------------------
# Konfiguration
# --------------------------------------------------------------------------------------------

def expand_env(value: Any) -> Any:
    """Ersetzt ${env:NAME} bzw. ${env:NAME:-default} rekursiv; fehlende Variable ohne Default → Fehler."""
    if isinstance(value, str):
        def sub(m: re.Match[str]) -> str:
            name, default = m.group(1), m.group(2)
            if name in os.environ:
                return os.environ[name]
            if default is not None:
                return default
            raise BridgeError(f"Umgebungsvariable {name} nicht gesetzt")
        return ENV_RE.sub(sub, value)
    if isinstance(value, list):
        return [expand_env(v) for v in value]
    if isinstance(value, dict):
        return {k: expand_env(v) for k, v in value.items()}
    return value


def normalize_flat_format(cfg: Json) -> Json:
    """Flaches Format (`.deepseek-code.json`: provider/model/apiKey/baseUrl, Werte "env:NAME",
    `enabled` je Server) → internes Format mit `llm`-Block; deaktivierte Server werden entfernt."""
    def env_ref(v: Any) -> Any:
        if isinstance(v, str) and v.startswith("env:"):
            if v[4:] not in os.environ:
                raise BridgeError(f"Umgebungsvariable {v[4:]} nicht gesetzt")
            return os.environ[v[4:]]
        return v
    if "llm" not in cfg and ("apiKey" in cfg or "model" in cfg):
        cfg["llm"] = {"provider": cfg.get("provider", "deepseek"), "model": env_ref(cfg.get("model")),
                      "api_key": env_ref(cfg.get("apiKey", "")),
                      "base_url": env_ref(cfg.get("baseUrl", "https://api.deepseek.com")),
                      "temperature": cfg.get("temperature", 0), "max_steps": cfg.get("maxSteps", 12)}
    servers = cfg.get("mcpServers")
    if isinstance(servers, dict):
        cfg["mcpServers"] = {k: v for k, v in servers.items() if v.get("enabled", True)}
    return cfg


def load_config(path: Path) -> Json:
    """Lädt JSON-Konfiguration; relative Dateipfade werden relativ zur Konfigurationsdatei aufgelöst."""
    cfg = expand_env(json.loads(path.read_text(encoding="utf-8")))
    if not isinstance(cfg, dict):
        raise BridgeError("Konfiguration muss ein JSON-Objekt sein")
    cfg = normalize_flat_format(cfg)
    if not isinstance(cfg.get("mcpServers"), dict) or not cfg["mcpServers"]:
        raise BridgeError("Konfiguration ohne `mcpServers`")
    base = path.parent
    for key in ("system_prompt_file", "audit_log"):
        if cfg.get(key) and not Path(cfg[key]).is_absolute():
            cfg[key] = str((base / cfg[key]).resolve())
    return cfg


# --------------------------------------------------------------------------------------------
# MCP-Client (stdio, newline-delimited JSON-RPC 2.0)
# --------------------------------------------------------------------------------------------

@dataclass
class McpServer:
    name: str
    command: str
    args: list[str]
    allow_tools: list[str] | None = None
    read_only: bool = True
    env: dict[str, str] = field(default_factory=dict)
    proc: subprocess.Popen[str] | None = None
    next_id: int = 0
    tools: list[Json] = field(default_factory=list)

    def start(self) -> None:
        env = {**os.environ, **self.env}
        exe = shutil.which(self.command) or self.command  # Windows: npx → npx.cmd über PATHEXT
        self.proc = subprocess.Popen([exe, *self.args], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                     stderr=subprocess.DEVNULL, text=True, encoding="utf-8", env=env)
        self.request("initialize", {"protocolVersion": PROTOCOL_VERSION, "capabilities": {},
                                    "clientInfo": {"name": "nexus-mcp-bridge", "version": "0.1"}})
        self.notify("notifications/initialized")
        self.tools = [t for t in self.request("tools/list", {}).get("tools", []) if self.permitted(t)]

    def permitted(self, tool: Json) -> bool:
        """Allowlist hat Vorrang; sonst bei read_only nur Tools mit annotations.readOnlyHint == true."""
        if self.allow_tools is not None:
            return tool["name"] in self.allow_tools
        if self.read_only:
            return bool(tool.get("annotations", {}).get("readOnlyHint", False))
        return True

    def notify(self, method: str) -> None:
        self._send({"jsonrpc": "2.0", "method": method})

    def request(self, method: str, params: Json) -> Json:
        self.next_id += 1
        rid = self.next_id
        self._send({"jsonrpc": "2.0", "id": rid, "method": method, "params": params})
        while True:  # Server-Notifications (z. B. Logging) überspringen, bis die Antwort mit rid kommt
            line = self.proc.stdout.readline() if self.proc and self.proc.stdout else ""
            if not line:
                raise BridgeError(f"{self.name}: Server hat die Verbindung beendet ({method})")
            msg = json.loads(line)
            if msg.get("id") == rid:
                if "error" in msg:
                    raise BridgeError(f"{self.name}: {method}: {msg['error']}")
                result: Json = msg.get("result", {})
                return result

    def call(self, tool: str, arguments: Json) -> tuple[bool, str]:
        """→ (is_error, text). Nicht freigegebene Tools werden ohne Serveraufruf abgewiesen."""
        if tool not in {t["name"] for t in self.tools}:
            return True, f"Tool '{tool}' auf Server '{self.name}' nicht freigegeben"
        res = self.request("tools/call", {"name": tool, "arguments": arguments})
        if "structuredContent" in res and not res.get("isError"):
            sc = res["structuredContent"]
            text = sc["content"] if isinstance(sc, dict) and set(sc) == {"content"} else json.dumps(sc, ensure_ascii=False)
        else:
            text = "\n".join(c.get("text", "") for c in res.get("content", []) if c.get("type") == "text")
        return bool(res.get("isError")), text

    def _send(self, msg: Json) -> None:
        if not self.proc or not self.proc.stdin:
            raise BridgeError(f"{self.name}: nicht gestartet")
        self.proc.stdin.write(json.dumps(msg) + "\n")
        self.proc.stdin.flush()

    def stop(self) -> None:
        if self.proc:
            self.proc.kill()
            self.proc.wait()
            for pipe in (self.proc.stdin, self.proc.stdout):
                if pipe:
                    pipe.close()


def start_servers(cfg: Json) -> dict[str, McpServer]:
    servers: dict[str, McpServer] = {}
    for name, spec in cfg["mcpServers"].items():
        if not re.fullmatch(r"[A-Za-z0-9_-]{1,20}", name):
            raise BridgeError(f"Servername '{name}' ungültig (A-Z, 0-9, _, -; max. 20)")
        srv = McpServer(name, spec["command"], spec.get("args", []), spec.get("allow_tools"),
                        spec.get("read_only", True), spec.get("env", {}))
        srv.start()
        servers[name] = srv
    return servers


# --------------------------------------------------------------------------------------------
# Function-Calling-Schicht (OpenAI-kompatibel: DeepSeek, OpenAI, lokale Server …)
# --------------------------------------------------------------------------------------------

def to_openai_tools(servers: dict[str, McpServer]) -> list[Json]:
    """MCP-Tools → `tools`-Liste; Name = <server>__<tool> (Regex ^[A-Za-z0-9_-]{1,64}$)."""
    out = []
    for srv in servers.values():
        for t in srv.tools:
            name = f"{srv.name}__{t['name']}"
            if not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", name):
                raise BridgeError(f"Tool-Name '{name}' nicht zulässig")
            schema = {k: v for k, v in t.get("inputSchema", {"type": "object"}).items() if k != "$schema"}
            out.append({"type": "function", "function": {
                "name": name, "description": t.get("description", "")[:1024], "parameters": schema}})
    return out


LlmFn = Callable[[list[Json], list[Json]], Json]


def http_llm(llm_cfg: Json) -> LlmFn:
    """POST {base_url}/chat/completions; temperature 0 (Default), Antwort = choices[0].message."""
    url = llm_cfg.get("base_url", "https://api.deepseek.com").rstrip("/") + "/chat/completions"
    key = llm_cfg.get("api_key") or ""
    if not key:
        raise BridgeError("llm.api_key leer (DEEPSEEK_API_KEY setzen)")

    def once(body: bytes) -> Json:
        req = urllib.request.Request(url, data=body, method="POST", headers={
            "Content-Type": "application/json", "Authorization": f"Bearer {key}"})
        with urllib.request.urlopen(req, timeout=llm_cfg.get("timeout_s", 120)) as r:
            message: Json = json.loads(r.read())["choices"][0]["message"]
            return message

    def call(messages: list[Json], tools: list[Json]) -> Json:
        body = json.dumps({"model": llm_cfg["model"], "messages": messages, "tools": tools,
                           "temperature": llm_cfg.get("temperature", 0), "stream": False}).encode()
        retries = int(llm_cfg.get("retries", 3))
        for attempt in range(retries + 1):  # Backoff 2/4/8 s bei Überlast (429/5xx)
            try:
                return once(body)
            except urllib.error.HTTPError as e:
                if e.code in RETRY_STATUS and attempt < retries:
                    time.sleep(2 ** (attempt + 1))
                    continue
                raise BridgeError(f"LLM HTTP {e.code}: {e.read().decode(errors='replace')[:500]}") from e
            except urllib.error.URLError as e:  # Reset/Timeout beim Verbindungsaufbau steckt in e.reason
                if isinstance(e.reason, (ConnectionError, TimeoutError)) and attempt < retries:
                    time.sleep(2 ** (attempt + 1))
                    continue
                raise BridgeError(f"LLM nicht erreichbar ({url}): {e.reason}") from e
            except (ConnectionError, TimeoutError) as e:  # Reset/Timeout beim Lesen → wie 5xx wiederholen
                if attempt < retries:
                    time.sleep(2 ** (attempt + 1))
                    continue
                raise BridgeError(f"LLM-Verbindung abgebrochen ({url}): {type(e).__name__}: {e}") from e
        raise BridgeError("unerreichbar")  # pragma: no cover
    return call


def scripted_llm(path: Path) -> LlmFn:
    """Offline-Test: liefert vorab definierte Assistant-Nachrichten der Reihe nach."""
    script = json.loads(path.read_text(encoding="utf-8"))
    it = iter(script)

    def call(messages: list[Json], tools: list[Json]) -> Json:
        try:
            return next(it)
        except StopIteration:
            raise BridgeError("LLM-Skript erschöpft") from None
    return call


# --------------------------------------------------------------------------------------------
# Agentenschleife + Audit + Zahlen-Gate
# --------------------------------------------------------------------------------------------

def audit(log_path: str | None, record: Json) -> None:
    if not log_path:
        return
    Path(log_path).parent.mkdir(parents=True, exist_ok=True)
    with open(log_path, "a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n")


def execute_tool_call(servers: dict[str, McpServer], call: Json, log: str | None) -> Json:
    """Führt einen tool_call aus und liefert die `tool`-Nachricht für das LLM."""
    fn = call["function"]
    server, _, tool = fn["name"].partition("__")
    t0 = time.perf_counter()
    try:
        args = json.loads(fn.get("arguments") or "{}")
        is_err, text = servers[server].call(tool, args) if server in servers else (True, f"Server '{server}' unbekannt")
    except (json.JSONDecodeError, BridgeError) as e:
        args, is_err, text = {}, True, f"Fehler: {e}"
    audit(log, {"ts": time.strftime("%Y-%m-%dT%H:%M:%S"), "server": server, "tool": tool, "arguments": args,
                "is_error": is_err, "result_sha256": hashlib.sha256(text.encode()).hexdigest(),
                "result_bytes": len(text.encode()), "duration_ms": round((time.perf_counter() - t0) * 1e3, 2)})
    return {"role": "tool", "tool_call_id": call["id"], "content": ("ERROR: " if is_err else "") + text}


def run_agent(prompt: str, servers: dict[str, McpServer], llm: LlmFn, cfg: Json) -> Json:
    system = Path(cfg["system_prompt_file"]).read_text(encoding="utf-8") if cfg.get("system_prompt_file") else ""
    messages: list[Json] = ([{"role": "system", "content": system}] if system else []) + [{"role": "user", "content": prompt}]
    tools, log = to_openai_tools(servers), cfg.get("audit_log")
    keep_reasoning = cfg.get("llm", {}).get("keep_reasoning_content", False)
    for step in range(int(cfg.get("llm", {}).get("max_steps", 12))):
        msg = llm(messages, tools)
        if not keep_reasoning:
            msg = {k: v for k, v in msg.items() if k != "reasoning_content"}
        messages.append({"role": "assistant", **{k: v for k, v in msg.items() if k != "role"}})
        if not msg.get("tool_calls"):
            answer = msg.get("content") or ""
            evidence = [m["content"] for m in messages if m["role"] in ("tool", "user", "system")]
            gate = number_gate(answer, evidence)
            audit(log, {"ts": time.strftime("%Y-%m-%dT%H:%M:%S"), "final": True, "steps": step + 1, **gate})
            return {"answer": answer, "steps": step + 1, **gate}
        messages.extend(execute_tool_call(servers, c, log) for c in msg["tool_calls"])
    raise BridgeError("max_steps erreicht ohne Endantwort")


def _numbers(text: str) -> list[str]:
    return [m.group(0).replace(",", ".") for m in NUM_RE.finditer(text)]


def _matches(val: float, tol: float, pool: list[float], scale: float = 1.0) -> bool:
    return any(abs(val - p * scale) <= tol for p in pool)


def _clean(text: str) -> str:
    """Typografisches Minus → '-', Normbezeichner und Array-Indizes entfernen."""
    return INDEX_RE.sub(" ", NORM_RE.sub(" ", text.replace("\u2212", "-")))


def number_gate(answer: str, evidence: list[str]) -> Json:
    """Jede Zahl der Antwort muss (gerundet auf ihre Nachkommastellen) in einer Quelle vorkommen.
    Normbezeichner/Indizes zählen nicht; Einheitenumrechnung ×/÷1000 ist zulässig (ausgewiesen);
    nur im Vorzeichen abweichende Zahlen → REVIEW (Zug/Druck!), sonst nicht belegte Zahlen → FAIL."""
    pool = [float(n) for e in evidence for n in _numbers(_clean(e))]
    unverified, scaled, sign = [], [], []
    tokens = _numbers(_clean(answer))
    for tok in tokens:
        val = float(tok)
        dec = len(tok.split(".")[1]) if "." in tok and "e" not in tok.lower() else 0
        tol = 0.5 * 10 ** (-dec) + 1e-12
        if _matches(val, tol, pool):
            continue
        if any(_matches(val, tol, pool, f) for f in UNIT_SCALES):
            scaled.append(tok)
        elif _matches(-val, tol, pool):
            sign.append(tok)
        else:
            unverified.append(tok)
    gate = "FAIL" if unverified else "REVIEW" if sign else "PASS"
    return {"numbers_checked": len(tokens), "numbers_unverified": unverified, "numbers_unit_scaled": scaled,
            "numbers_sign_differs": sign, "number_gate": gate}


# --------------------------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------------------------

def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", type=Path, required=True)
    ap.add_argument("--list-tools", action="store_true")
    ap.add_argument("--call", nargs=3, metavar=("SERVER", "TOOL", "JSON_ARGS"), help="direkter Tool-Aufruf ohne LLM")
    ap.add_argument("--llm-script", type=Path, help="Offline-LLM (Liste von Assistant-Nachrichten)")
    ap.add_argument("prompt", nargs="?")
    a = ap.parse_args(argv)
    cfg = load_config(a.config)
    servers = start_servers(cfg)
    try:
        if a.list_tools:
            print(json.dumps({s.name: [t["name"] for t in s.tools] for s in servers.values()}, indent=2))
            return 0
        if a.call:
            is_err, text = servers[a.call[0]].call(a.call[1], json.loads(a.call[2]))
            print(text)
            return 1 if is_err else 0
        if not a.prompt:
            ap.error("Prompt fehlt (oder --list-tools / --call)")
        llm = scripted_llm(a.llm_script) if a.llm_script else http_llm(cfg["llm"])
        result = run_agent(a.prompt, servers, llm, cfg)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return {"PASS": 0, "REVIEW": 4}.get(result["number_gate"], 2)
    finally:
        for s in servers.values():
            s.stop()


if __name__ == "__main__":
    try:
        sys.exit(main())
    except BridgeError as err:
        print(f"FEHLER: {err}", file=sys.stderr)
        sys.exit(3)
