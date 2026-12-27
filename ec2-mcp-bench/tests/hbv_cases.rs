//! HBV-Validierung: diskretes Kervenmodell gegen geschlossene Lösungen + Pipeline/Gates.
use ec2_mcp_bench::fem2l::{self, Section};
use ec2_mcp_bench::{dispatch, pipeline};
use serde_json::Value;
use std::path::Path;

const MANIFEST: &str = env!("CARGO_MANIFEST_DIR");
const L: f64 = 7780.0;
const Q: f64 = 8.44; // N/mm = kN/m

fn sec() -> Section { // HBV_TYP01: C30/37 675×140, GL24h 200×360
    Section { e1: 33_000.0, a1: 675.0 * 140.0, i1: 675.0 * 140f64.powi(3) / 12.0, h1: 140.0,
              e2: 11_500.0, a2: 200.0 * 360.0, i2: 200.0 * 360f64.powi(3) / 12.0, h2: 360.0 }
}

fn w_udl(ei: f64) -> f64 { 5.0 * Q * L.powi(4) / (384.0 * ei) }

/// Federn äquidistant im Abstand s über die ganze Länge (ohne Auflagerknoten).
fn uniform(s: f64) -> Vec<f64> { (1..).map(|i| i as f64 * s).take_while(|&x| x < L - 1.0).collect() }

#[test]
fn limit_rigid_connection() {
    let s = sec();
    let a = (s.h1 + s.h2) / 2.0;
    let (ea1, ea2) = (s.e1 * s.a1, s.e2 * s.a2);
    let ei_rigid = s.e1 * s.i1 + s.e2 * s.i2 + ea1 * ea2 / (ea1 + ea2) * a * a; // Steiner, volle Verbundwirkung
    let r = fem2l::solve(L, &s, &uniform(50.0), 1e12, Q, 50.0).unwrap();
    let dev = r.w_max_mm / w_udl(ei_rigid) - 1.0;
    assert!(dev.abs() < 5e-3, "starr: Abweichung {dev}");
}

#[test]
fn limit_no_connection() {
    let s = sec();
    let r = fem2l::solve(L, &s, &uniform(50.0), 1.0, Q, 50.0).unwrap();
    let dev = r.w_max_mm / w_udl(s.e1 * s.i1 + s.e2 * s.i2) - 1.0;
    assert!(dev.abs() < 5e-3, "ohne Verbund: Abweichung {dev}");
}

/// Dicht verteilte Federn ≈ kontinuierliche Fuge → γ-Verfahren (EC5 Anh. B) innerhalb 2 %.
#[test]
fn smeared_matches_gamma_method() {
    let s = sec();
    for (sp, k) in [(100.0, 30_000.0), (100.0, 240_000.0), (200.0, 100_000.0)] {
        let (ea1, ea2, a) = (s.e1 * s.a1, s.e2 * s.a2, (s.h1 + s.h2) / 2.0);
        let g1 = 1.0 / (1.0 + std::f64::consts::PI.powi(2) * ea1 * sp / (k * L * L));
        let a2 = g1 * ea1 * a / (g1 * ea1 + ea2);
        let ei = s.e1 * s.i1 + s.e2 * s.i2 + g1 * ea1 * (a - a2).powi(2) + ea2 * a2 * a2;
        let r = fem2l::solve(L, &s, &uniform(sp), k, Q, 50.0).unwrap();
        let dev = r.w_max_mm / w_udl(ei) - 1.0;
        assert!(dev.abs() < 0.02, "s={sp} K={k}: FEM {} vs γ {} ({dev:+.4})", r.w_max_mm, w_udl(ei));
    }
}

