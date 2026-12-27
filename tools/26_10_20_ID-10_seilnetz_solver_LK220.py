"""ID-10 – Unabhängiger nichtlinearer Seilnetz-Solver (Th. III. O.) zur Ergänzung LK220, Rev0.

Zweck: Projektblocker B3 umgehen (kein RFEM-Solverzugang). Das Modell wird 1:1 aus dem
RFEM-Tabellenexport 03_TABELLEN_VAR-NEU_RFEM.xlsx (COM-Export RFEM 5.29) gelesen, gegen die
dort enthaltenen RFEM-Ergebnisse (LF10, LK100, LK205, LK214) kalibriert und danach mit
LK220 = 1,35·LF10 + 1,50·LF43 (Ergänzung 2 vom 28.04.2015) gerechnet.

Modellierung:
  Seile (Stabtyp 9): Fachwerk, nur Zug, große Verschiebungen (Newton-Raphson, totale
      Lagrange-Formulierung), Unterteilung N_DIV je Seil, spannungslose Länge = Modelllänge
      (keine Vorspannung im Export), Temperatur über L0·(1 + αT·ΔT).
  Maste (Stabtyp 1): 3D-Biegebalken mit konischem Querschnitt (I, A je Unterteilung
      interpoliert), lineare Steifigkeit + geometrische Steifigkeit aus der Normalkraft (P-Δ).
  Lager: lt. Tabelle 1.7 (−1 = starr); Lasten: Tabellen 3.1/3.2, Eigengewicht lt. 2.1.
Einheiten: kN, m. Z positiv nach unten (wie RFEM).
Aufruf: python3 26_10_20_ID-10_seilnetz_solver_LK220.py 03_TABELLEN_VAR-NEU_RFEM.xlsx [--bestand]
"""
from __future__ import annotations

import math
import sys
from dataclasses import dataclass, field

import numpy as np
import openpyxl

N_DIV_CABLE = 4
N_DIV_MAST = 6
COMBOS: dict[str, dict[int, float]] = {
    "LF10": {10: 1.0},
    "LK100": {10: 1.0, 20: 1.0},
    "LK205": {10: 1.35, 22: 1.35, 40: 1.35},
    "LK214": {10: 1.35, 22: 1.35, 43: 0.27},
    "LK220": {10: 1.35, 43: 1.50},
    "LF43": {43: 1.0},
    "LK220_087": {10: 1.35, 43: 0.87},   # Erg. 2 S. 5: F_sk,RL = 0,48·1,82 = 0,87 kN statt 1,50 kN (Prüfvariante)
    "SLS_S": {10: 1.0, 43: 1.0},          # charakteristisch Eigengewicht + Schnee (informativ, Lichtraum)
}


def ranges(text: str) -> list[int]:
    """'1-3,7,10-11' → [1, 2, 3, 7, 10, 11]."""
    out: list[int] = []
    for part in str(text).split(","):
        part = part.strip()
        if "-" in part[1:]:
            a, b = part.split("-")
            out += list(range(int(a), int(b) + 1))
        elif part:
            out.append(int(part))
    return out


def rows(wb: openpyxl.Workbook, sheet: str) -> list[tuple]:
    return list(wb[sheet].iter_rows(values_only=True))[1:]


@dataclass
class Model:
    xyz: dict[int, np.ndarray] = field(default_factory=dict)       # Knoten-Nr → Koordinate
    cables: dict[int, tuple[int, int]] = field(default_factory=dict)  # Stab → (i, j)
    masts: dict[int, tuple[int, int, int, int]] = field(default_factory=dict)  # Stab → (Kopf, Fuß, QS_k, QS_f)
    cs: dict[int, dict[str, float]] = field(default_factory=dict)
    mat: dict[int, dict[str, float]] = field(default_factory=dict)
    sup: dict[int, list[bool]] = field(default_factory=dict)        # Knoten → 6 × starr?
    nodal: dict[int, list[tuple[list[int], np.ndarray]]] = field(default_factory=dict)
    line: dict[int, list[tuple[list[int], int, float]]] = field(default_factory=dict)  # LF → (Stäbe, Richtung, kN/m)
    temp: dict[int, list[tuple[list[int], float]]] = field(default_factory=dict)       # LF → (Stäbe, ΔT)
    selfweight: dict[int, bool] = field(default_factory=dict)


