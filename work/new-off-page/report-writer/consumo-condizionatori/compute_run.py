"""Topic driver — consumo-condizionatori, stage 3 (report-deep-draft).

MODELLO TERMOFISICO (v2, 2026-06-02): specchio del Foglio di Calcolo Riscaldamento
papernest applicato al fresco. Il carico di raffrescamento ha due termini:
  involucro  = K_tot x ΔT   (dipende dal salto termico interno-esterno)
  apporti    = Q_sole + Q_interni  (NON dipendono dal ΔT: d'estate sono il carico dominante)
Da W -> kWh termici -> kWh elettrici via SEER -> €. Due zone climatiche (calda Centro-Sud,
temperata Nord) come il foglio riscaldamento (zona fredda/temperata).

Provenienza input: ANCHOR sourced (.tmp/feeds/anchors.json — citati) + PARAMETRI-SCENARIO
fisici (sotto, etichettati come assunzioni trasparenti, derivati da U-value/ricambi d'aria/
superfici vetrate standard di fisica tecnica). NESSUN numero è asserito qui: ogni output è
aritmetica su input la cui provenienza è esplicita.

Iron rule: la matematica vive in compute.py; questo file fornisce input + li registra.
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

# --- sourced anchors (citati in anchors.json) ---
TARIFF = ANCHORS["tariff_eur_kwh"]["value"]          # 0.3024 €/kWh (ARERA 2026)
ANNUAL_BILL = ANCHORS["annual_bill_eur"]["value"]    # 889 €/yr (ARERA 2025)
DIFF = ANCHORS["diffusion"]                          # ISTAT 2013/2021/2024
HOUSEHOLDS = ANCHORS["households_it"]["value"]       # 26.3M (ISTAT)
CDD = {int(k): v for k, v in ANCHORS["cdd_italy"]["series"].items()}  # Eurostat
SEER_NEW = ANCHORS["seer"]["a_plus_plus_plus"]       # 8.5
SEER_OLD = ANCHORS["seer"]["old_fixed_eer"]          # 2.6

# --- assunzioni di modello trasparenti (NON sourced — dichiarate nel box metodologia) ---
SEASON_DAYS = 93           # stagione raffrescamento 15 giu - 15 set = 93 giorni
T_INT = 26                 # setpoint termostato (°C) — comfort raccomandato, default analisi
HEIGHT_M = 2.7             # altezza interna locali (m) — standard residenziale
IRRADIANCE = 220           # W/m²: irraggiamento estivo medio sulle vetrate nelle ore di AC
                           #        (orientamento misto, media ore di funzionamento)
Q_INTERNAL_W_M2 = 4        # W/m²: apporti interni (persone+elettrodomestici+luci), standard residenziale

# Zone climatiche: T_esterna media nelle ore di funzionamento dell'AC, giornata estiva calda tipo
ZONES = {
    "calda":     {"label": "Zona calda (Centro-Sud)",  "t_ext": 34},   # ΔT = 8 a 26°C interni
    "temperata": {"label": "Zona temperata (Nord)",    "t_ext": 31},   # ΔT = 5 a 26°C interni
}

# household total annual consumption anchor (Alessandro: 2700-3200 kWh, famiglia tipo)
CONS_LOW = ANCHORS["annual_consumption_kwh"]["low"]    # 2700
CONS_HIGH = ANCHORS["annual_consumption_kwh"]["high"]  # 3200
CONS_MID = (CONS_LOW + CONS_HIGH) / 2.0                # 2950
# bolletta elettrica estiva senza AC = consumo medio annuo x frazione stagione x tariffa
SUMMER_BASE_EUR = CONS_MID * (SEASON_DAYS / 365.0) * TARIFF

# GME PUN per fascia (maggio 2026) -> €/kWh.
GME = ANCHORS["gme_fasce"]
PRICE_F1 = GME["f1"] / 1000.0          # giorno 8-19 (quando l'AC gira) — la più economica nel 2026
PRICE_F2 = GME["f2"] / 1000.0          # sera 19-23 (dove "sposterei" l'AC)
G25 = ANCHORS["gme_fasce_2025"]

# --- 3 case-persona, ognuna con involucro FISICO (mirror foglio riscaldamento) -----------
# Parametri per scenario (assunzioni trasparenti, fisica tecnica standard):
#   m2       superficie utile
#   u_avg    trasmittanza media involucro (W/m²K): vecchio non isolato ~1,3 · anni'90 ~0,9 · nuovo ~0,3
#   a_disp   superficie disperdente (m²): villetta isolata=tutte le facce · appartamento=poche
#   ach      ricambi d'aria/ora (infiltrazioni): a tenuta 0,4 · medio 0,6 · cassonetti vecchi 0,8
#   a_window superficie vetrata (m²) ; shgc    fattore solare effettivo (vetro x schermatura/tende)
#   seer     efficienza apparecchio ; hours_day  ore AC/giorno (intensità d'uso)
SCENARIOS = [
    {"id": "mono", "name": "Monolocale nuovo efficiente",
     "m2": 40,  "u_avg": 0.30, "a_disp": 50,  "ach": 0.4, "a_window": 5,  "shgc": 0.30,
     "seer": SEER_NEW, "hours_day": 6},
    {"id": "tri",  "name": "Trilocale anni '90",
     "m2": 90,  "u_avg": 0.90, "a_disp": 150, "ach": 0.6, "a_window": 14, "shgc": 0.45,
     "seer": 3.2,      "hours_day": 8},
    {"id": "villa", "name": "Villetta vecchia non isolata",
     "m2": 140, "u_avg": 1.30, "a_disp": 300, "ach": 0.8, "a_window": 22, "shgc": 0.55,
     "seer": SEER_OLD, "hours_day": 10},
]


def scenario_numbers(s):
    volume = s["m2"] * HEIGHT_M
    env = C.envelope_conductance(s["u_avg"], s["a_disp"], s["ach"], volume)
    gains = C.solar_internal_gains(s["a_window"], IRRADIANCE, s["shgc"], s["m2"], Q_INTERNAL_W_M2)
    k_tot = env["k_tot"]

    # carico + costo per zona climatica (ΔT = T_esterna_zona − setpoint interno)
    zones = {}
    for zk, z in ZONES.items():
        dt = z["t_ext"] - T_INT
        load = C.cooling_load(k_tot, dt, gains["q_gain"], s["seer"], s["hours_day"], SEASON_DAYS, TARIFF)
        share = C.share_pct(load["season_eur"], SUMMER_BASE_EUR)
        zones[zk] = {
            "delta_T": load["delta_T"],
            "power_envelope_w": load["power_envelope_w"],
            "power_gain_w": load["power_gain_w"],
            "power_w": load["power_w"],
            "thermal_kwh": load["thermal_kwh_season"],
            "season_kwh": load["el_kwh_season"],
            "season_eur": load["season_eur"],
            "share_summer_bill_pct": round(share, 1),
        }

    # #2 costo per grado: PURO INVOLUCRO, indipendente dalla zona (gli apporti non variano col ΔT)
    deg = C.marginal_degree_cost(k_tot, s["seer"], s["hours_day"], SEASON_DAYS, TARIFF)
    eur_per_deg = deg["eur_per_deg"]
    degree_table = {f"+{dt}C": round(eur_per_deg * dt, 1) for dt in (1, 2, 3, 4, 5)}
    # ondata di calore: +4°C per 14 giorni (rispetto a una stagione tipo)
    heatwave_plus4_14d = round(eur_per_deg / SEASON_DAYS * 4 * 14, 1)

    return {
        "id": s["id"], "name": s["name"], "m2": s["m2"],
        "u_avg": s["u_avg"], "a_disp": s["a_disp"], "ach": s["ach"],
        "a_window": s["a_window"], "shgc": s["shgc"],
        "seer": s["seer"], "hours_day": s["hours_day"],
        "k_cond": env["k_cond"], "k_inf": env["k_inf"], "k_tot": k_tot,
        "q_solar": gains["q_solar"], "q_internal": gains["q_internal"], "q_gain": gains["q_gain"],
        "zones": zones,
        "eur_per_degree_season": eur_per_deg,
        "el_kwh_per_degree": deg["el_kwh_per_deg"],
        "degree_table_eur": degree_table,          # #2 differenziazione €/grado
        "heatwave_plus4_14d_eur": heatwave_plus4_14d,
    }


def main():
    scen = [scenario_numbers(s) for s in SCENARIOS]

    # #8 vecchio vs A+++ sullo STESSO fabbisogno termico, per zona (tri + villa = parco aggiornabile)
    eff = {}
    for s in scen:
        if s["id"] in ("tri", "villa"):
            per_zone = {}
            for zk in ZONES:
                e = C.efficiency_savings(s["zones"][zk]["thermal_kwh"], s["seer"], SEER_NEW, TARIFF)
                per_zone[zk] = {"kwh_old": round(e["kwh_old"], 1), "kwh_new": round(e["kwh_new"], 1),
                                "eur_saved": round(e["eur_saved"], 1), "pct_saved": round(e["pct_saved"], 1)}
            eff[s["id"]] = {"name": s["name"], "seer_old": s["seer"], "zones": per_zone,
                            "pct_saved": per_zone["calda"]["pct_saved"]}  # % uguale per zona (rapporto SEER)

    # #4 nazionale bottom-up (avg_kwh = ASSUNZIONE; range, non punto)
    nat = {}
    for avg in (300, 400, 500):
        n = C.national_estimate(HOUSEHOLDS, DIFF["2024"], avg, TARIFF)
        nat[str(avg)] = {"ac_households_m": round(n["ac_households"] / 1e6, 2),
                         "twh": round(n["twh"], 2), "eur_bn": round(n["eur_total"] / 1e9, 2)}

    # #4 decomposizione crescita 2013 -> 2024 (rapporti su serie REALI)
    cdd_old = (CDD[2013] + CDD[2014] + CDD[2015]) / 3.0     # smoothed (2014 outlier freddo)
    cdd_new = (CDD[2022] + CDD[2023] + CDD[2024]) / 3.0
    diff_ratio = DIFF["2024"] / DIFF["2013"]
    cdd_ratio = cdd_new / cdd_old
    g = C.growth_multiplier(diff_ratio, cdd_ratio)
    growth = {"diffusion_ratio": round(diff_ratio, 3), "cdd_ratio": round(cdd_ratio, 3),
              "cdd_old_smoothed": round(cdd_old, 1), "cdd_new_smoothed": round(cdd_new, 1),
              "combined_multiplier": round(g["multiplier"], 3),
              "pct_growth": round(g["pct_growth"], 1)}

    # contesto: AC su totale elettrico residenziale
    res_low = HOUSEHOLDS * CONS_LOW / 1e9      # TWh, tutte le famiglie
    res_high = HOUSEHOLDS * CONS_HIGH / 1e9
    nat_ctx = {"residential_twh_low": round(res_low, 1), "residential_twh_high": round(res_high, 1),
               "ac_share_residential_pct_low": round(nat["300"]["twh"] / res_high * 100, 1),
               "ac_share_residential_pct_high": round(nat["500"]["twh"] / res_low * 100, 1),
               "annual_consumption_kwh": [CONS_LOW, CONS_HIGH]}

    # #10 TOU: giorno F1 vs sera F2; confronto YoY vs estate 2025. AC kWh = zona calda (rappresentativa)
    summer25 = {b: round(C.weighted_mean([(G25[m][b], 1) for m in ("giugno", "luglio", "agosto")]), 2)
                for b in ("f1", "f2", "f3")}
    yoy_maggio = {b: round((GME[b] - G25["maggio"][b]) / G25["maggio"][b] * 100, 1)
                  for b in ("f1", "f2", "f3")}
    shift = {}
    for s in scen:
        t = C.tou_shift(s["zones"]["calda"]["season_kwh"], PRICE_F1, PRICE_F2)
        shift[s["id"]] = round(t["eur_diff_season"], 1)  # >0 = sera costa di più
    tou = {
        "maggio2026": {"f1": GME["f1"], "f2": GME["f2"], "f3": GME["f3"]},
        "maggio2025": {"f1": G25["maggio"]["f1"], "f2": G25["maggio"]["f2"], "f3": G25["maggio"]["f3"]},
        "summer2025_avg": summer25,
        "yoy_maggio_pct": yoy_maggio,
        "evening_premium_eur_kwh_2026": round(PRICE_F2 - PRICE_F1, 4),  # F2-F1, >0 = sera più cara
        "f2_always_priciest_2025": all(G25[m]["f2"] > G25[m]["f1"] and G25[m]["f2"] > G25[m]["f3"]
                                       for m in ("maggio", "giugno", "luglio", "agosto")),
        "per_scenario_shift_to_evening_eur": shift,
    }

    out = {
        "topic": "consumo-condizionatori",
        "model": "termofisico v2 (involucro + apporti solari) — mirror Foglio Riscaldamento papernest",
        "constants": {"tariff_eur_kwh": TARIFF, "season_days": SEASON_DAYS,
                      "t_int_setpoint": T_INT, "height_m": HEIGHT_M,
                      "irradiance_w_m2": IRRADIANCE, "q_internal_w_m2": Q_INTERNAL_W_M2,
                      "rho_c_air": 0.34, "zones": ZONES,
                      "summer_base_eur": round(SUMMER_BASE_EUR, 1),
                      "annual_bill_eur": ANNUAL_BILL,
                      "annual_consumption_kwh_mid": CONS_MID},
        "scenarios": scen,                 # #1 (peso bolletta, per zona) + #2 (€/grado) per persona
        "efficiency_swap": eff,            # #8 vecchio vs A+++ (per zona)
        "national": nat,                   # #4 scala nazionale (range, assunzione avg_kwh)
        "national_growth": growth,         # #4 trend/decomposizione (serie reali)
        "national_context": nat_ctx,       # #4 AC su totale elettrico residenziale
        "tou": tou,                        # #10 GME maggio 2026
    }
    (HERE / "numbers.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")

    # echo leggibile
    print("=== INVOLUCRO (K, W/K) + APPORTI (W) per scenario ===")
    for s in scen:
        print(f"  {s['name']:32} K_cond={s['k_cond']:6.1f} K_inf={s['k_inf']:5.1f} K_tot={s['k_tot']:6.1f}"
              f"  Q_sole={s['q_solar']:6.1f} Q_int={s['q_internal']:5.1f}")
    for zk, z in ZONES.items():
        print(f"\n=== #1 PESO BOLLETTA — {z['label']} (T_est {z['t_ext']}°C, interni {T_INT}°C) ===")
        for s in scen:
            zd = s["zones"][zk]
            print(f"  {s['name']:32} {zd['season_kwh']:7.1f} kWh  €{zd['season_eur']:7.1f}/stag  "
                  f"{zd['share_summer_bill_pct']:4.1f}% boll.estiva  (involucro {zd['power_envelope_w']:.0f}W + apporti {zd['power_gain_w']:.0f}W)")
    print("\n=== #2 COSTO PER GRADO (puro involucro, indip. dalla zona) ===")
    for s in scen:
        print(f"  {s['name']:32} €{s['eur_per_degree_season']:6.2f}/+1°C  tabella {s['degree_table_eur']}")
    print("\n=== #8 vecchio -> A+++ (zona calda) ===")
    for k, e in eff.items():
        z = e["zones"]["calda"]
        print(f"  {e['name']:32} -{e['pct_saved']}%  risparmio €{z['eur_saved']}/anno  ({z['kwh_old']}->{z['kwh_new']} kWh)")
    print("\n=== #4 nazionale (range avg kWh) ===")
    for avg, n in nat.items():
        print(f"  avg {avg} kWh/fam -> {n['ac_households_m']}M fam AC  {n['twh']} TWh  €{n['eur_bn']} mld")
    print(f"=== #4 crescita 2013->2024: diffusione x{growth['diffusion_ratio']} "
          f"x CDD x{growth['cdd_ratio']} = x{growth['combined_multiplier']} (+{growth['pct_growth']}%)")
    print(f"=== #10 premio sera 2026 F2-F1={tou['evening_premium_eur_kwh_2026']} €/kWh; "
          f"spostare a sera costa: " + " · ".join(f"{s['id']} +€{shift[s['id']]}" for s in scen))
    print(f"\nbolletta estiva senza AC = €{SUMMER_BASE_EUR:.1f}")
    print(f"OK -> {HERE / 'numbers.json'}")


if __name__ == "__main__":
    main()
