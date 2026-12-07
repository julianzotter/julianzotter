"""
EC2 §6.2 Schubnachweis — Fertigteilträger Kernel
Vertikaler Slice M1-B

Norm: EN 1992-1-1 §6.2.2 (ohne Schubbewehrung) + §6.2.3 (mit Schubbewehrung)
Methode: Fachwerkmodell mit geneigten Druckstreben (cot θ = 2.5)
Gültigkeitsbereich: Querkraftnachweis Rechteckbalken, keine Auflagerung/Vorspannung

Ausführung: standalone — kein Framework-Import erforderlich.
Aufruf (Colab / lokal):
    from ec2_fertigteil_kernel_B import run, run_case_M1B
    result = run_case_M1B()   # M1-B golden case
"""
from __future__ import annotations
import math
from datetime import datetime, timezone


def run(
    b_mm: float,
    d_mm: float,
    fck_MPa: float,
    fyk_MPa: float,
    As_long_mm2: float,
    V_Ed_kN: float,
    Asw_mm2_per_stirrup: float,
    n_legs: int,
    s_mm: float,
    cot_theta: float = 2.5,
    gamma_C: float = 1.5,
    gamma_S: float = 1.15,
    alpha_cc: float = 0.85,
    case_id: str = "EC2-SCHUB",
) -> dict:
    """
    EC2 §6.2 Schubnachweis.

    Parameters
    ----------
    b_mm                Stegbreite [mm]
    d_mm                statische Höhe [mm]
    fck_MPa             char. Betondruckfestigkeit [MPa]
    fyk_MPa             char. Streckgrenze [MPa]
    As_long_mm2         Längsbewehrung (für ρl) [mm²]
    V_Ed_kN             Bemessungsquerkraft am Auflager [kN]
    Asw_mm2_per_stirrup Querschnitt eines Bügelschenkels [mm²]
    n_legs              Anzahl Bügelschenkel je Schnitt
    s_mm                Bügelabstand [mm]
    cot_theta           Druckstrebenneigung (1.0 ≤ cot θ ≤ 2.5)
    """
    # ── Material ───────────────────────────────────────────────────────────────
    fcd = alpha_cc * fck_MPa / gamma_C       # N/mm²
    fyd = fyk_MPa / gamma_S                  # N/mm²
    fywd = fyd                               # Bügelstahl = B500B

    # ── §6.2.2 Querkrafttragfähigkeit ohne Schubbewehrung ─────────────────────
    rho_l = min(As_long_mm2 / (b_mm * d_mm), 0.02)
    k = min(1 + math.sqrt(200 / d_mm), 2.0)
    CRdc = 0.18 / gamma_C

    VRdc_N = (CRdc * k * (100 * rho_l * fck_MPa) ** (1/3)) * b_mm * d_mm
    # Minimum (§6.2.2 (1)):
    v_min = 0.035 * k ** 1.5 * fck_MPa ** 0.5
    VRdc_min_N = v_min * b_mm * d_mm
    VRdc_N = max(VRdc_N, VRdc_min_N)
    VRdc_kN = VRdc_N * 1e-3

    V_Ed_N = V_Ed_kN * 1e3
    shear_reinf_required = V_Ed_N > VRdc_N

    if not shear_reinf_required:
        return {
            "norm_tag":               "EC2",
            "material_tag":           "BETON-STAHL",
            "nachweis_typ":           "SCHUB",
            "norm_ref":               "EN 1992-1-1 §6.2.2",
            "case_id":                case_id,
            "status":                 "PASS",
            "eta":                    round(V_Ed_kN / VRdc_kN, 4),
            "V_Ed_kN":                round(V_Ed_kN, 1),
            "VRdc_kN":                round(VRdc_kN, 1),
            "shear_reinf_required":   False,
            "rho_l":                  round(rho_l, 5),
            "k_factor":               round(k, 3),
            "ts":                     datetime.now(timezone.utc).isoformat(),
        }

    # ── §6.2.3 Mit Schubbewehrung ─────────────────────────────────────────────
    z_mm = 0.9 * d_mm                                     # innerer Hebelarm [mm]
    Asw_per_m = n_legs * Asw_mm2_per_stirrup / s_mm       # mm²/mm

    VRds_N = Asw_per_m * z_mm * fywd * cot_theta           # [N]
    VRds_kN = VRds_N * 1e-3

    # §6.2.3(3) Maximale Querkraft (Betondruckstrebenversagen)
    nu_1 = 0.6 * (1 - fck_MPa / 250)
    theta_rad = math.atan(1 / cot_theta)
    VRdmax_N = (1.0 * b_mm * z_mm * nu_1 * fcd /
                (cot_theta + math.tan(theta_rad)))          # αcw=1.0 (kein σcp)
    VRdmax_kN = VRdmax_N * 1e-3

    # Ausnutzungsgrade
    eta_stirrup = V_Ed_kN / VRds_kN
    eta_strut   = V_Ed_kN / VRdmax_kN

    status = "PASS" if (eta_stirrup <= 1.0 and eta_strut <= 1.0) else "FAIL"

    return {
        "norm_tag":               "EC2",
        "material_tag":           "BETON-STAHL",
        "nachweis_typ":           "SCHUB",
        "norm_ref":               "EN 1992-1-1 §6.2.2 + §6.2.3",
        "case_id":                case_id,
        "status":                 status,
        "eta":                    round(max(eta_stirrup, eta_strut), 4),
        "V_Ed_kN":                round(V_Ed_kN, 1),
        "VRdc_kN":                round(VRdc_kN, 1),
        "VRds_kN":                round(VRds_kN, 1),
        "VRdmax_kN":              round(VRdmax_kN, 1),
        "shear_reinf_required":   True,
        "eta_stirrup":            round(eta_stirrup, 4),
        "eta_strut":              round(eta_strut, 4),
        # Detail
        "rho_l":                  round(rho_l, 5),
        "k_factor":               round(k, 3),
        "z_mm":                   round(z_mm, 1),
        "Asw_per_m_mm2":          round(Asw_per_m * 1000, 1),
        "cot_theta":              cot_theta,
        "nu_1":                   round(nu_1, 4),
        "fcd_MPa":                round(fcd, 3),
        "fywd_MPa":               round(fywd, 3),
        "ts":                     datetime.now(timezone.utc).isoformat(),
    }


