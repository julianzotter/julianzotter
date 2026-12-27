//! Diskretes Verbundmodell (Zweischichtbalken) für HBV-Träger mit Kerven.
//!
//! Modell: Beton (1) und Holz (2) als Bernoulli-Stäbe mit gemeinsamer Durchbiegung w und
//! Verdrehung θ = w' (kein Abheben); getrennte Längsverschiebungen u_c, u_t.
//! Kerven = diskrete Schubfedern K in der Fuge: Schlupf s = u_t − u_c + a·θ, a = (h1+h2)/2.
//! Einfeldträger, Gleichlast q. Einheiten intern: N, mm (q in N/mm = kN/m).
//! FE: Hermite-Biegeelement (EI1+EI2), lineare Stabelemente (EA1, EA2); Band-Cholesky.

/// Freiheitsgrade je Knoten: [u_c, u_t, w, θ].
const NDOF: usize = 4;
const HB: usize = 2 * NDOF - 1; // halbe Bandbreite

#[derive(Debug, Clone)]
pub struct Section {
    pub e1: f64, pub a1: f64, pub i1: f64, pub h1: f64, // Beton
    pub e2: f64, pub a2: f64, pub i2: f64, pub h2: f64, // Holz
}

#[derive(Debug, Clone)]
pub struct FemResult {
    pub w_max_mm: f64,
    /// Kervenkräfte (Betrag) [N] in Reihenfolge der Positionen.
    pub notch_forces_n: Vec<f64>,
    /// Je Element und Ende: (x, N_c, N_t, M_c, M_t) [mm, N, N, Nmm, Nmm]
    pub sections: Vec<(f64, f64, f64, f64, f64)>,
    /// ΣV: R_links + R_rechts + q·L  [N]
    pub res_v_n: f64,
    /// ΣH Feldmitte: N_c(L/2) + Σ Kervenkräfte linke Hälfte (vorzeichenrichtig) [N]
    pub res_h_n: f64,
    /// ΣM Feldmitte: q·L²/8 − (M_c + M_t + N_t·a) [Nmm]
    pub res_m_nmm: f64,
    pub n_dof: usize,
}

/// Knoten-x: Auflager, Feldmitte, Kervenpositionen, Unterteilung auf max. `le_max`.
pub fn mesh(l: f64, notch_x: &[f64], le_max: f64) -> Vec<f64> {
    let mut key: Vec<f64> = vec![0.0, l, l / 2.0];
    key.extend_from_slice(notch_x);
    key.sort_by(|a, b| a.partial_cmp(b).expect("keine NaN"));
    key.dedup_by(|a, b| (*a - *b).abs() < 1e-6);
    let mut xs = vec![key[0]];
    for w in key.windows(2) {
        let n = ((w[1] - w[0]) / le_max).ceil().max(1.0) as usize;
        for k in 1..=n {
            xs.push(w[0] + (w[1] - w[0]) * k as f64 / n as f64);
        }
    }
    xs
}

/// Symmetrische Bandmatrix (obere Hälfte), Speicher n × (HB+1).
struct Band { n: usize, a: Vec<f64> }

