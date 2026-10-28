//! Deklarative YAML-Pipeline → Rust-Rechenkern (Tools) + Rhai-Regelbausteine (sandboxed).
//!
//! Prinzip: Das LLM liefert/füllt nur YAML (Daten), nie ausführbaren Host-Code.
//! - `tool:`  ruft einen kompilierten EC2-Kern auf (crate::dispatch, identisch zum MCP-Server)
//! - `rhai:`  wertet eine Regel/Auswahllogik in einer Sandbox aus (kein FS/Netz, Operationslimit)
//! - `when:`  Rhai-Bedingung; false → Schritt wird übersprungen (im Trace protokolliert)
//! - `asserts:` Rhai-Ausdrücke, die am Ende alle `true` sein müssen (fail-closed)

use crate::bench::{StdioServer, Target};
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
    /// Berichtsvorlage (Pfad relativ zur YAML); Platzhalter `{{ pfad }}` / `{{ pfad | .2 }}`.
    #[serde(default)]
    pub report_template: Option<String>,
    /// Externe MCP-Server (stdio), z. B. Filesystem-Server auf dem Google-Drive-Mount.
    /// `${env:NAME}` in command/args wird aus der Umgebung ersetzt (fehlend → Abbruch).
    #[serde(default)]
    pub servers: BTreeMap<String, ServerSpec>,
}

#[derive(Debug, Clone, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct ServerSpec {
    pub command: String,
    #[serde(default)]
    pub args: Vec<String>,
    /// Erlaubte Tools (Allowlist). Leer = Abbruch beim Aufruf (fail-closed, kein implizites Schreiben).
    pub allow_tools: Vec<String>,
}

#[derive(Debug, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Step {
    pub id: String,
    #[serde(default)]
    pub tool: Option<String>,
    /// Name aus `servers:` → Tool wird extern über MCP-stdio aufgerufen, sonst in-process.
    #[serde(default)]
    pub server: Option<String>,
    /// Ergebnistext (bzw. `content` aus structuredContent) als JSON parsen, z. B. gelesene Datei.
    #[serde(default)]
    pub parse_json: bool,
    /// Ausgabe (Objekt) in `inputs` übernehmen → nachfolgende Schritte/Gates lesen `inputs.…`.
    #[serde(default)]
    pub merge_into_inputs: bool,
    #[serde(default)]
    pub args: BTreeMap<String, Value>,
    #[serde(default)]
    pub rhai: Option<String>,
    /// Rhai-Skript aus Datei (Pfad relativ zur YAML); wird beim Laden in `rhai` übernommen.
    #[serde(default)]
    pub rhai_file: Option<String>,
    #[serde(default)]
    pub when: Option<String>,
    #[serde(default)]
    pub note: String,
}

#[derive(Debug, Serialize)]
pub struct StepTrace { pub id: String, pub kind: String, pub skipped: bool, pub output: Value, pub duration_us: f64 }

#[derive(Debug, Serialize)]
pub struct AssertTrace { pub expr: String, pub passed: bool, pub error: Option<String> }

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
    /// Vollständiger Kontext (inputs + Schrittergebnisse) für Bericht/Audit.
    #[serde(skip)]
    pub context: Value,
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

/// Lädt YAML und löst `rhai_file`/`report_template` relativ zum YAML-Verzeichnis auf.
pub fn load(path: &std::path::Path) -> Result<Pipeline, String> {
    let src = std::fs::read_to_string(path).map_err(|e| format!("{}: {e}", path.display()))?;
    let mut p = parse_yaml(&src)?;
    let dir = path.parent().unwrap_or(std::path::Path::new("."));
    for s in &mut p.steps {
        if let Some(f) = s.rhai_file.take() {
            if s.rhai.is_some() { return Err(format!("{}: `rhai` und `rhai_file` gleichzeitig", s.id)); }
            let full = dir.join(&f);
            s.rhai = Some(std::fs::read_to_string(&full).map_err(|e| format!("{}: {e}", full.display()))?);
        }
    }
    if let Some(t) = p.report_template.take() {
        p.report_template = Some(dir.join(t).to_string_lossy().into_owned());
    }
    Ok(p)
}

