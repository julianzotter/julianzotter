# PRÜFBERICHT HBV_TYP01_NULL

| | |
|---|---|
| Pipeline | hbv_typ01 v2.1 |
| Normbasis | EN 1995-1-1 Anh. B; ONR CEN/TS 19103 (Kerven: Sekundärquelle, VERIFY); EN 1992-1-1; EN 1990 Gl. 6.10 |
| **Gesamtstatus** | **FAIL** |
| result_hash (Reproduzierbarkeit) | `982d2f97437985a9` |

> Alle Zahlen in diesem Bericht werden deterministisch aus dem Pipeline-Kontext eingesetzt (kein LLM-Text).

## 1 Eingangsdaten (Stufe 1, Bestellschein)

| Größe | Wert |
|---|---:|
| Spannweite L | 7780 mm |
| Holz b × h | 200 × 360 mm, GL24h |
| Beton b × h | 675 × 140 mm, C30/37 |
| Kerven n / b_K / l_K / t_K | 8 / 160 / 240 / — (nicht berechnet) mm |
| Vorholz l_V / Abstand l_s | 420 / 850 mm |
| g_k / q_k | 4.39 / 4.05 kN/m |

## 2 Vorprüfung (Rhai Hard Gates)

- Bestanden: **nein**
- Befund: G0: kerven.t_K_mm = null → Rückfrage an Nutzer

## 3 Ergebnisse Rechenkern (Stufe 5)

| Größe | γ-Verfahren (EC5 Anh. B) | diskret (Kerven als Federn) |
|---|---:|---:|
| EI_ef (t0, K_ser) [kNm²] | — (nicht berechnet) | – |
| γ1 (t0) | — (nicht berechnet) | – |
| w_inst [mm] | — (nicht berechnet) | — (nicht berechnet) |
| w_fin [mm] | — (nicht berechnet) | — (nicht berechnet) |
| F_Kerve,max [kN] | — (nicht berechnet) | — (nicht berechnet) |
| η_max | — (nicht berechnet) | — (nicht berechnet) |

- K_ser je Kerve: — (nicht berechnet) kN/mm · q_d (6.10): — (nicht berechnet) kN/m
- Kervenkräfte (diskret, maßgebend) [kN]: — (nicht berechnet)
- Abweichung w_inst γ vs. diskret: — (nicht berechnet) %
- Maßgebend: — (nicht berechnet) → **— (nicht berechnet)** (η_max = — (nicht berechnet))

### Nachweise (diskretes Modell, t0 und t∞, LK G und G+Q)

— (nicht berechnet)

## 4 Gleichgewichtskontrolle (berechnet, nicht behauptet)

| Kontrolle | Residuum |
|---|---:|
| ΣV = 0 | — (nicht berechnet) ·10⁻⁶ kN |
| ΣH = 0 (N_c(L/2) + Σ F_Kerve) | — (nicht berechnet) ·10⁻⁶ kN |
| ΣM = 0 (Feldmitte) | — (nicht berechnet) ·10⁻⁶ kNm |

## 5 Modellgrenzen

— (nicht berechnet)
