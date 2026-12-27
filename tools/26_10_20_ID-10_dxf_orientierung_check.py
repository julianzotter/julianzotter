"""ID-10 QA – Orientierungs- und Längencheck RF5-DXF ↔ Lageplan (Seilstatik Böblingen), Rev0.

Input  (read-only):
  dxf   _SEILNETZ_CLEAN_ID-01.1.dxf (SHA-256 0c3e1dce…) – enthält Block _SEILNETZ_NEU-C06-C07_ID-0
        (RF5-Export, Layer SEIL_PE…/DL_NUMBER_NODE) und nachgezeichnete Lageplan-Polylinien
        (Layer _SEILNETZ_NEU-C06-C07).
Output: Konsole (Protokoll für 26_10_20_1646_ID-10-QA-Assistant_QA-BEGLEITKONTROLLE_v001.md).

Prüfungen:
  QA-03  Geometer-GK → Modell: x = X − 3500460,605 ; y = 5394418,936 − Y (Konstanten lt. ID-01 LOGFILE).
  QA-04  Orientierung: Vorzeichen Dreiecksfläche (3006, 9, 10) + Procrustes mit/ohne Spiegelung.
  QA-06  S19/S22: L0(DXF) + N/EA·L + αT·ΔT·L gegen Doku L(LK100).
Regeln: keine Änderung an Quelldateien; Korrespondenz über Startschätzung + Nächster-Knoten (< 0,5 m),
Ergebnis ist Prüfindiz, kein Koordinatenpatch.
"""
from __future__ import annotations

import math
import sys
from decimal import Decimal as D

import ezdxf
import numpy as np

X0, Y0 = D("3500460.605"), D("5394418.936")
GEO = {  # 06_BELEG_Z-HOEHEN Beleg 2: Punkt → (X, Y, RF-Knoten)
    "7100": (D("3500583.235695"), D("5394361.511256"), "105"),
    "7101": (D("3500603.253225"), D("5394360.193464"), "3006"),
    "7102": (D("3500622.488353"), D("5394374.696996"), "3007"),
    "7103": (D("3500612.121911"), D("5394381.784935"), "106"),
    "7104": (D("3500653.694022"), D("5394403.251533"), "3021"),
}
EA_KN = 130e6 * 38e-6   # E = 130 GPa, A_m = 38 mm² (Doku 00 Teil III) → 4940 kN
ALPHA_T = 16e-6          # ANNAHME 1.4401 (EN 1993-1-4 Tab. 2.1); gegen RFEM-Material bestätigen
CABLES = (("S19", "3006", "9", 4.62, 4.925), ("S22", "3007", "10", 3.83, 9.576))  # N_LK100, L_LK100 (Doku §4.1/§4.3)


def read_dxf(path: str) -> tuple[dict[str, np.ndarray], list[np.ndarray]]:
    """RF-Knoten (Seil-Endpunkte + nächstes Knotenlabel) und Lageplan-Stützpunkte."""
    doc = ezdxf.readfile(path)
    ends: dict[tuple[float, float], np.ndarray] = {}
    labels: list[tuple[str, np.ndarray]] = []
    plan: list[np.ndarray] = []
    for e in doc.modelspace():
        for v in (e.virtual_entities() if e.dxftype() == "INSERT" else [e]):
            t, layer = v.dxftype(), v.dxf.layer
            if t == "LINE" and layer.startswith("SEIL_PE"):
                for p in (v.dxf.start, v.dxf.end):
                    ends[(round(p.x, 3), round(p.y, 3))] = np.array([p.x, p.y, p.z])
            elif t == "TEXT" and layer == "DL_NUMBER_NODE":
                labels.append((v.dxf.text, np.array(v.dxf.insert)[:2]))
        if e.dxf.layer == "_SEILNETZ_NEU-C06-C07" and e.dxftype() in ("POLYLINE", "LINE"):
            pts = list(e.points()) if e.dxftype() == "POLYLINE" else [e.dxf.start, e.dxf.end]
            for p in pts:
                q = np.array([p[0], p[1]])
                if not any(np.linalg.norm(q - r) < 0.02 for r in plan):
                    plan.append(q)
    nodes = {min(labels, key=lambda lb: np.linalg.norm(lb[1] - p[:2]))[0]: p for p in ends.values()}
    return nodes, plan


