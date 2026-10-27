//! Deklarative YAML-Pipeline → Rust-Rechenkern (Tools) + Rhai-Regelbausteine (sandboxed).
//!
//! Prinzip: Das LLM liefert/füllt nur YAML (Daten), nie ausführbaren Host-Code.
//! - `tool:`  ruft einen kompilierten EC2-Kern auf (crate::dispatch, identisch zum MCP-Server)
//! - `rhai:`  wertet eine Regel/Auswahllogik in einer Sandbox aus (kein FS/Netz, Operationslimit)
//! - `when:`  Rhai-Bedingung; false → Schritt wird übersprungen (im Trace protokolliert)
//! - `asserts:` Rhai-Ausdrücke, die am Ende alle `true` sein müssen (fail-closed)

use rhai::{Dynamic, Engine, Scope};
use serde::{Deserialize, Serialize};
use serde_json::{Map, Value};
use std::collections::BTreeMap;
use std::time::Instant;

#[derive(Debug, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Pipeline {
    pub pipeline: String,
    pub version: String,
    #[serde(default)]
    pub norm: String,
    pub inputs: BTreeMap<String, Value>,
    pub steps: Vec<Step>,
    #[serde(default)]
    pub asserts: Vec<String>,
}

#[derive(Debug, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Step {
    pub id: String,
    #[serde(default)]
    pub tool: Option<String>,
    #[serde(default)]
    pub args: BTreeMap<String, Value>,
    #[serde(default)]
    pub rhai: Option<String>,
    #[serde(default)]
    pub when: Option<String>,
    #[serde(default)]
    pub note: String,
}

#[derive(Debug, Serialize)]
pub struct StepTrace { pub id: String, pub kind: String, pub skipped: bool, pub output: Value, pub duration_us: f64 }

#[derive(Debug, Serialize)]
pub struct AssertTrace { pub expr: String, pub passed: bool }

#[derive(Debug, Serialize)]
pub struct RunReport {
    pub pipeline: String,
    pub version: String,
    pub norm: String,
    pub steps: Vec<StepTrace>,
    pub asserts: Vec<AssertTrace>,
    pub passed: bool,
    /// FNV-1a-64 über den kanonischen JSON-Kontext (sortierte Schlüssel) → Reproduzierbarkeitsnachweis.
    pub result_hash: String,
    pub total_us: f64,
}

/// Sandbox-Engine: Ressourcenlimits gesetzt (Default wäre unbegrenzt), print/debug stumm,
/// `eval` deaktiviert; Module sind per Feature `no_module` gar nicht verfügbar.
pub fn sandbox_engine() -> Engine {
    let mut e = Engine::new();
    e.set_max_operations(50_000);
    e.set_max_call_levels(16);
    e.set_max_expr_depths(64, 32);
    e.set_max_string_size(4_096);
    e.set_max_array_size(1_024);
    e.set_max_map_size(256);
    e.on_print(|_| {});
    e.on_debug(|_, _, _| {});
    e.disable_symbol("eval");
    e
}

pub fn parse_yaml(src: &str) -> Result<Pipeline, String> {
    serde_yaml::from_str(src).map_err(|e| format!("YAML: {e}"))
}

