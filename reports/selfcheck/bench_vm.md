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
| stdio: /usr/local/bin/python3 -I /home/user/juli… | TC1 | ✅ PASS | 0.0e0 | ✓ |  |
| stdio: /usr/local/bin/python3 -I /home/user/juli… | TC1-E1 | ✅ PASS | 0.0e0 | ✓ |  |
| stdio: /usr/local/bin/python3 -I /home/user/juli… | TC1-E2 | ✅ PASS | 2.1e-16 | ✓ |  |
| stdio: /usr/local/bin/python3 -I /home/user/juli… | TC2 | ✅ PASS | 0.0e0 | ✓ |  |
| stdio: /usr/local/bin/python3 -I /home/user/juli… | TC2-EN | ✅ PASS | 2.0e-16 | ✓ |  |
| stdio: /usr/local/bin/python3 -I /home/user/juli… | TC3 | ✅ PASS | 1.7e-16 | ✓ |  |
| stdio: /usr/local/bin/python3 -I /home/user/juli… | TC3-REC | ✅ PASS | 1.4e-16 | ✓ |  |
| stdio: /usr/local/bin/python3 -I /home/user/juli… | TC3-UK | ✅ PASS | 1.4e-16 | ✓ |  |
| stdio: /usr/local/bin/python3 -I /home/user/juli… | TC3-FAIL | ✅ PASS | 1.9e-16 | ✓ |  |
| stdio: /usr/local/bin/python3 -I /home/user/juli… | ERR-1 | ✅ PASS | 0.0e0 | ✓ | InputError: d_mm muss endlich und > 0 sein (ist 0) |
| stdio: /usr/local/bin/python3 -I /home/user/juli… | ERR-2 | ✅ PASS | 0.0e0 | ✓ | InvalidParams: unknown field(s) ['M_Ed'] |
| stdio: /usr/local/bin/python3 -I /home/user/juli… | ERR-3 | ✅ PASS | 0.0e0 | ✓ | UnknownTool: ec2_flexure |

## 2  Latenz pro Aufruf [µs] (warm, persistenter Prozess)