#[test]
fn equilibrium_and_symmetry_discrete() {
    let xs = [540.0, 1390.0, 2240.0, 3090.0, 4690.0, 5540.0, 6390.0, 7240.0];
    let r = fem2l::solve(L, &sec(), &xs, 160_000.0, Q, 50.0).unwrap();
    assert!(r.res_v_n.abs() < 1e-6 * Q * L, "ΣV {}", r.res_v_n);
    assert!(r.res_h_n.abs() < 1e-6, "ΣH {}", r.res_h_n);
    assert!(r.res_m_nmm.abs() < 1e-9 * Q * L * L / 8.0, "ΣM {}", r.res_m_nmm);
    let f = &r.notch_forces_n;
    for i in 0..4 { assert!((f[i] - f[7 - i]).abs() < 1e-6 * f[0], "Symmetrie Kerve {i}"); }
    assert!(f.windows(2).take(3).all(|w| w[0] > w[1]), "Kervenkraft nimmt zur Mitte ab");
    let total: f64 = f[..4].iter().sum(); // ΣH: Σ F (halbe Spannweite) = |N_c(L/2)|
    assert!(total > 0.0);
}

/// Mesh-Konvergenz: Elementlänge 100 → 25 mm ändert w_max < 0.1 % (Hermite exakt für Gleichlast).
#[test]
fn mesh_independence() {
    let xs = [540.0, 1390.0, 2240.0, 3090.0, 4690.0, 5540.0, 6390.0, 7240.0];
    let w100 = fem2l::solve(L, &sec(), &xs, 160_000.0, Q, 100.0).unwrap().w_max_mm;
    let w25 = fem2l::solve(L, &sec(), &xs, 160_000.0, Q, 25.0).unwrap().w_max_mm;
    assert!((w100 / w25 - 1.0).abs() < 1e-3, "{w100} vs {w25}");
}

fn run_variant(file: &str) -> pipeline::RunReport {
    let mut p = pipeline::load(&Path::new(MANIFEST).join("pipelines/hbv_typ01.yaml")).unwrap();
    let raw = std::fs::read_to_string(Path::new(MANIFEST).join("inputs").join(file)).unwrap();
    p.inputs = serde_json::from_str(&raw).unwrap();
    pipeline::run(&p, &pipeline::sandbox_engine()).unwrap()
}

fn step<'a>(r: &'a pipeline::RunReport, id: &str) -> &'a pipeline::StepTrace { r.steps.iter().find(|s| s.id == id).unwrap() }

#[test]
fn gate_blocks_original_bestellschein() {
    let r = run_variant("hbv_typ01_bestellschein.json");
    assert!(!r.passed);
    assert_eq!(step(&r, "gates").output["passed"], Value::Bool(false));
    assert!(step(&r, "gates").output["text"].as_str().unwrap().starts_with("G2"));
    assert!(step(&r, "tcc").skipped, "Rechenkern darf bei FAIL-Gate nicht laufen");
}

#[test]
fn gate_null_triggers_rueckfrage() {
    let r = run_variant("hbv_typ01_missing_tK.json");
    assert!(step(&r, "gates").output["text"].as_str().unwrap().contains("t_K_mm = null"));
    assert!(step(&r, "tcc").skipped);
}

#[test]
fn rev1_computes_and_is_reproducible() {
    let (r1, r2) = (run_variant("hbv_typ01_rev1_lV440.json"), run_variant("hbv_typ01_rev1_lV440.json"));
    assert_eq!(r1.result_hash, r2.result_hash);
    let tcc = &step(&r1, "tcc").output;
    assert!((tcc["gamma"]["EI_ef_t0_kNm2"].as_f64().unwrap() - 43_715.0).abs() < 1.0); // Handrechnung
    assert!((tcc["gamma"]["w_inst_mm"].as_f64().unwrap() - 9.21).abs() < 0.01);
    for a in r1.asserts.iter().filter(|a| !a.expr.contains("status")) { assert!(a.passed, "{}", a.expr); }
}

#[test]
fn hbv_tool_rejects_hallucinated_keys() {
    let raw = std::fs::read_to_string(Path::new(MANIFEST).join("inputs/hbv_typ01_rev1_lV440.json")).unwrap();
    let mut v: Value = serde_json::from_str(&raw).unwrap();
    v["kerven"]["Kerventiefe"] = 35.into();
    assert!(dispatch("hbv_tcc_beam", &v).is_err());
}
