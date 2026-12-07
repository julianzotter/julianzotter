//! Benchmark-/Validierungslogik: Targets (in-process, JSON-RPC, stdio-MCP), Prüfung, Statistik.

use serde::Serialize;
use serde_json::{json, Value};
use std::io::{BufRead, BufReader, Write};
use std::process::{Child, ChildStdin, ChildStdout, Command, Stdio};
use std::time::{Duration, Instant};

/// Ergebnis eines Tool-Aufrufs: Ok(structuredContent) oder Err(Fehlertext / isError).
pub type CallResult = Result<Value, String>;

pub trait Target {
    fn name(&self) -> String;
    fn call(&mut self, tool: &str, args: &Value) -> CallResult;
    /// Kaltstart (Prozessstart + initialize), falls zutreffend.
    fn cold_start(&self) -> Option<Duration> { None }
}

/// L0: direkter Funktionsaufruf (Value rein/raus) – reine Rechen- + serde-Zeit.
pub struct InProc;
impl Target for InProc {
    fn name(&self) -> String { "L0 inproc (Rust fn)".into() }
    fn call(&mut self, tool: &str, args: &Value) -> CallResult { crate::dispatch(tool, args) }
}

/// L1: vollständige JSON-RPC-(De)Serialisierung, aber ohne IPC.
pub struct JsonRpc { id: u64 }
impl JsonRpc { pub fn new() -> Self { Self { id: 0 } } }
impl Default for JsonRpc { fn default() -> Self { Self::new() } }
impl Target for JsonRpc {
    fn name(&self) -> String { "L1 jsonrpc (Rust, ohne IPC)".into() }
    fn call(&mut self, tool: &str, args: &Value) -> CallResult {
        self.id += 1;
        let req = rpc_request(self.id, "tools/call", json!({"name": tool, "arguments": args}));
        let resp = crate::mcp::handle_line(&req).ok_or("keine Antwort")?;
        parse_tool_response(&resp)
    }
}

/// L2/L3: externer MCP-Server über stdio (persistenter Prozess, newline-delimited JSON-RPC).
pub struct StdioServer {
    cmd: String,
    child: Child,
    stdin: ChildStdin,
    stdout: BufReader<ChildStdout>,
    id: u64,
    cold: Duration,
}

impl StdioServer {
    /// Kommando als ein String; Pfade mit Leerzeichen in "…" setzen
    /// (z. B. `"C:\\Program Files\\Python313\\python.exe" -I ref.py`).
    pub fn spawn(cmd: &str) -> Result<Self, String> {
        let parts = split_cmd(cmd)?;
        let (prog, rest) = parts.split_first().ok_or("leeres Kommando")?;
        Self::spawn_argv(prog, rest)
    }

    /// Programm + Argumentliste (Pfade mit Leerzeichen, z. B. "G:\\Meine Ablage").
    pub fn spawn_argv(prog: &str, rest: &[String]) -> Result<Self, String> {
        let t0 = Instant::now();
        let cmd = std::iter::once(prog.to_string()).chain(rest.iter().cloned()).collect::<Vec<_>>().join(" ");
        let mut child = Command::new(prog)
            .args(rest)
            .stdin(Stdio::piped())
            .stdout(Stdio::piped())
            .stderr(Stdio::inherit())
            .spawn()
            .map_err(|e| format!("spawn '{cmd}': {e}"))?;
        let stdin = child.stdin.take().ok_or("kein stdin")?;
        let stdout = BufReader::new(child.stdout.take().ok_or("kein stdout")?);
        let mut s = Self { cmd, child, stdin, stdout, id: 0, cold: Duration::ZERO };
        let init = json!({"protocolVersion": crate::mcp::PROTOCOL_VERSION, "capabilities": {},
                          "clientInfo": {"name": "ec2-bench", "version": "0.1"}});
        s.roundtrip("initialize", init)?;
        s.send(&json!({"jsonrpc": "2.0", "method": "notifications/initialized"}).to_string())?;
        s.cold = t0.elapsed();
        Ok(s)
    }

    fn send(&mut self, line: &str) -> Result<(), String> {
        self.stdin.write_all(line.as_bytes()).map_err(|e| e.to_string())?;
        self.stdin.write_all(b"\n").map_err(|e| e.to_string())?;
        self.stdin.flush().map_err(|e| e.to_string())
    }

    fn roundtrip(&mut self, method: &str, params: Value) -> Result<String, String> {
        self.id += 1;
        self.send(&rpc_request(self.id, method, params))?;
        let mut line = String::new();
        let n = self.stdout.read_line(&mut line).map_err(|e| e.to_string())?;
        if n == 0 { return Err("Server hat stdout geschlossen".into()); }
        Ok(line)
    }
}

impl Target for StdioServer {
    fn name(&self) -> String { format!("stdio: {}", self.cmd) }
    fn call(&mut self, tool: &str, args: &Value) -> CallResult {
        let resp = self.roundtrip("tools/call", json!({"name": tool, "arguments": args}))?;
        parse_tool_response(&resp)
    }
    fn cold_start(&self) -> Option<Duration> { Some(self.cold) }
}

impl Drop for StdioServer {
    fn drop(&mut self) { let _ = self.child.kill(); let _ = self.child.wait(); }
}

