# Analysis Summary — bnb-mare-vs-casa-citta

> Generato deterministicamente da `build_analysis_summary.py`. Non modificare a mano.

## Headline number

**241.0** (`headline_number`)

## report_keys (tutti i valori)

| Chiave | Valore |
|---|---|
| `bnb_base_break_even_nights_at_100eur` | 13.7 |
| `bnb_base_cooling_bill_eur` | 338.3 |
| `bnb_base_cooling_kwh` | 1,210 |
| `bnb_base_cooling_share_pct` | 24.8 |
| `bnb_base_eur_per_occupied_night` | 11.9 |
| `bnb_base_fixed_eur_year` | 144.0 |
| `bnb_base_fixed_share_pct` | 10.5 |
| `bnb_base_occupied_nights` | 115 |
| `bnb_base_summer_bill_eur` | 973.8 |
| `bnb_base_summer_kwh` | 3,482 |
| `bnb_base_summer_share_pct` | 71.3 |
| `bnb_base_total_bill_eur_year` | 1,365 |
| `bnb_base_total_kwh_year` | 4,365 |
| `bnb_conservative_delta_vs_city_base_eur` | -292.3 |
| `bnb_high_use_delta_vs_city_base_eur` | 820.2 |
| `bnb_vs_city_base_delta_eur_year` | 241.0 |
| `bnb_vs_city_base_delta_pct` | 21.4 |
| `city_base_electricity_kwh_year` | 2,200 |
| `city_base_gas_smc_year` | 450 |
| `city_base_total_bill_eur_year` | 1,124 |
| `electricity_price_eur_kwh` | 0.28 |
| `gas_price_eur_smc` | 1.13 |
| `headline_number` | 241.0 |
| `italy_cdd_2024` | 365.2 |

## Struttura computazionale

- **sources**: dict con 6 chiavi (istat_cef, arera_electricity_q1_2026, arera_gas_jan_2026, eurostat_cdd...)
- **constants**: dict con 12 chiavi (electricity_price_eur_kwh, gas_price_eur_smc, electricity_fixed_eur_year, italy_cdd_2024...)
- **bnb_profiles**: lista di 3 elementi
- **city_profiles**: lista di 3 elementi
- **scenario_matrix**: lista di 9 elementi
- **analyses**: dict con 5 chiavi (a1_delta_total_bill, a2_summer_weight, a3_cooling_extra, a4_fixed_costs...)
- **method_notes**: lista di 3 elementi
