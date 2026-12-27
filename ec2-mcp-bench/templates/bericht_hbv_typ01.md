# PRÜFBERICHT {{ inputs.system_id }}

| | |
|---|---|
| Pipeline | {{ meta.pipeline }} v{{ meta.version }} |
| Normbasis | {{ meta.norm }} |
| **Gesamtstatus** | **{{ meta.status }}** |
| result_hash (Reproduzierbarkeit) | `{{ meta.result_hash }}` |

> Alle Zahlen in diesem Bericht werden deterministisch aus dem Pipeline-Kontext eingesetzt (kein LLM-Text).

## 1 Eingangsdaten (Stufe 1, Bestellschein)

| Größe | Wert |
|---|---:|
| Spannweite L | {{ inputs.geometry.L_sp_mm }} mm |
| Holz b × h | {{ inputs.geometry.b_wood_mm }} × {{ inputs.geometry.h_wood_mm }} mm, {{ inputs.material.holz }} |
| Beton b × h | {{ inputs.geometry.b_concrete_mm }} × {{ inputs.geometry.h_concrete_mm }} mm, {{ inputs.material.beton }} |
| Kerven n / b_K / l_K / t_K | {{ inputs.kerven.anzahl }} / {{ inputs.kerven.b_K_mm }} / {{ inputs.kerven.l_K_mm }} / {{ inputs.kerven.t_K_mm }} mm |
| Vorholz l_V / Abstand l_s | {{ inputs.kerven.l_V_mm }} / {{ inputs.kerven.l_s_mm }} mm |
| g_k / q_k | {{ inputs.lasten.g_k_kN_m }} / {{ inputs.lasten.q_k_kN_m }} kN/m |

## 2 Vorprüfung (Rhai Hard Gates)

- Bestanden: **{{ gates.passed }}**
- Befund: {{ gates.text }}

## 3 Ergebnisse Rechenkern (Stufe 5)

| Größe | γ-Verfahren (EC5 Anh. B) | diskret (Kerven als Federn) |
|---|---:|---:|
| EI_ef (t0, K_ser) [kNm²] | {{ tcc.gamma.EI_ef_t0_kNm2 | .0 }} | – |
| γ1 (t0) | {{ tcc.gamma.gamma_1_t0 | .3 }} | – |
| w_inst [mm] | {{ tcc.gamma.w_inst_mm | .2 }} | {{ tcc.discrete.w_inst_mm | .2 }} |
| w_fin [mm] | {{ tcc.gamma.w_fin_mm | .2 }} | {{ tcc.discrete.w_fin_mm | .2 }} |
| F_Kerve,max [kN] | {{ tcc.gamma.F_notch_max_kN | .2 }} | {{ tcc.discrete.F_notch_max_kN | .2 }} |
| η_max | {{ tcc.gamma.eta_max | .3 }} | {{ tcc.discrete.eta_max | .3 }} |

- K_ser je Kerve: {{ tcc.K_ser_kN_mm | .1 }} kN/mm · q_d (6.10): {{ tcc.q_d_kN_m | .3 }} kN/m
- Kervenkräfte (diskret, maßgebend) [kN]: {{ tables.forces_txt }}
- Abweichung w_inst γ vs. diskret: {{ tcc.deviation_w_inst_pct | .2 }} %
- Maßgebend: {{ tcc.governing_method }} → **{{ tcc.status }}** (η_max = {{ tcc.eta_max | .3 }})

### Nachweise (diskretes Modell, t0 und t∞, LK G und G+Q)

{{ tables.checks_md }}

## 4 Gleichgewichtskontrolle (berechnet, nicht behauptet)

| Kontrolle | Residuum |
|---|---:|
| ΣV = 0 | {{ tables.abs_res_V }} ·10⁻⁶ kN |
| ΣH = 0 (N_c(L/2) + Σ F_Kerve) | {{ tables.abs_res_H }} ·10⁻⁶ kN |
| ΣM = 0 (Feldmitte) | {{ tables.abs_res_M }} ·10⁻⁶ kNm |

## 5 Modellgrenzen

{{ tcc.notch_model }}