def load_model(path: str) -> Model:
    """Liest Geometrie, Querschnitte, Lager und Lasten aus dem RFEM-COM-Export."""
    wb, m = openpyxl.load_workbook(path, read_only=True), Model()
    for r in rows(wb, "1.1 Knoten"):
        m.xyz[r[0]] = np.array([r[4], r[5], r[6]], float)
    lines = {r[0]: [int(v) for v in r[5].split(",")] for r in rows(wb, "1.2 Linien")}
    for r in rows(wb, "1.3 Materialien"):
        m.mat[r[0]] = {"E": r[5] / 1e3, "G": r[6] / 1e3, "gamma": r[8] / 1e3, "alpha": r[9], "gM": r[10]}
    for r in rows(wb, "1.13 Querschnitte"):
        m.cs[r[0]] = {"mat": r[5], "It": r[8], "Iy": r[9], "Iz": r[10], "A": r[11], "D": r[14]}
    for r in rows(wb, "1.17 Staebe"):
        a, b = lines[r[3]]
        if r[4] == 9:
            m.cables[r[0]] = (a, b)
        else:
            m.masts[r[0]] = (a, b, r[9], r[10])
    hdr = list(wb["1.7 Knotenlager"].iter_rows(values_only=True))[0]
    keys = ["SupportConstantX", "SupportConstantY", "SupportConstantZ",
            "RestraintConstantX", "RestraintConstantY", "RestraintConstantZ"]
    for r in rows(wb, "1.7 Knotenlager"):
        rec = dict(zip(hdr, r))
        flags = [rec[k] == -1 for k in keys]
        for n in ranges(rec["NodeList"]):
            m.sup[n] = flags
    for r in rows(wb, "3.1 Knotenlasten"):
        f = np.array([r[6], r[7], r[8]], float) / 1e3
        m.nodal.setdefault(r[0], []).append((ranges(r[3]), f))
    for r in rows(wb, "3.2 Stablasten"):
        if r[5] == 3:   # Temperatur: Magnitude1 = Tc (gleichmäßig), Magnitude2 = ΔT (Gradient, für Seile ohne Wirkung)
            m.temp.setdefault(r[0], []).append((ranges(r[4]), float(r[8])))
        else:
            m.line.setdefault(r[0], []).append((ranges(r[4]), int(r[7]), float(r[8]) / 1e3))
    m.selfweight = {r[1]: bool(r[7]) for r in rows(wb, "2.1 Lastfaelle")}
    return m


@dataclass
class Mesh:
    X: np.ndarray                        # Ausgangskoordinaten (n × 3)
    nid: dict[int, int]                  # RFEM-Knoten → Mesh-Index
    truss: list[tuple[int, int, int, float, float, float]]  # (i, j, Stab, L0, EA, α)
    beam: list[tuple[int, int, int, float, float, float, float, float]]  # (i, j, Stab, E, G, A, I, It)
    fixed: np.ndarray                    # bool (n × 6)


def taper(ch: dict[str, float], cf: dict[str, float], t: float) -> tuple[float, float, float]:
    """A, I, It an der Stelle t (0 = Kopf, 1 = Fuß): Durchmesser linear, Kennwert ∝ D^p (p aus beiden Enden)."""
    rho = cf["D"] / ch["D"]
    if abs(rho - 1) < 1e-9:
        return ch["A"], 0.5 * (ch["Iy"] + ch["Iz"]), ch["It"]
    f = 1 + (rho - 1) * t
    out = []
    for a, b in ((ch["A"], cf["A"]), (0.5 * (ch["Iy"] + ch["Iz"]), 0.5 * (cf["Iy"] + cf["Iz"])), (ch["It"], cf["It"])):
        p = math.log(b / a) / math.log(rho)
        out.append(a * f ** p)
    return out[0], out[1], out[2]


