//! YAML-Pipeline-Runner.
//! Aufruf: `ec2-pipeline <pipeline.yaml> [--inputs stufe1.json] [--report-out bericht.md] [--repeat N]`
//! - `--inputs`: ersetzt `inputs` der YAML durch das JSON aus Stufe 1 (LLM-Parser), Schema = Tool-Typen.
//! - `--report-out`: rendert `report_template` deterministisch (Zahlen ausschließlich aus dem Kontext).
//!
//! Ausgabe: JSON-Trace auf stdout; Exit 1 bei FAIL oder nicht reproduzierbarem result_hash.
use ec2_mcp_bench::pipeline;
use std::path::PathBuf;

fn arg(args: &[String], flag: &str) -> Option<String> {
    args.iter().position(|a| a == flag).and_then(|i| args.get(i + 1).cloned())
}

fn die(msg: String, code: i32) -> ! {
    eprintln!("{msg}");
    std::process::exit(code)
}

fn main() {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let Some(path) = args.first().map(PathBuf::from) else {
        die("Aufruf: ec2-pipeline <pipeline.yaml> [--inputs f.json] [--report-out f.md] [--repeat N]".into(), 2)
    };
    let repeat: usize = arg(&args, "--repeat").and_then(|s| s.parse().ok()).unwrap_or(1).max(1);
    let mut p = pipeline::load(&path).unwrap_or_else(|e| die(e, 2));
    if let Some(f) = arg(&args, "--inputs") {
        let raw = std::fs::read_to_string(&f).unwrap_or_else(|e| die(format!("{f}: {e}"), 2));
        p.inputs = serde_json::from_str(&raw).unwrap_or_else(|e| die(format!("{f}: kein JSON-Objekt: {e}"), 2));
    }
    let engine = pipeline::sandbox_engine();
    let mut hashes = std::collections::BTreeSet::new();
    let mut times = Vec::with_capacity(repeat);
    let mut last = None;
    for _ in 0..repeat {
        let r = pipeline::run(&p, &engine).unwrap_or_else(|e| die(format!("ABBRUCH: {e}"), 1));
        hashes.insert(r.result_hash.clone());
        times.push(r.total_us);
        last = Some(r);
    }
    let r = last.expect("repeat >= 1");
    println!("{}", serde_json::to_string_pretty(&r).expect("serialisierbar"));
    if let (Some(out), Some(tpl)) = (arg(&args, "--report-out"), &p.report_template) {
        let t = std::fs::read_to_string(tpl).unwrap_or_else(|e| die(format!("{tpl}: {e}"), 2));
        std::fs::write(&out, pipeline::render(&t, &r)).unwrap_or_else(|e| die(format!("{out}: {e}"), 2));
        eprintln!("Bericht: {out}");
    }
    if repeat > 1 {
        times.sort_by(|a, b| a.partial_cmp(b).expect("keine NaN"));
        eprintln!("repeat={repeat}: median {:.1} µs, p95 {:.1} µs, distinct result_hash = {}",
                  times[repeat / 2], times[(repeat - 1) * 95 / 100], hashes.len());
    }
    std::process::exit(if r.passed && hashes.len() == 1 { 0 } else { 1 });
}