def run_case_M1B() -> dict:
    """Golden Case M1-B: Fertigteilträger L=7.5m, 4Ø25, C30/37, Bügel 2×Ø8@150."""
    # Geometrie
    b, d = 200.0, 430.0          # mm (h=480mm)

    # Material
    fck, fyk = 30.0, 500.0       # MPa

    # Längsbewehrung: 4Ø25
    As_long = 4 * math.pi * (25 / 2) ** 2   # 1963.5 mm²

    # Einwirkung: gk=12.0 kN/m, qk=8.5 kN/m, L=7.5m
    gk, qk, L = 12.0, 8.5, 7.5
    qd = 1.35 * gk + 1.5 * qk
    VEd = qd * L / 2              # Auflagerquerkraft [kN]

    # Schubbewehrung: 2 × Ø8 @ 150mm
    Asw = math.pi * (8 / 2) ** 2  # 50.3 mm² je Schenkel
    n_legs = 2
    s = 150.0                     # mm

    return run(
        b_mm=b, d_mm=d,
        fck_MPa=fck, fyk_MPa=fyk,
        As_long_mm2=As_long,
        V_Ed_kN=VEd,
        Asw_mm2_per_stirrup=Asw, n_legs=n_legs, s_mm=s,
        case_id="M1-B",
    )


if __name__ == "__main__":
    import json
    result = run_case_M1B()
    print(json.dumps(result, indent=2, ensure_ascii=False))