def build_mesh(m: Model, stiff_gm: bool = False) -> Mesh:
    """Unterteilt Seile und Maste; erzeugt Lagerbedingungen. stiff_gm: E/γM je Material (RFEM-LK-Option)."""
    pts = [m.xyz[k] for k in m.xyz]
    nid = {k: i for i, k in enumerate(m.xyz)}
    truss, beam = [], []

    def add_chain(a: int, b: int, n: int) -> list[int]:
        ids = [nid[a]]
        for s in range(1, n):
            pts.append(m.xyz[a] + (m.xyz[b] - m.xyz[a]) * s / n)
            ids.append(len(pts) - 1)
        return ids + [nid[b]]

    for k, (a, b) in m.cables.items():
        c = m.cs[1]; mt = m.mat[c["mat"]]; g = mt["gM"] if stiff_gm else 1.0
        ids = add_chain(a, b, N_DIV_CABLE)
        L0 = float(np.linalg.norm(m.xyz[b] - m.xyz[a])) / N_DIV_CABLE
        for i, j in zip(ids, ids[1:]):
            truss.append((i, j, k, L0, mt["E"] * c["A"] / g, mt["alpha"]))
    for k, (a, b, ch, cf) in m.masts.items():
        ids = add_chain(a, b, N_DIV_MAST)
        mt = m.mat[m.cs[ch]["mat"]]; g = mt["gM"] if stiff_gm else 1.0
        for s, (i, j) in enumerate(zip(ids, ids[1:])):
            t = (s + 0.5) / N_DIV_MAST
            beam.append((i, j, k, mt["E"] / g, mt["G"] / g, *taper(m.cs[ch], m.cs[cf], t)))
    X = np.array(pts)
    fixed = np.zeros((len(X), 6), bool)
    beam_nodes = {i for e in beam for i in e[:2]}
    for i in range(len(X)):
        if i not in beam_nodes:
            fixed[i, 3:] = True                     # reine Seilknoten: keine Drehfreiheitsgrade
    for n, fl in m.sup.items():
        if n in nid:
            fixed[nid[n]] = np.array(fl) | fixed[nid[n]]
    return Mesh(X, nid, truss, beam, fixed)


DIR_GLOBAL = {9: 0, 10: 1, 11: 2}   # RFEM-Lastrichtung (global X/Y/Z, wahre Länge); 1 = lokal x (Stabachse)


def load_vector(m: Model, ms: Mesh, combo: dict[int, float]) -> tuple[np.ndarray, dict[int, float]]:
    """Äußere Knotenlasten (n × 6) und Temperatur je Seilstab [K] für eine Kombination."""
    F = np.zeros((len(ms.X), 6))
    dT: dict[int, float] = {}
    for lf, fac in combo.items():
        for nodes, f in m.nodal.get(lf, []):
            for n in nodes:
                if n in ms.nid:
                    F[ms.nid[n], :3] += fac * f
        if m.selfweight.get(lf):
            for i, j, k, L0, EA, _ in ms.truss:
                w = m.mat[m.cs[1]["mat"]]["gamma"] * m.cs[1]["A"] * L0 / 2
                F[i, 2] += fac * w; F[j, 2] += fac * w
            for i, j, k, E, G, A, I, It in ms.beam:
                w = m.mat[m.cs[m.masts[k][2]]["mat"]]["gamma"] * A * np.linalg.norm(ms.X[j] - ms.X[i]) / 2
                F[i, 2] += fac * w; F[j, 2] += fac * w
        for bars, d, q in m.line.get(lf, []):
            for i, j, k, L0, EA, _ in ms.truss:
                if k not in bars:
                    continue
                e = ms.X[j] - ms.X[i]
                vec = np.zeros(3)
                if d in DIR_GLOBAL:
                    vec[DIR_GLOBAL[d]] = 1.0
                elif d == 1:
                    vec = e / np.linalg.norm(e)
                F[i, :3] += fac * q * L0 / 2 * vec; F[j, :3] += fac * q * L0 / 2 * vec
        for bars, t in m.temp.get(lf, []):
            for k in bars:
                dT[k] = dT.get(k, 0.0) + fac * t
    return F, dT


