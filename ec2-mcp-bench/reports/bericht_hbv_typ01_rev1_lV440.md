# PRÜFBERICHT HBV_TYP01_REV1

| | |
|---|---|
| Pipeline | hbv_typ01 v2.1 |
| Normbasis | EN 1995-1-1 Anh. B; ONR CEN/TS 19103 (Kerven: Sekundärquelle, VERIFY); EN 1992-1-1; EN 1990 Gl. 6.10 |
| **Gesamtstatus** | **FAIL** |
| result_hash (Reproduzierbarkeit) | `f5c4b12764874bef` |

> Alle Zahlen in diesem Bericht werden deterministisch aus dem Pipeline-Kontext eingesetzt (kein LLM-Text).

## 1 Eingangsdaten (Stufe 1, Bestellschein)

| Größe | Wert |
|---|---:|
| Spannweite L | 7780 mm |
| Holz b × h | 200 × 360 mm, GL24h |
| Beton b × h | 675 × 140 mm, C30/37 |
| Kerven n / b_K / l_K / t_K | 8 / 160 / 240 / 35 mm |
| Vorholz l_V / Abstand l_s | 440 / 850 mm |
| g_k / q_k | 4.39 / 4.05 kN/m |

## 2 Vorprüfung (Rhai Hard Gates)

- Bestanden: **ja**
- Befund: alle Gates bestanden

## 3 Ergebnisse Rechenkern (Stufe 5)

| Größe | γ-Verfahren (EC5 Anh. B) | diskret (Kerven als Federn) |
|---|---:|---:|
| EI_ef (t0, K_ser) [kNm²] | 43715 | – |
| γ1 (t0) | 0.357 | – |
| w_inst [mm] | 9.21 | 9.51 |
| w_fin [mm] | 14.90 | 15.39 |
| F_Kerve,max [kN] | 105.48 | 95.33 |
| η_max | 1.226 | 1.108 |

- K_ser je Kerve: 240.0 kN/mm · q_d (6.10): 12.002 kN/m
- Kervenkräfte (diskret, maßgebend) [kN]: 95.328 · 73.28 · 48.835 · 23.431 · 23.431 · 48.835 · 73.28 · 95.328
- Abweichung w_inst γ vs. diskret: -3.12 %
- Maßgebend: discrete → **FAIL** (η_max = 1.108)

### Nachweise (diskretes Modell, t0 und t∞, LK G und G+Q)

| Nachweis | Ref. | E_d | R_d | η |
|---|---|---:|---:|---:|
| t0/G Holz Zug+Biegung | EC5 §6.2.3 Gl. 6.17 | 0.358 | 1.0 | 0.358 |
| t0/G Beton Druck OK | EC2 §3.1.6 | 3.821 | 20.0 | 0.191 |
| t0/G Holz Schub Auflager | EC5 §6.1.7 (V voll im Holz, konservativ) | 0.717 | 1.68 | 0.427 |
| t0/G Kerve Holz | VERIFY TS 19103 (vereinfacht) | 45.819 | 64.512 | 0.71 |
| t0/G+Q Holz Zug+Biegung | EC5 §6.2.3 Gl. 6.17 | 0.544 | 1.0 | 0.544 |
| t0/G+Q Beton Druck OK | EC2 §3.1.6 | 7.737 | 20.0 | 0.387 |
| t0/G+Q Holz Schub Auflager | EC5 §6.1.7 (V voll im Holz, konservativ) | 1.452 | 2.24 | 0.648 |
| t0/G+Q Kerve Holz | VERIFY TS 19103 (vereinfacht) | 92.785 | 86.016 | 1.079 ❌ |
| tinf/G Holz Zug+Biegung | EC5 §6.2.3 Gl. 6.17 | 0.379 | 1.0 | 0.379 |
| tinf/G Beton Druck OK | EC2 §3.1.6 | 3.159 | 20.0 | 0.158 |
| tinf/G Holz Schub Auflager | EC5 §6.1.7 (V voll im Holz, konservativ) | 0.717 | 1.68 | 0.427 |
| tinf/G Kerve Holz | VERIFY TS 19103 (vereinfacht) | 47.074 | 64.512 | 0.73 |
| tinf/G+Q Holz Zug+Biegung | EC5 §6.2.3 Gl. 6.17 | 0.575 | 1.0 | 0.575 |
| tinf/G+Q Beton Druck OK | EC2 §3.1.6 | 6.398 | 20.0 | 0.32 |
| tinf/G+Q Holz Schub Auflager | EC5 §6.1.7 (V voll im Holz, konservativ) | 1.452 | 2.24 | 0.648 |
| tinf/G+Q Kerve Holz | VERIFY TS 19103 (vereinfacht) | 95.328 | 86.016 | 1.108 ❌ |
| SLS w_inst ≤ L/300 | EC5 §7.2 (NA-Grenzwert prüfen) | 9.507 | 25.933 | 0.367 |
| SLS w_fin ≤ L/250 | EC5 §7.2, §2.2.3 | 15.385 | 31.12 | 0.494 |


## 4 Gleichgewichtskontrolle (berechnet, nicht behauptet)

| Kontrolle | Residuum |
|---|---:|
| ΣV = 0 | 0.017 ·10⁻⁶ kN |
| ΣH = 0 (N_c(L/2) + Σ F_Kerve) | 0.0 ·10⁻⁶ kN |
| ΣM = 0 (Feldmitte) | 0.022 ·10⁻⁶ kNm |

## 5 Modellgrenzen

K_ser: TS 19103 lt. Sekundärquelle (1000/1500 kN/mm je m); K_u = ku_factor·K_ser; F_Rd = min(b_K·t_K·f_c,0,d ; b_K·min(l_V, k_lv·t_K)·f_v,d); Betonnachweis Kerve, Schwinden, Querschnittsschwächung durch Kerve NICHT enthalten – VERIFY gegen ONR CEN/TS 19103
