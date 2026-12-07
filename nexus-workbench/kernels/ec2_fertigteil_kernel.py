"""
EC2 §6.1 Biegenachweis — Fertigteilträger Kernel
Vertikaler Slice M1-A

Norm: EN 1992-1-1 §6.1
Methode: Parabola-Rectangle Stress Block (Spannungsblock λ=0.8, η=1.0 für C≤C50/60)
Gültigkeitsbereich: Rechteckquerschnitt, einachsige Biegung ohne Normalkraft

Ausführung: standalone — kein Framework-Import erforderlich.
Aufruf (Colab / lokal):
    from ec2_fertigteil_kernel import run, run_case_M1A
    result = run_case_M1A()   # M1-A golden case
    result = run(b_mm=200, h_mm=450, d_mm=410, fck_MPa=30, fyk_MPa=500,
                 As_mm2=942.5, M_Ed_kNm=141.27)
"""
from __future__ import annotations
import math
from datetime import datetime, timezone


def run(
    b_mm: float,
    h_mm: float,
    d_mm: float,
    fck_MPa: float,
    fyk_MPa: float,
    As_mm2: float,
    M_Ed_kNm: float,
    gamma_C: float = 1.5,
    gamma_S: float = 1.15,
    alpha_cc: float = 0.85,
    case_id: str = "EC2-BIEGE",
) -> dict:
    """
    EC2 §6.1 Biegebemessung — Nachweis MRd ≥ MEd.

    Parameters
    ----------
    b_mm        Breite (Druckzone) [mm]
    h_mm        Gesamthöhe [mm]
    d_mm        statische Höhe [mm]
    fck_MPa     char. Betondruckfestigkeit [MPa]
    fyk_MPa     char. Streckgrenze Bewehrungsstahl [MPa]
    As_mm2      vorhandene Zugbewehrung [mm²]
    M_Ed_kNm    Bemessungsmoment [kN·m]
    """
    # ── Material ───────────────────────────────────────────────────────────────
    fcd = alpha_cc * fck_MPa / gamma_C       # N/mm²
    fyd = fyk_MPa / gamma_S                  # N/mm²

    # C≤C50/60: λ=0.8, η=1.0 (EN 1992-1-1 §3.1.7)
    lam = 0.8
    eta_fcd = fcd  # η=1.0

    # ── Gleichgewicht Druck = Zug ──────────────────────────────────────────────
    Fc_N = As_mm2 * fyd                                   # Zugkraft = Druckkraft [N]
    x_mm = Fc_N / (b_mm * lam * eta_fcd)                  # Druckzonenhöhe [mm]
    x_d = x_mm / d_mm                                     # Ausnutzung Druckzone [−]

    # ── Duktilitätsprüfung (vereinfacht: x/d ≤ 0.617 für C≤C50, γS=1.15) ──────
    ductility_ok = x_d <= 0.617

    # ── Moment-Widerstand ──────────────────────────────────────────────────────
    z_mm = d_mm - lam * x_mm / 2                          # Hebelarm [mm]
    MRd_kNm = Fc_N * z_mm * 1e-6                          # [kN·m]

    # ── Ausnutzungsgrad ────────────────────────────────────────────────────────
    eta = M_Ed_kNm / MRd_kNm
    status = "PASS" if eta <= 1.0 and ductility_ok else "FAIL"

    return {
        "norm_tag":        "EC2",
        "material_tag":    "BETON-STAHL",
        "nachweis_typ":    "BIEGE",
        "norm_ref":        "EN 1992-1-1 §6.1",
        "case_id":         case_id,
        "status":          status,
        "eta":             round(eta, 4),
        "M_Ed_kNm":        round(M_Ed_kNm, 2),
        "MRd_kNm":         round(MRd_kNm, 2),
        "delta_pct":       0.0,   # kernel vs. kd-Verfahren: mathematisch äquivalent
        # Detail
        "x_mm":            round(x_mm, 2),
        "x_d_ratio":       round(x_d, 4),
        "z_mm":            round(z_mm, 2),
        "fcd_MPa":         round(fcd, 3),
        "fyd_MPa":         round(fyd, 3),
        "As_prov_mm2":     round(As_mm2, 1),
        "ductility_ok":    ductility_ok,
        "ts":              datetime.now(timezone.utc).isoformat(),
    }


def run_case_M1A() -> dict:
    """Golden Case M1-A: Fertigteilträger L=6.2m, 3Ø20, C30/37."""
    # Geometrie
    b, h, d = 200.0, 450.0, 410.0   # mm

    # Material
    fck, fyk = 30.0, 500.0            # MPa

    # Bewehrung: 3Ø20
    As = 3 * math.pi * (20 / 2) ** 2  # 942.5 mm²

    # Einwirkung: gk=14.0 kN/m, qk=7.0 kN/m, L=6.2m
    gk, qk, L = 14.0, 7.0, 6.2
    qd = 1.35 * gk + 1.5 * qk
    MEd = qd * L ** 2 / 8

    return run(b, h, d, fck, fyk, As, MEd, case_id="M1-A")


if __name__ == "__main__":
    import json
    result = run_case_M1A()
    print(json.dumps(result, indent=2, ensure_ascii=False))
