//! YAML-Pipeline-Runner. Aufruf: `ec2-pipeline pipelines/ec2_slab_check.yaml [--repeat N]`
//! Ausgabe: JSON-Report (Trace je Schritt, Asserts, result_hash) auf stdout; Exit 1 bei FAIL.
use ec2_mcp_bench::pipeline;

fn main() {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let Some(path) = args.first() else {
        eprintln!("Aufruf: ec2-pipeline <pipeline.yaml> [--repeat N]");
        std::process::exit(2);
    };
    let repeat: usize = match args.iter().position(|a| a == "--repeat") {
        Some(i) => args.get(i + 1).and_then(|s| s.parse().ok()).unwrap_or(1).max(1),
        None => 1,
    };
    let src = std::fs::read_to_string(path).unwrap_or_else(|e| { eprintln!("{path}: {e}"); std::process::exit(2) });
    let p = pipeline::parse_yaml(&src).unwrap_or_else(|e| { eprintln!("{e}"); std::process::exit(2) });
    let engine = pipeline::sandbox_engine();
    let mut last = None;
    let mut hashes = std::collections::BTreeSet::new();
    let mut times = Vec::with_capacity(repeat);
    for _ in 0..repeat {
        let r = pipeline::run(&p, &engine).unwrap_or_else(|e| { eprintln!("ABBRUCH: {e}"); std::process::exit(1) });
        hashes.insert(r.result_hash.clone());
        times.push(r.total_us);
        last = Some(r);
    }
    let r = last.expect("repeat >= 1");
    println!("{}", serde_json::to_string_pretty(&r).expect("serialisierbar"));
    if repeat > 1 {
        times.sort_by(|a, b| a.partial_cmp(b).expect("keine NaN"));
        eprintln!("repeat={repeat}: median {:.1} µs, p95 {:.1} µs, distinct result_hash = {}",
                  times[repeat / 2], times[(repeat - 1) * 95 / 100], hashes.len());
    }
    std::process::exit(if r.passed && hashes.len() == 1 { 0 } else { 1 });
}
