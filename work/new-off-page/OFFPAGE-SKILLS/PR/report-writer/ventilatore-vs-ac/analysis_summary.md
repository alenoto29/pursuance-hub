# Analysis Summary — ventilatore-vs-ac

> Generato deterministicamente da `build_analysis_summary.py`. Non modificare a mano.

## Headline number

**87.2** (`headline_number`)

## Insight fattuali (da report_keys)

- Payback upgrade più rapido: **payback** con 23.3 anni
- Range costo stagionale: da **1.40 €** (fan_ceil_light_season_eur) a **168.8 €** (ac_allin_season_eur) — rapporto 120.6×

## report_keys (tutti i valori)

| Chiave | Valore |
|---|---|
| `ac_allin_season_eur` | 168.8 |
| `ac_allin_vs_fan_ratio` | 25.5 |
| `ac_coverage_m2` | 25 |
| `ac_inv_eur_h` | 0.13 |
| `ac_inv_eur_h_for_3dc_equiv` | 0.06 |
| `ac_inv_eur_per_degree` | 0.02 |
| `ac_inv_eur_per_m2` | 3.75 |
| `ac_inv_heavy_season_eur` | 93.8 |
| `ac_inv_light_season_eur` | 46.9 |
| `ac_inv_season_12h_eur` | 140.8 |
| `ac_inv_season_pcrisis_eur` | 250.2 |
| `ac_inv_season_plow_eur` | 62.6 |
| `ac_onoff_eur_h` | 0.18 |
| `ac_onoff_heavy_season_eur` | 132.5 |
| `ac_onoff_light_season_eur` | 66.2 |
| `ac_real_cooling_dc` | 6.00 |
| `ac_time_to_cool_min` | 20 |
| `acinv_crisis_vs_now_extra_eur` | 156.4 |
| `acinv_vs_fan_degree_ratio` | 7.10 |
| `acinv_vs_fanstand_hour_ratio` | 14.2 |
| `acinv_vs_onoff_annual_saving_eur` | 38.6 |
| `breakeven_acinv_100eur_hours` | 8.50 |
| `fan_ceil_eur_h` | 0.00 |
| `fan_ceil_heavy_season_eur` | 2.80 |
| `fan_ceil_light_season_eur` | 1.40 |
| `fan_coverage_m2` | 4 |
| `fan_coverage_pct_of_ac` | 16.0 |
| `fan_perceived_cooling_dc` | 3.00 |
| `fan_perceived_pct_of_ac_real` | 50.0 |
| `fan_real_cooling_dc` | 0.00 |
| `fan_real_dc_pct_of_ac` | 0.00 |
| `fan_stand_eur_h` | 0.01 |
| `fan_stand_eur_per_degree` | 0.00 |
| `fan_stand_eur_per_m2` | 1.66 |
| `fan_stand_heavy_season_eur` | 6.62 |
| `fan_stand_light_season_eur` | 3.31 |
| `fan_stand_season_12h_eur` | 9.94 |
| `fan_stand_season_pcrisis_eur` | 17.7 |
| `fan_table_eur_h` | 0.01 |
| `fan_table_heavy_season_eur` | 5.00 |
| `fan_table_light_season_eur` | 2.50 |
| `fan_time_to_cool_min` | 0 |
| `fan_vs_acequiv_3dc_ratio` | 7.10 |
| `fan_vs_acequiv_cheaper_pct` | 85.9 |
| `fan_vs_acinv_hour_cheaper_pct` | 92.9 |
| `headline_number` | 87.2 |
| `p_el_eur_kwh` | 0.15 |
| `payback_inverter_vs_onoff_years` | 23.3 |
| `savings_fan_vs_acinv_heavy_eur` | 87.2 |
| `savings_fan_vs_acinv_heavy_pct` | 92.9 |
| `season_days` | 92 |

## Struttura computazionale

- **angle**: A — La soglia nascosta
- **analyses_pick**: lista di 6 elementi
- **inputs**: dict con 18 chiavi (p_el_eur_kwh, season_days, prof_light_h, prof_heavy_h...)
- **scen_prices**: dict con 4 chiavi (p_low, p_now, p_high, p_crisis)
- **scen_labels**: dict con 4 chiavi (p_low, p_now, p_high, p_crisis)
- **sweep_hours**: lista di 6 elementi
- **entities**: lista di 5 elementi
- **a1_hourly**: dict con 5 chiavi (fan_table_eur_h, fan_stand_eur_h, fan_ceil_eur_h, ac_inv_eur_h...)
- **a2_season**: dict con 10 chiavi (fan_table_light_season_eur, fan_table_heavy_season_eur, fan_stand_light_season_eur, fan_stand_heavy_season_eur...)
- **sweep**: dict con 5 chiavi (fan_table, fan_stand, fan_ceil, ac_inv...)
- **scenarios**: dict con 5 chiavi (fan_table, fan_stand, fan_ceil, ac_inv...)
- **ranking**: lista di 5 elementi
- **a3_breakeven**: dict con 4 chiavi (savings_fan_vs_acinv_heavy_eur, savings_fan_vs_acinv_heavy_pct, acinv_vs_fanstand_hour_ratio, breakeven_acinv_100eur_hours)
- **a4_payback**: dict con 4 chiavi (acinv_vs_onoff_annual_saving_eur, payback_inverter_vs_onoff_years, ac_allin_season_eur, ac_allin_vs_fan_ratio)
- **a5_degree_index**: dict con 8 chiavi (fan_stand_eur_per_degree, ac_inv_eur_per_degree, acinv_vs_fan_degree_ratio, ac_inv_eur_h_for_3dc_equiv...)
- **a6_efficacy**: dict con 6 chiavi (fan_stand_eur_per_m2, ac_inv_eur_per_m2, fan_coverage_m2, ac_coverage_m2...)
- **dashboard_order**: lista di 37 elementi
- **sources**: lista di 8 elementi