def beam_k(L: float, E: float, G: float, A: float, I: float, It: float, N: float) -> np.ndarray:
    """Lokale 12×12-Steifigkeit (Euler-Bernoulli) + geometrische Steifigkeit (N > 0 Zug)."""
    k = np.zeros((12, 12))
    k[0, 0] = k[6, 6] = E * A / L; k[0, 6] = k[6, 0] = -E * A / L
    k[3, 3] = k[9, 9] = G * It / L; k[3, 9] = k[9, 3] = -G * It / L
    for (v, r, sgn) in ((1, 5, 1.0), (2, 4, -1.0)):
        a, b, c, d = 12 * E * I / L**3, 6 * E * I / L**2, 4 * E * I / L, 2 * E * I / L
        idx = [v, r, v + 6, r + 6]
        sub = np.array([[a, sgn * b, -a, sgn * b], [sgn * b, c, -sgn * b, d],
                        [-a, -sgn * b, a, -sgn * b], [sgn * b, d, -sgn * b, c]])
        g = N / (30 * L) * np.array([[36, sgn * 3 * L, -36, sgn * 3 * L], [sgn * 3 * L, 4 * L * L, -sgn * 3 * L, -L * L],
                                     [-36, -sgn * 3 * L, 36, -sgn * 3 * L], [sgn * 3 * L, -L * L, -sgn * 3 * L, 4 * L * L]])
        k[np.ix_(idx, idx)] += sub + g
    return k


def beam_T(xi: np.ndarray, xj: np.ndarray) -> np.ndarray:
    """Transformationsmatrix 12×12 (lokal x = Stabachse)."""
    ex = (xj - xi) / np.linalg.norm(xj - xi)
    ref = np.array([1.0, 0, 0]) if abs(ex[0]) < 0.9 else np.array([0, 1.0, 0])
    ey = np.cross(ref, ex); ey /= np.linalg.norm(ey); ez = np.cross(ex, ey)
    R = np.vstack([ex, ey, ez])
    T = np.zeros((12, 12))
    for b in range(4):
        T[3 * b:3 * b + 3, 3 * b:3 * b + 3] = R
    return T


def assemble(ms: Mesh, U: np.ndarray, dT: dict[int, float]) -> tuple[np.ndarray, np.ndarray, dict[int, float]]:
    """Innere Kräfte (n×6), Tangentensteifigkeit (6n×6n), Seilkraft je Stab (Maximum der Teilstücke)."""
    n = len(ms.X)
    Fi, K, Nmax = np.zeros((n, 6)), np.zeros((6 * n, 6 * n)), {}
    x = ms.X + U[:, :3]
    for i, j, k, L0, EA, al in ms.truss:
        d = x[j] - x[i]; L = float(np.linalg.norm(d)); e = d / L
        L0t = L0 * (1 + al * dT.get(k, 0.0))
        N = max(EA * (L - L0t) / L0t, 0.0)
        Nmax[k] = max(Nmax.get(k, 0.0), N)
        Fi[j, :3] += N * e; Fi[i, :3] -= N * e
        kt = (EA / L0t if N > 0 else 0.0) * np.outer(e, e) + max(N, 0.05) / L * (np.eye(3) - np.outer(e, e))
        for a, b, s in ((i, i, 1), (j, j, 1), (i, j, -1), (j, i, -1)):
            K[6 * a:6 * a + 3, 6 * b:6 * b + 3] += s * kt
    for i, j, k, E, G, A, I, It in ms.beam:
        T = beam_T(ms.X[i], ms.X[j]); L = float(np.linalg.norm(ms.X[j] - ms.X[i]))
        ue = T @ np.concatenate([U[i], U[j]])
        N = E * A / L * (ue[6] - ue[0])
        ke = beam_k(L, E, G, A, I, It, N)
        fe = T.T @ (ke @ ue)
        Fi[i] += fe[:6]; Fi[j] += fe[6:]
        idx = np.r_[6 * i:6 * i + 6, 6 * j:6 * j + 6]
        K[np.ix_(idx, idx)] += T.T @ ke @ T
    return Fi, K, Nmax


def solve(ms: Mesh, F: np.ndarray, dT: dict[int, float], steps: int = 10, tol: float = 5e-6) -> tuple[np.ndarray, dict]:
    """Newton-Raphson mit Laststeigerung (Last und Temperatur proportional)."""
    n = len(ms.X); U = np.zeros((n, 6)); free = ~ms.fixed.reshape(-1)
    info = {"iterations": 0, "residual": None}
    for s in range(1, steps + 1):
        lam = s / steps
        dTs = {k: v * lam for k, v in dT.items()}
        for it in range(200):
            Fi, K, _ = assemble(ms, U, dTs)
            R = (lam * F - Fi).reshape(-1)[free]
            res = float(np.abs(R).max())
            if res < tol:
                break
            du = np.linalg.solve(K[np.ix_(free, free)], R)
            mx = np.abs(du).max()
            if mx > 0.25:
                du *= 0.25 / mx
            flat = U.reshape(-1); flat[free] += du; U = flat.reshape(n, 6)
            info["iterations"] += 1
        info["residual"] = res
        if res >= tol:
            raise RuntimeError(f"keine Konvergenz in Laststufe {s}: max|R| = {res:.3e} kN")
    return U, info


