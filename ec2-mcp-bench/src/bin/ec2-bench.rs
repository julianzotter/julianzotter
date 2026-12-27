//! EC2-MCP-Benchmark-Runner: validiert ein Testset gegen mehrere Targets und misst Latenzen.
//!
//! Aufruf (Beispiele):
//!   ec2-bench                                   # Default: L0 inproc, L1 jsonrpc, L2 stdio Rust-Server
//!   ec2-bench --iters 2000 --target "stdio:python3 -I python/ec2_mcp_ref.py"
//!   ec2-bench --json-out reports/run.json
use ec2_mcp_bench::bench::{self, Check, Stats, Target};
use serde::Serialize;
use serde_json::Value;
use std::path::PathBuf;

struct Opts { testset: PathBuf, iters: usize, warmup: usize, targets: Vec<String>, json_out: Option<PathBuf> }

#[derive(Serialize)]
struct CaseResult {
    target: String, case: String, tool: String, passed: bool, deterministic: bool,
    checks: Vec<Check>, error: Option<String>, latency: Stats, output: Option<Value>,
}

#[derive(Serialize)]
struct TargetInfo { target: String, cold_start_ms: Option<f64> }

fn parse_opts() -> Result<Opts, String> {
    let exe_dir = std::env::current_exe().map_err(|e| e.to_string())?
        .parent().map(PathBuf::from).unwrap_or_default();
    let mut o = Opts { testset: "testset/ec2_testset.json".into(), iters: 1000, warmup: 50,
                       targets: vec![], json_out: None };
    let mut it = std::env::args().skip(1);
    while let Some(a) = it.next() {
        let mut val = || it.next().ok_or(format!("Wert fehlt für {a}"));
        match a.as_str() {
            "--testset" => o.testset = val()?.into(),
            "--iters" => o.iters = val()?.parse().map_err(|e| format!("--iters: {e}"))?,
            "--warmup" => o.warmup = val()?.parse().map_err(|e| format!("--warmup: {e}"))?,
            "--target" => o.targets.push(val()?),
            "--json-out" => o.json_out = Some(val()?.into()),
            other => return Err(format!("unbekannte Option {other}")),
        }
    }
    if o.iters == 0 { return Err("--iters muss >= 1 sein".into()); }
    if o.targets.is_empty() {
        let srv = exe_dir.join("ec2-mcp");
        o.targets = vec!["inproc".into(), "jsonrpc".into(), format!("stdio:{}", srv.display())];
    }
    Ok(o)
}

fn make_target(spec: &str) -> Result<Box<dyn Target>, String> {
    match spec {
        "inproc" => Ok(Box::new(bench::InProc)),
        "jsonrpc" => Ok(Box::new(bench::JsonRpc::new())),
        s if s.starts_with("stdio:") => Ok(Box::new(bench::StdioServer::spawn(&s["stdio:".len()..])?)),
        other => Err(format!("unbekanntes Target '{other}' (inproc | jsonrpc | stdio:<cmd>)")),
    }
}

fn run_case(t: &mut dyn Target, case: &Value, tol: f64, o: &Opts) -> CaseResult {
    let id = case["id"].as_str().unwrap_or("?").to_string();
    let tool = case["tool"].as_str().unwrap_or("").to_string();
    let args = &case["arguments"];
    let expect_error = case["expect_error"].as_bool().unwrap_or(false);
    let first = t.call(&tool, args);
    let (passed, checks, error, output) = match (&first, expect_error) {
        (Err(e), true) => (true, vec![], Some(e.clone()), None),
        (Err(e), false) => (false, vec![], Some(e.clone()), None),
        (Ok(v), true) => (false, vec![], Some("Fehler erwartet, Ergebnis erhalten".into()), Some(v.clone())),
        (Ok(v), false) => {
            let c = bench::check_expected(v, &case["expected"], tol);
            (c.iter().all(|c| c.passed), c, None, Some(v.clone()))
        }
    };
    let (latency, deterministic) = bench::measure(t, &tool, args, o.warmup, o.iters);
    CaseResult { target: t.name(), case: id, tool, passed: passed && deterministic, deterministic,
                 checks, error, latency, output }
}

