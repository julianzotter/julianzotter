//! EC2-Nachweise (EN 1992-1-1:2004 + AC:2010) als reine, deterministische Funktionen.
//!
//! Einheitenkonvention (Ein-/Ausgabe): Kräfte kN, Momente kNm, Längen mm, Spannungen MPa (= N/mm²).
//! Intern wird auf N und N·mm umgerechnet; jede Umrechnung steht explizit im Code.

use serde::{Deserialize, Serialize};

/// Fehler bei unzulässigen Eingaben (fail-closed: kein Ergebnis statt geratener Zahl).
#[derive(Debug, Clone, PartialEq)]
pub struct InputError(pub String);

impl std::fmt::Display for InputError {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        write!(f, "InputError: {}", self.0)
    }
}

fn require_pos(name: &str, v: f64) -> Result<(), InputError> {
    if v.is_finite() && v > 0.0 {
        Ok(())
    } else {
        Err(InputError(format!("{name} muss endlich und > 0 sein (ist {v})")))
    }
}

fn require_nonneg(name: &str, v: f64) -> Result<(), InputError> {
    if v.is_finite() && v >= 0.0 {
        Ok(())
    } else {
        Err(InputError(format!("{name} muss endlich und >= 0 sein (ist {v})")))
    }
}

fn default_gamma_c() -> f64 { 1.5 } // EN 1992-1-1 Tab. 2.1N (ständig/vorübergehend)
fn default_gamma_s() -> f64 { 1.15 } // EN 1992-1-1 Tab. 2.1N
fn default_k_prime() -> f64 { 0.168 } // Concrete Centre WE Vol.1 (x/d <= 0.45, UK-NA); NDP-abhängig
fn default_alpha_cc() -> f64 { 1.0 } // EN 1992-1-1 §3.1.6(1) empf. Wert; UK-NA 0.85
fn default_c_vrdmax() -> f64 { 0.4 } // EN 1992-1-1 §6.4.5(3) Anm., empf. Wert seit AC:2010

/// fctm nach EN 1992-1-1 Tab. 3.1 (fck <= 50 MPa: 0.30·fck^(2/3); sonst 2.12·ln(1+fcm/10)).
pub fn fctm(f_ck: f64) -> f64 {
    if f_ck <= 50.0 {
        0.30 * f_ck.powf(2.0 / 3.0)
    } else {
        2.12 * (1.0 + (f_ck + 8.0) / 10.0).ln()
    }
}

// ---------------------------------------------------------------------------------------------
// TC1 – Biegung, einfach bewehrter Rechteckquerschnitt (§6.1, Spannungsblock §3.1.7(3))
// ---------------------------------------------------------------------------------------------

#[derive(Debug, Clone, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct FlexureIn {
    #[serde(rename = "M_Ed_kNm")] pub m_ed_knm: f64,
    pub b_mm: f64,
    pub d_mm: f64,
    #[serde(rename = "f_ck_MPa")] pub f_ck: f64,
    #[serde(rename = "f_yk_MPa")] pub f_yk: f64,
    #[serde(default = "default_gamma_s")] pub gamma_s: f64,
    #[serde(rename = "K_prime", default = "default_k_prime")] pub k_prime: f64,
}

#[derive(Debug, Clone, Serialize, PartialEq)]
pub struct FlexureOut {
    #[serde(rename = "K")] pub k: f64,
    #[serde(rename = "K_prime")] pub k_prime: f64,
    pub z_mm: f64,
    pub z_capped_095d: bool,
    pub f_yd_MPa: f64,
    pub As_req_mm2: f64,
    pub As_min_mm2: f64,
    /// Gleichgewicht ΣM = 0: As·fyd·z − M_Ed  [kNm], muss ≈ 0 sein.
    pub equilibrium_residual_kNm: f64,
    pub status: String,
}

/// K-Verfahren (Concrete Centre, "How to design concrete structures using EC2", Kap. Beams):
/// K = M/(b·d²·fck); z = d/2·[1+√(1−3.53K)] ≤ 0.95d; As = M/(fyd·z).
/// As,min nach §9.2.1.1(1) Gl. (9.1N): max(0.26·fctm/fyk·b·d; 0.0013·b·d).
pub fn flexure_singly(p: &FlexureIn) -> Result<FlexureOut, InputError> {
    for (n, v) in [("M_Ed_kNm", p.m_ed_knm), ("b_mm", p.b_mm), ("d_mm", p.d_mm),
                   ("f_ck_MPa", p.f_ck), ("f_yk_MPa", p.f_yk), ("gamma_s", p.gamma_s), ("K_prime", p.k_prime)] {
        require_pos(n, v)?;
    }
    let m_nmm = p.m_ed_knm * 1.0e6; // kNm -> N·mm
    let k = m_nmm / (p.b_mm * p.d_mm * p.d_mm * p.f_ck); // [-]
    let f_yd = p.f_yk / p.gamma_s; // MPa
    let as_min = (0.26 * fctm(p.f_ck) / p.f_yk * p.b_mm * p.d_mm).max(0.0013 * p.b_mm * p.d_mm);
    if k > p.k_prime {
        return Ok(FlexureOut {
            k, k_prime: p.k_prime, z_mm: f64::NAN, z_capped_095d: false, f_yd_MPa: f_yd,
            As_req_mm2: f64::NAN, As_min_mm2: as_min, equilibrium_residual_kNm: f64::NAN,
            status: "COMPRESSION_REINF_REQUIRED".into(),
        });
    }
    let z_raw = p.d_mm / 2.0 * (1.0 + (1.0 - 3.53 * k).sqrt()); // mm
    let z = z_raw.min(0.95 * p.d_mm);
    let as_req = m_nmm / (f_yd * z); // mm²
    let residual = as_req * f_yd * z / 1.0e6 - p.m_ed_knm; // N·mm -> kNm
    Ok(FlexureOut {
        k, k_prime: p.k_prime, z_mm: z, z_capped_095d: z_raw > 0.95 * p.d_mm, f_yd_MPa: f_yd,
        As_req_mm2: as_req, As_min_mm2: as_min, equilibrium_residual_kNm: residual,
        status: "PASS".into(),
    })
}

