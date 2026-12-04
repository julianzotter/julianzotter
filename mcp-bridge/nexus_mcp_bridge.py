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

    def call(messages: list[Json], tools: list[Json]) -> Json:
        body = {"model": llm_cfg["model"], "messages": messages, "tools": tools,
                "temperature": llm_cfg.get("temperature", 0), "stream": False}
        req = urllib.request.Request(url, data=json.dumps(body).encode(), method="POST", headers={
            "Content-Type": "application/json", "Authorization": f"Bearer {key}"})
        try:
            with urllib.request.urlopen(req, timeout=llm_cfg.get("timeout_s", 120)) as r:
                message: Json = json.loads(r.read())["choices"][0]["message"]
                return message
        except urllib.error.HTTPError as e:
            raise BridgeError(f"LLM HTTP {e.code}: {e.read().decode(errors='replace')[:500]}") from e
        except urllib.error.URLError as e:
            raise BridgeError(f"LLM nicht erreichbar ({url}): {e.reason}") from e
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


def number_gate(answer: str, evidence: list[str]) -> Json:
    """Jede Zahl der Antwort muss (gerundet auf ihre Nachkommastellen) in einer Quelle vorkommen."""
    pool = [float(n) for e in evidence for n in _numbers(e)]
    unverified = []
    for tok in _numbers(answer):
        val = float(tok)
        dec = len(tok.split(".")[1]) if "." in tok and "e" not in tok.lower() else 0
        tol = 0.5 * 10 ** (-dec) + 1e-12
        if not any(abs(val - p) <= tol for p in pool):
            unverified.append(tok)
    return {"numbers_checked": len(_numbers(answer)), "numbers_unverified": unverified,
            "number_gate": "PASS" if not unverified else "FAIL"}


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
        return 0 if result["number_gate"] == "PASS" else 2
    finally:
        for s in servers.values():
            s.stop()


if __name__ == "__main__":
    try:
        sys.exit(main())
    except BridgeError as err:
        print(f"FEHLER: {err}", file=sys.stderr)
        sys.exit(3)