| Target | Case | n | min | median | p95 | p99 | max |
|---|---|---:|---:|---:|---:|---:|---:|
| L0 inproc (Rust fn) | TC1 | 300 | 0.37 | 0.38 | 0.66 | 0.71 | 1.02 |
| L0 inproc (Rust fn) | TC1-E1 | 300 | 0.37 | 0.39 | 0.43 | 0.71 | 1.34 |
| L0 inproc (Rust fn) | TC1-E2 | 300 | 0.38 | 0.40 | 0.68 | 0.75 | 124.11 |
| L0 inproc (Rust fn) | TC2 | 300 | 0.15 | 0.16 | 0.28 | 0.39 | 0.47 |
| L0 inproc (Rust fn) | TC2-EN | 300 | 0.35 | 0.36 | 0.41 | 0.44 | 5.72 |
| L0 inproc (Rust fn) | TC3 | 300 | 0.27 | 0.31 | 0.34 | 0.36 | 0.62 |
| L0 inproc (Rust fn) | TC3-REC | 300 | 0.24 | 0.25 | 0.42 | 0.49 | 1.04 |
| L0 inproc (Rust fn) | TC3-UK | 300 | 0.25 | 0.26 | 0.29 | 0.31 | 0.47 |
| L0 inproc (Rust fn) | TC3-FAIL | 300 | 0.25 | 0.26 | 0.29 | 0.31 | 0.41 |
| L0 inproc (Rust fn) | ERR-1 | 300 | 0.15 | 0.15 | 0.31 | 0.33 | 0.65 |
| L0 inproc (Rust fn) | ERR-2 | 300 | 0.42 | 0.44 | 0.48 | 0.62 | 0.85 |
| L0 inproc (Rust fn) | ERR-3 | 300 | 0.06 | 0.06 | 0.06 | 0.06 | 0.09 |
| L1 jsonrpc (Rust, ohne IPC) | TC1 | 300 | 9.01 | 9.40 | 13.73 | 22.16 | 36.24 |
| L1 jsonrpc (Rust, ohne IPC) | TC1-E1 | 300 | 8.74 | 9.95 | 12.56 | 34.81 | 56.89 |
| L1 jsonrpc (Rust, ohne IPC) | TC1-E2 | 300 | 10.03 | 10.61 | 14.36 | 25.26 | 39.16 |
| L1 jsonrpc (Rust, ohne IPC) | TC2 | 300 | 7.06 | 7.48 | 11.12 | 22.33 | 56.67 |
| L1 jsonrpc (Rust, ohne IPC) | TC2-EN | 300 | 8.30 | 10.00 | 13.96 | 25.26 | 41.92 |
| L1 jsonrpc (Rust, ohne IPC) | TC3 | 300 | 8.35 | 8.77 | 11.44 | 25.04 | 56.20 |
| L1 jsonrpc (Rust, ohne IPC) | TC3-REC | 300 | 7.41 | 7.68 | 11.92 | 25.08 | 35.57 |
| L1 jsonrpc (Rust, ohne IPC) | TC3-UK | 300 | 7.19 | 8.26 | 12.64 | 28.54 | 38.44 |
| L1 jsonrpc (Rust, ohne IPC) | TC3-FAIL | 300 | 7.38 | 7.77 | 11.26 | 13.68 | 51.52 |
| L1 jsonrpc (Rust, ohne IPC) | ERR-1 | 300 | 4.37 | 4.57 | 7.43 | 14.58 | 25.14 |
| L1 jsonrpc (Rust, ohne IPC) | ERR-2 | 300 | 4.88 | 5.17 | 8.18 | 11.47 | 25.88 |
| L1 jsonrpc (Rust, ohne IPC) | ERR-3 | 300 | 3.47 | 3.71 | 5.40 | 6.53 | 36.46 |
| stdio: /home/user/julianzotter/ec2-mcp-bench/tar… | TC1 | 300 | 45.26 | 53.38 | 88.11 | 145.62 | 351.28 |
| stdio: /home/user/julianzotter/ec2-mcp-bench/tar… | TC1-E1 | 300 | 41.31 | 51.24 | 69.09 | 80.57 | 93.77 |
| stdio: /home/user/julianzotter/ec2-mcp-bench/tar… | TC1-E2 | 300 | 41.48 | 50.25 | 63.26 | 83.84 | 113.82 |
| stdio: /home/user/julianzotter/ec2-mcp-bench/tar… | TC2 | 300 | 39.94 | 45.59 | 60.39 | 83.49 | 212.51 |
| stdio: /home/user/julianzotter/ec2-mcp-bench/tar… | TC2-EN | 300 | 45.12 | 52.32 | 70.69 | 96.65 | 212.37 |
| stdio: /home/user/julianzotter/ec2-mcp-bench/tar… | TC3 | 300 | 50.14 | 56.58 | 73.25 | 107.05 | 141.22 |
| stdio: /home/user/julianzotter/ec2-mcp-bench/tar… | TC3-REC | 300 | 44.37 | 57.68 | 74.71 | 101.55 | 126.86 |
| stdio: /home/user/julianzotter/ec2-mcp-bench/tar… | TC3-UK | 300 | 47.38 | 53.37 | 66.45 | 82.36 | 112.41 |
| stdio: /home/user/julianzotter/ec2-mcp-bench/tar… | TC3-FAIL | 300 | 46.14 | 53.24 | 67.32 | 79.99 | 102.52 |
| stdio: /home/user/julianzotter/ec2-mcp-bench/tar… | ERR-1 | 300 | 40.17 | 44.01 | 58.13 | 76.19 | 98.81 |
| stdio: /home/user/julianzotter/ec2-mcp-bench/tar… | ERR-2 | 300 | 36.52 | 45.24 | 123.47 | 263.97 | 2379.38 |
| stdio: /home/user/julianzotter/ec2-mcp-bench/tar… | ERR-3 | 300 | 35.51 | 36.81 | 53.69 | 65.56 | 90.69 |
| stdio: /usr/local/bin/python3 -I /home/user/juli… | TC1 | 300 | 66.29 | 78.67 | 114.19 | 133.13 | 199.06 |
| stdio: /usr/local/bin/python3 -I /home/user/juli… | TC1-E1 | 300 | 61.86 | 73.84 | 98.84 | 111.79 | 453.85 |
| stdio: /usr/local/bin/python3 -I /home/user/juli… | TC1-E2 | 300 | 68.13 | 77.32 | 108.40 | 123.91 | 134.19 |
| stdio: /usr/local/bin/python3 -I /home/user/juli… | TC2 | 300 | 56.71 | 62.64 | 79.93 | 106.77 | 159.65 |
| stdio: /usr/local/bin/python3 -I /home/user/juli… | TC2-EN | 300 | 62.91 | 70.04 | 86.10 | 113.99 | 149.18 |
| stdio: /usr/local/bin/python3 -I /home/user/juli… | TC3 | 300 | 61.06 | 65.76 | 99.33 | 162.42 | 313.37 |
| stdio: /usr/local/bin/python3 -I /home/user/juli… | TC3-REC | 300 | 54.73 | 63.71 | 89.74 | 135.98 | 248.27 |
| stdio: /usr/local/bin/python3 -I /home/user/juli… | TC3-UK | 300 | 55.47 | 61.71 | 99.11 | 171.93 | 1453.57 |
| stdio: /usr/local/bin/python3 -I /home/user/juli… | TC3-FAIL | 300 | 59.30 | 62.90 | 84.48 | 166.16 | 236.11 |
| stdio: /usr/local/bin/python3 -I /home/user/juli… | ERR-1 | 300 | 43.62 | 50.25 | 96.06 | 1596.49 | 4490.91 |
| stdio: /usr/local/bin/python3 -I /home/user/juli… | ERR-2 | 300 | 41.21 | 47.35 | 70.35 | 250.87 | 367.86 |
| stdio: /usr/local/bin/python3 -I /home/user/juli… | ERR-3 | 300 | 37.12 | 43.77 | 81.89 | 123.24 | 231.07 |

## 3  Kaltstart (spawn + initialize) [ms]

| Target | Kaltstart |
|---|---:|
| L0 inproc (Rust fn) | – (in-process) |
| L1 jsonrpc (Rust, ohne IPC) | – (in-process) |
| stdio: /home/user/julianzotter/ec2-mcp-bench/tar… | 1.92 |
| stdio: /usr/local/bin/python3 -I /home/user/juli… | 26.02 |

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
