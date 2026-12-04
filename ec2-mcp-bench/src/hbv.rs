//! HBV-Träger (Holz-Beton-Verbund) mit Kerven: Verfahren A = γ-Verfahren (EN 1995-1-1 Anh. B),
//! Verfahren B = diskretes Kervenmodell (crate::fem2l). Einheiten Ein-/Ausgabe: mm, kN, kN/m, MPa.
//!
//! Bemessungsfaktoren (Defaults = empfohlene Werte; ÖNORM B 1995-1-1 / B 1992-1-1 prüfen):
//! kmod (EC5 Tab. 3.1), kdef (Tab. 3.2), γM = 1.25 BSH (Tab. 2.3), kh (§3.3(3)), kcr = 0.67 (§6.1.7(2)),
//! γG = 1.35, γQ = 1.5 (EN 1990 Gl. 6.10), ψ2 = 0.3 (Kat. A), γc = 1.5, αcc = 1.0 (EC2 §3.1.6).
//! Kerven-Steifigkeit/Widerstand: vereinfachte Modelle, siehe `notch_model` im Output (VERIFY).

use crate::fem2l::{self, Section};
use serde::{Deserialize, Serialize};

#[derive(Debug, Clone, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Geometry { pub L_sp_mm: f64, pub b_wood_mm: f64, pub h_wood_mm: f64, pub b_concrete_mm: f64, pub h_concrete_mm: f64 }

#[derive(Debug, Clone, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Notches { pub anzahl: u32, pub b_K_mm: f64, pub l_K_mm: f64, pub t_K_mm: f64, pub l_V_mm: f64, pub l_s_mm: f64 }

#[derive(Debug, Clone, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Materials { pub holz: String, pub beton: String }

#[derive(Debug, Clone, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Loads { pub g_k_kN_m: f64, pub q_k_kN_m: f64 }

/// Bemessungsparameter (alle optional; Default = empfohlener Wert, wird im Output ausgewiesen).
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields, default)]
pub struct Design {
    pub nkl: u8, pub gamma_G: f64, pub gamma_Q: f64, pub psi_2: f64,
    pub kmod_perm: f64, pub kmod_medium: f64, pub kdef: f64, pub gamma_M: f64, pub k_cr: f64,
    pub gamma_c: f64, pub alpha_cc: f64, pub phi_inf: f64,
    /// K_ser je Kerve [kN/mm]; None → TS-19103-Ansatz (Sekundärquelle): 1000 (t<30) / 1500 (t≥30) kN/mm je m Breite.
    pub K_ser_kN_mm: Option<f64>,
    pub ku_factor: f64, pub k_lv: f64, pub w_inst_limit: f64, pub w_fin_limit: f64, pub le_max_mm: f64,
}

impl Default for Design {
    fn default() -> Self {
        Self { nkl: 1, gamma_G: 1.35, gamma_Q: 1.5, psi_2: 0.3, kmod_perm: 0.6, kmod_medium: 0.8, kdef: 0.6,
               gamma_M: 1.25, k_cr: 0.67, gamma_c: 1.5, alpha_cc: 1.0, phi_inf: 2.5, K_ser_kN_mm: None,
               ku_factor: 2.0 / 3.0, k_lv: 8.0, w_inst_limit: 300.0, w_fin_limit: 250.0, le_max_mm: 50.0 }
    }
}

#[derive(Debug, Clone, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct HbvIn {
    pub system_id: String,
    pub geometry: Geometry,
    pub kerven: Notches,
    pub material: Materials,
    pub lasten: Loads,
    #[serde(default)]
    pub design: Design,
}

/// Brettschichtholz EN 14080:2013 Tab. 5: (f_m,k, f_t,0,k, f_c,0,k, f_v,k, E0,mean) [MPa]
fn glulam(name: &str) -> Option<[f64; 5]> {
    match name {
        "GL24h" => Some([24.0, 19.2, 24.0, 3.5, 11_500.0]),
        "GL28h" => Some([28.0, 22.3, 28.0, 3.5, 12_600.0]),
        "GL30h" => Some([30.0, 24.0, 30.0, 3.5, 13_600.0]),
        _ => None,
    }
}

/// Beton EN 1992-1-1 Tab. 3.1: (f_ck, f_ctm, E_cm) [MPa]
fn concrete(name: &str) -> Option<[f64; 3]> {
    match name {
        "C25/30" => Some([25.0, 2.6, 31_000.0]),
        "C30/37" => Some([30.0, 2.9, 33_000.0]),
        "C35/45" => Some([35.0, 3.2, 34_000.0]),
        _ => None,
    }
}

