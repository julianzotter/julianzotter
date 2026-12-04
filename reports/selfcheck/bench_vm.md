# EC2-MCP-Benchmark – 12 Cases × 4 Targets, iters=300, warmup=50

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
| stdio: /usr/bin/python3 -I /home/user/julianzott… | TC1 | ✅ PASS | 0.0e0 | ✓ |  |
| stdio: /usr/bin/python3 -I /home/user/julianzott… | TC1-E1 | ✅ PASS | 0.0e0 | ✓ |  |
| stdio: /usr/bin/python3 -I /home/user/julianzott… | TC1-E2 | ✅ PASS | 2.1e-16 | ✓ |  |
| stdio: /usr/bin/python3 -I /home/user/julianzott… | TC2 | ✅ PASS | 0.0e0 | ✓ |  |
| stdio: /usr/bin/python3 -I /home/user/julianzott… | TC2-EN | ✅ PASS | 2.0e-16 | ✓ |  |
| stdio: /usr/bin/python3 -I /home/user/julianzott… | TC3 | ✅ PASS | 1.7e-16 | ✓ |  |
| stdio: /usr/bin/python3 -I /home/user/julianzott… | TC3-REC | ✅ PASS | 1.4e-16 | ✓ |  |
| stdio: /usr/bin/python3 -I /home/user/julianzott… | TC3-UK | ✅ PASS | 1.4e-16 | ✓ |  |
| stdio: /usr/bin/python3 -I /home/user/julianzott… | TC3-FAIL | ✅ PASS | 1.9e-16 | ✓ |  |
| stdio: /usr/bin/python3 -I /home/user/julianzott… | ERR-1 | ✅ PASS | 0.0e0 | ✓ | InputError: d_mm muss endlich und > 0 sein (ist 0) |
| stdio: /usr/bin/python3 -I /home/user/julianzott… | ERR-2 | ✅ PASS | 0.0e0 | ✓ | InvalidParams: unknown field(s) ['M_Ed'] |
| stdio: /usr/bin/python3 -I /home/user/julianzott… | ERR-3 | ✅ PASS | 0.0e0 | ✓ | UnknownTool: ec2_flexure |

## 2  Latenz pro Aufruf [µs] (warm, persistenter Prozess)