fn print_validation(results: &[CaseResult]) {
    println!("\n## 1  Validierung (Soll/Ist, Determinismus)\n");
    println!("| Target | Case | Status | max rel. Abw. | Determ. | Hinweis |");
    println!("|---|---|---|---:|:-:|---|");
    for r in results {
        let max_rel = r.checks.iter().filter_map(|c| c.rel_dev).fold(0.0_f64, f64::max);
        let failed: Vec<String> = r.checks.iter().filter(|c| !c.passed)
            .map(|c| format!("{}: {}", c.field, c.detail)).collect();
        let note = match (&r.error, failed.is_empty()) {
            (Some(e), _) => truncate(e, 70),
            (None, true) => String::new(),
            (None, false) => truncate(&failed.join("; "), 70),
        };
        println!("| {} | {} | {} | {:.1e} | {} | {} |", short(&r.target), r.case,
                 if r.passed { "✅ PASS" } else { "❌ FAIL" }, max_rel,
                 if r.deterministic { "✓" } else { "✗" }, note);
    }
}

fn print_latency(results: &[CaseResult], infos: &[TargetInfo]) {
    println!("\n## 2  Latenz pro Aufruf [µs] (warm, persistenter Prozess)\n");
    println!("| Target | Case | n | min | median | p95 | p99 | max |");
    println!("|---|---|---:|---:|---:|---:|---:|---:|");
    for r in results {
        let s = &r.latency;
        println!("| {} | {} | {} | {:.2} | {:.2} | {:.2} | {:.2} | {:.2} |", short(&r.target), r.case,
                 s.n, s.min_us, s.median_us, s.p95_us, s.p99_us, s.max_us);
    }
    println!("\n## 3  Kaltstart (spawn + initialize) [ms]\n");
    println!("| Target | Kaltstart |");
    println!("|---|---:|");
    for i in infos {
        let v = i.cold_start_ms.map(|c| format!("{c:.2}")).unwrap_or_else(|| "– (in-process)".into());
        println!("| {} | {} |", short(&i.target), v);
    }
}

fn print_audit(cases: &[Value], results: &[CaseResult]) {
    println!("\n## 4  Audit der Vorlage (original_claim vs. deterministisch)\n");
    println!("| Case | Feld | Vorlage | berechnet | Abw. [%] |");
    println!("|---|---|---:|---:|---:|");
    for c in cases {
        let (Some(id), Some(claim)) = (c["id"].as_str(), c["original_claim"].as_object()) else { continue };
        let Some(out) = results.iter().find(|r| r.case == id).and_then(|r| r.output.as_ref()) else { continue };
        for (f, v) in claim {
            let (Some(want), Some(got)) = (v.as_f64(), out[f].as_f64()) else { continue };
            println!("| {id} | {f} | {want} | {got:.4} | {:+.2} |", (want - got) / got * 100.0);
        }
    }
}

fn short(s: &str) -> String { truncate(s, 48) }
fn truncate(s: &str, n: usize) -> String {
    let s = s.replace('|', "/");
    if s.chars().count() <= n { s } else { s.chars().take(n).collect::<String>() + "…" }
}

fn main() {
    let o = parse_opts().unwrap_or_else(|e| { eprintln!("Fehler: {e}"); std::process::exit(2) });
    let raw = std::fs::read_to_string(&o.testset)
        .unwrap_or_else(|e| { eprintln!("Testset {}: {e}", o.testset.display()); std::process::exit(2) });
    let ts: Value = serde_json::from_str(&raw).expect("Testset ist kein gültiges JSON");
    let tol = ts["meta"]["default_tol_rel"].as_f64().unwrap_or(1e-6);
    let cases = ts["cases"].as_array().cloned().unwrap_or_default();
    println!("# EC2-MCP-Benchmark – {} Cases × {} Targets, iters={}, warmup={}",
             cases.len(), o.targets.len(), o.iters, o.warmup);
    let (mut results, mut infos) = (Vec::new(), Vec::new());
    for spec in &o.targets {
        let mut t = match make_target(spec) {
            Ok(t) => t,
            Err(e) => { eprintln!("Target übersprungen: {e}"); continue }
        };
        infos.push(TargetInfo { target: t.name(), cold_start_ms: t.cold_start().map(|d| d.as_secs_f64() * 1e3) });
        for c in &cases { results.push(run_case(t.as_mut(), c, tol, &o)); }
    }
    print_validation(&results);
    print_latency(&results, &infos);
    print_audit(&cases, &results);
    let n_fail = results.iter().filter(|r| !r.passed).count();
    println!("\n**Summe:** {} Läufe, {} FAIL", results.len(), n_fail);
    if let Some(p) = &o.json_out {
        let rep = serde_json::json!({"meta": ts["meta"], "targets": infos, "results": results});
        std::fs::write(p, serde_json::to_string_pretty(&rep).expect("serialisierbar")).expect("JSON-Report schreiben");
        println!("JSON-Report: {}", p.display());
    }
    std::process::exit(if n_fail == 0 { 0 } else { 1 });
}
