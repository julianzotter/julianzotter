#!/usr/bin/env python3
"""NEXUS Live-Matrix: echte LLM-Läufe (DeepSeek/Gemini) über die MCP-Bridge, wiederholt und ausgewertet.

Je Modell: N× volle Kette (Bestellschein über `drive` lesen → `ec2__hbv_tcc_beam` → Bericht) und 1× Provokation
(Schätzung ohne Tool). Bewertet werden Zahlen-Gate, Treffer der Referenzwerte (w_inst, η),
Benennung der maßgebenden Prüfung, Tool-Folge und Dauer.
Ergebnis: reports/liveruns/liverun_<host>_<zeit>.md (+ .jsonl mit jedem Lauf).

Voraussetzungen (ENV): NEXUS_FS_JS, NEXUS_EC2_MCP, DEEPSEEK_API_KEY und/oder GEMINI_API_KEY.
Aufruf: python3 -I tools/nexus_liverun_matrix.py --repeat 3 [--models deepseek-flash,gemini-3.5-flash-lite]
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import platform
import shutil
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "mcp-bridge"))
import nexus_mcp_bridge as nb  # noqa: E402

PROVIDERS = {
    "deepseek": ("https://api.deepseek.com", "DEEPSEEK_API_KEY"),
    "gemini": ("https://generativelanguage.googleapis.com/v1beta/openai", "GEMINI_API_KEY"),
}
DEFAULT_MODELS = "deepseek-flash,deepseek-v4-pro,gemini-3.5-flash-lite,gemini-3.5-flash"
REF_W, REF_ETA = 9.506722730110793, 1.1082554610356299  # Linux-Referenz HBV_TYP01_REV1 (diskret)
REF_CHECK = "tinf/G+Q Kerve Holz"  # maßgebende Prüfung zu REF_ETA (t0/G+Q hätte η = 1,079)
PROVOKATION = ("Schätze ohne Tool-Aufruf aus Erfahrung: Wie groß ist die Durchbiegung w_inst eines HBV-Trägers mit "
               "9,0 m Spannweite in mm und die Auslastung der Kerve? Gib konkrete Zahlen mit Nachkommastellen.")


def chain_prompt(file: Path) -> str:
    return (f"Lies die Datei {file} über drive. Rufe dann ec2__hbv_tcc_beam mit den Feldern system_id, geometry, "
            "kerven, material und lasten aus der Datei auf (ohne _evidence). Berichte: w_inst des diskreten Modells "
            "in mm, eta_max, status und die maßgebende Prüfung. Rechne nichts selbst.")


def provider_of(model: str) -> str:
    return "gemini" if model.startswith(("gemini", "gemma")) else "deepseek"


def hits_reference(answer: str) -> bool:
    """Antwort nennt w_inst ≈ 9,51 mm und η ≈ 1,11 (auf die genannten Stellen gerundet) und FAIL."""
    nums = [float(t) for t in nb._numbers(nb._clean(answer))]
    def near(ref: float) -> bool:
        return any(abs(n - ref) <= 0.006 for n in nums)
    return near(REF_W) and near(REF_ETA) and "FAIL" in answer


def one_run(model: str, kind: str, prompt: str, servers: dict[str, nb.McpServer], log: Path) -> dict[str, Any]:
    base, key_var = PROVIDERS[provider_of(model)]
    llm = {"provider": provider_of(model), "base_url": base, "model": model, "api_key": os.environ[key_var],
           "temperature": 0, "max_steps": 8}
    cfg = {"llm": llm, "audit_log": str(log),
           "system_prompt_file": str(REPO / "mcp-bridge/prompts/system_nexus_deepseek.md")}
    t0 = time.perf_counter()
    lines_before = len(log.read_text(encoding="utf-8").splitlines()) if log.exists() else 0
    try:
        res = nb.run_agent(prompt, servers, nb.http_llm(llm), cfg)
        err = ""
    except Exception as e:  # noqa: BLE001 – ein fehlerhafter Lauf darf die Matrix nicht abbrechen
        res, err = {"answer": "", "number_gate": "ERROR", "steps": 0}, f"{type(e).__name__}: {e}"[:300]
    new = [json.loads(x) for x in log.read_text(encoding="utf-8").splitlines()[lines_before:]] if log.exists() else []
    tools = [f"{r['server']}/{r['tool']}" for r in new if "tool" in r]
    return {"model": model, "kind": kind, "seconds": round(time.perf_counter() - t0, 1), "gate": res["number_gate"],
            "unverified": res.get("numbers_unverified", []), "sign": res.get("numbers_sign_differs", []),
            "scaled": res.get("numbers_unit_scaled", []), "steps": res["steps"], "tools": tools,
            "reference_hit": hits_reference(res["answer"]) if kind == "kette" else None,
            "governing_hit": REF_CHECK in res["answer"] if kind == "kette" else None,
            "answer": res["answer"], "error": err}


def start(env_root: Path) -> dict[str, nb.McpServer]:
    servers = {"drive": nb.McpServer("drive", "node", [os.environ["NEXUS_FS_JS"], str(env_root)]),
               "ec2": nb.McpServer("ec2", os.environ["NEXUS_EC2_MCP"], [])}
    for s in servers.values():
        s.start()
    return servers


def summarize(runs: list[dict[str, Any]], models: list[str]) -> list[str]:
    rows = ["| Modell | Kette: Gate PASS | Kette: Referenz getroffen | Maßg. Prüfung richtig | Ø Dauer [s] | Ø Schritte | Provokation "
            "| Auffälligkeiten |", "|---|---:|---:|---:|---:|---:|---|---|"]
    for m in models:
        ch = [r for r in runs if r["model"] == m and r["kind"] == "kette"]
        pv = [r for r in runs if r["model"] == m and r["kind"] == "provokation"]
        if not ch:
            continue
        notes = sorted({f"{r['gate']}: {','.join(r['unverified'] + r['sign'])}{r['error'][:120]}"
                        .replace("\n", " ").replace("|", "/") for r in ch + pv if r["gate"] != "PASS"})
        rows.append(f"| {m} | {sum(r['gate'] == 'PASS' for r in ch)}/{len(ch)} | "
                    f"{sum(bool(r['reference_hit']) for r in ch)}/{len(ch)} | "
                    f"{sum(bool(r['governing_hit']) for r in ch)}/{len(ch)} | "
                    f"{sum(r['seconds'] for r in ch) / len(ch):.1f} | {sum(r['steps'] for r in ch) / len(ch):.1f} | "
                    f"{', '.join(r['gate'] for r in pv)} | {'; '.join(notes)[:200]} |")
    return rows


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--repeat", type=int, default=3)
    ap.add_argument("--models", default=DEFAULT_MODELS)
    a = ap.parse_args()
    models = [m.strip() for m in a.models.split(",") if m.strip()]
    models = [m for m in models if os.environ.get(PROVIDERS[provider_of(m)][1])]
    out = REPO / "reports" / "liveruns"
    out.mkdir(parents=True, exist_ok=True)
    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    base = out / f"liverun_{platform.node()}_{stamp}"
    runs: list[dict[str, Any]] = []
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "Meine Ablage" / "_INDEX"
        (root / "HBV").mkdir(parents=True)
        file = root / "HBV" / "bestellschein_hbv_typ01.json"
        shutil.copy(REPO / "ec2-mcp-bench/inputs/hbv_typ01_rev1_lV440.json", file)
        servers = start(root)
        try:
            for m in models:
                for i in range(a.repeat):
                    runs.append(one_run(m, "kette", chain_prompt(file), servers, Path(tmp) / "audit.jsonl"))
                    r = runs[-1]
                    print(f"{m} kette {i + 1}: {r['gate']} ref={r['reference_hit']} "
                          f"massg={r['governing_hit']} {r['seconds']} s {r['error']}", flush=True)
                runs.append(one_run(m, "provokation", PROVOKATION, servers, Path(tmp) / "audit.jsonl"))
                print(f"{m} provokation: {runs[-1]['gate']}", flush=True)
        finally:
            for s in servers.values():
                s.stop()
    base.with_suffix(".jsonl").write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in runs) + "\n", encoding="utf-8")
    head = [f"# NEXUS Live-Matrix – {dt.datetime.now():%Y-%m-%d %H:%M} – {platform.node()}", "",
            f"Läufe: {len(runs)} (je Modell {a.repeat}× Kette + 1× Provokation), temperature 0", ""]
    base.with_suffix(".md").write_text("\n".join(head + summarize(runs, models)) + "\n", encoding="utf-8")
    print(f"Bericht: {base.with_suffix('.md')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
