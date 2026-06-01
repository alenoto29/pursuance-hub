"""Topic driver — consumo-condizionatori, stage 3 (report-deep-draft).

Wires SOURCED anchors (.tmp/feeds/anchors.json — cited) + TRANSPARENT scenario
assumptions (below, labelled) into the deterministic primitives in tools/compute.py.
Writes numbers.json. NO number is asserted here: every output is arithmetic on
inputs whose provenance is explicit (anchor = cited; scenario = assumption).

Iron rule: math lives in compute.py; this file only supplies inputs + records them.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOLS = HERE.parent / "tools"
sys.path.insert(0, str(TOOLS))
import compute as C  # noqa: E402

ANCHORS = json.loads((HERE / ".tmp" / "feeds" / "anchors.json").read_text(encoding="utf-8"))

# --- sourced anchors (cited in anchors.json) ---
TARIFF = ANCHORS["tariff_eur_kwh"]["value"]          # 0.3024 €/kWh (ARERA 2026)
ANNUAL_BILL = ANCHORS["annual_bill_eur"]["value"]    # 889 €/yr (ARERA 2025)
DIFF = ANCHORS["diffusion"]                          # ISTAT 2013/2021/2024
HOUSEHOLDS = ANCHORS["households_it"]["value"]       # 26.3M (ISTAT)
CDD = {int(k): v for k, v in ANCHORS["cdd_italy"]["series"].items()}  # Eurostat
SEER_NEW = ANCHORS["seer"]["a_plus_plus_plus"]       # 8.5
SEER_OLD = ANCHORS["seer"]["old_fixed_eer"]          # 2.6

# --- transparent model assumptions (NOT sourced — stated in methodology box) ---
SEASON_DAYS = 93           # cooling season 15 giu - 15 set (Alessandro) = 93 giorni
DUTY = 0.5                 # compressor average duty cycle over the season
SEASON_CDD = CDD[2024]     # 380.47 — annual CDD ≈ season CDD (Eurostat); approssimazione

# household total annual consumption anchor (Alessandro: 2700-3200 kWh, famiglia tipo)
CONS_LOW = ANCHORS["annual_consumption_kwh"]["low"]    # 2700
CONS_HIGH = ANCHORS["annual_consumption_kwh"]["high"]  # 3200
CONS_MID = (CONS_LOW + CONS_HIGH) / 2.0                # 2950
# non-AC summer electricity bill = mid annual consumption x season fraction x tariff
SUMMER_BASE_EUR = CONS_MID * (SEASON_DAYS / 365.0) * TARIFF

# GME PUN per fascia (maggio 2026) -> €/kWh. Sera = F2 (19-23), la più cara nei dati.
GME = ANCHORS["gme_fasce"]
PRICE_F1 = GME["f1"] / 1000.0          # giorno 8-19 (quando l'AC gira)
PRICE_F2 = GME["f2"] / 1000.0          # sera 19-23 (dove "sposterei" l'AC)
PRICE_F23 = C.weighted_mean([(GME["f2"], GME["f2_hours"]), (GME["f3"], GME["f3_hours"])]) / 1000.0
G25 = ANCHORS["gme_fasce_2025"]

# 3 house-personas: params variabili = metratura/isolamento/ore/potenza/SEER
SCENARIOS = [
    {"id": "mono", "name": "Monolocale nuovo efficiente",
     "m2": 40,  "p_cool_kw": 2.5, "seer": SEER_NEW, "hours_day": 6},
    {"id": "tri",  "name": "Trilocale anni '90",
     "m2": 90,  "p_cool_kw": 5.0, "seer": 3.2,      "hours_day": 8},
    {"id": "villa", "name": "Villetta vecchia non isolata",
     "m2": 140, "p_cool_kw": 8.0, "seer": SEER_OLD, "hours_day": 10},
]


def scenario_numbers(s):
    eflh = s["hours_day"] * SEASON_DAYS * DUTY          # equivalent full-load hours
    cool = C.cooling_kwh(s["p_cool_kw"], eflh, s["seer"])
    ac_eur = C.to_eur(cool["kwh_el"], TARIFF)
    share = C.share_pct(ac_eur, SUMMER_BASE_EUR)
    dd = C.degree_day_cost(cool["kwh_el"], SEASON_CDD, TARIFF)
    eur_per_degree = dd["eur_per_cdd"] * SEASON_DAYS   # +1°C sostenuto su tutta la stagione
    # tabella €/grado: +1..+5°C, cumulato stagionale (120 gg) — coerente con headline
    degree_table = {f"+{dt}C": round(eur_per_degree * dt, 1) for dt in (1, 2, 3, 4, 5)}
    tou = C.tou_shift(cool["kwh_el"], PRICE_F1, PRICE_F2)  # giorno F1 vs sera F2
    return {
        "id": s["id"], "name": s["name"], "m2": s["m2"],
        "p_cool_kw": s["p_cool_kw"], "seer": s["seer"], "hours_day": s["hours_day"],
        "eflh_h": eflh,
        "thermal_kwh": round(cool["thermal_kwh"], 1),
        "season_kwh": round(cool["kwh_el"], 1),
        "season_eur": round(ac_eur, 1),
        "share_summer_bill_pct": round(share, 1),
        "eur_per_cdd": round(dd["eur_per_cdd"], 3),
        "eur_per_degree_season": round(eur_per_degree, 1),
        "eur_per_heatwave_50cdd": round(dd["eur_per_cdd"] * 50, 1),
        "degree_table_eur": degree_table,                      # #2 differenziazione €/grado
        "tou_shift_to_evening_eur": round(tou["eur_diff_season"], 1),  # #10 (>0 = sera costa di più)
    }


def main():
    scen = [scenario_numbers(s) for s in SCENARIOS]

    # #8 old vs A+++ on the SAME thermal demand (tri + villa = the upgradeable stock)
    eff = {}
    for s in scen:
        if s["id"] in ("tri", "villa"):
            e = C.efficiency_savings(s["thermal_kwh"], s["seer"], SEER_NEW, TARIFF)
            eff[s["id"]] = {"name": s["name"],
                            "kwh_old": round(e["kwh_old"], 1), "kwh_new": round(e["kwh_new"], 1),
                            "eur_saved": round(e["eur_saved"], 1), "pct_saved": round(e["pct_saved"], 1)}

    # #4 national bottom-up (avg_kwh = ASSUMPTION; report a range, not a point)
    nat = {}
    for avg in (300, 400, 500):
        n = C.national_estimate(HOUSEHOLDS, DIFF["2024"], avg, TARIFF)
        nat[str(avg)] = {"ac_households_m": round(n["ac_households"] / 1e6, 2),
                         "twh": round(n["twh"], 2), "eur_bn": round(n["eur_total"] / 1e9, 2)}

    # #4 growth decomposition 2013 -> 2024 (REAL series ratios)
    cdd_old = (CDD[2013] + CDD[2014] + CDD[2015]) / 3.0     # smoothed (2014 was a cool outlier)
    cdd_new = (CDD[2022] + CDD[2023] + CDD[2024]) / 3.0
    diff_ratio = DIFF["2024"] / DIFF["2013"]
    cdd_ratio = cdd_new / cdd_old
    g = C.growth_multiplier(diff_ratio, cdd_ratio)
    growth = {"diffusion_ratio": round(diff_ratio, 3), "cdd_ratio": round(cdd_ratio, 3),
              "cdd_old_smoothed": round(cdd_old, 1), "cdd_new_smoothed": round(cdd_new, 1),
              "combined_multiplier": round(g["multiplier"], 3),
              "pct_growth": round(g["pct_growth"], 1)}

    # national context: AC cooling vs total residential electricity (consumption anchor)
    res_low = HOUSEHOLDS * CONS_LOW / 1e9      # TWh, all households
    res_high = HOUSEHOLDS * CONS_HIGH / 1e9
    nat_ctx = {"residential_twh_low": round(res_low, 1), "residential_twh_high": round(res_high, 1),
               "ac_share_residential_pct_low": round(nat["300"]["twh"] / res_high * 100, 1),
               "ac_share_residential_pct_high": round(nat["500"]["twh"] / res_low * 100, 1),
               "annual_consumption_kwh": [CONS_LOW, CONS_HIGH]}

    # #10 TOU: GME — giorno F1 vs sera F2; confronto YoY vs estate 2025
    summer25 = {b: round(C.weighted_mean([(G25[m][b], 1) for m in ("giugno", "luglio", "agosto")]), 2)
                for b in ("f1", "f2", "f3")}   # media semplice giu-ago 2025
    yoy_maggio = {b: round((GME[b] - G25["maggio"][b]) / G25["maggio"][b] * 100, 1)
                  for b in ("f1", "f2", "f3")}
    tou = {
        "maggio2026": {"f1": GME["f1"], "f2": GME["f2"], "f3": GME["f3"]},
        "maggio2025": {"f1": G25["maggio"]["f1"], "f2": G25["maggio"]["f2"], "f3": G25["maggio"]["f3"]},
        "summer2025_avg": summer25,
        "yoy_maggio_pct": yoy_maggio,
        "evening_premium_eur_kwh_2026": round(PRICE_F2 - PRICE_F1, 4),  # F2-F1, >0 = sera più cara
        "f2_always_priciest_2025": all(G25[m]["f2"] > G25[m]["f1"] and G25[m]["f2"] > G25[m]["f3"]
                                       for m in ("maggio", "giugno", "luglio", "agosto")),
        "per_scenario_shift_to_evening_eur": {s["id"]: s["tou_shift_to_evening_eur"] for s in scen},
    }

    out = {
        "topic": "consumo-condizionatori",
        "constants": {"tariff_eur_kwh": TARIFF, "season_days": SEASON_DAYS,
                      "duty_cycle": DUTY, "season_cdd_2024": SEASON_CDD,
                      "summer_base_eur": round(SUMMER_BASE_EUR, 1),
                      "annual_bill_eur": ANNUAL_BILL,
                      "annual_consumption_kwh_mid": CONS_MID},
        "scenarios": scen,                 # #1 (peso bolletta) + #2 (costo °C + tabella grado) per persona
        "efficiency_swap": eff,            # #8 vecchio vs A+++
        "national": nat,                   # #4 scala nazionale (range, assunzione avg_kwh)
        "national_growth": growth,         # #4 trend/decomposizione (serie reali)
        "national_context": nat_ctx,       # #4 AC su totale elettrico residenziale
        "tou": tou,                        # #10 risolto da GME maggio 2026
    }
    (HERE / "numbers.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")

    # human echo
    print("=== SCENARIOS (#1 peso bolletta + #2 costo °C) ===")
    for s in scen:
        print(f"  {s['name']:32} {s['season_kwh']:7.1f} kWh  €{s['season_eur']:6.1f}/stag  "
              f"{s['share_summer_bill_pct']:4.1f}% boll.estiva  €{s['eur_per_degree_season']}/+1°C")
    print("=== #8 vecchio -> A+++ ===")
    for k, e in eff.items():
        print(f"  {e['name']:32} -{e['pct_saved']}%  risparmio €{e['eur_saved']}/anno")
    print("=== #4 nazionale (range avg kWh) ===")
    for avg, n in nat.items():
        print(f"  avg {avg} kWh/fam -> {n['ac_households_m']}M fam AC  {n['twh']} TWh  €{n['eur_bn']} mld")
    print(f"=== #4 crescita 2013->2024: diffusione x{growth['diffusion_ratio']} "
          f"x CDD x{growth['cdd_ratio']} = x{growth['combined_multiplier']} (+{growth['pct_growth']}%)")
    print(f"=== #4 contesto: residenziale {nat_ctx['residential_twh_low']}-{nat_ctx['residential_twh_high']} TWh; "
          f"AC = {nat_ctx['ac_share_residential_pct_low']}-{nat_ctx['ac_share_residential_pct_high']}% del residenziale")
    print(f"=== #10 TOU: sera F2 sempre piu' cara 2025={tou['f2_always_priciest_2025']}; "
          f"premio sera 2026 F2-F1={tou['evening_premium_eur_kwh_2026']} €/kWh; "
          f"YoY maggio f1 {yoy_maggio['f1']}% f2 {yoy_maggio['f2']}% f3 {yoy_maggio['f3']}%")
    print(f"     estate2025 media: F1 {summer25['f1']} F2 {summer25['f2']} F3 {summer25['f3']} €/MWh")
    for s in scen:
        print(f"     {s['name']:32} spostare a sera (F2) costa +€{s['tou_shift_to_evening_eur']}/stag")
    print("=== #2 tabella €/grado (cumulato stagionale 120gg) ===")
    for s in scen:
        print(f"  {s['name']:32} {s['degree_table_eur']}")
    print(f"\nOK -> {HERE / 'numbers.json'}")


if __name__ == "__main__":
    main()