/// Zerlegt eine Kommandozeile an Leerzeichen; "…" gruppiert (ohne Escape-Sequenzen).
pub fn split_cmd(cmd: &str) -> Result<Vec<String>, String> {
    let (mut parts, mut cur, mut quoted, mut has) = (Vec::new(), String::new(), false, false);
    for c in cmd.chars() {
        match c {
            '"' => { quoted = !quoted; has = true; }
            c if c.is_whitespace() && !quoted => {
                if has { parts.push(std::mem::take(&mut cur)); has = false; }
            }
            c => { cur.push(c); has = true; }
        }
    }
    if quoted { return Err(format!("unvollständige Anführungszeichen in '{cmd}'")); }
    if has { parts.push(cur); }
    Ok(parts)
}

fn rpc_request(id: u64, method: &str, params: Value) -> String {
    json!({"jsonrpc": "2.0", "id": id, "method": method, "params": params}).to_string()
}

/// MCP-Antwort → structuredContent (bevorzugt) bzw. JSON aus content[0].text.
pub fn parse_tool_response(resp: &str) -> CallResult {
    let v: Value = serde_json::from_str(resp).map_err(|e| format!("Antwort kein JSON: {e}"))?;
    if let Some(err) = v.get("error") { return Err(format!("JSON-RPC error: {err}")); }
    let res = v.get("result").ok_or("kein result")?;
    let text = res.pointer("/content/0/text").and_then(Value::as_str).unwrap_or("");
    if res.get("isError").and_then(Value::as_bool).unwrap_or(false) { return Err(text.into()); }
    match res.get("structuredContent") {
        Some(sc) => Ok(sc.clone()),
        None => serde_json::from_str(text).map_err(|e| format!("content.text kein JSON: {e}")),
    }
}

// ------------------------------------------------------------------------------------------------
// Prüfung gegen Sollwerte
// ------------------------------------------------------------------------------------------------

#[derive(Debug, Clone, Serialize)]
pub struct Check { pub field: String, pub passed: bool, pub detail: String, pub rel_dev: Option<f64> }

/// Vergleicht ein Ergebnis mit `expected` (Zahl: {value, tol_rel?, tol_abs?}; sonst exakter Vergleich).
pub fn check_expected(out: &Value, expected: &Value, default_tol_rel: f64) -> Vec<Check> {
    let Some(map) = expected.as_object() else { return vec![] };
    map.iter().map(|(field, exp)| {
        let got = out.get(field).cloned().unwrap_or(Value::Null);
        match exp.get("value").and_then(Value::as_f64) {
            Some(want) => check_number(field, &got, want, exp, default_tol_rel),
            None => Check { field: field.clone(), passed: &got == exp, rel_dev: None,
                            detail: format!("erwartet {exp}, erhalten {got}") },
        }
    }).collect()
}

fn check_number(field: &str, got: &Value, want: f64, exp: &Value, tol_rel: f64) -> Check {
    let tol_rel = exp.get("tol_rel").and_then(Value::as_f64).unwrap_or(tol_rel);
    let tol_abs = exp.get("tol_abs").and_then(Value::as_f64).unwrap_or(0.0);
    let Some(g) = got.as_f64() else {
        return Check { field: field.into(), passed: false, rel_dev: None, detail: format!("keine Zahl: {got}") };
    };
    let abs = (g - want).abs();
    let rel = if want != 0.0 { abs / want.abs() } else { abs };
    let passed = abs <= tol_abs.max(tol_rel * want.abs());
    Check { field: field.into(), passed, rel_dev: Some(rel),
            detail: format!("soll {want:.6e}, ist {g:.6e}, |Δ|={abs:.2e}") }
}

// ------------------------------------------------------------------------------------------------
// Statistik
// ------------------------------------------------------------------------------------------------

#[derive(Debug, Clone, Serialize)]
pub struct Stats { pub n: usize, pub min_us: f64, pub median_us: f64, pub p95_us: f64, pub p99_us: f64,
                   pub max_us: f64, pub mean_us: f64 }

pub fn stats(samples: &mut [f64]) -> Stats {
    samples.sort_by(|a, b| a.partial_cmp(b).expect("keine NaN-Zeiten"));
    let n = samples.len();
    let q = |p: f64| samples[(((n - 1) as f64) * p).round() as usize];
    Stats { n, min_us: samples[0], median_us: q(0.5), p95_us: q(0.95), p99_us: q(0.99),
            max_us: samples[n - 1], mean_us: samples.iter().sum::<f64>() / n as f64 }
}

/// Misst `iters` Aufrufe nach `warmup` Aufwärmrunden; prüft Bit-Identität aller Ausgaben.
pub fn measure(t: &mut dyn Target, tool: &str, args: &Value, warmup: usize, iters: usize)
    -> (Stats, bool)
{
    let reference = format!("{:?}", t.call(tool, args));
    for _ in 0..warmup { let _ = t.call(tool, args); }
    let mut samples = Vec::with_capacity(iters);
    let mut deterministic = true;
    for _ in 0..iters {
        let t0 = Instant::now();
        let r = t.call(tool, args);
        samples.push(t0.elapsed().as_secs_f64() * 1.0e6);
        deterministic &= format!("{r:?}") == reference;
    }
    (stats(&mut samples), deterministic)
}