impl Band {
    fn new(n: usize) -> Self { Self { n, a: vec![0.0; n * (HB + 1)] } }
    fn idx(&self, i: usize, j: usize) -> usize { i * (HB + 1) + (j - i) }
    fn add(&mut self, i: usize, j: usize, v: f64) {
        let (i, j) = if i <= j { (i, j) } else { (j, i) };
        assert!(j - i <= HB, "außerhalb Bandbreite");
        let k = self.idx(i, j);
        self.a[k] += v;
    }
    /// Randbedingung u_i = 0: Zeile/Spalte nullen, Diagonale 1.
    fn fix(&mut self, i: usize) {
        for j in i.saturating_sub(HB)..=(i + HB).min(self.n - 1) {
            let (r, c) = if i <= j { (i, j) } else { (j, i) };
            let k = self.idx(r, c);
            self.a[k] = 0.0;
        }
        let k = self.idx(i, i);
        self.a[k] = 1.0;
    }
    /// In-place Cholesky (A = LLᵀ, gespeichert als Lᵀ) und Lösung; Err bei nicht pos. definit.
    fn solve(mut self, mut b: Vec<f64>) -> Result<Vec<f64>, String> {
        let n = self.n;
        for i in 0..n {
            let jmax = (i + HB).min(n - 1);
            let mut d = self.a[self.idx(i, i)];
            for k in i.saturating_sub(HB)..i {
                let v = self.a[self.idx(k, i)];
                d -= v * v;
            }
            if d <= 0.0 { return Err(format!("Matrix nicht positiv definit (Zeile {i})")); }
            let d = d.sqrt();
            let ii = self.idx(i, i);
            self.a[ii] = d;
            for j in i + 1..=jmax {
                let mut s = self.a[self.idx(i, j)];
                for k in j.saturating_sub(HB)..i {
                    s -= self.a[self.idx(k, i)] * self.a[self.idx(k, j)];
                }
                let ij = self.idx(i, j);
                self.a[ij] = s / d;
            }
        }
        for i in 0..n { // Vorwärts: Lᵀᵀ y = b
            for k in i.saturating_sub(HB)..i { b[i] -= self.a[self.idx(k, i)] * b[k]; }
            b[i] /= self.a[self.idx(i, i)];
        }
        for i in (0..n).rev() { // Rückwärts: Lᵀ x = y
            for j in i + 1..=(i + HB).min(n - 1) { b[i] -= self.a[self.idx(i, j)] * b[j]; }
            b[i] /= self.a[self.idx(i, i)];
        }
        Ok(b)
    }
}

fn k_beam(ei: f64, le: f64) -> [[f64; 4]; 4] {
    let c = ei / le.powi(3);
    let (l, l2) = (le, le * le);
    [[12.0 * c, 6.0 * l * c, -12.0 * c, 6.0 * l * c],
     [6.0 * l * c, 4.0 * l2 * c, -6.0 * l * c, 2.0 * l2 * c],
     [-12.0 * c, -6.0 * l * c, 12.0 * c, -6.0 * l * c],
     [6.0 * l * c, 2.0 * l2 * c, -6.0 * l * c, 4.0 * l2 * c]]
}

fn f_beam(q: f64, le: f64) -> [f64; 4] { [q * le / 2.0, q * le * le / 12.0, q * le / 2.0, -q * le * le / 12.0] }

/// Globale Indizes der Biege-DOFs [w1, θ1, w2, θ2] und Stab-DOFs eines Elements e.
fn bend_dofs(e: usize) -> [usize; 4] { [e * NDOF + 2, e * NDOF + 3, (e + 1) * NDOF + 2, (e + 1) * NDOF + 3] }

/// Steifigkeit + Last assemblieren (ohne Randbedingungen).
fn assemble(xs: &[f64], s: &Section, springs: &[(usize, f64)], q: f64) -> (Band, Vec<f64>) {
    let n = xs.len() * NDOF;
    let (mut k, mut f) = (Band::new(n), vec![0.0; n]);
    let ei = s.e1 * s.i1 + s.e2 * s.i2;
    for e in 0..xs.len() - 1 {
        let le = xs[e + 1] - xs[e];
        let (kb, fb, d) = (k_beam(ei, le), f_beam(q, le), bend_dofs(e));
        for r in 0..4 {
            f[d[r]] += fb[r];
            for c in 0..4 { if d[r] <= d[c] { k.add(d[r], d[c], kb[r][c]); } }
        }
        for (off, ea) in [(0, s.e1 * s.a1), (1, s.e2 * s.a2)] {
            let (i, j, c) = (e * NDOF + off, (e + 1) * NDOF + off, ea / le);
            k.add(i, i, c); k.add(j, j, c); k.add(i, j, -c);
        }
    }
    let a = (s.h1 + s.h2) / 2.0;
    for &(node, kk) in springs { // s = −u_c + u_t + a·θ
        let (dofs, b) = ([node * NDOF, node * NDOF + 1, node * NDOF + 3], [-1.0, 1.0, a]);
        for r in 0..3 { for c in 0..3 { if dofs[r] <= dofs[c] { k.add(dofs[r], dofs[c], kk * b[r] * b[c]); } } }
    }
    (k, f)
}

