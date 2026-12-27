# EC2-MCP-Benchmark – 12 Cases × 4 Targets, iters=2000, warmup=50

## 1  Validierung (Soll/Ist, Determinismus)

| Target | Case | Status | max rel. Abw. | Determ. | Hinweis |
|---|---|---|---:|:-:|---|
| L0 inproc (Rust fn) | TC1 | ✅ PASS | 0.0e0 | ✓ |  |
| L0 inproc (Rust fn) | TC1-E1 | ✅ PASS | 0.0e0 | ✓ |  |
| L0 inproc (Rust fn) | TC1-E2 | ✅ PASS | 2.1e-16 | ✓ |  |
| L0 inproc (Rust fn) | TC2 | ✅ PASS | 0.0e0 | ✓ |  |
| L0 inproc (Rust fn) | TC2-EN | ✅ PASS | 2.0e-16 | ✓ |  |
| L0 inproc (Rust fn) | TC3 | ✅ PASS | 1.7e-16 | ✓ |  |
| L0 inproc (Rust fn) | TC3-REC | ✅ PASS | 1.4e-16 | ✓ |  |
| L0 inproc (Rust fn) | TC3-UK | ✅ PASS | 1.4e-16 | ✓ |  |
| L0 inproc (Rust fn) | TC3-FAIL | ✅ PASS | 1.9e-16 | ✓ |  |
| L0 inproc (Rust fn) | ERR-1 | ✅ PASS | 0.0e0 | ✓ | InputError: d_mm muss endlich und > 0 sein (ist 0) |
| L0 inproc (Rust fn) | ERR-2 | ✅ PASS | 0.0e0 | ✓ | InvalidParams: unknown field `M_Ed`, expected one of `M_Ed_kNm`, `b_mm… |
| L0 inproc (Rust fn) | ERR-3 | ✅ PASS | 0.0e0 | ✓ | UnknownTool: ec2_flexure |
| L1 jsonrpc (Rust, ohne IPC) | TC1 | ✅ PASS | 0.0e0 | ✓ |  |
| L1 jsonrpc (Rust, ohne IPC) | TC1-E1 | ✅ PASS | 0.0e0 | ✓ |  |
| L1 jsonrpc (Rust, ohne IPC) | TC1-E2 | ✅ PASS | 2.1e-16 | ✓ |  |
| L1 jsonrpc (Rust, ohne IPC) | TC2 | ✅ PASS | 0.0e0 | ✓ |  |
| L1 jsonrpc (Rust, ohne IPC) | TC2-EN | ✅ PASS | 2.0e-16 | ✓ |  |
| L1 jsonrpc (Rust, ohne IPC) | TC3 | ✅ PASS | 1.7e-16 | ✓ |  |
| L1 jsonrpc (Rust, ohne IPC) | TC3-REC | ✅ PASS | 1.4e-16 | ✓ |  |
| L1 jsonrpc (Rust, ohne IPC) | TC3-UK | ✅ PASS | 1.4e-16 | ✓ |  |
| L1 jsonrpc (Rust, ohne IPC) | TC3-FAIL | ✅ PASS | 1.9e-16 | ✓ |  |
| L1 jsonrpc (Rust, ohne IPC) | ERR-1 | ✅ PASS | 0.0e0 | ✓ | InputError: d_mm muss endlich und > 0 sein (ist 0) |
| L1 jsonrpc (Rust, ohne IPC) | ERR-2 | ✅ PASS | 0.0e0 | ✓ | InvalidParams: unknown field `M_Ed`, expected one of `M_Ed_kNm`, `b_mm… |
| L1 jsonrpc (Rust, ohne IPC) | ERR-3 | ✅ PASS | 0.0e0 | ✓ | UnknownTool: ec2_flexure |
| stdio: /home/user/julianzotter/ec2-mcp-bench/tar… | TC1 | ✅ PASS | 0.0e0 | ✓ |  |
| stdio: /home/user/julianzotter/ec2-mcp-bench/tar… | TC1-E1 | ✅ PASS | 0.0e0 | ✓ |  |
| stdio: /home/user/julianzotter/ec2-mcp-bench/tar… | TC1-E2 | ✅ PASS | 2.1e-16 | ✓ |  |
| stdio: /home/user/julianzotter/ec2-mcp-bench/tar… | TC2 | ✅ PASS | 0.0e0 | ✓ |  |
| stdio: /home/user/julianzotter/ec2-mcp-bench/tar… | TC2-EN | ✅ PASS | 2.0e-16 | ✓ |  |
| stdio: /home/user/julianzotter/ec2-mcp-bench/tar… | TC3 | ✅ PASS | 1.7e-16 | ✓ |  |
| stdio: /home/user/julianzotter/ec2-mcp-bench/tar… | TC3-REC | ✅ PASS | 1.4e-16 | ✓ |  |
| stdio: /home/user/julianzotter/ec2-mcp-bench/tar… | TC3-UK | ✅ PASS | 1.4e-16 | ✓ |  |
| stdio: /home/user/julianzotter/ec2-mcp-bench/tar… | TC3-FAIL | ✅ PASS | 1.9e-16 | ✓ |  |
| stdio: /home/user/julianzotter/ec2-mcp-bench/tar… | ERR-1 | ✅ PASS | 0.0e0 | ✓ | InputError: d_mm muss endlich und > 0 sein (ist 0) |
| stdio: /home/user/julianzotter/ec2-mcp-bench/tar… | ERR-2 | ✅ PASS | 0.0e0 | ✓ | InvalidParams: unknown field `M_Ed`, expected one of `M_Ed_kNm`, `b_mm… |
| stdio: /home/user/julianzotter/ec2-mcp-bench/tar… | ERR-3 | ✅ PASS | 0.0e0 | ✓ | UnknownTool: ec2_flexure |
| stdio: python3 -I /home/user/julianzotter/ec2-mc… | TC1 | ✅ PASS | 0.0e0 | ✓ |  |
| stdio: python3 -I /home/user/julianzotter/ec2-mc… | TC1-E1 | ✅ PASS | 0.0e0 | ✓ |  |
| stdio: python3 -I /home/user/julianzotter/ec2-mc… | TC1-E2 | ✅ PASS | 2.1e-16 | ✓ |  |
| stdio: python3 -I /home/user/julianzotter/ec2-mc… | TC2 | ✅ PASS | 0.0e0 | ✓ |  |
| stdio: python3 -I /home/user/julianzotter/ec2-mc… | TC2-EN | ✅ PASS | 2.0e-16 | ✓ |  |
| stdio: python3 -I /home/user/julianzotter/ec2-mc… | TC3 | ✅ PASS | 1.7e-16 | ✓ |  |
| stdio: python3 -I /home/user/julianzotter/ec2-mc… | TC3-REC | ✅ PASS | 1.4e-16 | ✓ |  |
| stdio: python3 -I /home/user/julianzotter/ec2-mc… | TC3-UK | ✅ PASS | 1.4e-16 | ✓ |  |
| stdio: python3 -I /home/user/julianzotter/ec2-mc… | TC3-FAIL | ✅ PASS | 1.9e-16 | ✓ |  |
| stdio: python3 -I /home/user/julianzotter/ec2-mc… | ERR-1 | ✅ PASS | 0.0e0 | ✓ | InputError: d_mm muss endlich und > 0 sein (ist 0) |
| stdio: python3 -I /home/user/julianzotter/ec2-mc… | ERR-2 | ✅ PASS | 0.0e0 | ✓ | InvalidParams: unknown field(s) ['M_Ed'] |
| stdio: python3 -I /home/user/julianzotter/ec2-mc… | ERR-3 | ✅ PASS | 0.0e0 | ✓ | UnknownTool: ec2_flexure |

## 2  Latenz pro Aufruf [µs] (warm, persistenter Prozess)

| Target | Case | n | min | median | p95 | p99 | max |
|---|---|---:|---:|---:|---:|---:|---:|
| L0 inproc (Rust fn) | TC1 | 2000 | 0.29 | 0.30 | 0.35 | 0.42 | 25.51 |
| L0 inproc (Rust fn) | TC1-E1 | 2000 | 0.30 | 0.31 | 0.34 | 0.41 | 0.85 |
| L0 inproc (Rust fn) | TC1-E2 | 2000 | 0.30 | 0.31 | 0.34 | 0.36 | 12.97 |
| L0 inproc (Rust fn) | TC2 | 2000 | 0.11 | 0.11 | 0.13 | 0.18 | 0.45 |
| L0 inproc (Rust fn) | TC2-EN | 2000 | 0.27 | 0.28 | 0.37 | 0.43 | 1.59 |
| L0 inproc (Rust fn) | TC3 | 2000 | 0.20 | 0.21 | 0.24 | 0.32 | 1.16 |
| L0 inproc (Rust fn) | TC3-REC | 2000 | 0.19 | 0.20 | 0.23 | 0.24 | 0.88 |
| L0 inproc (Rust fn) | TC3-UK | 2000 | 0.19 | 0.20 | 0.23 | 0.24 | 0.48 |
| L0 inproc (Rust fn) | TC3-FAIL | 2000 | 0.19 | 0.21 | 0.23 | 0.24 | 25.04 |
| L0 inproc (Rust fn) | ERR-1 | 2000 | 0.11 | 0.11 | 0.12 | 0.14 | 0.19 |
| L0 inproc (Rust fn) | ERR-2 | 2000 | 0.34 | 0.36 | 0.38 | 0.40 | 0.74 |
| L0 inproc (Rust fn) | ERR-3 | 2000 | 0.04 | 0.04 | 0.05 | 0.06 | 0.13 |
| L1 jsonrpc (Rust, ohne IPC) | TC1 | 2000 | 7.53 | 8.13 | 8.71 | 9.86 | 35.28 |
| L1 jsonrpc (Rust, ohne IPC) | TC1-E1 | 2000 | 6.65 | 7.08 | 7.46 | 9.60 | 58.90 |
| L1 jsonrpc (Rust, ohne IPC) | TC1-E2 | 2000 | 6.65 | 7.16 | 7.57 | 11.58 | 43.41 |
| L1 jsonrpc (Rust, ohne IPC) | TC2 | 2000 | 4.76 | 5.17 | 5.46 | 6.50 | 33.58 |
| L1 jsonrpc (Rust, ohne IPC) | TC2-EN | 2000 | 6.27 | 6.81 | 7.13 | 9.17 | 33.03 |
| L1 jsonrpc (Rust, ohne IPC) | TC3 | 2000 | 6.21 | 6.83 | 7.20 | 11.77 | 132.06 |
| L1 jsonrpc (Rust, ohne IPC) | TC3-REC | 2000 | 5.70 | 6.16 | 6.61 | 10.88 | 32.61 |
| L1 jsonrpc (Rust, ohne IPC) | TC3-UK | 2000 | 5.91 | 6.37 | 6.69 | 10.69 | 63.66 |
| L1 jsonrpc (Rust, ohne IPC) | TC3-FAIL | 2000 | 5.56 | 6.06 | 6.49 | 9.35 | 36.67 |
| L1 jsonrpc (Rust, ohne IPC) | ERR-1 | 2000 | 3.30 | 3.52 | 3.72 | 3.87 | 40.98 |
| L1 jsonrpc (Rust, ohne IPC) | ERR-2 | 2000 | 3.92 | 4.26 | 4.51 | 5.66 | 30.30 |
| L1 jsonrpc (Rust, ohne IPC) | ERR-3 | 2000 | 2.58 | 2.79 | 2.96 | 3.19 | 28.89 |
| stdio: /home/user/julianzotter/ec2-mcp-bench/tar… | TC1 | 2000 | 36.42 | 39.81 | 45.09 | 65.38 | 194.39 |
| stdio: /home/user/julianzotter/ec2-mcp-bench/tar… | TC1-E1 | 2000 | 32.05 | 39.75 | 42.60 | 59.71 | 2025.03 |
| stdio: /home/user/julianzotter/ec2-mcp-bench/tar… | TC1-E2 | 2000 | 30.43 | 39.60 | 42.74 | 57.82 | 224.87 |
| stdio: /home/user/julianzotter/ec2-mcp-bench/tar… | TC2 | 2000 | 32.45 | 35.61 | 37.77 | 52.91 | 131.95 |
| stdio: /home/user/julianzotter/ec2-mcp-bench/tar… | TC2-EN | 2000 | 31.29 | 38.12 | 40.11 | 58.80 | 591.32 |
| stdio: /home/user/julianzotter/ec2-mcp-bench/tar… | TC3 | 2000 | 34.16 | 37.22 | 39.33 | 56.49 | 147.39 |
| stdio: /home/user/julianzotter/ec2-mcp-bench/tar… | TC3-REC | 2000 | 32.82 | 41.25 | 43.55 | 59.05 | 878.21 |
| stdio: /home/user/julianzotter/ec2-mcp-bench/tar… | TC3-UK | 2000 | 34.88 | 38.64 | 44.33 | 58.19 | 572.08 |
| stdio: /home/user/julianzotter/ec2-mcp-bench/tar… | TC3-FAIL | 2000 | 34.03 | 37.15 | 39.78 | 57.47 | 2032.62 |
| stdio: /home/user/julianzotter/ec2-mcp-bench/tar… | ERR-1 | 2000 | 22.22 | 31.93 | 34.27 | 46.60 | 62.69 |
| stdio: /home/user/julianzotter/ec2-mcp-bench/tar… | ERR-2 | 2000 | 29.59 | 32.74 | 36.62 | 48.53 | 60.98 |
| stdio: /home/user/julianzotter/ec2-mcp-bench/tar… | ERR-3 | 2000 | 19.86 | 30.23 | 32.51 | 44.08 | 216.66 |
| stdio: python3 -I /home/user/julianzotter/ec2-mc… | TC1 | 2000 | 55.65 | 59.48 | 65.50 | 90.70 | 10414.39 |
| stdio: python3 -I /home/user/julianzotter/ec2-mc… | TC1-E1 | 2000 | 52.98 | 56.90 | 61.24 | 78.68 | 107.08 |
| stdio: python3 -I /home/user/julianzotter/ec2-mc… | TC1-E2 | 2000 | 56.50 | 60.31 | 65.96 | 85.47 | 102.97 |
| stdio: python3 -I /home/user/julianzotter/ec2-mc… | TC2 | 2000 | 41.49 | 50.42 | 53.68 | 68.79 | 399.21 |
| stdio: python3 -I /home/user/julianzotter/ec2-mc… | TC2-EN | 2000 | 50.63 | 55.56 | 59.97 | 78.85 | 258.98 |
| stdio: python3 -I /home/user/julianzotter/ec2-mc… | TC3 | 2000 | 53.26 | 57.09 | 61.14 | 78.27 | 159.51 |
| stdio: python3 -I /home/user/julianzotter/ec2-mc… | TC3-REC | 2000 | 51.62 | 55.23 | 61.51 | 83.02 | 168.29 |
| stdio: python3 -I /home/user/julianzotter/ec2-mc… | TC3-UK | 2000 | 52.70 | 56.39 | 63.01 | 78.35 | 351.65 |
| stdio: python3 -I /home/user/julianzotter/ec2-mc… | TC3-FAIL | 2000 | 51.67 | 55.22 | 61.56 | 76.30 | 108.95 |
| stdio: python3 -I /home/user/julianzotter/ec2-mc… | ERR-1 | 2000 | 35.47 | 45.50 | 49.98 | 70.80 | 104.73 |
| stdio: python3 -I /home/user/julianzotter/ec2-mc… | ERR-2 | 2000 | 36.44 | 42.45 | 46.20 | 61.65 | 385.00 |
| stdio: python3 -I /home/user/julianzotter/ec2-mc… | ERR-3 | 2000 | 35.47 | 38.65 | 42.05 | 56.23 | 144.13 |

## 3  Kaltstart (spawn + initialize) [ms]

| Target | Kaltstart |
|---|---:|
| L0 inproc (Rust fn) | – (in-process) |
| L1 jsonrpc (Rust, ohne IPC) | – (in-process) |
| stdio: /home/user/julianzotter/ec2-mcp-bench/tar… | 1.40 |
| stdio: python3 -I /home/user/julianzotter/ec2-mc… | 33.08 |

## 4  Audit der Vorlage (original_claim vs. deterministisch)

| Case | Feld | Vorlage | berechnet | Abw. [%] |
|---|---|---:|---:|---:|
| TC1 | As_req_mm2 | 594 | 597.0809 | -0.52 |
| TC1 | K | 0.057 | 0.0569 | +0.17 |
| TC1 | z_mm | 137 | 136.3634 | +0.47 |
| TC2 | V_Rd1_kN | 90.3 | 94.2797 | -4.22 |
| TC3 | v_Ed_MPa | 3.46 | 3.4638 | -0.11 |
| TC3 | v_Rd_max_MPa | 5.28 | 5.2800 | +0.00 |

**Summe:** 48 Läufe, 0 FAIL
