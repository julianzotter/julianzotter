#!/usr/bin/env python3
"""Python-Referenz-MCP-Server (nur stdlib) mit denselben EC2-Tools wie der Rust-Server.

Zweck: Vergleich Rust vs. Python (Latenz, Kaltstart) und Kreuzvalidierung der Ergebnisse.
Transport: MCP stdio, newline-delimited JSON-RPC 2.0. Start: python3 -I ec2_mcp_ref.py
Einheiten: kN, kNm, mm, MPa (wie Rust-Server, siehe src/ec2.rs).
"""
from __future__ import annotations

import json
import math
import sys
from typing import Any, Callable

PROTOCOL_VERSION = "2025-06-18"
Args = dict[str, Any]


class InputError(ValueError):
    """Unzulässige Eingabe -> fail-closed (isError)."""


def _get(a: Args, spec: dict[str, float | None]) -> dict[str, float]:
    """Liest Parameter; None = Pflicht. Unbekannte Schlüssel -> Fehler (wie serde deny_unknown_fields)."""
    unknown = set(a) - set(spec)
    if unknown:
        raise InputError(f"InvalidParams: unknown field(s) {sorted(unknown)}")
    out: dict[str, float] = {}
    for k, default in spec.items():
        if k not in a and default is None:
            raise InputError(f"InvalidParams: missing field `{k}`")
        out[k] = a.get(k, default)  # type: ignore[assignment]
    return out


def _pos(**kw: float) -> None:
    for n, v in kw.items():
        if not (isinstance(v, (int, float)) and math.isfinite(v) and v > 0):
            raise InputError(f"InputError: {n} muss endlich und > 0 sein (ist {v})")


def fctm(f_ck: float) -> float:
    """EN 1992-1-1 Tab. 3.1."""
    return 0.30 * f_ck ** (2.0 / 3.0) if f_ck <= 50 else 2.12 * math.log(1 + (f_ck + 8) / 10)


def flexure(a: Args) -> Args:
    """K-Verfahren, §6.1; As,min §9.2.1.1(1)."""
    p = _get(a, {"M_Ed_kNm": None, "b_mm": None, "d_mm": None, "f_ck_MPa": None,
                 "f_yk_MPa": None, "gamma_s": 1.15, "K_prime": 0.168})
    _pos(**p)
    m = p["M_Ed_kNm"] * 1e6                                   # kNm -> N·mm
    b, d, fck = p["b_mm"], p["d_mm"], p["f_ck_MPa"]
    k = m / (b * d * d * fck)
    fyd = p["f_yk_MPa"] / p["gamma_s"]
    as_min = max(0.26 * fctm(fck) / p["f_yk_MPa"] * b * d, 0.0013 * b * d)
    base = {"K": k, "K_prime": p["K_prime"], "f_yd_MPa": fyd, "As_min_mm2": as_min}
    if k > p["K_prime"]:
        return {**base, "z_mm": None, "z_capped_095d": False, "As_req_mm2": None,
                "equilibrium_residual_kNm": None, "status": "COMPRESSION_REINF_REQUIRED"}
    z_raw = d / 2 * (1 + math.sqrt(1 - 3.53 * k))
    z = min(z_raw, 0.95 * d)
    as_req = m / (fyd * z)
    return {**base, "z_mm": z, "z_capped_095d": z_raw > 0.95 * d, "As_req_mm2": as_req,
            "equilibrium_residual_kNm": as_req * fyd * z / 1e6 - p["M_Ed_kNm"], "status": "PASS"}


def shear_en(a: Args) -> Args:
    """§6.2.2(1) Gl. 6.2a/b, empfohlene Werte."""
    p = _get(a, {"f_ck_MPa": None, "d_mm": None, "b_w_mm": None, "rho_l": None,
                 "gamma_c": 1.5, "sigma_cp_MPa": 0.0, "V_Ed_kN": float("nan")})
    _pos(f_ck_MPa=p["f_ck_MPa"], d_mm=p["d_mm"], b_w_mm=p["b_w_mm"], gamma_c=p["gamma_c"])
    fck, d = p["f_ck_MPa"], p["d_mm"]
    c_rdc = 0.18 / p["gamma_c"]
    k = min(1 + math.sqrt(200 / d), 2.0)
    rho = min(p["rho_l"], 0.02)
    s_cp = min(p["sigma_cp_MPa"], 0.2 * fck / p["gamma_c"])
    v_c = c_rdc * k * math.cbrt(100 * rho * fck) + 0.15 * s_cp
    v_min = 0.035 * k ** 1.5 * math.sqrt(fck)
    v_rdc = max(v_c, v_min + 0.15 * s_cp)
    V = v_rdc * p["b_w_mm"] * d / 1e3                         # N -> kN
    ved = p["V_Ed_kN"]
    util = None if math.isnan(ved) else ved / V
    status = "RESISTANCE_ONLY" if util is None else ("PASS" if util <= 1 else "FAIL")
    return {"C_Rd_c": c_rdc, "k": k, "rho_l_used": rho, "v_min_MPa": v_min, "v_Rd_c_MPa": v_rdc,
            "V_Rd_c_kN": V, "utilization": util, "status": status}