// ---------------------------------------------------------------------------------------------
// TC2a – Querkraft ohne Querkraftbewehrung, EN 1992-1-1 §6.2.2(1) Gl. (6.2a/b)
// ---------------------------------------------------------------------------------------------

#[derive(Debug, Clone, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct ShearEnIn {
    #[serde(rename = "f_ck_MPa")] pub f_ck: f64,
    pub d_mm: f64,
    pub b_w_mm: f64,
    pub rho_l: f64,
    #[serde(default = "default_gamma_c")] pub gamma_c: f64,
    #[serde(rename = "sigma_cp_MPa", default)] pub sigma_cp: f64,
    #[serde(rename = "V_Ed_kN", default)] pub v_ed_kn: Option<f64>,
}

#[derive(Debug, Clone, Serialize, PartialEq)]
pub struct ShearEnOut {
    pub C_Rd_c: f64,
    pub k: f64,
    pub rho_l_used: f64,
    pub v_min_MPa: f64,
    pub v_Rd_c_MPa: f64,
    pub V_Rd_c_kN: f64,
    pub utilization: Option<f64>,
    pub status: String,
}

/// V_Rd,c = [C_Rd,c·k·(100·ρl·fck)^(1/3) + k1·σcp]·bw·d ≥ (v_min + k1·σcp)·bw·d
/// C_Rd,c = 0.18/γc, k = 1+√(200/d) ≤ 2.0, ρl ≤ 0.02, k1 = 0.15, v_min = 0.035·k^1.5·fck^0.5
/// (empfohlene Werte; NDP gem. Nationalem Anhang prüfen, z. B. ÖNORM B 1992-1-1).
pub fn shear_vrdc_en(p: &ShearEnIn) -> Result<ShearEnOut, InputError> {
    for (n, v) in [("f_ck_MPa", p.f_ck), ("d_mm", p.d_mm), ("b_w_mm", p.b_w_mm), ("gamma_c", p.gamma_c)] {
        require_pos(n, v)?;
    }
    require_nonneg("rho_l", p.rho_l)?;
    require_nonneg("sigma_cp_MPa", p.sigma_cp)?;
    let c_rdc = 0.18 / p.gamma_c;
    let k = (1.0 + (200.0 / p.d_mm).sqrt()).min(2.0);
    let rho = p.rho_l.min(0.02);
    let k1 = 0.15;
    let sigma_cp = p.sigma_cp.min(0.2 * p.f_ck / p.gamma_c); // σcp < 0.2·fcd (αcc = 1)
    let v_c = c_rdc * k * (100.0 * rho * p.f_ck).cbrt() + k1 * sigma_cp; // MPa
    let v_min = 0.035 * k.powf(1.5) * p.f_ck.sqrt(); // MPa
    let v_rdc = v_c.max(v_min + k1 * sigma_cp);
    let v_rdc_kn = v_rdc * p.b_w_mm * p.d_mm / 1.0e3; // N -> kN
    let (util, status) = utilization(p.v_ed_kn, v_rdc_kn)?;
    Ok(ShearEnOut { C_Rd_c: c_rdc, k, rho_l_used: rho, v_min_MPa: v_min, v_Rd_c_MPa: v_rdc,
                    V_Rd_c_kN: v_rdc_kn, utilization: util, status })
}

fn utilization(e_d: Option<f64>, r_d: f64) -> Result<(Option<f64>, String), InputError> {
    match e_d {
        None => Ok((None, "RESISTANCE_ONLY".into())),
        Some(e) => {
            require_nonneg("V_Ed_kN", e)?;
            let eta = e / r_d;
            Ok((Some(eta), if eta <= 1.0 { "PASS".into() } else { "FAIL".into() }))
        }
    }
}