def check_gk(nodes: dict[str, np.ndarray]) -> None:
    """QA-03: Geometerpunkte über Spiegel-Translation ins Modellsystem."""
    print("QA-03 Geometer → Modell (Spiegelung Y, keine Rotation)")
    for pt, (X, Y, kn) in GEO.items():
        x, y = float(X - X0), float(Y0 - Y)
        if kn not in nodes:  # Label-Zuordnung über nächstes Textlabel kann bei Mastköpfen abweichen
            kn = min(nodes, key=lambda k: math.hypot(nodes[k][0] - x, nodes[k][1] - y)) + "?"
        p = nodes[kn.rstrip("?")]
        print(f"  {pt}→{kn:>5}: x={x:9.3f} y={y:8.3f} | RF {p[0]:9.3f} {p[1]:8.3f} | |Δ|={math.hypot(x - p[0], y - p[1]):.3f} m")


def signed_area(a: np.ndarray, b: np.ndarray, c: np.ndarray) -> float:
    """Vorzeichenbehaftete Dreiecksfläche [m²]; Vorzeichenwechsel ⇒ Spiegelung."""
    return 0.5 * float((b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]))


def procrustes(A: np.ndarray, B: np.ndarray, reflection: bool) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """min |R·A + t − B| mit det R = −1 (reflection) bzw. +1; Rückgabe R, t, Residuen [m]."""
    ca, cb = A.mean(0), B.mean(0)
    U, _, Vt = np.linalg.svd((A - ca).T @ (B - cb))
    d = np.linalg.det(Vt.T @ U.T)
    Dm = np.diag([1.0, -1.0 if (d > 0) == reflection else 1.0])
    R = Vt.T @ Dm @ U.T
    t = cb - R @ ca
    return R, t, np.linalg.norm((R @ A.T).T + t - B, axis=1)


def check_orientation(nodes: dict[str, np.ndarray], plan: list[np.ndarray]) -> None:
    """QA-04: Chiralität + Ausgleich mit/ohne Spiegelung."""
    corr = []
    for q in plan:  # Startschätzung aus Ankerpaar 7101/7102: x' = x + 4,23 ; y' = 171,72 − y
        g = np.array([q[0] - 4.23, 171.72 - q[1]])
        k, p = min(nodes.items(), key=lambda kv: np.linalg.norm(kv[1][:2] - g))
        if np.linalg.norm(p[:2] - g) < 0.5:
            corr.append((k, p[:2], q))
    by = {k: q for k, _, q in corr}
    if not {"3006", "9", "10"} <= by.keys():  # fail-closed: Plan nicht in Ursprungslage (z. B. ID-01.2/01.3)
        print(f"QA-04 ABBRUCH: Ankerdreieck nicht zuordenbar, Korrespondenzen={sorted(by)}")
        return
    a_rf = signed_area(*(nodes[k][:2] for k in ("3006", "9", "10")))
    a_pl = signed_area(*(by[k] for k in ("3006", "9", "10")))
    print(f"QA-04 Dreiecksfläche (3006,9,10): RF {a_rf:+.4f} m² | Plan {a_pl:+.4f} m²")
    A, B = np.array([c[1] for c in corr]), np.array([c[2] for c in corr])
    for refl in (False, True):
        R, t, r = procrustes(A, B, refl)
        ang = math.degrees(math.atan2(R[1, 0], R[0, 0]))
        print(f"  {'Spiegelung' if refl else 'nur Rotation'}: det={np.linalg.det(R):+.0f} φ={ang:+.4f}° "
              f"t=({t[0]:.4f}; {t[1]:.4f}) n={len(r)} max={r.max():.4f} m rms={math.sqrt((r ** 2).mean()):.4f} m")


def check_lengths(nodes: dict[str, np.ndarray]) -> None:
    """QA-06: unverformte Sehnenlänge + elastische + thermische Dehnung (LF20 +10 K)."""
    print(f"QA-06 Seillängen (EA = {EA_KN:.0f} kN, αT = {ALPHA_T:.1e} 1/K Annahme)")
    for s, a, b, n, l_doc in CABLES:
        l0 = float(np.linalg.norm(nodes[a] - nodes[b]))
        dl_e, dl_t = n / EA_KN * l0, ALPHA_T * 10.0 * l0   # [kN/kN·m] = m ; [1/K·K·m] = m
        l1 = l0 + dl_e + dl_t
        print(f"  {s}: L0={l0:.4f} +{dl_e * 1e3:.1f} +{dl_t * 1e3:.1f} mm = {l1:.4f} m | Doku {l_doc} | Δ={(l1 - l_doc) * 1e3:+.1f} mm")


if __name__ == "__main__":
    n, p = read_dxf(sys.argv[1] if len(sys.argv) > 1 else "_SEILNETZ_CLEAN_ID-01.1.dxf")
    print(f"RF-Knoten {len(n)} | Lageplan-Stützpunkte {len(p)}")
    check_gk(n)
    check_orientation(n, p)
    check_lengths(n)
