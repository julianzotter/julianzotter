//! Zeitmessung diskretes Kervenmodell: `cargo run --release --example fem_timing`
use ec2_mcp_bench::fem2l::{self, Section};
use std::time::Instant;

fn main() {
    let s = Section { e1: 33_000.0, a1: 94_500.0, i1: 675.0 * 140f64.powi(3) / 12.0, h1: 140.0,
                      e2: 11_500.0, a2: 72_000.0, i2: 200.0 * 360f64.powi(3) / 12.0, h2: 360.0 };
    let xs = [540.0, 1390.0, 2240.0, 3090.0, 4690.0, 5540.0, 6390.0, 7240.0];
    for le in [50.0, 20.0, 5.0] {
        let r = fem2l::solve(7780.0, &s, &xs, 160_000.0, 8.44, le).unwrap();
        let n = 2000;
        let t0 = Instant::now();
        for _ in 0..n { std::hint::black_box(fem2l::solve(7780.0, &s, &xs, 160_000.0, 8.44, le).unwrap()); }
        let us = t0.elapsed().as_secs_f64() / n as f64 * 1e6;
        println!("le_max = {le:>4} mm | DOF = {:>5} | Assemblierung+Lösung+Post: {us:>8.1} µs | w_max = {:.4} mm", r.n_dof, r.w_max_mm);
    }
}