// ---------------------------------------------------------------------------------------------
// TC2b – Altformat ENV 1992-1-1:1991 §4.3.2.3 (V_Rd1 mit τ_Rd) – nur zur Reproduktion des Inputs
// ---------------------------------------------------------------------------------------------

#[derive(Debug, Clone, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct ShearEnvIn {
    #[serde(rename = "tau_Rd_MPa")] pub tau_rd: f64,
    pub k_factor: f64,
    pub rho_1: f64,
    pub b_w_mm: f64,
    pub d_mm: f64,
    #[serde(rename = "sigma_cp_MPa", default)] pub sigma_cp: f64,
}

#[derive(Debug, Clone, Serialize, PartialEq)]
pub struct ShearEnvOut {
    pub v_Rd1_MPa: f64,
    pub V_Rd1_kN: f64,
    pub norm_basis: String,
}

/// V_Rd1 = [τ_Rd·k·(1.2 + 40·ρ1) + 0.15·σcp]·bw·d   (ENV, nicht EN 1992-1-1:2004!)
pub fn shear_vrd1_env(p: &ShearEnvIn) -> Result<ShearEnvOut, InputError> {
    for (n, v) in [("tau_Rd_MPa", p.tau_rd), ("k_factor", p.k_factor), ("b_w_mm", p.b_w_mm), ("d_mm", p.d_mm)] {
        require_pos(n, v)?;
    }
    require_nonneg("rho_1", p.rho_1)?;
    let rho = p.rho_1.min(0.02); // ENV: ρ1 ≤ 0.02
    let v = p.tau_rd * p.k_factor * (1.2 + 40.0 * rho) + 0.15 * p.sigma_cp; // MPa
    Ok(ShearEnvOut { v_Rd1_MPa: v, V_Rd1_kN: v * p.b_w_mm * p.d_mm / 1.0e3,
                     norm_basis: "ENV 1992-1-1:1991 §4.3.2.3 (LEGACY)".into() })
}

// ---------------------------------------------------------------------------------------------
// TC3 – Durchstanzen, Nachweis am Stützenanschnitt u0, EN 1992-1-1 §6.4.5(3) Gl. (6.53)
// ---------------------------------------------------------------------------------------------

#[derive(Debug, Clone, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct PunchingIn {
    #[serde(rename = "V_Ed_kN")] pub v_ed_kn: f64,
    pub beta: f64,
    pub u_0_mm: f64,
    pub d_mm: f64,
    #[serde(rename = "f_ck_MPa")] pub f_ck: f64,
    #[serde(default = "default_gamma_c")] pub gamma_c: f64,
    #[serde(default = "default_alpha_cc")] pub alpha_cc: f64,
    /// Beiwert c in v_Rd,max = c·ν·fcd (NDP): 0.4 empf. (AC:2010), 0.5 UK-NA / EN 2004 Erstausgabe.
    #[serde(default = "default_c_vrdmax")] pub c_vrdmax: f64,
    /// Optional vorgegebenes ν; sonst ν = 0.6·(1 − fck/250), Gl. (6.6N).
    #[serde(default)] pub nu_factor: Option<f64>,
}

#[derive(Debug, Clone, Serialize, PartialEq)]
pub struct PunchingOut {
    pub nu: f64,
    pub f_cd_MPa: f64,
    pub v_Ed_MPa: f64,
    pub v_Rd_max_MPa: f64,
    pub utilization: f64,
    pub status: String,
}

/// v_Ed = β·V_Ed/(u0·d) ≤ v_Rd,max = c·ν·fcd ; fcd = αcc·fck/γc (§3.1.6(1) Gl. 3.15).
pub fn punching_column_face(p: &PunchingIn) -> Result<PunchingOut, InputError> {
    for (n, v) in [("V_Ed_kN", p.v_ed_kn), ("beta", p.beta), ("u_0_mm", p.u_0_mm), ("d_mm", p.d_mm),
                   ("f_ck_MPa", p.f_ck), ("gamma_c", p.gamma_c), ("alpha_cc", p.alpha_cc), ("c_vrdmax", p.c_vrdmax)] {
        require_pos(n, v)?;
    }
    if p.beta < 1.0 {
        return Err(InputError(format!("beta muss >= 1.0 sein (ist {})", p.beta)));
    }
    let nu = match p.nu_factor {
        Some(n) => { require_pos("nu_factor", n)?; n }
        None => 0.6 * (1.0 - p.f_ck / 250.0),
    };
    let f_cd = p.alpha_cc * p.f_ck / p.gamma_c; // MPa
    let v_ed = p.beta * p.v_ed_kn * 1.0e3 / (p.u_0_mm * p.d_mm); // kN -> N ; N/mm² = MPa
    let v_rd_max = p.c_vrdmax * nu * f_cd;
    let eta = v_ed / v_rd_max;
    Ok(PunchingOut { nu, f_cd_MPa: f_cd, v_Ed_MPa: v_ed, v_Rd_max_MPa: v_rd_max, utilization: eta,
                     status: if eta <= 1.0 { "PASS".into() } else { "FAIL".into() } })
}
