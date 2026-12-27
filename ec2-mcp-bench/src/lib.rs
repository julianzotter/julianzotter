//! ec2_mcp_bench – deterministische EC2-Tools + MCP-Protokollschicht + Benchmark-Hilfen.
#![allow(non_snake_case)] // Feldnamen folgen der EC2-Notation (V_Rd_c_kN, v_Ed_MPa, …)

pub mod bench;
pub mod ec2;
pub mod fem2l;
pub mod hbv;
pub mod mcp;
pub mod pipeline;

use serde_json::{json, Value};

/// Registrierte Tools: (Name, Beschreibung, Pflichtparameter).
pub const TOOLS: &[(&str, &str, &[&str])] = &[
    ("ec2_flexure_singly_reinforced",
     "Biegung einfach bewehrt, K-Verfahren, EN 1992-1-1 §6.1/§3.1.7, As,min §9.2.1.1",
     &["M_Ed_kNm", "b_mm", "d_mm", "f_ck_MPa", "f_yk_MPa"]),
    ("ec2_shear_vrdc_en",
     "Querkraft ohne Querkraftbewehrung, EN 1992-1-1 §6.2.2(1) Gl. 6.2a/b",
     &["f_ck_MPa", "d_mm", "b_w_mm", "rho_l"]),
    ("ec2_shear_resistance_no_reinf",
     "LEGACY ENV 1992-1-1:1991 §4.3.2.3: V_Rd1 = tau_Rd·k·(1.2+40·rho_1)·bw·d",
     &["tau_Rd_MPa", "k_factor", "rho_1", "b_w_mm", "d_mm"]),
    ("ec2_punching_shear_column_face",
     "Durchstanzen am Stützenanschnitt u0, EN 1992-1-1 §6.4.5(3) Gl. 6.53",
     &["V_Ed_kN", "beta", "u_0_mm", "d_mm", "f_ck_MPa"]),
    ("hbv_tcc_beam",
     "HBV-Einfeldträger mit Kerven: γ-Verfahren EN 1995-1-1 Anh. B + diskretes Kervenmodell (FE), ULS t0/t∞, SLS",
     &["system_id", "geometry", "kerven", "material", "lasten"]),
];

/// JSON-Typ eines Pflichtparameters für `tools/list` (verschachtelte Objekte vs. Zahlen/Strings).
fn param_type(name: &str) -> &'static str {
    match name {
        "geometry" | "kerven" | "material" | "lasten" => "object",
        "system_id" => "string",
        _ => "number",
    }
}

/// Ruft ein Tool mit JSON-Argumenten auf (in-process). Fehler → Err(String), nie Panik.
pub fn dispatch(tool: &str, args: &Value) -> Result<Value, String> {
    fn run<I, O, F>(args: &Value, f: F) -> Result<Value, String>
    where
        I: serde::de::DeserializeOwned,
        O: serde::Serialize,
        F: Fn(&I) -> Result<O, ec2::InputError>,
    {
        let input: I = I::deserialize(args).map_err(|e| format!("InvalidParams: {e}"))?;
        let out = f(&input).map_err(|e| e.to_string())?;
        serde_json::to_value(out).map_err(|e| e.to_string())
    }
    match tool {
        "ec2_flexure_singly_reinforced" => run(args, ec2::flexure_singly),
        "ec2_shear_vrdc_en" => run(args, ec2::shear_vrdc_en),
        "ec2_shear_resistance_no_reinf" => run(args, ec2::shear_vrd1_env),
        "ec2_punching_shear_column_face" => run(args, ec2::punching_column_face),
        "hbv_tcc_beam" => run(args, hbv::hbv_tcc_beam),
        other => Err(format!("UnknownTool: {other}")),
    }
}

/// MCP `tools/list`-Antwortinhalt (JSON-Schema minimal: Pflichtfelder als number).
pub fn tools_list() -> Value {
    let tools: Vec<Value> = TOOLS
        .iter()
        .map(|(name, desc, req)| {
            let props: serde_json::Map<String, Value> =
                req.iter().map(|r| (r.to_string(), json!({"type": param_type(r)}))).collect();
            json!({
                "name": name,
                "description": desc,
                "inputSchema": {"type": "object", "properties": props, "required": req},
                // reine Rechenfunktionen: keine Seiteneffekte, gleiche Eingabe → gleiche Ausgabe
                "annotations": {"readOnlyHint": true, "idempotentHint": true, "openWorldHint": false}
            })
        })
        .collect();
    json!({ "tools": tools })
}
