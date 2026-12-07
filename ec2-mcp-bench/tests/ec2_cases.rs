//! Integrationstests: Testset (alle Cases), Gleichgewicht, Rust↔Python-Gleichheit, Pipeline-Sandbox.
use ec2_mcp_bench::bench::{self, Target};
use ec2_mcp_bench::{dispatch, pipeline};
use serde_json::{json, Value};

const MANIFEST: &str = env!("CARGO_MANIFEST_DIR");

fn testset() -> Value {
    let raw = std::fs::read_to_string(format!("{MANIFEST}/testset/ec2_testset.json")).unwrap();
    serde_json::from_str(&raw).unwrap()
}

fn assert_case(t: &mut dyn Target, case: &Value) {
    let id = case["id"].as_str().unwrap();
    let r = t.call(case["tool"].as_str().unwrap(), &case["arguments"]);
    if case["expect_error"].as_bool().unwrap_or(false) {
        assert!(r.is_err(), "{id}: Fehler erwartet, erhalten {r:?}");
        return;
    }
    let out = r.unwrap_or_else(|e| panic!("{id}: {e}"));
    for c in bench::check_expected(&out, &case["expected"], 1e-6) {
        assert!(c.passed, "{id}.{}: {}", c.field, c.detail);
    }
}

#[test]
fn testset_inproc_and_jsonrpc() {
    let ts = testset();
    for case in ts["cases"].as_array().unwrap() {
        assert_case(&mut bench::InProc, case);
        assert_case(&mut bench::JsonRpc::new(), case);
    }
}

/// ΣM = 0: As·fyd·z = M_Ed für ein Raster aus M_Ed, d, fck (nur Fälle K <= K').
#[test]
fn flexure_equilibrium_grid() {
    for m in [5.0_f64, 20.0, 35.4, 60.0, 90.0] {
        for d in [120.0, 144.0, 200.0, 250.0] {
            for fck in [20.0, 25.0, 30.0, 40.0, 50.0] {
                let a = json!({"M_Ed_kNm": m, "b_mm": 1000, "d_mm": d, "f_ck_MPa": fck, "f_yk_MPa": 500});
                let o = dispatch("ec2_flexure_singly_reinforced", &a).unwrap();
                if o["status"] != "PASS" { continue; }
                let res = o["equilibrium_residual_kNm"].as_f64().unwrap();
                assert!(res.abs() < 1e-9 * m.max(1.0), "M={m} d={d} fck={fck}: Residuum {res}");
                assert!(o["z_mm"].as_f64().unwrap() <= 0.95 * d + 1e-12);
            }
        }
    }
}

/// Kreuzvalidierung: Python-Referenzserver liefert bit-identische Ergebnisse (IEEE-754 f64).
#[test]
fn rust_python_bit_identical() {
    let py = format!("python3 -I {MANIFEST}/python/ec2_mcp_ref.py");
    let Ok(mut srv) = bench::StdioServer::spawn(&py) else {
        eprintln!("python3 nicht verfügbar – Test übersprungen");
        return;
    };
    for case in testset()["cases"].as_array().unwrap() {
        let (tool, args) = (case["tool"].as_str().unwrap(), &case["arguments"]);
        match (dispatch(tool, args), srv.call(tool, args)) {
            (Ok(r), Ok(p)) => assert_eq!(r, p, "{}: Rust != Python", case["id"]),
            (Err(_), Err(_)) => {}
            (r, p) => panic!("{}: Rust {r:?} vs Python {p:?}", case["id"]),
        }
    }
}

#[test]
fn pipeline_slab_check_deterministic() {
    let src = std::fs::read_to_string(format!("{MANIFEST}/pipelines/ec2_slab_check.yaml")).unwrap();
    let p = pipeline::parse_yaml(&src).unwrap();
    let e = pipeline::sandbox_engine();
    let r1 = pipeline::run(&p, &e).unwrap();
    let r2 = pipeline::run(&p, &e).unwrap();
    assert!(r1.passed);
    assert_eq!(r1.result_hash, r2.result_hash);
    let rebar = &r1.steps.iter().find(|s| s.id == "rebar").unwrap().output;
    assert_eq!((rebar["phi_mm"].as_i64(), rebar["s_mm"].as_i64()), (Some(12), Some(150)));
}

fn one_step(rhai: &str) -> Result<pipeline::RunReport, String> {
    let y = format!("pipeline: t\nversion: '0'\ninputs: {{}}\nsteps:\n  - id: s\n    rhai: '{rhai}'\n");
    pipeline::run(&pipeline::parse_yaml(&y)?, &pipeline::sandbox_engine())
}

#[test]
fn sandbox_limits() {
    assert!(one_step("loop { }").unwrap_err().contains("operations"), "Endlosschleife muss abbrechen");
    assert!(one_step("eval(\"1\")").is_err(), "eval muss deaktiviert sein");
    assert!(one_step("1 + 1").is_ok());
}

#[test]
fn pipeline_rejects_unknown_yaml_keys() {
    let y = "pipeline: t\nversion: '0'\ninputs: {}\nsteps:\n  - id: s\n    rhai: '1'\n    shell: 'rm -rf /'\n";
    assert!(pipeline::parse_yaml(y).is_err());
}