/// Führt die Pipeline aus. Jeder Fehler bricht ab (kein Weiterrechnen mit Teilergebnissen).
pub fn run(p: &Pipeline, engine: &Engine) -> Result<RunReport, String> {
    let t_all = Instant::now();
    let mut ctx = Map::new();
    ctx.insert("inputs".into(), Value::Object(p.inputs.clone().into_iter().collect()));
    let mut steps = Vec::with_capacity(p.steps.len());
    for s in &p.steps {
        if ctx.contains_key(&s.id) {
            return Err(format!("Schritt-ID '{}' doppelt/reserviert", s.id));
        }
        let t0 = Instant::now();
        let (kind, skipped, out) = run_step(s, &ctx, engine)?;
        steps.push(StepTrace { id: s.id.clone(), kind, skipped, output: out.clone(),
                               duration_us: t0.elapsed().as_secs_f64() * 1e6 });
        ctx.insert(s.id.clone(), out);
    }
    let mut asserts = Vec::with_capacity(p.asserts.len());
    for a in &p.asserts {
        let ok = eval_rhai(engine, &ctx, a)?.as_bool().ok_or(format!("assert kein bool: {a}"))?;
        asserts.push(AssertTrace { expr: a.clone(), passed: ok });
    }
    let passed = asserts.iter().all(|a| a.passed);
    let hash = fnv1a64(Value::Object(ctx).to_string().as_bytes());
    Ok(RunReport { pipeline: p.pipeline.clone(), version: p.version.clone(), norm: p.norm.clone(),
                   steps, asserts, passed, result_hash: format!("{hash:016x}"),
                   total_us: t_all.elapsed().as_secs_f64() * 1e6 })
}

fn run_step(s: &Step, ctx: &Map<String, Value>, engine: &Engine) -> Result<(String, bool, Value), String> {
    if let Some(cond) = &s.when {
        let go = eval_rhai(engine, ctx, cond)?.as_bool().ok_or(format!("{}: when kein bool", s.id))?;
        if !go {
            return Ok(("skipped".into(), true, Value::Null));
        }
    }
    match (&s.tool, &s.rhai) {
        (Some(tool), None) => {
            let args = resolve_args(&s.args, ctx).map_err(|e| format!("{}: {e}", s.id))?;
            let out = crate::dispatch(tool, &Value::Object(args)).map_err(|e| format!("{}: {e}", s.id))?;
            Ok((format!("tool:{tool}"), false, out))
        }
        (None, Some(script)) => Ok(("rhai".into(), false, eval_rhai(engine, ctx, script)
            .map_err(|e| format!("{}: {e}", s.id))?)),
        _ => Err(format!("{}: genau eines von `tool` oder `rhai` angeben", s.id)),
    }
}

/// `"$a.b.c"` → Pfad im Kontext; alles andere wird als Literal übernommen.
fn resolve_args(args: &BTreeMap<String, Value>, ctx: &Map<String, Value>) -> Result<Map<String, Value>, String> {
    args.iter().map(|(k, v)| {
        let val = match v.as_str().and_then(|s| s.strip_prefix('$')) {
            Some(path) => lookup(ctx, path).ok_or(format!("Referenz ${path} nicht gefunden"))?.clone(),
            None => v.clone(),
        };
        Ok((k.clone(), val))
    }).collect()
}

fn lookup<'a>(ctx: &'a Map<String, Value>, path: &str) -> Option<&'a Value> {
    let mut parts = path.split('.');
    let mut cur = ctx.get(parts.next()?)?;
    for p in parts {
        cur = cur.get(p)?;
    }
    Some(cur)
}

/// Rhai-Auswertung: Kontext wird als Konstanten in den Scope gelegt (Skript kann ihn nicht ändern).
fn eval_rhai(engine: &Engine, ctx: &Map<String, Value>, script: &str) -> Result<Value, String> {
    let mut scope = Scope::new();
    for (k, v) in ctx {
        let d: Dynamic = rhai::serde::to_dynamic(v).map_err(|e| e.to_string())?;
        scope.push_constant(k.as_str(), d);
    }
    let out: Dynamic = engine.eval_with_scope(&mut scope, script).map_err(|e| format!("Rhai: {e}"))?;
    rhai::serde::from_dynamic(&out).map_err(|e| format!("Rhai→JSON: {e}"))
}

fn fnv1a64(bytes: &[u8]) -> u64 {
    bytes.iter().fold(0xcbf2_9ce4_8422_2325_u64, |h, b| (h ^ u64::from(*b)).wrapping_mul(0x0100_0000_01b3))
}