/// Führt die Pipeline aus. Jeder Fehler bricht ab (kein Weiterrechnen mit Teilergebnissen).
pub fn run(p: &Pipeline, engine: &Engine) -> Result<RunReport, String> {
    let t_all = Instant::now();
    let mut ctx = Map::new();
    ctx.insert("inputs".into(), Value::Object(p.inputs.clone().into_iter().collect()));
    let mut steps = Vec::with_capacity(p.steps.len());
    let mut servers: BTreeMap<String, StdioServer> = BTreeMap::new(); // lazy, Ende des Laufs → Drop
    for s in &p.steps {
        if ctx.contains_key(&s.id) {
            return Err(format!("Schritt-ID '{}' doppelt/reserviert", s.id));
        }
        let t0 = Instant::now();
        let (kind, skipped, out) = run_step(s, &ctx, engine, p, &mut servers)?;
        steps.push(StepTrace { id: s.id.clone(), kind, skipped, output: out.clone(),
                               duration_us: t0.elapsed().as_secs_f64() * 1e6 });
        if s.merge_into_inputs && !skipped {
            let obj = out.as_object().ok_or(format!("{}: merge_into_inputs erfordert ein JSON-Objekt", s.id))?;
            let inputs = ctx.get_mut("inputs").and_then(Value::as_object_mut).expect("inputs ist Objekt");
            inputs.extend(obj.iter().map(|(k, v)| (k.clone(), v.clone())));
        }
        ctx.insert(s.id.clone(), out);
    }
    // Asserts: Auswertungsfehler (z. B. Zugriff auf übersprungenen Schritt) zählen als FAIL.
    let asserts: Vec<AssertTrace> = p.asserts.iter().map(|a| match eval_rhai(engine, &ctx, a) {
        Ok(Value::Bool(b)) => AssertTrace { expr: a.clone(), passed: b, error: None },
        Ok(v) => AssertTrace { expr: a.clone(), passed: false, error: Some(format!("kein bool: {v}")) },
        Err(e) => AssertTrace { expr: a.clone(), passed: false, error: Some(e) },
    }).collect();
    let passed = asserts.iter().all(|a| a.passed);
    let context = Value::Object(ctx);
    let hash = fnv1a64(context.to_string().as_bytes());
    Ok(RunReport { pipeline: p.pipeline.clone(), version: p.version.clone(), norm: p.norm.clone(),
                   steps, asserts, passed, result_hash: format!("{hash:016x}"),
                   total_us: t_all.elapsed().as_secs_f64() * 1e6, context })
}

type StepOut = (String, bool, Value);

fn run_step(s: &Step, ctx: &Map<String, Value>, engine: &Engine, p: &Pipeline,
            servers: &mut BTreeMap<String, StdioServer>) -> Result<StepOut, String> {
    if let Some(cond) = &s.when {
        let go = eval_rhai(engine, ctx, cond)?.as_bool().ok_or(format!("{}: when kein bool", s.id))?;
        if !go {
            return Ok(("skipped".into(), true, Value::Null));
        }
    }
    match (&s.tool, &s.rhai) {
        (Some(tool), None) => {
            let args = Value::Object(resolve_args(&s.args, ctx).map_err(|e| format!("{}: {e}", s.id))?);
            let (kind, out) = match &s.server {
                None => (format!("tool:{tool}"), crate::dispatch(tool, &args)),
                Some(name) => (format!("mcp:{name}/{tool}"), call_external(p, servers, name, tool, &args)),
            };
            let out = out.map_err(|e| format!("{}: {e}", s.id))?;
            let out = if s.parse_json { parse_json_output(&out).map_err(|e| format!("{}: {e}", s.id))? } else { out };
            Ok((kind, false, out))
        }
        (None, Some(script)) => Ok(("rhai".into(), false, eval_rhai(engine, ctx, script)
            .map_err(|e| format!("{}: {e}", s.id))?)),
        _ => Err(format!("{}: genau eines von `tool` oder `rhai` angeben", s.id)),
    }
}

/// Ruft `tool` auf Server `name` auf (Prozess wird beim ersten Aufruf gestartet); Allowlist-Pflicht.
fn call_external(p: &Pipeline, servers: &mut BTreeMap<String, StdioServer>, name: &str, tool: &str,
                 args: &Value) -> Result<Value, String> {
    let spec = p.servers.get(name).ok_or(format!("Server '{name}' nicht unter `servers:` definiert"))?;
    if !spec.allow_tools.iter().any(|t| t == tool) {
        return Err(format!("Tool '{tool}' auf '{name}' nicht in allow_tools {:?}", spec.allow_tools));
    }
    if !servers.contains_key(name) {
        let cmd = expand_env(&spec.command)?;
        let argv = spec.args.iter().map(|a| expand_env(a)).collect::<Result<Vec<_>, _>>()?;
        servers.insert(name.into(), StdioServer::spawn_argv(&cmd, &argv)?);
    }
    servers.get_mut(name).expect("eben gestartet").call(tool, args)
}