def shear_env(a: Args) -> Args:
    """LEGACY ENV 1992-1-1:1991 §4.3.2.3."""
    p = _get(a, {"tau_Rd_MPa": None, "k_factor": None, "rho_1": None, "b_w_mm": None,
                 "d_mm": None, "sigma_cp_MPa": 0.0})
    _pos(tau_Rd_MPa=p["tau_Rd_MPa"], k_factor=p["k_factor"], b_w_mm=p["b_w_mm"], d_mm=p["d_mm"])
    v = p["tau_Rd_MPa"] * p["k_factor"] * (1.2 + 40 * min(p["rho_1"], 0.02)) + 0.15 * p["sigma_cp_MPa"]
    return {"v_Rd1_MPa": v, "V_Rd1_kN": v * p["b_w_mm"] * p["d_mm"] / 1e3,
            "norm_basis": "ENV 1992-1-1:1991 §4.3.2.3 (LEGACY)"}


def punching(a: Args) -> Args:
    """§6.4.5(3) Gl. 6.53; v_Rd,max = c·ν·fcd."""
    p = _get(a, {"V_Ed_kN": None, "beta": None, "u_0_mm": None, "d_mm": None, "f_ck_MPa": None,
                 "gamma_c": 1.5, "alpha_cc": 1.0, "c_vrdmax": 0.4, "nu_factor": 0.0})
    nu_in = p.pop("nu_factor")
    _pos(**p)
    if p["beta"] < 1.0:
        raise InputError(f"InputError: beta muss >= 1.0 sein (ist {p['beta']})")
    nu = nu_in if nu_in else 0.6 * (1 - p["f_ck_MPa"] / 250)
    fcd = p["alpha_cc"] * p["f_ck_MPa"] / p["gamma_c"]
    v_ed = p["beta"] * p["V_Ed_kN"] * 1e3 / (p["u_0_mm"] * p["d_mm"])
    v_max = p["c_vrdmax"] * nu * fcd
    eta = v_ed / v_max
    return {"nu": nu, "f_cd_MPa": fcd, "v_Ed_MPa": v_ed, "v_Rd_max_MPa": v_max,
            "utilization": eta, "status": "PASS" if eta <= 1 else "FAIL"}


TOOLS: dict[str, Callable[[Args], Args]] = {
    "ec2_flexure_singly_reinforced": flexure,
    "ec2_shear_vrdc_en": shear_en,
    "ec2_shear_resistance_no_reinf": shear_env,
    "ec2_punching_shear_column_face": punching,
}


def tools_call(params: Args) -> Args:
    fn = TOOLS.get(params.get("name", ""))
    try:
        if fn is None:
            raise InputError(f"UnknownTool: {params.get('name')}")
        out = fn(params.get("arguments") or {})
        return {"content": [{"type": "text", "text": json.dumps(out)}],
                "structuredContent": out, "isError": False}
    except (InputError, TypeError) as e:
        return {"content": [{"type": "text", "text": str(e)}], "isError": True}


def handle(req: Args) -> Args | None:
    if "id" not in req:
        return None  # Notification
    method = req.get("method")
    if method == "initialize":
        res: Args = {"protocolVersion": PROTOCOL_VERSION, "capabilities": {"tools": {}},
                     "serverInfo": {"name": "ec2-mcp-py", "version": "0.1.0"}}
    elif method == "tools/list":
        res = {"tools": [{"name": n, "inputSchema": {"type": "object"}} for n in TOOLS]}
    elif method == "tools/call":
        res = tools_call(req.get("params") or {})
    elif method == "ping":
        res = {}
    else:
        return {"jsonrpc": "2.0", "id": req["id"], "error": {"code": -32601, "message": "Method not found"}}
    return {"jsonrpc": "2.0", "id": req["id"], "result": res}


def main() -> None:
    for line in sys.stdin:
        if not line.strip():
            continue
        resp = handle(json.loads(line))
        if resp is not None:
            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