#[derive(Debug, Clone, Serialize, PartialEq)]
pub struct Check { pub id: String, #[serde(rename = "ref")] pub ref_: String, pub E_d: f64, pub R_d: f64, pub eta: f64 }

#[derive(Debug, Clone, Serialize, PartialEq)]
pub struct MethodOut {
    pub method: String,
    pub w_inst_mm: f64, pub w_fin_mm: f64,
    pub F_notch_max_kN: f64, pub notch_forces_kN: Vec<f64>,
    pub EI_ef_t0_kNm2: Option<f64>, pub gamma_1_t0: Option<f64>,
    pub checks: Vec<Check>,
    pub eta_max: f64,
    pub residual_V_kN: Option<f64>, pub residual_H_kN: Option<f64>, pub residual_M_kNm: Option<f64>,
}

#[derive(Debug, Clone, Serialize, PartialEq)]
pub struct HbvOut {
    pub system_id: String,
    pub notch_x_mm: Vec<f64>,
    pub K_ser_kN_mm: f64,
    pub q_d_kN_m: f64,
    pub gamma: MethodOut,
    pub discrete: MethodOut,
    pub deviation_w_inst_pct: f64,
    pub governing_method: String,
    pub eta_max: f64,
    pub status: String,
    pub design: Design,
    pub notch_model: String,
}

/// Stiffness set: (E_c, E_t, K) – Kriechen über effektive Moduln analog EN 1995-1-1 §2.3.2.2.
#[derive(Debug, Clone, Copy)]
struct Stiff { ec: f64, et: f64, k: f64 }

struct Ctx { p: HbvIn, ft: [f64; 5], fc: [f64; 3], xs: Vec<f64>, kser: f64 }

pub fn hbv_tcc_beam(p: &HbvIn) -> Result<HbvOut, crate::ec2::InputError> {
    let c = prepare(p)?;
    let sets = stiffness_sets(&c);
    let gamma = run_gamma(&c, &sets)?;
    let discrete = run_discrete(&c, &sets)?;
    let dev = (gamma.w_inst_mm - discrete.w_inst_mm) / discrete.w_inst_mm * 100.0;
    let eta = discrete.eta_max; // Referenz: diskretes Modell (Kerven = Einzelfedern)
    let d = &c.p.design;
    let q_d = d.gamma_G * c.p.lasten.g_k_kN_m + d.gamma_Q * c.p.lasten.q_k_kN_m;
    Ok(HbvOut {
        system_id: c.p.system_id.clone(), notch_x_mm: c.xs.clone(), K_ser_kN_mm: c.kser / 1e3, q_d_kN_m: q_d,
        gamma, discrete, deviation_w_inst_pct: dev, governing_method: "discrete".into(), eta_max: eta,
        status: if eta <= 1.0 { "PASS".into() } else { "FAIL".into() }, design: d.clone(),
        notch_model: "K_ser: TS 19103 lt. Sekundärquelle (1000/1500 kN/mm je m); K_u = ku_factor·K_ser; \
F_Rd = min(b_K·t_K·f_c,0,d ; b_K·min(l_V, k_lv·t_K)·f_v,d); Betonnachweis Kerve, Schwinden, \
Querschnittsschwächung durch Kerve NICHT enthalten – VERIFY gegen ONR CEN/TS 19103".into(),
    })
}

fn prepare(p: &HbvIn) -> Result<Ctx, crate::ec2::InputError> {
    use crate::ec2::InputError as E;
    let g = &p.geometry;
    let n = &p.kerven;
    for (k, v) in [("L_sp_mm", g.L_sp_mm), ("b_wood_mm", g.b_wood_mm), ("h_wood_mm", g.h_wood_mm),
                   ("b_concrete_mm", g.b_concrete_mm), ("h_concrete_mm", g.h_concrete_mm), ("b_K_mm", n.b_K_mm),
                   ("l_K_mm", n.l_K_mm), ("t_K_mm", n.t_K_mm), ("l_V_mm", n.l_V_mm), ("l_s_mm", n.l_s_mm)] {
        if !(v.is_finite() && v > 0.0) { return Err(E(format!("{k} muss > 0 sein (ist {v})"))); }
    }
    if n.anzahl == 0 || !n.anzahl.is_multiple_of(2) { return Err(E(format!("anzahl muss gerade und > 0 sein (ist {})", n.anzahl))); }
    let ft = glulam(&p.material.holz).ok_or_else(|| E(format!("Holz '{}' nicht im Katalog (GL24h/GL28h/GL30h)", p.material.holz)))?;
    let fc = concrete(&p.material.beton).ok_or_else(|| E(format!("Beton '{}' nicht im Katalog", p.material.beton)))?;
    // Kervenmitten je Hälfte: x_i = l_V + l_K/2 + i·l_s (l_s = Achsabstand, Annahme), gespiegelt
    let half = (0..n.anzahl / 2).map(|i| n.l_V_mm + n.l_K_mm / 2.0 + f64::from(i) * n.l_s_mm);
    let mut xs: Vec<f64> = half.clone().collect();
    if xs.last().copied().unwrap_or(0.0) + n.l_K_mm / 2.0 >= g.L_sp_mm / 2.0 {
        return Err(E("Kerven überschreiten Feldmitte (Layout passt nicht in L/2)".into()));
    }
    xs.extend(half.rev().map(|x| g.L_sp_mm - x));
    let kser = match p.design.K_ser_kN_mm {
        Some(k) => k * 1e3,
        None => (if n.t_K_mm >= 30.0 { 1500.0 } else { 1000.0 }) * n.b_K_mm / 1000.0 * 1e3, // N/mm
    };
    Ok(Ctx { p: p.clone(), ft, fc, xs, kser })
}

/// [SLS t0, ULS t0, ULS t∞, SLS-fin G, SLS-fin Q]
fn stiffness_sets(c: &Ctx) -> [Stiff; 5] {
    let d = &c.p.design;
    let (ec, et, ks, ku) = (c.fc[2], c.ft[4], c.kser, c.kser * d.ku_factor);
    let lt = |psi: f64, k: f64| Stiff { ec: ec / (1.0 + psi * d.phi_inf), et: et / (1.0 + psi * d.kdef), k: k / (1.0 + psi * d.kdef) };
    [Stiff { ec, et, k: ks }, Stiff { ec, et, k: ku }, lt(d.psi_2, ku), lt(1.0, ks), lt(d.psi_2, ks)]
}

fn section(c: &Ctx, s: Stiff) -> Section {
    let g = &c.p.geometry;
    Section { e1: s.ec, a1: g.b_concrete_mm * g.h_concrete_mm, i1: g.b_concrete_mm * g.h_concrete_mm.powi(3) / 12.0,
              h1: g.h_concrete_mm, e2: s.et, a2: g.b_wood_mm * g.h_wood_mm, i2: g.b_wood_mm * g.h_wood_mm.powi(3) / 12.0,
              h2: g.h_wood_mm }
}

/// Schnittgrößen je Bauteil für Gleichlast q [N/mm]: (N_c, N_t, M_c, M_t) an maßgebender Stelle.
struct Forces { n_c: f64, n_t: f64, m_c: f64, m_t: f64 }

/// γ-Verfahren EN 1995-1-1 Anh. B (2 Teile, γ2 = 1): liefert (EI_ef, γ1, a1, a2).
fn gamma_props(s: &Section, k: f64, spacing: f64, l: f64) -> (f64, f64, f64, f64) {
    let (ea1, ea2) = (s.e1 * s.a1, s.e2 * s.a2);
    let g1 = 1.0 / (1.0 + std::f64::consts::PI.powi(2) * ea1 * spacing / (k * l * l)); // Gl. B.5
    let a = (s.h1 + s.h2) / 2.0;
    let a2 = g1 * ea1 * a / (g1 * ea1 + ea2); // Gl. B.6 (γ2 = 1)
    let a1 = a - a2;
    let ei = s.e1 * s.i1 + s.e2 * s.i2 + g1 * ea1 * a1 * a1 + ea2 * a2 * a2; // Gl. B.1
    (ei, g1, a1, a2)
}

fn run_gamma(c: &Ctx, sets: &[Stiff; 5]) -> Result<MethodOut, crate::ec2::InputError> {
    let (l, sp) = (c.p.geometry.L_sp_mm, c.p.kerven.l_s_mm);
    let w = |st: Stiff, q: f64| { let (ei, ..) = gamma_props(&section(c, st), st.k, sp, l); 5.0 * q * l.powi(4) / (384.0 * ei) };
    let forces = |st: Stiff, q: f64| {
        let s = section(c, st);
        let (ei, g1, a1, a2) = gamma_props(&s, st.k, sp, l);
        let m = q * l * l / 8.0;
        let n_c = -g1 * s.e1 * s.a1 * a1 * m / ei; // σ1·A1 (Druck)
        let f_notch = g1 * s.e1 * s.a1 * a1 * sp * (q * l / 2.0) / ei; // Gl. B.10 mit V am Auflager
        (Forces { n_c, n_t: s.e2 * s.a2 * a2 * m / ei, m_c: s.e1 * s.i1 * m / ei, m_t: s.e2 * s.i2 * m / ei }, f_notch)
    };
    let (ei0, g10, ..) = gamma_props(&section(c, sets[0]), sets[0].k, sp, l);
    let mut checks = Vec::new();
    let mut f_max: f64 = 0.0;
    for (tag, st) in [("t0", sets[1]), ("tinf", sets[2])] {
        for (combo, q, kmod) in uls_combos(c) {
            let (fr, fnotch) = forces(st, q);
            f_max = f_max.max(fnotch);
            push_checks(c, &mut checks, &format!("{tag}/{combo}"), &fr, q, kmod, fnotch);
        }
    }
    let (gk, qk) = (c.p.lasten.g_k_kN_m, c.p.lasten.q_k_kN_m);
    let w_inst = w(sets[0], gk + qk);
    let w_fin = w(sets[3], gk) + w(sets[4], qk);
    sls_checks(c, &mut checks, w_inst, w_fin);
    Ok(finish("gamma (EN 1995-1-1 Anh. B, s = l_s)", w_inst, w_fin, f_max, vec![], Some(ei0), Some(g10), checks, None))
}

fn uls_combos(c: &Ctx) -> [(&'static str, f64, f64); 2] {
    let (d, g, q) = (&c.p.design, c.p.lasten.g_k_kN_m, c.p.lasten.q_k_kN_m);
    [("G", d.gamma_G * g, d.kmod_perm), ("G+Q", d.gamma_G * g + d.gamma_Q * q, d.kmod_medium)]
}

fn run_discrete(c: &Ctx, sets: &[Stiff; 5]) -> Result<MethodOut, crate::ec2::InputError> {
    let l = c.p.geometry.L_sp_mm;
    let le = c.p.design.le_max_mm;
    let fem = |st: Stiff, q: f64| fem2l::solve(l, &section(c, st), &c.xs, st.k, q, le).map_err(crate::ec2::InputError);
    let mut checks = Vec::new();
    let (mut f_max, mut forces_kn, mut res) = (0.0_f64, vec![], None);
    for (tag, st) in [("t0", sets[1]), ("tinf", sets[2])] {
        for (combo, q, kmod) in uls_combos(c) {
            let r = fem(st, q)?;
            let fn_max = r.notch_forces_n.iter().cloned().fold(0.0, f64::max);
            if fn_max >= f_max { f_max = fn_max; forces_kn = r.notch_forces_n.iter().map(|f| f / 1e3).collect(); }
            if res.is_none() { res = Some((r.res_v_n / 1e3, r.res_h_n / 1e3, r.res_m_nmm / 1e6)); }
            let worst = worst_section(c, &r, kmod);
            push_checks(c, &mut checks, &format!("{tag}/{combo}"), &worst, q, kmod, fn_max);
        }
    }
    let (gk, qk) = (c.p.lasten.g_k_kN_m, c.p.lasten.q_k_kN_m);
    let w_inst = fem(sets[0], gk + qk)?.w_max_mm;
    let w_fin = fem(sets[3], gk)?.w_max_mm + fem(sets[4], qk)?.w_max_mm;
    sls_checks(c, &mut checks, w_inst, w_fin);
    let out = finish("discrete (Zweischichtbalken, Kerven als Einzelfedern)", w_inst, w_fin, f_max, forces_kn, None, None, checks, res);
    Ok(out)
}

/// Stelle mit maximaler Holzausnutzung (Zug + Biegung) entlang des Trägers.
fn worst_section(c: &Ctx, r: &fem2l::FemResult, kmod: f64) -> Forces {
    let (ft_d, fm_d) = timber_strengths(c, kmod);
    let g = &c.p.geometry;
    let (a2, w2) = (g.b_wood_mm * g.h_wood_mm, g.b_wood_mm * g.h_wood_mm.powi(2) / 6.0);
    let eta = |s: &(f64, f64, f64, f64, f64)| (s.2 / a2) / ft_d + (s.4 / w2).abs() / fm_d;
    let s = r.sections.iter().max_by(|a, b| eta(a).partial_cmp(&eta(b)).expect("keine NaN")).expect("≥ 1 Element");
    Forces { n_c: s.1, n_t: s.2, m_c: s.3, m_t: s.4 }
}

fn timber_strengths(c: &Ctx, kmod: f64) -> (f64, f64) {
    let kh = (600.0 / c.p.geometry.h_wood_mm).powf(0.1).min(1.1); // EC5 §3.3(3), BSH
    let gm = c.p.design.gamma_M;
    (kh * kmod * c.ft[1] / gm, kh * kmod * c.ft[0] / gm)
}

fn push_checks(c: &Ctx, out: &mut Vec<Check>, tag: &str, f: &Forces, q: f64, kmod: f64, f_notch: f64) {
    let (g, n, d) = (&c.p.geometry, &c.p.kerven, &c.p.design);
    let (ft_d, fm_d) = timber_strengths(c, kmod);
    let (fc0d, fvd) = (kmod * c.ft[2] / d.gamma_M, kmod * c.ft[3] / d.gamma_M);
    let (a1, w1) = (g.b_concrete_mm * g.h_concrete_mm, g.b_concrete_mm * g.h_concrete_mm.powi(2) / 6.0);
    let (a2, w2) = (g.b_wood_mm * g.h_wood_mm, g.b_wood_mm * g.h_wood_mm.powi(2) / 6.0);
    let (st, sm) = (f.n_t / a2, f.m_t.abs() / w2);
    let eta_t = st / ft_d + sm / fm_d;
    out.push(Check { id: format!("{tag} Holz Zug+Biegung"), ref_: "EC5 §6.2.3 Gl. 6.17".into(), E_d: eta_t, R_d: 1.0, eta: eta_t });
    let sc = (f.n_c / a1 - f.m_c.abs() / w1).abs();
    let fcd = d.alpha_cc * c.fc[0] / d.gamma_c;
    out.push(Check { id: format!("{tag} Beton Druck OK"), ref_: "EC2 §3.1.6".into(), E_d: sc, R_d: fcd, eta: sc / fcd });
    let v = q * g.L_sp_mm / 2.0; // N
    let tau = 1.5 * v / (d.k_cr * g.b_wood_mm * g.h_wood_mm);
    out.push(Check { id: format!("{tag} Holz Schub Auflager"), ref_: "EC5 §6.1.7 (V voll im Holz, konservativ)".into(), E_d: tau, R_d: fvd, eta: tau / fvd });
    let f_rd = (n.b_K_mm * n.t_K_mm * fc0d).min(n.b_K_mm * n.l_V_mm.min(d.k_lv * n.t_K_mm) * fvd);
    out.push(Check { id: format!("{tag} Kerve Holz"), ref_: "VERIFY TS 19103 (vereinfacht)".into(), E_d: f_notch / 1e3, R_d: f_rd / 1e3, eta: f_notch / f_rd });
}

fn sls_checks(c: &Ctx, out: &mut Vec<Check>, w_inst: f64, w_fin: f64) {
    let (l, d) = (c.p.geometry.L_sp_mm, &c.p.design);
    let (wi, wf) = (l / d.w_inst_limit, l / d.w_fin_limit);
    out.push(Check { id: format!("SLS w_inst ≤ L/{}", d.w_inst_limit), ref_: "EC5 §7.2 (NA-Grenzwert prüfen)".into(), E_d: w_inst, R_d: wi, eta: w_inst / wi });
    out.push(Check { id: format!("SLS w_fin ≤ L/{}", d.w_fin_limit), ref_: "EC5 §7.2, §2.2.3".into(), E_d: w_fin, R_d: wf, eta: w_fin / wf });
}

#[allow(clippy::too_many_arguments)]
fn finish(method: &str, w_inst: f64, w_fin: f64, f_max: f64, forces: Vec<f64>, ei0: Option<f64>, g1: Option<f64>,
          checks: Vec<Check>, res: Option<(f64, f64, f64)>) -> MethodOut {
    let eta_max = checks.iter().map(|c| c.eta).fold(0.0, f64::max);
    MethodOut { method: method.into(), w_inst_mm: w_inst, w_fin_mm: w_fin, F_notch_max_kN: f_max / 1e3,
                notch_forces_kN: forces, EI_ef_t0_kNm2: ei0.map(|e| e / 1e9), gamma_1_t0: g1, checks, eta_max,
                residual_V_kN: res.map(|r| r.0), residual_H_kN: res.map(|r| r.1), residual_M_kNm: res.map(|r| r.2) }
}
