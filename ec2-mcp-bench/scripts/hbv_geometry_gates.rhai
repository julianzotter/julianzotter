// HBV-Kerven: deterministische Vorprüfung (Hard Gates) vor dem Rechenkern.
// Kontext (Konstanten): `inputs` = Bestellschein-JSON aus Stufe 1.
// Regelwerte (Quelle): ONR CEN/TS 19103 lt. Sekundärquelle MDPI Buildings 16(5):923 (2026);
// Primärtext NICHT geprüft → Werte vor Freigabe gegen TS 19103 (Abschnitt Kervenverbindungen) verifizieren.
let cfg = #{
    t_K_min: 20.0,        // Kerventiefe ≥ 20 mm (normale Lasten)
    t_K_heavy: 30.0,      // ≥ 30 mm bei hohen Lasten (Hinweis, kein Gate)
    k_l: 12.5,            // l_V ≥ 12.5·t_K und lichter Kervenabstand ≥ 12.5·t_K
    holz: ["GL24h", "GL28h", "GL30h"],
    beton: ["C25/30", "C30/37", "C35/45"]
};
fn join(a) { let t = ""; for (m, i) in a { if i > 0 { t += "; "; } t += m; } t }
let r = #{ passed: true, messages: [], warnings: [], text: "" };

// G0 Vollständigkeit: Stufe-1-Parser setzt fehlende Werte auf null → hier fail-closed
for grp in ["geometry", "kerven", "material", "lasten"] {
    if inputs[grp] == () { r.passed = false; r.messages.push(`G0: Gruppe '${grp}' fehlt`); continue; }
    for k in inputs[grp].keys() {
        if inputs[grp][k] == () { r.passed = false; r.messages.push(`G0: ${grp}.${k} = null → Rückfrage an Nutzer`); }
    }
}
if !r.passed { r.text = join(r.messages); return r; }

let g = inputs.geometry;
let k = inputs.kerven;
let lmin = cfg.k_l * k.t_K_mm;

// G1 Kerventiefe
if k.t_K_mm < cfg.t_K_min { r.passed = false; r.messages.push(`G1: t_K = ${k.t_K_mm} mm < ${cfg.t_K_min} mm`); }
else if k.t_K_mm < cfg.t_K_heavy { r.warnings.push(`G1: t_K < ${cfg.t_K_heavy} mm → nur für normale Lasten`); }
// G2 Vorholzlänge
if k.l_V_mm < lmin { r.passed = false; r.messages.push(`G2: l_V = ${k.l_V_mm} mm < 12.5·t_K = ${lmin} mm`); }
// G3 lichter Kervenabstand (l_s als Achsabstand interpretiert → licht = l_s − l_K; konservativ)
let clear = k.l_s_mm - k.l_K_mm;
if clear < lmin { r.passed = false; r.messages.push(`G3: l_s − l_K = ${clear} mm < ${lmin} mm`); }
// G4 Anzahl gerade (symmetrische Anordnung) und Layout innerhalb L/2
if k.anzahl <= 0 || k.anzahl % 2 != 0 { r.passed = false; r.messages.push(`G4: anzahl = ${k.anzahl} (gerade, > 0)`); }
else {
    let x_end = k.l_V_mm + k.l_K_mm + (k.anzahl / 2 - 1) * k.l_s_mm;
    if x_end > g.L_sp_mm / 2.0 { r.passed = false; r.messages.push(`G4: Kervenfeld ${x_end} mm > L/2`); }
}
// G5 Geometrie-Plausibilität (keine Normregel)
if g.L_sp_mm <= 0 || g.h_wood_mm <= 0 || g.h_concrete_mm <= 0 { r.passed = false; r.messages.push("G5: Abmessungen ≤ 0"); }
if k.b_K_mm > g.b_wood_mm { r.passed = false; r.messages.push(`G5: b_K = ${k.b_K_mm} > b_Holz = ${g.b_wood_mm}`); }
if g.b_concrete_mm < g.b_wood_mm { r.passed = false; r.messages.push("G5: b_Beton < b_Holz"); }
if k.t_K_mm >= g.h_wood_mm / 4.0 { r.warnings.push("G5: t_K ≥ h_Holz/4 – Querschnittsschwächung prüfen"); }
// G6 Materialkatalog
if !cfg.holz.contains(inputs.material.holz) { r.passed = false; r.messages.push(`G6: Holz '${inputs.material.holz}' unbekannt`); }
if !cfg.beton.contains(inputs.material.beton) { r.passed = false; r.messages.push(`G6: Beton '${inputs.material.beton}' unbekannt`); }

r.text = if r.messages.is_empty() { "alle Gates bestanden" } else { join(r.messages) };
r
