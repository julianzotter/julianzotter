#!/usr/bin/env python3
"""NEXUS-AI-AEC Selbsttest – prüft die komplette Kette auf dem Zielrechner und bricht NIE ab.

Jeder Schritt endet mit PASS / WARN / FAIL / SKIP. Was nicht passt, wird als Vermerk (V-xx)
protokolliert und später ausgewertet. Ergebnis: reports/selfcheck/selfcheck_<host>_<zeit>.md (+ .json).

Aufruf (Repo-Wurzel):  py -3 -I tools\\nexus_selfcheck.py            (Windows)
                       python3 -I tools/nexus_selfcheck.py          (Linux/macOS)
Optionen: --no-install (Filesystem-Server nicht nachinstallieren), --skip-build, --only S05,S12

Secrets (DEEPSEEK_API_KEY, GITHUB_MCP_PAT, GEMINI_API_KEY) werden nie ausgegeben, nur „gesetzt“.
Keine Schreibzugriffe auf Google Drive; Tests mit Testdaten laufen in einem Temp-Ordner.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import traceback
import urllib.error
import urllib.request
from collections.abc import Callable
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parent.parent
BENCH = REPO / "ec2-mcp-bench"
BRIDGE = REPO / "mcp-bridge"
sys.path.insert(0, str(BRIDGE))
import nexus_mcp_bridge as nb  # noqa: E402

FS_PKG = "@modelcontextprotocol/server-filesystem@2.0.1"
SECRETS = ("DEEPSEEK_API_KEY", "GITHUB_MCP_PAT", "GEMINI_API_KEY")
# Linux-Referenz (Container, Commit mit float_roundtrip): Abweichung → Vermerk „libm/Plattform“
REF: dict[str, dict[str, Any]] = {
    "bestellschein": {"hash": "1adb364f98bf52c4", "gate": "G2"},
    "rev1_lV440": {"hash": "f5c4b12764874bef", "w_inst_mm": 9.506722730110793, "eta_max": 1.1082554610356299},
    "missing_tK": {"hash": "982d2f97437985a9", "gate": "G0"},
    "slab": {"hash": "19a300c6308a8562"},
}
StepOut = tuple[str, str, list[str]]  # (Status, Detail, Vermerke)


@dataclass
class Result:
    sid: str
    title: str
    status: str
    detail: str
    vermerke: list[str] = field(default_factory=list)
    seconds: float = 0.0


@dataclass
class Ctx:
    args: argparse.Namespace
    work: Path
    env: dict[str, str]
    bins: dict[str, str] = field(default_factory=dict)
    drive_root: Path | None = None
    drive_is_mock: bool = False
    results: list[Result] = field(default_factory=list)


# --------------------------------------------------------------------------------------------
# Hilfsfunktionen
# --------------------------------------------------------------------------------------------

def run(cmd: list[str], ctx: Ctx, cwd: Path | None = None, timeout: int = 900,
        extra_env: dict[str, str] | None = None) -> tuple[int, str]:
    """Startet ein Programm (Windows: .cmd/.exe über PATHEXT); rc = -1 bei Start-/Timeout-Fehler."""
    exe = shutil.which(cmd[0], path=ctx.env.get("PATH")) or cmd[0]
    try:
        p = subprocess.run([exe, *cmd[1:]], cwd=cwd, env={**ctx.env, **(extra_env or {})}, capture_output=True,
                           text=True, encoding="utf-8", errors="replace", timeout=timeout)
        return p.returncode, (p.stdout or "") + (p.stderr or "")
    except (OSError, subprocess.TimeoutExpired) as e:
        return -1, f"{type(e).__name__}: {e}"


def tail(text: str, n: int = 6) -> str:
    return " ⏎ ".join(line.strip() for line in text.strip().splitlines()[-n:])[:600]


def exe_name(name: str) -> str:
    return name + (".exe" if os.name == "nt" else "")


def mask(name: str, ctx: Ctx) -> str:
    v = ctx.env.get(name)
    if v is None:
        return "— nicht gesetzt"
    return f"gesetzt ({len(v)} Zeichen)" if name in SECRETS else v


def fs_js_path(ctx: Ctx) -> Path | None:
    p = ctx.env.get("NEXUS_FS_JS")
    return Path(p) if p and Path(p).is_file() else None


def ec2_bin(ctx: Ctx) -> Path | None:
    for cand in (ctx.env.get("NEXUS_EC2_MCP"), ctx.bins.get("ec2-mcp")):
        if cand and Path(cand).is_file():
            return Path(cand)
    return None


# --------------------------------------------------------------------------------------------
# Schritte
# --------------------------------------------------------------------------------------------

def s01_tools(ctx: Ctx) -> StepOut:
    probes = {"python": [sys.executable, "--version"], "node": ["node", "--version"], "npm": ["npm", "--version"],
              "cargo": ["cargo", "--version"], "rustc": ["rustc", "--version"], "git": ["git", "--version"],
              "docker": ["docker", "--version"], "gemini": ["gemini", "--version"]}
    found, v = [], []
    for name, cmd in probes.items():
        rc, out = run(cmd, ctx, timeout=60)
        found.append(f"{name}: {out.strip().splitlines()[0] if rc == 0 and out.strip() else '—'}")
        if rc != 0:
            ctx.bins.pop(name, None)
            v.append(f"{name} nicht gefunden/startbar" + (" → Pflicht" if name in ("node", "npm", "cargo") else " (optional)"))
        else:
            ctx.bins[name] = name
    mandatory_missing = any(n not in ctx.bins for n in ("node", "npm", "cargo"))
    return ("FAIL" if mandatory_missing else "WARN" if v else "PASS"), "; ".join(found), v


def s02_env(ctx: Ctx) -> StepOut:
    req = ("NEXUS_DRIVE_ROOT", "NEXUS_FS_JS", "NEXUS_EC2_MCP")
    opt = ("DEEPSEEK_API_KEY", "DEEPSEEK_MODEL", "GITHUB_MCP_PAT", "GEMINI_API_KEY", "GEMINI_MODEL")
    detail = "; ".join(f"{n}: {mask(n, ctx)}" for n in (*req, *opt))
    v = [f"{n} nicht gesetzt (setx {n} \"…\")" for n in req if n not in ctx.env]
    v += [f"{n} nicht gesetzt → zugehöriger Live-Test wird übersprungen" for n in opt if n not in ctx.env]
    return ("WARN" if v else "PASS"), detail, v


def s03_drive(ctx: Ctx) -> StepOut:
    root = ctx.env.get("NEXUS_DRIVE_ROOT")
    v: list[str] = []
    gdfs = ""
    if os.name == "nt":
        _, out = run(["tasklist", "/FI", "IMAGENAME eq GoogleDriveFS.exe"], ctx, timeout=30)
        running = "GoogleDriveFS" in out
        gdfs = "Google Drive for desktop läuft" if running else "GoogleDriveFS.exe nicht gefunden"
        if not running:
            v.append("Google Drive for desktop läuft nicht → Mount evtl. nicht verfügbar")
    if root and Path(root).is_dir():
        n = sum(1 for _ in Path(root).iterdir())
        ctx.drive_root = Path(root)
        v.append("Offline-Verfügbarkeit von _INDEX manuell prüfen (Rechtsklick → Offline verfügbar)")
        return "PASS", f"{root}: {n} Einträge. {gdfs}".strip(), v
    mock = ctx.work / "drive_mock" / "Meine Ablage" / "_INDEX"
    (mock / "HBV").mkdir(parents=True, exist_ok=True)
    ctx.drive_root, ctx.drive_is_mock = mock, True
    v.append(f"NEXUS_DRIVE_ROOT fehlt/kein Ordner ({root}) → weitere Tests mit Mock-Ordner {mock}")
    return "FAIL", f"Mount nicht verfügbar. {gdfs}".strip(), v


def s04_fs_server(ctx: Ctx) -> StepOut:
    v: list[str] = []
    js = fs_js_path(ctx)
    if js is None and not ctx.args.no_install and "npm" in ctx.bins:
        target = Path(ctx.env.get("NEXUS_MCP_DIR", Path.home() / "nexus-mcp"))
        target.mkdir(parents=True, exist_ok=True)
        rc, out = run(["npm", "install", "--no-audit", "--no-fund", FS_PKG], ctx, cwd=target, timeout=600)
        cand = target / "node_modules" / "@modelcontextprotocol" / "server-filesystem" / "dist" / "index.js"
        if rc == 0 and cand.is_file():
            ctx.env["NEXUS_FS_JS"] = str(cand)
            js = cand
            v.append(f"Filesystem-Server installiert → dauerhaft setzen: setx NEXUS_FS_JS \"{cand}\"")
        else:
            v.append(f"npm install fehlgeschlagen: {tail(out, 3)}")
    if js is None:
        return "FAIL", "Filesystem-MCP-Server nicht vorhanden", v + ["NEXUS_FS_JS setzen oder ohne --no-install starten"]
    pkg = json.loads((js.parent.parent / "package.json").read_text(encoding="utf-8"))
    ver = pkg.get("version", "?")
    ok = version_ok(ver)
    if not ok:
        v.append(f"Version {ver}: Path-Bypass-Fix erst ab 2025.7.1 bzw. 2.x → aktualisieren")
    return ("PASS" if ok else "FAIL"), f"{js} (v{ver})", v


def version_ok(ver: str) -> bool:
    """Path-Bypass-Fix: Datumsversionen ab 2025.7.1, SemVer-Linie ab 2.0 (npm: 2.0.1)."""
    nums = [int(x) for x in re.findall(r"\d+", ver)[:2]]
    if len(nums) < 2:
        return False
    return tuple(nums) >= (2025, 7) if nums[0] >= 2000 else nums[0] >= 2


def s05_build(ctx: Ctx) -> StepOut:
    if ctx.args.skip_build:
        rc, out = 0, "übersprungen (--skip-build)"
    else:
        rc, out = run(["cargo", "build", "--release"], ctx, cwd=BENCH, timeout=1800)
    rel = BENCH / "target" / "release"
    for b in ("ec2-mcp", "ec2-pipeline", "ec2-bench"):
        p = rel / exe_name(b)
        if p.is_file():
            ctx.bins[b] = str(p)
    v = [] if rc == 0 else [f"cargo build: {tail(out)}"]
    if "NEXUS_EC2_MCP" not in ctx.env and "ec2-mcp" in ctx.bins:
        ctx.env["NEXUS_EC2_MCP"] = ctx.bins["ec2-mcp"]
        v.append(f"NEXUS_EC2_MCP nicht gesetzt → verwende {ctx.bins['ec2-mcp']} (dauerhaft setzen)")
    missing = [b for b in ("ec2-mcp", "ec2-pipeline", "ec2-bench") if b not in ctx.bins]
    return ("FAIL" if rc != 0 or missing else "PASS"), f"Binaries: {sorted(ctx.bins)}; fehlend: {missing}", v


def s06_cargo_test(ctx: Ctx) -> StepOut:
    rc, out = run(["cargo", "test", "--release"], ctx, cwd=BENCH, timeout=1800)
    passed = sum(int(n) for n in re.findall(r"test result: \w+\. (\d+) passed", out))
    failed = sum(int(n) for n in re.findall(r"(\d+) failed", out))
    v = [] if rc == 0 else [f"cargo test rc={rc}: {tail(out, 8)}"]
    if passed < 19:
        v.append(f"nur {passed} Tests bestanden (erwartet ≥ 19)")
    return ("PASS" if rc == 0 and passed >= 19 else "FAIL"), f"{passed} bestanden, {failed} fehlgeschlagen", v


def s07_bridge_tests(ctx: Ctx) -> StepOut:
    rc, out = run([sys.executable, "-I", "-m", "unittest", "discover", "-s", str(BRIDGE / "tests")], ctx, cwd=REPO,
                  timeout=600)
    ran = re.search(r"Ran (\d+) test", out)
    skipped = re.search(r"skipped=(\d+)", out)
    v = [] if rc == 0 else [f"unittest: {tail(out, 8)}"]
    if skipped:
        v.append(f"{skipped.group(1)} Ende-zu-Ende-Tests übersprungen (NEXUS_FS_JS / ec2-mcp fehlen?)")
    return ("PASS" if rc == 0 and not skipped else "WARN" if rc == 0 else "FAIL"), \
        f"Ran {ran.group(1) if ran else '?'}, rc={rc}", v


def s08_bench(ctx: Ctx) -> StepOut:
    if "ec2-bench" not in ctx.bins:
        return "SKIP", "ec2-bench fehlt (S05)", ["S05 zuerst beheben"]
    out_dir = REPO / "reports" / "selfcheck"
    out_dir.mkdir(parents=True, exist_ok=True)
    py = f'stdio:"{sys.executable}" -I "{BENCH / "python" / "ec2_mcp_ref.py"}"'
    rust = f'stdio:"{ctx.bins["ec2-mcp"]}"'
    rc, out = run([ctx.bins["ec2-bench"], "--iters", "300", "--target", "inproc", "--target", "jsonrpc",
                   "--target", rust, "--target", py, "--json-out", str(out_dir / f"bench_{host()}.json")],
                  ctx, cwd=BENCH, timeout=900)
    (out_dir / f"bench_{host()}.md").write_text(out, encoding="utf-8")
    m = re.search(r"\*\*Summe:\*\* (\d+) Läufe, (\d+) FAIL", out)
    cold_sec = out.split("## 3", 1)[-1].split("## 4", 1)[0]
    cold = re.findall(r"^\| stdio: .*\| ([\d.]+) \|$", cold_sec, re.MULTILINE)
    detail = f"{m.group(1)} Läufe, {m.group(2)} FAIL; Kaltstart Rust/Python [ms]: {cold}" if m else tail(out)
    v = [] if rc == 0 else [f"ec2-bench rc={rc}: siehe reports/selfcheck/bench_{host()}.md"]
    return ("PASS" if rc == 0 else "FAIL"), detail, v


def s09_ec2_handshake(ctx: Ctx) -> StepOut:
    b = ec2_bin(ctx)
    if b is None:
        return "FAIL", "ec2-mcp nicht gefunden", ["NEXUS_EC2_MCP setzen / S05"]
    srv = nb.McpServer("ec2", str(b), [], None, True)
    try:
        srv.start()
        names = [t["name"] for t in srv.tools]
        err, text = srv.call("ec2_shear_resistance_no_reinf",
                             {"tau_Rd_MPa": 0.24, "k_factor": 2.0, "rho_1": 0.0041, "b_w_mm": 1000, "d_mm": 144})
    finally:
        srv.stop()
    ok = len(names) == 5 and not err and '"V_Rd1_kN":94.27968' in text.replace(" ", "")
    v = [] if ok else [f"ec2-Handshake: tools={names}, Antwort={text[:200]}"]
    return ("PASS" if ok else "FAIL"), f"{len(names)} Tools (readOnly), V_Rd1 = 94.27968 kN/m: {ok}", v


def s10_fs_handshake(ctx: Ctx) -> StepOut:
    js = fs_js_path(ctx)
    if js is None or ctx.drive_root is None:
        return "SKIP", "Filesystem-Server oder Drive-Root fehlt", ["S03/S04 zuerst beheben"]
    srv = nb.McpServer("drive", "node", [str(js), str(ctx.drive_root)], None, True)
    try:
        srv.start()
        names = {t["name"] for t in srv.tools}
        err_in, listing = srv.call("list_directory", {"path": str(ctx.drive_root)})
        err_out, denied = srv.call("read_text_file", {"path": str(REPO / "README.md")})
    finally:
        srv.stop()
    write_hidden = not (names & {"write_file", "edit_file", "move_file", "create_directory"})
    ok = len(names) == 10 and write_hidden and not err_in and err_out
    v = [] if ok else [f"FS: tools={sorted(names)}, list_err={err_in}, außerhalb_abgewiesen={err_out}: {denied[:150]}"]
    detail = f"{len(names)} Lese-Tools, Schreib-Tools ausgeblendet: {write_hidden}, " \
             f"Scoping (Repo-README außerhalb) abgewiesen: {err_out}, Einträge: {listing.count(chr(10)) + 1}"
    return ("PASS" if ok else "FAIL"), detail + (" [MOCK]" if ctx.drive_is_mock else ""), v


def s11_deepseek_config(ctx: Ctx) -> StepOut:
    extra = {"NEXUS_DRIVE_ROOT": str(ctx.drive_root or ""), "DEEPSEEK_MODEL": ctx.env.get("DEEPSEEK_MODEL", "dummy"),
             "DEEPSEEK_API_KEY": ctx.env.get("DEEPSEEK_API_KEY", "dummy")}
    v = [] if "DEEPSEEK_API_KEY" in ctx.env else ["DEEPSEEK_* nicht gesetzt → für --list-tools Dummy-Werte verwendet"]
    rc, out = run([sys.executable, "-I", str(BRIDGE / "nexus_mcp_bridge.py"), "--config", str(BRIDGE / ".deepseek-code.json"),
                   "--list-tools"], ctx, cwd=BRIDGE, timeout=300, extra_env=extra)
    try:
        tools = json.loads(out[out.index("{"):])
        detail = f"drive: {len(tools.get('drive', []))} Tools, ec2: {len(tools.get('ec2', []))} Tools"
        ok = rc == 0 and len(tools.get("drive", [])) == 10 and len(tools.get("ec2", [])) == 5
    except ValueError:
        detail, ok = tail(out), False
    if not ok:
        v.append(f".deepseek-code.json (npx-Start): rc={rc} {detail}")
    return ("PASS" if ok else "FAIL"), detail, v


def pipeline_run(ctx: Ctx, yaml: str, inputs: Path | None,
                 extra: dict[str, str] | None = None) -> tuple[int, dict[str, Any]]:
    cmd = [ctx.bins["ec2-pipeline"], str(BENCH / "pipelines" / yaml)] + (["--inputs", str(inputs)] if inputs else [])
    rc, out = run(cmd, ctx, cwd=BENCH, timeout=300, extra_env=extra)
    try:
        return rc, json.loads(out[out.index("{"):out.rindex("}") + 1])
    except ValueError:
        return rc, {"_raw": tail(out)}


def step_out(r: dict[str, Any], sid: str) -> Any:
    return next((s["output"] for s in r.get("steps", []) if s["id"] == sid), None)


def s12_pipelines_local(ctx: Ctx) -> StepOut:
    if "ec2-pipeline" not in ctx.bins:
        return "SKIP", "ec2-pipeline fehlt", ["S05 zuerst beheben"]
    v, parts, fail = [], [], False
    for key in ("bestellschein", "rev1_lV440", "missing_tK"):
        _, r = pipeline_run(ctx, "hbv_typ01.yaml", BENCH / "inputs" / f"hbv_typ01_{key}.json")
        ref, gates, tcc = REF[key], step_out(r, "gates") or {}, step_out(r, "tcc") or {}
        if "gate" in ref and not str(gates.get("text", "")).startswith(ref["gate"]):
            fail = True
            v.append(f"{key}: Gate erwartet {ref['gate']}, erhalten {gates.get('text')}")
        if "w_inst_mm" in ref:
            dw = abs(tcc.get("discrete", {}).get("w_inst_mm", float("nan")) - ref["w_inst_mm"])
            fail |= not dw < 1e-9
            parts.append(f"rev1 w_inst Δ={dw:.1e} mm")
        if r.get("result_hash") != ref["hash"]:
            v.append(f"{key}: result_hash {r.get('result_hash')} ≠ Linux {ref['hash']} → libm/Plattform prüfen")
    _, slab = pipeline_run(ctx, "ec2_slab_check.yaml", None)
    if slab.get("result_hash") != REF["slab"]["hash"]:
        v.append(f"slab: result_hash {slab.get('result_hash')} ≠ Linux {REF['slab']['hash']}")
    parts.append(f"Hash-Abweichungen: {sum('result_hash' in x for x in v)}/4")
    return ("FAIL" if fail else "WARN" if v else "PASS"), "; ".join(parts), v


def s13_pipeline_drive(ctx: Ctx) -> StepOut:
    if "ec2-pipeline" not in ctx.bins or fs_js_path(ctx) is None or ctx.drive_root is None:
        return "SKIP", "Voraussetzungen fehlen (S03–S05)", ["S03–S05 zuerst beheben"]
    v: list[str] = []
    root, src = ctx.drive_root, ctx.drive_root / "HBV" / "bestellschein_hbv_typ01.json"
    if not src.is_file():
        root = ctx.work / "drive_copy" / "Meine Ablage" / "_INDEX"
        (root / "HBV").mkdir(parents=True, exist_ok=True)
        src = root / "HBV" / "bestellschein_hbv_typ01.json"
        shutil.copy(BENCH / "inputs" / "hbv_typ01_rev1_lV440.json", src)
        v.append("Kein HBV/bestellschein_hbv_typ01.json auf dem Drive → Test mit Kopie im Temp-Ordner (Drive unverändert)")
    req = ctx.work / "drive_request.json"
    req.write_text(json.dumps({"file": str(src)}), encoding="utf-8")
    rc, r = pipeline_run(ctx, "hbv_typ01_from_drive.yaml", req,
                         {"NEXUS_DRIVE_ROOT": str(root), "NEXUS_FS_JS": str(fs_js_path(ctx))})
    kinds = [s.get("kind") for s in r.get("steps", [])]
    ok = kinds[:2] == ["mcp:drive/read_text_file", "mcp:drive/get_file_info"] and step_out(r, "gates") is not None
    if not ok:
        v.append(f"Drive-Pipeline: rc={rc}, Schritte={kinds}, {r.get('_raw', '')}")
    tcc = step_out(r, "tcc") or {}
    return ("PASS" if ok else "FAIL"), f"Schritte: {kinds}; Status Rechenkern: {tcc.get('status', '—')}", v


def agent_prompt() -> str:
    return ("Rufe genau einmal ec2__ec2_shear_resistance_no_reinf mit tau_Rd_MPa=0.24, k_factor=2.0, rho_1=0.0041, "
            "b_w_mm=1000, d_mm=144 auf. Antworte dann nur: V_Rd1 = <Wert> kN/m (Wert aus dem Tool, 2 Nachkommastellen).")


def live_agent(ctx: Ctx, llm_cfg: dict[str, Any]) -> StepOut:
    b = ec2_bin(ctx)
    if b is None:
        return "SKIP", "ec2-mcp fehlt", ["S05 zuerst beheben"]
    srv = nb.McpServer("ec2", str(b), [], None, True)
    log = ctx.work / f"audit_{llm_cfg['provider']}.jsonl"
    try:
        srv.start()
        cfg = {"llm": llm_cfg, "audit_log": str(log),
               "system_prompt_file": str(BRIDGE / "prompts" / "system_nexus_deepseek.md")}
        res = nb.run_agent(agent_prompt(), {"ec2": srv}, nb.http_llm(llm_cfg), cfg)
    finally:
        srv.stop()
    ok = "94.28" in res["answer"].replace(",", ".") and res["number_gate"] == "PASS"
    v = [] if ok else [f"{llm_cfg['provider']}: Antwort/Zahlen-Gate unerwartet: {res}"]
    return ("PASS" if ok else "FAIL"), f"Antwort: {res['answer'][:120]!r}; Gate {res['number_gate']}; Schritte {res['steps']}", v


# Live bestätigt am 2026-12-07: DeepSeek /models → deepseek-flash, deepseek-v4-pro (deepseek-chat entfällt);
# Gemini: gemini-2.5-flash für neue Nutzer gesperrt (404) → gemini-3.5-flash-lite / gemini-3.5-flash.
DEFAULT_MODELS = {"DEEPSEEK_MODEL": "deepseek-flash", "GEMINI_MODEL": "gemini-3.5-flash-lite"}


def model_or_default(ctx: Ctx, var: str) -> tuple[str, list[str]]:
    if ctx.env.get(var):
        return ctx.env[var], []
    return DEFAULT_MODELS[var], [f"{var} nicht gesetzt → Default {DEFAULT_MODELS[var]} (Stand 2026-12-07)"]


def s14_deepseek_live(ctx: Ctx) -> StepOut:
    if not ctx.env.get("DEEPSEEK_API_KEY"):
        return "SKIP", "DEEPSEEK_API_KEY nicht gesetzt", ["Live-Test DeepSeek offen"]
    model, v = model_or_default(ctx, "DEEPSEEK_MODEL")
    st, detail, v2 = live_agent(ctx, {"provider": "deepseek", "model": model, "api_key": ctx.env["DEEPSEEK_API_KEY"],
                                      "base_url": ctx.env.get("DEEPSEEK_BASE_URL", "https://api.deepseek.com"),
                                      "temperature": 0, "max_steps": 4})
    return st, f"[{model}] {detail}", v + v2


def s15_gemini_api_live(ctx: Ctx) -> StepOut:
    if not ctx.env.get("GEMINI_API_KEY"):
        return "SKIP", "GEMINI_API_KEY nicht gesetzt", ["Live-Test Gemini-API (OpenAI-kompatibel) offen"]
    model, v = model_or_default(ctx, "GEMINI_MODEL")
    st, detail, v2 = live_agent(ctx, {"provider": "gemini", "model": model, "api_key": ctx.env["GEMINI_API_KEY"],
                                      "base_url": "https://generativelanguage.googleapis.com/v1beta/openai",
                                      "temperature": 0, "max_steps": 4})
    return st, f"[{model}] {detail}", v + v2


def gemini_list(ctx: Ctx, variant: str) -> dict[str, str]:
    proj = ctx.work / f"gemini_{variant}"
    (proj / ".gemini").mkdir(parents=True, exist_ok=True)
    shutil.copy(BRIDGE / "gemini" / f"settings.{variant}.json", proj / ".gemini" / "settings.json")
    trusted = ctx.work / f"trusted_{variant}.json"
    trusted.write_text(json.dumps({str(proj): "TRUST_FOLDER"}), encoding="utf-8")
    home = ctx.work / f"home_{variant}"
    home.mkdir(exist_ok=True)
    extra = {"GEMINI_CLI_TRUSTED_FOLDERS_PATH": str(trusted), "HOME": str(home), "USERPROFILE": str(home),
             "NEXUS_DRIVE_ROOT": str(ctx.drive_root or ""), "NEXUS_FS_JS": str(fs_js_path(ctx) or "")}
    _, out = run(["gemini", "mcp", "list"], ctx, cwd=proj, timeout=300, extra_env=extra)
    status = {}
    for m in re.finditer(r"^[✓✗○]\s+(\w+):.*-\s+(\w+)\s*$", out, re.MULTILINE):
        status[m.group(1)] = m.group(2)
    return status or {"_raw": tail(out)}


def s16_gemini_cli(ctx: Ctx) -> StepOut:
    if "gemini" not in ctx.bins:
        return "SKIP", "Gemini CLI nicht installiert", ["npm install -g @google/gemini-cli"]
    v, parts, fail = [], [], False
    for variant in ("remote", "docker"):
        st = gemini_list(ctx, variant)
        parts.append(f"{variant}: {st}")
        for srv in ("drive", "ec2"):
            if st.get(srv) != "Connected":
                fail = True
                v.append(f"Gemini {variant}: {srv} = {st.get(srv)} (erwartet Connected)")
        if st.get("github") != "Connected":
            v.append(f"Gemini {variant}: github = {st.get('github')} (PAT gesetzt: {'GITHUB_MCP_PAT' in ctx.env}"
                     f"{', Docker: ' + str('docker' in ctx.bins) if variant == 'docker' else ''})")
    return ("FAIL" if fail else "WARN" if v else "PASS"), "; ".join(parts), v


def http_status(url: str, token: str, data: bytes | None = None, headers: dict[str, str] | None = None) -> tuple[int, str]:
    req = urllib.request.Request(url, data=data, method="POST" if data else "GET",
                                 headers={"Authorization": f"Bearer {token}", "User-Agent": "nexus-selfcheck",
                                          **(headers or {})})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, r.read(400).decode(errors="replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read(300).decode(errors="replace")
    except (urllib.error.URLError, TimeoutError) as e:
        return -1, str(e)


def s17_github(ctx: Ctx) -> StepOut:
    pat = ctx.env.get("GITHUB_MCP_PAT")
    if not pat:
        return "SKIP", "GITHUB_MCP_PAT nicht gesetzt", ["GitHub-MCP-Test offen (fine-grained PAT, nur lesend)"]
    v, parts = [], []
    code, _ = http_status("https://api.github.com/repos/julianzotter/julianzotter", pat)
    parts.append(f"REST repo: {code}")
    params = {"protocolVersion": nb.PROTOCOL_VERSION, "capabilities": {},
              "clientInfo": {"name": "selfcheck", "version": "0"}}
    init = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": params}).encode()
    code2, body = http_status("https://api.githubcopilot.com/mcp/", pat, init,
                              {"Content-Type": "application/json", "Accept": "application/json, text/event-stream"})
    parts.append(f"Remote-MCP initialize: {code2}")
    if code != 200:
        v.append(f"GitHub REST {code}: PAT ohne Zugriff auf julianzotter/julianzotter?")
    if code2 != 200:
        v.append(f"Remote-MCP {code2}: {body[:150]}")
    if "docker" in ctx.bins:
        parts.append(github_docker(ctx, pat, v))
    return ("PASS" if not v else "WARN"), "; ".join(parts), v


def github_docker(ctx: Ctx, pat: str, v: list[str]) -> str:
    srv = nb.McpServer("github", "docker", ["run", "-i", "--rm", "-e", "GITHUB_PERSONAL_ACCESS_TOKEN", "-e",
                                            "GITHUB_READ_ONLY", "-e", "GITHUB_TOOLSETS", "ghcr.io/github/github-mcp-server"],
                       None, False, {"GITHUB_PERSONAL_ACCESS_TOKEN": pat, "GITHUB_READ_ONLY": "1",
                                     "GITHUB_TOOLSETS": "repos,issues,pull_requests"})
    try:
        srv.start()
        rw = [t["name"] for t in srv.tools if not t.get("annotations", {}).get("readOnlyHint")]
        if rw:
            v.append(f"Docker-GitHub-MCP bietet nicht-lesende Tools trotz READ_ONLY: {rw[:5]}")
        return f"Docker-MCP: {len(srv.tools)} Tools, nicht-lesend: {len(rw)}"
    except (nb.BridgeError, OSError) as e:
        v.append(f"Docker-GitHub-MCP startet nicht: {e} (Docker Desktop läuft? Image-Pull erlaubt?)")
        return "Docker-MCP: Fehler"
    finally:
        srv.stop()


STEPS: list[tuple[str, str, Callable[[Ctx], StepOut]]] = [
    ("S01", "Werkzeuge & Versionen", s01_tools), ("S02", "Umgebungsvariablen", s02_env),
    ("S03", "Google-Drive-Mount", s03_drive), ("S04", "Filesystem-MCP-Server", s04_fs_server),
    ("S05", "Rust-Build (ec2-mcp, ec2-pipeline, ec2-bench)", s05_build), ("S06", "cargo test", s06_cargo_test),
    ("S07", "Bridge-Tests (Python)", s07_bridge_tests), ("S08", "ec2-bench (Rust vs. Python, Latenz)", s08_bench),
    ("S09", "MCP-Handshake ec2", s09_ec2_handshake), ("S10", "MCP-Handshake drive + Scoping", s10_fs_handshake),
    ("S11", ".deepseek-code.json (--list-tools)", s11_deepseek_config),
    ("S12", "Pipelines lokal + Referenz-Hashes", s12_pipelines_local), ("S13", "Pipeline vom Drive", s13_pipeline_drive),
    ("S14", "DeepSeek live (Bridge)", s14_deepseek_live), ("S15", "Gemini-API live (Bridge)", s15_gemini_api_live),
    ("S16", "Gemini CLI: gemini mcp list", s16_gemini_cli), ("S17", "GitHub: REST, Remote-MCP, Docker-MCP", s17_github),
]


# --------------------------------------------------------------------------------------------
# Ablauf + Bericht
# --------------------------------------------------------------------------------------------

def host() -> str:
    return re.sub(r"[^A-Za-z0-9_-]", "_", platform.node() or "host")


def execute(ctx: Ctx, only: set[str] | None) -> None:
    for sid, title, fn in STEPS:
        if only and sid not in only:
            continue
        t0 = dt.datetime.now()
        print(f"[{sid}] {title} …", flush=True)
        try:
            status, detail, verm = fn(ctx)
        except Exception as e:  # noqa: BLE001 – Selbsttest darf nie abbrechen
            status, detail = "FAIL", f"Ausnahme: {type(e).__name__}: {e}"
            verm = [f"Unerwartete Ausnahme: {traceback.format_exc(limit=3)[-400:]}"]
        secs = (dt.datetime.now() - t0).total_seconds()
        ctx.results.append(Result(sid, title, status, detail, verm, round(secs, 1)))
        print(f"      → {status} ({secs:.1f} s) {detail[:140]}", flush=True)


def report(ctx: Ctx) -> Path:
    out_dir = REPO / "reports" / "selfcheck"
    out_dir.mkdir(parents=True, exist_ok=True)
    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    md = out_dir / f"selfcheck_{host()}_{stamp}.md"
    counts = {s: sum(r.status == s for r in ctx.results) for s in ("PASS", "WARN", "FAIL", "SKIP")}
    head = [f"# NEXUS Selbsttest – {platform.node()} – {dt.datetime.now():%Y-%m-%d %H:%M}", "",
            f"System: {platform.platform()} · Python {platform.python_version()} · Repo {REPO}", "",
            "**Ergebnis:** " + " · ".join(f"{k} {v}" for k, v in counts.items()), "",
            "| Schritt | Prüfung | Status | Dauer [s] | Detail |", "|---|---|:-:|---:|---|"]
    rows = [f"| {r.sid} | {r.title} | {r.status} | {r.seconds} | {r.detail.replace('|', '/')} |" for r in ctx.results]
    verm, n = ["", "## Vermerke (zur späteren Auswertung)", ""], 0
    for r in ctx.results:
        for x in r.vermerke:
            n += 1
            verm.append(f"- **V-{n:02d}** [{r.sid}, {r.status}] {x}")
    md.write_text("\n".join(head + rows + verm) + "\n", encoding="utf-8")
    md.with_suffix(".json").write_text(json.dumps([asdict(r) for r in ctx.results], ensure_ascii=False, indent=2),
                                       encoding="utf-8")
    return md


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--no-install", action="store_true")
    ap.add_argument("--skip-build", action="store_true")
    ap.add_argument("--only", default="", help="z. B. S05,S12")
    args = ap.parse_args()
    with tempfile.TemporaryDirectory(prefix="nexus_selfcheck_") as tmp:
        ctx = Ctx(args, Path(tmp), dict(os.environ))
        execute(ctx, {s.strip().upper() for s in args.only.split(",") if s.strip()} or None)
        md = report(ctx)
    print(f"\nBericht: {md}")
    return 1 if any(r.status == "FAIL" for r in ctx.results) else 0


if __name__ == "__main__":
    sys.exit(main())