| Target | Case | n | min | median | p95 | p99 | max |
|---|---|---:|---:|---:|---:|---:|---:|
| L0 inproc (Rust fn) | TC1 | 300 | 0.29 | 0.30 | 0.34 | 0.35 | 0.71 |
| L0 inproc (Rust fn) | TC1-E1 | 300 | 0.29 | 0.30 | 0.34 | 0.35 | 0.43 |
| L0 inproc (Rust fn) | TC1-E2 | 300 | 0.29 | 0.31 | 0.43 | 0.52 | 20.32 |
| L0 inproc (Rust fn) | TC2 | 300 | 0.11 | 0.12 | 0.14 | 0.16 | 0.16 |
| L0 inproc (Rust fn) | TC2-EN | 300 | 0.27 | 0.28 | 0.30 | 0.32 | 0.37 |
| L0 inproc (Rust fn) | TC3 | 300 | 0.20 | 0.21 | 0.24 | 0.27 | 0.71 |
| L0 inproc (Rust fn) | TC3-REC | 300 | 0.19 | 0.19 | 0.22 | 0.25 | 0.48 |
| L0 inproc (Rust fn) | TC3-UK | 300 | 0.19 | 0.20 | 0.23 | 0.25 | 0.45 |
| L0 inproc (Rust fn) | TC3-FAIL | 300 | 0.20 | 0.20 | 0.22 | 0.24 | 0.25 |
| L0 inproc (Rust fn) | ERR-1 | 300 | 0.11 | 0.11 | 0.14 | 0.18 | 0.42 |
| L0 inproc (Rust fn) | ERR-2 | 300 | 0.32 | 0.34 | 0.37 | 0.43 | 0.71 |
| L0 inproc (Rust fn) | ERR-3 | 300 | 0.04 | 0.05 | 0.05 | 0.06 | 0.06 |
| L1 jsonrpc (Rust, ohne IPC) | TC1 | 300 | 6.66 | 7.07 | 7.50 | 11.82 | 26.42 |
| L1 jsonrpc (Rust, ohne IPC) | TC1-E1 | 300 | 6.57 | 7.47 | 8.47 | 12.66 | 30.20 |
| L1 jsonrpc (Rust, ohne IPC) | TC1-E2 | 300 | 7.29 | 7.81 | 8.76 | 14.40 | 25.57 |
| L1 jsonrpc (Rust, ohne IPC) | TC2 | 300 | 5.17 | 5.47 | 5.97 | 9.64 | 24.12 |
| L1 jsonrpc (Rust, ohne IPC) | TC2-EN | 300 | 6.43 | 7.43 | 8.03 | 10.36 | 25.68 |
| L1 jsonrpc (Rust, ohne IPC) | TC3 | 300 | 6.29 | 6.66 | 7.10 | 11.83 | 25.00 |
| L1 jsonrpc (Rust, ohne IPC) | TC3-REC | 300 | 5.56 | 5.85 | 6.21 | 10.84 | 22.98 |
| L1 jsonrpc (Rust, ohne IPC) | TC3-UK | 300 | 5.91 | 6.19 | 6.56 | 10.44 | 26.42 |
| L1 jsonrpc (Rust, ohne IPC) | TC3-FAIL | 300 | 5.66 | 5.89 | 6.15 | 9.33 | 25.07 |
| L1 jsonrpc (Rust, ohne IPC) | ERR-1 | 300 | 3.33 | 3.51 | 3.74 | 5.05 | 18.50 |
| L1 jsonrpc (Rust, ohne IPC) | ERR-2 | 300 | 3.70 | 3.91 | 4.83 | 7.53 | 20.52 |
| L1 jsonrpc (Rust, ohne IPC) | ERR-3 | 300 | 2.55 | 2.66 | 2.87 | 4.17 | 19.51 |
| stdio: /home/user/julianzotter/ec2-mcp-bench/tar… | TC1 | 300 | 41.98 | 43.01 | 55.95 | 63.74 | 77.11 |
| stdio: /home/user/julianzotter/ec2-mcp-bench/tar… | TC1-E1 | 300 | 41.71 | 42.44 | 56.88 | 65.47 | 67.95 |
| stdio: /home/user/julianzotter/ec2-mcp-bench/tar… | TC1-E2 | 300 | 41.79 | 42.59 | 48.50 | 63.43 | 80.88 |
| stdio: /home/user/julianzotter/ec2-mcp-bench/tar… | TC2 | 300 | 36.92 | 37.56 | 42.17 | 58.84 | 75.01 |
| stdio: /home/user/julianzotter/ec2-mcp-bench/tar… | TC2-EN | 300 | 36.01 | 42.04 | 54.48 | 62.83 | 80.06 |
| stdio: /home/user/julianzotter/ec2-mcp-bench/tar… | TC3 | 300 | 33.82 | 41.44 | 55.05 | 62.37 | 73.60 |
| stdio: /home/user/julianzotter/ec2-mcp-bench/tar… | TC3-REC | 300 | 38.75 | 40.43 | 53.95 | 70.87 | 118.20 |
| stdio: /home/user/julianzotter/ec2-mcp-bench/tar… | TC3-UK | 300 | 34.21 | 41.50 | 57.01 | 63.53 | 79.35 |
| stdio: /home/user/julianzotter/ec2-mcp-bench/tar… | TC3-FAIL | 300 | 38.47 | 40.32 | 53.22 | 62.17 | 140.27 |
| stdio: /home/user/julianzotter/ec2-mcp-bench/tar… | ERR-1 | 300 | 24.93 | 33.28 | 39.68 | 53.33 | 76.87 |
| stdio: /home/user/julianzotter/ec2-mcp-bench/tar… | ERR-2 | 300 | 28.08 | 28.57 | 33.07 | 58.12 | 217.46 |
| stdio: /home/user/julianzotter/ec2-mcp-bench/tar… | ERR-3 | 300 | 18.27 | 26.37 | 30.56 | 63.07 | 218.44 |
| stdio: /usr/bin/python3 -I /home/user/julianzott… | TC1 | 300 | 56.07 | 57.19 | 72.18 | 82.55 | 228.35 |
| stdio: /usr/bin/python3 -I /home/user/julianzott… | TC1-E1 | 300 | 49.69 | 54.21 | 66.91 | 70.42 | 81.22 |
| stdio: /usr/bin/python3 -I /home/user/julianzott… | TC1-E2 | 300 | 56.51 | 57.69 | 71.66 | 78.64 | 80.94 |
| stdio: /usr/bin/python3 -I /home/user/julianzott… | TC2 | 300 | 47.10 | 48.19 | 61.64 | 64.60 | 77.83 |
| stdio: /usr/bin/python3 -I /home/user/julianzott… | TC2-EN | 300 | 53.07 | 54.05 | 68.00 | 72.42 | 82.32 |
| stdio: /usr/bin/python3 -I /home/user/julianzott… | TC3 | 300 | 53.77 | 54.84 | 68.66 | 75.59 | 80.05 |
| stdio: /usr/bin/python3 -I /home/user/julianzott… | TC3-REC | 300 | 51.74 | 52.92 | 66.12 | 74.50 | 95.62 |
| stdio: /usr/bin/python3 -I /home/user/julianzott… | TC3-UK | 300 | 53.19 | 54.18 | 69.95 | 79.87 | 191.34 |
| stdio: /usr/bin/python3 -I /home/user/julianzott… | TC3-FAIL | 300 | 50.30 | 51.25 | 65.89 | 73.44 | 170.73 |
| stdio: /usr/bin/python3 -I /home/user/julianzott… | ERR-1 | 300 | 41.27 | 41.92 | 54.94 | 59.72 | 71.91 |
| stdio: /usr/bin/python3 -I /home/user/julianzott… | ERR-2 | 300 | 39.30 | 39.99 | 53.24 | 59.57 | 74.08 |
| stdio: /usr/bin/python3 -I /home/user/julianzott… | ERR-3 | 300 | 35.15 | 35.69 | 40.81 | 51.89 | 63.24 |

## 3  Kaltstart (spawn + initialize) [ms]

| Target | Kaltstart |
|---|---:|
| L0 inproc (Rust fn) | – (in-process) |
| L1 jsonrpc (Rust, ohne IPC) | – (in-process) |
| stdio: /home/user/julianzotter/ec2-mcp-bench/tar… | 1.42 |
| stdio: /usr/bin/python3 -I /home/user/julianzott… | 23.52 |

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
JSON-Report: /home/user/julianzotter/reports/selfcheck/bench_vm.json