def results(m: Model, ms: Mesh, combo: dict[int, float], steps: int = 10) -> dict:
    """Seilkräfte, Lagerkräfte und Knotenverschiebungen einer Kombination."""
    F, dT = load_vector(m, ms, combo)
    U, info = solve(ms, F, dT, steps)
    Fi, _, Nmax = assemble(ms, U, dT)
    Rk = Fi - F
    react = {nn: Rk[i, :3] for nn, i in ms.nid.items() if ms.fixed[i, :3].all()}
    disp = {nn: U[i, :3] for nn, i in ms.nid.items()}
    return {"N": Nmax, "R": react, "u": disp, "info": info, "sumF": F[:, :3].sum(0), "sumR": sum(react.values())}


F_RD = 27.9          # kN, Seil PE5: F_Rk 46,1 / (1,5·1,1) – Bestandsstatik §4.1.1
PYLONS = {           # Bestand 5e (06_BELEG_Z-HOEHEN Beleg 1): Kopf → (x, y, z_Kopf, Fuß, z_Fuß)
    3006: (141.809, 58.051, -0.038, 2006, 8.662),
    3007: (160.376, 43.764, 0.186, 2007, 8.886),
}


def make_bestand(m: Model) -> Model:
    """Bestandssystem 5e: 3006/3007 als Pylonköpfe C06/C07 (Stäbe 1006/1007, KR 200/82 → KR 405/185, Fuß eingespannt)."""
    for head, (x, y, zh, foot, zf) in PYLONS.items():
        m.xyz[head] = np.array([x, y, zh]); m.xyz[foot] = np.array([x, y, zf])
        m.sup.pop(head, None); m.sup[foot] = [True] * 6
        m.masts[1000 + head - 3000] = (head, foot, 5, 4)
    return m


def anchor_force(res: dict, node: int) -> tuple[float, float, float, float]:
    """Kraft auf Konsole = RFEM-Lagerkraft P (Vorzeichen wie Kurzdoku §4.4, Z nach unten)."""
    p = -res["R"][node]
    return float(p[0]), float(p[1]), float(p[2]), float(np.linalg.norm(p))


def report(m: Model, res: dict, label: str) -> dict:
    """Kennwerte einer LK: max N, Seile im Umbaubereich, Anker, Tiefpunkte."""
    top = sorted(res["N"].items(), key=lambda kv: -kv[1])[:5]
    out = {"label": label, "iterations": res["info"]["iterations"], "residual_kN": res["info"]["residual"],
           "sum_loads_Z": float(res["sumF"][2]), "sum_reactions_Z": float(-res["sumR"][2]),
           "N_max": [(f"S{k}", round(v, 3), round(v / F_RD, 3)) for k, v in top],
           "N_sel": {f"S{k}": round(res["N"][k], 3) for k in (18, 19, 20, 21, 22, 54, 60, 61, 62, 63, 64, 81) if k in res["N"]},
           "anchors": {n: [round(v, 3) for v in anchor_force(res, n)] for n in (3006, 3007, 105, 106, 113, 114) if n in res["R"]},
           "z_tief": {n: round(float(m.xyz[n][2] + res["u"][n][2]), 3) for n in (6, 8, 9, 10, 17, 29, 30)},
           "wall_anchors_Pres": {n: round(anchor_force(res, n)[3], 3) for n in sorted(res["R"]) if 101 <= n <= 115}}
    return out


def main(argv: list[str]) -> None:
    import json
    xl = argv[1]; variant = "BESTAND" if "--bestand" in argv else "NEU"
    combos = [c for c in ("LF43", "LK214", "LK220", "LK220_087", "SLS_S") if f"--{c}" in argv] or ["LK220"]
    for gm in (True, False):
        for c in combos:
            m = load_model(xl)
            if variant == "BESTAND":
                m = make_bestand(m)
            res = results(m, build_mesh(m, stiff_gm=gm), COMBOS[c])
            print(json.dumps(report(m, res, f"{variant} {c} {'E/γM' if gm else 'E'}"), ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv)