/// Gelesene Datei → JSON: String direkt, oder `{ "content": "<text>" }` (Filesystem-Server v2).
fn parse_json_output(v: &Value) -> Result<Value, String> {
    let text = match v {
        Value::String(s) => s.as_str(),
        Value::Object(m) => m.get("content").and_then(Value::as_str).ok_or("kein Textinhalt (`content`)")?,
        _ => return Err("Ausgabe ist weder Text noch {content}".into()),
    };
    serde_json::from_str(text).map_err(|e| format!("parse_json: {e}"))
}

/// Ersetzt `${env:NAME}`; fehlende Variable → Fehler (keine stillen Defaults).
pub fn expand_env(s: &str) -> Result<String, String> {
    let mut out = String::new();
    let mut rest = s;
    while let Some(i) = rest.find("${env:") {
        out.push_str(&rest[..i]);
        let end = rest[i..].find('}').ok_or(format!("unvollständiges ${{env:…}} in '{s}'"))?;
        let name = &rest[i + 6..i + end];
        out.push_str(&std::env::var(name).map_err(|_| format!("Umgebungsvariable {name} nicht gesetzt"))?);
        rest = &rest[i + end + 1..];
    }
    out.push_str(rest);
    Ok(out)
}

/// `"$a.b.c"` → Pfad im Kontext; alles andere wird als Literal übernommen.
fn resolve_args(args: &BTreeMap<String, Value>, ctx: &Map<String, Value>) -> Result<Map<String, Value>, String> {
    args.iter().map(|(k, v)| {
        let val = match v.as_str().and_then(|s| s.strip_prefix('$')) {
            Some(path) => lookup(ctx, path).ok_or(format!("Referenz ${path} nicht gefunden"))?.clone(),
            None => match v.as_str() {
                Some(s) if s.contains("${env:") => Value::String(expand_env(s)?),
                _ => v.clone(),
            },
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

/// Deterministischer Bericht: ersetzt `{{ pfad }}` bzw. `{{ pfad | .N }}` (N Nachkommastellen).
/// Pfade: Kontext (`inputs.…`, `<schritt>.…`) sowie `meta.pipeline|version|norm|result_hash|status`.
/// Fehlende/übersprungene Werte → „— (nicht berechnet)“; keine Ausdrücke, keine Logik.
pub fn render(template: &str, r: &RunReport) -> String {
    let mut ctx = r.context.as_object().cloned().unwrap_or_default();
    ctx.insert("meta".into(), serde_json::json!({
        "pipeline": r.pipeline, "version": r.version, "norm": r.norm, "result_hash": r.result_hash,
        "status": if r.passed { "PASS" } else { "FAIL" },
    }));
    let mut out = String::with_capacity(template.len());
    let mut rest = template;
    while let Some(start) = rest.find("{{") {
        out.push_str(&rest[..start]);
        let Some(end) = rest[start..].find("}}") else { out.push_str(&rest[start..]); return out };
        out.push_str(&render_placeholder(rest[start + 2..start + end].trim(), &ctx));
        rest = &rest[start + end + 2..];
    }
    out.push_str(rest);
    out
}

fn render_placeholder(expr: &str, ctx: &Map<String, Value>) -> String {
    let (path, fmt) = match expr.split_once('|') {
        Some((p, f)) => (p.trim(), f.trim().strip_prefix('.').and_then(|n| n.parse::<usize>().ok())),
        None => (expr, None),
    };
    match lookup_path(ctx, path) {
        None | Some(Value::Null) => "— (nicht berechnet)".into(),
        Some(Value::Number(n)) => match (fmt, n.as_f64()) {
            (Some(d), Some(x)) => format!("{x:.d$}"),
            _ => n.to_string(),
        },
        Some(Value::String(s)) => s.clone(),
        Some(Value::Bool(b)) => if *b { "ja".into() } else { "nein".into() },
        Some(v) => v.to_string(),
    }
}

/// Wie `lookup`, zusätzlich Array-Index als Pfadsegment (`a.0.b`).
fn lookup_path<'a>(ctx: &'a Map<String, Value>, path: &str) -> Option<&'a Value> {
    let mut parts = path.split('.');
    let mut cur = ctx.get(parts.next()?)?;
    for p in parts {
        cur = match p.parse::<usize>() {
            Ok(i) if cur.is_array() => cur.get(i)?,
            _ => cur.get(p)?,
        };
    }
    Some(cur)
}
