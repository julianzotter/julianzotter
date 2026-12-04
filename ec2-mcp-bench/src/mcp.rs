//! Minimale MCP-Serverlogik (JSON-RPC 2.0 über stdio, newline-delimited).
//! Spezifikation: https://modelcontextprotocol.io/specification (Transport "stdio", tools/list, tools/call).

use serde_json::{json, Value};

pub const PROTOCOL_VERSION: &str = "2025-06-18";

/// Verarbeitet eine JSON-RPC-Zeile. `None` = keine Antwort (Notification).
pub fn handle_line(line: &str) -> Option<String> {
    let req: Value = match serde_json::from_str(line) {
        Ok(v) => v,
        Err(e) => return Some(error(Value::Null, -32700, &format!("Parse error: {e}"))),
    };
    let method = req.get("method").and_then(Value::as_str).unwrap_or("");
    let id = req.get("id").cloned()?; // ohne id = Notification (z. B. notifications/initialized)
    let result = match method {
        "initialize" => json!({
            "protocolVersion": PROTOCOL_VERSION,
            "capabilities": {"tools": {}},
            "serverInfo": {"name": "ec2-mcp", "version": env!("CARGO_PKG_VERSION")}
        }),
        "ping" => json!({}),
        "tools/list" => crate::tools_list(),
        "tools/call" => tools_call(req.get("params").unwrap_or(&Value::Null)),
        _ => return Some(error(id, -32601, &format!("Method not found: {method}"))),
    };
    Some(json!({"jsonrpc": "2.0", "id": id, "result": result}).to_string())
}

/// Tool-Fehler werden gemäß MCP als Ergebnis mit `isError: true` geliefert (kein Protokollfehler).
fn tools_call(params: &Value) -> Value {
    let name = params.get("name").and_then(Value::as_str).unwrap_or("");
    let empty = json!({});
    let args = params.get("arguments").unwrap_or(&empty);
    match crate::dispatch(name, args) {
        Ok(out) => json!({
            "content": [{"type": "text", "text": out.to_string()}],
            "structuredContent": out,
            "isError": false
        }),
        Err(msg) => json!({
            "content": [{"type": "text", "text": msg}],
            "isError": true
        }),
    }
}

fn error(id: Value, code: i64, msg: &str) -> String {
    json!({"jsonrpc": "2.0", "id": id, "error": {"code": code, "message": msg}}).to_string()
}
