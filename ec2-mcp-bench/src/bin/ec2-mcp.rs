//! EC2-MCP-Server (stdio). Start: `ec2-mcp` – liest JSON-RPC-Zeilen von stdin, schreibt auf stdout.
use std::io::{self, BufRead, Write};

fn main() -> io::Result<()> {
    let stdin = io::stdin();
    let mut out = io::BufWriter::new(io::stdout().lock());
    for line in stdin.lock().lines() {
        let line = line?;
        if line.trim().is_empty() {
            continue;
        }
        if let Some(resp) = ec2_mcp_bench::mcp::handle_line(&line) {
            out.write_all(resp.as_bytes())?;
            out.write_all(b"\n")?;
            out.flush()?; // pro Antwort flushen, sonst blockiert der Client
        }
    }
    Ok(())
}