/// Löst den Zweischichtbalken. `notch_x` = Kervenpositionen [mm], `k_notch` [N/mm] je Kerve.
pub fn solve(l: f64, s: &Section, notch_x: &[f64], k_notch: f64, q: f64, le_max: f64) -> Result<FemResult, String> {
    if k_notch.is_nan() || k_notch <= 0.0 { return Err("k_notch muss > 0 sein".into()); }
    let xs = mesh(l, notch_x, le_max);
    let node_of = |x: f64| xs.iter().position(|&xi| (xi - x).abs() < 1e-6).expect("Kerve im Netz");
    let springs: Vec<(usize, f64)> = notch_x.iter().map(|&x| (node_of(x), k_notch)).collect();
    let (mut k, mut f) = assemble(&xs, s, &springs, q);
    let last = xs.len() - 1;
    for dof in [2, last * NDOF + 2, 1] { k.fix(dof); f[dof] = 0.0; } // w(0)=w(L)=0, u_t(0)=0
    let u = k.solve(f)?;
    Ok(post(&xs, s, &springs, q, &u))
}

fn post(xs: &[f64], s: &Section, springs: &[(usize, f64)], q: f64, u: &[f64]) -> FemResult {
    let a = (s.h1 + s.h2) / 2.0;
    let l = xs[xs.len() - 1];
    let ei = s.e1 * s.i1 + s.e2 * s.i2;
    let slip_force = |&(nd, kk): &(usize, f64)| kk * (u[nd * NDOF + 1] - u[nd * NDOF] + a * u[nd * NDOF + 3]);
    let forces: Vec<f64> = springs.iter().map(slip_force).collect();
    let mut sections = Vec::new();
    let (mut r_left, mut r_right, mut mid) = (0.0, 0.0, (0.0, 0.0, 0.0));
    for e in 0..xs.len() - 1 {
        let le = xs[e + 1] - xs[e];
        let (kb, fb, d) = (k_beam(ei, le), f_beam(q, le), bend_dofs(e));
        let end: Vec<f64> = (0..4).map(|r| (0..4).map(|c| kb[r][c] * u[d[c]]).sum::<f64>() - fb[r]).collect();
        let n_c = s.e1 * s.a1 * (u[(e + 1) * NDOF] - u[e * NDOF]) / le;
        let n_t = s.e2 * s.a2 * (u[(e + 1) * NDOF + 1] - u[e * NDOF + 1]) / le;
        for (x, m) in [(xs[e], end[1]), (xs[e + 1], -end[3])] { // M_int(0)=m1, M_int(le)=−m2
            sections.push((x, n_c, n_t, m * s.e1 * s.i1 / ei, m * s.e2 * s.i2 / ei));
        }
        if e == 0 { r_left = end[0]; }
        if e == xs.len() - 2 { r_right = end[2]; }
        if (xs[e + 1] - l / 2.0).abs() < 1e-6 { mid = (n_c, n_t, -end[3]); }
    }
    let left_sum: f64 = springs.iter().zip(&forces).filter(|((nd, _), _)| xs[*nd] < l / 2.0).map(|(_, f)| f).sum();
    let w_max = (0..xs.len()).map(|i| u[i * NDOF + 2]).fold(f64::MIN, f64::max);
    FemResult {
        w_max_mm: w_max,
        notch_forces_n: forces.iter().map(|f| f.abs()).collect(),
        sections,
        res_v_n: r_left + r_right + q * l,
        res_h_n: mid.0 + left_sum,
        res_m_nmm: q * l * l / 8.0 - (mid.2 + mid.1 * a),
        n_dof: u.len(),
    }
}
