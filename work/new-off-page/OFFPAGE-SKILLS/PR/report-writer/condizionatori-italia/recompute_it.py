"""recompute_it.py — rigenera numbers.json per il mercato ITALIANO (deterministico).

Stesso motore termofisico di condizionatori-spagna (tools/compute.py, replicato qui
con identico arrotondamento), ma con parametri/ancore ITALIANI:
  - prezzo elettricità: ARERA "spesa materia energia" 0,158 €/kWh (II trim 2026, pre-imposte)
  - fattore CO2: ISPRA consumo 0,256 kgCO2/kWh (2023)
  - scenari prezzo: ARERA materia energia (2024 / 2026 / 2022 crisi) + stress +20%
Clima, geometrie, involucro, SEER: IDENTICI alla versione ES (comparabilità), fonti
rietichettate a ENEA/ISPRA/ARERA/UNI.

Iron rule: ogni numero qui è input dichiarato o formula su input. Zero invenzione LLM.

Modalità:
  python3 recompute_it.py --selftest   # ricalcola con costanti ES e confronta a ../condizionatori-spagna/numbers.json
  python3 recompute_it.py              # scrive ./numbers.json (IT)
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ES_NUMBERS = HERE.parent / "condizionatori-spagna" / "numbers.json"

R = round

# ---------------------------------------------------------------- config
def base_constants():
    return {
        "t_ext_c": 33, "setpoint_c": 26, "delta_T_base": 7, "season_days": 93,
        "hours_day": 6, "u_avg": 1.0, "ach": 0.6, "height_m": 2.7, "irradiance": 250,
        "shgc": 0.45, "q_internal": 4, "rho_c_air": 0.34, "seer_Appp": 8.5, "seer_G": 2.4,
    }

DWELLINGS = [
    {"id": "mono", "name": "Monolocale", "m2": 45, "splits": 1, "a_disp": 60, "a_window": 6},
    {"id": "apt", "name": "Appartamento", "m2": 90, "splits": 2, "a_disp": 150, "a_window": 13},
    {"id": "villa", "name": "Villa", "m2": 140, "splits": 3, "a_disp": 320, "a_window": 22},
]
DW_ORDER = ["mono", "apt", "villa"]
COMBO_ORDER = [("mono", "A+++"), ("mono", "G"), ("apt", "A+++"), ("apt", "G"),
               ("villa", "A+++"), ("villa", "G")]
NAME = {"mono": "Monolocale", "apt": "Appartamento", "villa": "Villa"}

ES_CFG = {
    "price": 0.129, "price_period": "media anual 2026", "co2": 0.258,
    "extra_cost": 250, "lifespan": 12,
    "scenarios": {
        "ES 2024 (mín. reciente)": 0.128, "ES 2026 (actual)": 0.129,
        "ES 2022 (crisis real)": 0.287, "Estrés +20%": 0.1548,
    },
}

IT_CFG = {
    "price": 0.158, "price_period": "II trimestre 2026 (apr-giu)", "co2": 0.256,
    "extra_cost": 250, "lifespan": 12,
    "scenarios": {
        "IT 2024 (min. recente)": 0.119, "IT 2026 (attuale)": 0.158,
        "IT 2022 (crisi reale)": 0.332, "Stress +20%": R(0.158 * 1.2, 4),
    },
}


def seer_of(cls, C):
    return C["seer_Appp"] if cls == "A+++" else C["seer_G"]


# ---------------------------------------------------------------- geometry
def dwelling_geometry(d, C):
    volume = d["m2"] * C["height_m"]
    k_cond = R(C["u_avg"] * d["a_disp"], 1)
    k_inf = R(C["rho_c_air"] * C["ach"] * volume, 1)
    k_tot = R(C["u_avg"] * d["a_disp"] + C["rho_c_air"] * C["ach"] * volume, 1)
    q_solar = R(d["a_window"] * C["irradiance"] * C["shgc"], 1)
    q_int = R(C["q_internal"] * d["m2"], 1)
    q_gain = R(d["a_window"] * C["irradiance"] * C["shgc"] + C["q_internal"] * d["m2"], 1)
    return {"id": d["id"], "name": d["name"], "m2": d["m2"], "splits": d["splits"],
            "a_disp": d["a_disp"], "a_window": d["a_window"], "volume_m3": R(volume, 1),
            "k_cond": k_cond, "k_inf": k_inf, "k_tot": k_tot, "q_solar": q_solar,
            "q_internal": q_int, "q_gain": q_gain}


def combo_record(did, cls, geo, C, price):
    g = geo[did]
    seer = seer_of(cls, C)
    dt = C["delta_T_base"]; hours = C["hours_day"]; season = C["season_days"]
    k_tot = g["k_tot"]; q_gain = g["q_gain"]
    power_env = R(k_tot * dt, 1)
    power_w = R(power_env + q_gain, 1)
    pct_app = R(q_gain / power_w * 100, 1)
    thermal_day = R(power_w * hours / 1000, 2)
    thermal_season = R(power_w * hours / 1000 * season, 1)
    el_unrounded = power_w * hours / 1000 * season / seer
    el_season = R(el_unrounded, 1)
    season_eur = R(el_unrounded * price, 2)
    kwh_per_deg = R(R(k_tot * hours * season / 1000, 2) / seer, 2)
    eur_per_deg = R(kwh_per_deg * price, 2)
    pct_per_deg = R(eur_per_deg / season_eur * 100, 1)

    sweep = []
    base_el = base_eur = None
    cum = 0.0
    for i, sp in enumerate([26, 25, 24, 23, 22, 21, 20]):
        d_t = C["t_ext_c"] - sp
        carico_env = R(k_tot * d_t, 1)
        carico_tot = R(carico_env + q_gain, 1)
        pct_a = R(q_gain / carico_tot * 100, 1)
        kt_day = R(carico_tot * hours / 1000, 3)
        kel_day = R(kt_day / seer, 3)
        kel_unrounded = carico_tot * hours / 1000 * season / seer
        kel_season = R(kel_unrounded, 1)
        eur_season = R(kel_unrounded * price, 2)
        if i == 0:
            base_el, base_eur = kel_season, eur_season
            row = {"setpoint_c": sp, "delta_T": d_t, "carico_involucro_w": carico_env,
                   "apporti_w": q_gain, "carico_totale_w": carico_tot, "pct_apporti": pct_a,
                   "kwh_term_giorno": kt_day, "kwh_el_giorno": kel_day,
                   "kwh_el_stagione": kel_season, "eur_stagione": eur_season,
                   "sovracons_kwh_vs_base": None, "incremento_eur_vs_base": None,
                   "cumulato_progressivo_eur": None}
        else:
            inc = R(eur_season - base_eur, 2)
            cum = R(cum + inc, 2)
            row = {"setpoint_c": sp, "delta_T": d_t, "carico_involucro_w": carico_env,
                   "apporti_w": q_gain, "carico_totale_w": carico_tot, "pct_apporti": pct_a,
                   "kwh_term_giorno": kt_day, "kwh_el_giorno": kel_day,
                   "kwh_el_stagione": kel_season, "eur_stagione": eur_season,
                   "sovracons_kwh_vs_base": R(kel_season - base_el, 1),
                   "incremento_eur_vs_base": inc, "cumulato_progressivo_eur": cum}
        sweep.append(row)

    return {"dwelling_id": did, "dwelling": g["name"], "m2": g["m2"], "splits": g["splits"],
            "class": cls, "seer": seer, "k_cond": g["k_cond"], "k_inf": g["k_inf"],
            "k_tot": k_tot, "q_solar": g["q_solar"], "q_internal": g["q_internal"],
            "q_gain": q_gain, "delta_T": dt, "power_envelope_w": power_env,
            "power_gain_w": q_gain, "power_w": power_w, "pct_apporti": pct_app,
            "thermal_kwh_giorno": thermal_day, "thermal_kwh_season": thermal_season,
            "el_kwh_season": el_season, "season_eur": season_eur,
            "eur_per_degree": eur_per_deg, "kwh_per_degree": kwh_per_deg,
            "pct_per_degree_model": pct_per_deg, "sweep": sweep}


def build(cfg):
    C = base_constants()
    price = cfg["price"]; co2 = cfg["co2"]; extra = cfg["extra_cost"]; life = cfg["lifespan"]
    geo = {d["id"]: dwelling_geometry(d, C) for d in DWELLINGS}
    combos = {(did, cls): combo_record(did, cls, geo, C, price) for did, cls in COMBO_ORDER}
    # pct_per_degree_model è una proprietà della casa (rapporto kWh/°C su kWh stagione, ~price/seer-indip):
    # ES lo calcola una volta per abitazione (dall'A+++) e lo condivide con la classe G.
    for did in DW_ORDER:
        shared = combos[(did, "A+++")]["pct_per_degree_model"]
        combos[(did, "G")]["pct_per_degree_model"] = shared

    constants = {"price_eur_kwh": price, "price_period": cfg["price_period"]}
    constants.update({k: C[k] for k in ["t_ext_c", "setpoint_c", "delta_T_base", "season_days",
                                        "hours_day", "u_avg", "ach", "height_m", "irradiance",
                                        "shgc", "q_internal", "rho_c_air", "seer_Appp", "seer_G"]})

    params = [{"id": g["id"], "name": g["name"], "m2": g["m2"], "splits": g["splits"],
               "a_disp": g["a_disp"], "a_window": g["a_window"], "volume_m3": g["volume_m3"],
               "k_cond": g["k_cond"], "k_inf": g["k_inf"], "k_tot": g["k_tot"],
               "q_solar": g["q_solar"], "q_internal": g["q_internal"], "q_gain": g["q_gain"]}
              for g in (geo[i] for i in DW_ORDER)]

    combos_list = [combos[(did, cls)] for did, cls in COMBO_ORDER]

    # a12 degree (linear)
    a12 = []
    for did, cls in COMBO_ORDER:
        c = combos[(did, cls)]
        base = c["season_eur"]; epd = c["eur_per_degree"]
        check = [{"degrees": n, "cumulative_eur": R(n * epd, 2),
                  "pct_of_base": R(n * epd / base * 100, 1)} for n in range(1, 7)]
        a12.append({"dwelling": c["dwelling"], "class": cls, "seer": c["seer"],
                    "base_eur": base, "eur_per_degree": epd, "kwh_per_degree": c["kwh_per_degree"],
                    "pct_per_degree_model": c["pct_per_degree_model"], "linear": True,
                    "check": check,
                    "equal_steps": {"step_26_24": R(2 * epd, 2), "step_24_22": R(2 * epd, 2),
                                    "identical": True}})

    # a3 rating impact
    sg, sa = C["seer_G"], C["seer_Appp"]
    a3 = []
    for did in DW_ORDER:
        c = combos[(did, "A+++")]
        thermal = c["thermal_kwh_season"]
        kwh_g = R(thermal / sg, 1); kwh_a = R(thermal / sa, 1)
        eur_g = R(kwh_g * price, 2); eur_a = R(kwh_a * price, 2)
        saved = R(eur_g - eur_a, 2); kwh_saved = R(kwh_g - kwh_a, 1)
        a3.append({"dwelling": c["dwelling"], "m2": c["m2"], "thermal_kwh": thermal,
                   "kwh_G": kwh_g, "kwh_Appp": kwh_a, "eur_G": eur_g, "eur_Appp": eur_a,
                   "eur_saved_season": saved, "pct_cut": R((1 - sg / sa) * 100, 1),
                   "kwh_saved": kwh_saved, "co2_saved_kg": R(kwh_saved * co2, 1),
                   "payback_years": R(extra / saved, 1), "saving_5yr": R(saved * 5, 0),
                   "saving_lifespan": R(saved * life, 0), "cost_lifespan_G": R(eur_g * life, 0),
                   "cost_lifespan_Appp": R(eur_a * life, 0)})

    # a5 paradox
    ranking = []
    for did, cls in COMBO_ORDER:
        c = combos[(did, cls)]
        ranking.append({"label": f'{c["dwelling"]} {cls} ({c["m2"]}m²)', "m2": c["m2"],
                        "kwh": c["el_kwh_season"], "eur": c["season_eur"],
                        "eur_per_m2": R(c["season_eur"] / c["m2"], 2)})
    ranking.sort(key=lambda r: r["eur"])
    pair_keys = [(("mono", "G"), ("apt", "A+++")), (("mono", "G"), ("villa", "A+++")),
                 (("apt", "G"), ("villa", "A+++"))]
    pairs = []
    for (sd, sc), (bd, bc) in pair_keys:
        s = combos[(sd, sc)]; b = combos[(bd, bc)]
        pairs.append({"small": f'{s["dwelling"]} {sc} ({s["m2"]}m²)', "small_kwh": s["el_kwh_season"],
                      "small_eur": s["season_eur"], "big": f'{b["dwelling"]} {bc} ({b["m2"]}m²)',
                      "big_kwh": b["el_kwh_season"], "big_eur": b["season_eur"],
                      "ratio_eur": R(s["season_eur"] / b["season_eur"], 2),
                      "paradox_holds": s["season_eur"] > b["season_eur"]})

    # projections
    scen_labels = list(cfg["scenarios"].keys())
    scen_prices = cfg["scenarios"]
    ps_rows = []
    for did, cls in COMBO_ORDER:
        c = combos[(did, cls)]
        row = {"combo": f'{c["dwelling"]} {cls}', "kwh": c["el_kwh_season"]}
        for lab in scen_labels:
            row[lab] = R(c["el_kwh_season"] * scen_prices[lab], 2)
        ps_rows.append(row)

    clim_rows = []
    for did, cls in COMBO_ORDER:
        c = combos[(did, cls)]
        row = {"combo": f'{c["dwelling"]} {cls}', "base_eur": c["season_eur"]}
        for n in (1, 2, 3):
            row[f"+{n}C"] = R(c["season_eur"] + n * c["eur_per_degree"], 2)
        clim_rows.append(row)

    my_rows = []
    for did, cls in COMBO_ORDER:
        c = combos[(did, cls)]
        my_rows.append({"combo": f'{c["dwelling"]} {cls}', "y1": c["season_eur"],
                        "y5": R(c["season_eur"] * 5, 0), "y10": R(c["season_eur"] * 10, 0),
                        "y12_vida": R(c["season_eur"] * life, 0)})

    ue_rows = [{"dwelling": a["dwelling"], "payback_years": a["payback_years"],
                "saving_lifespan": a["saving_lifespan"], "co2_saved_kg_season": a["co2_saved_kg"]}
               for a in a3]

    projections = {
        "price_scenarios": {"scenarios": scen_labels, "prices": scen_prices, "rows": ps_rows},
        "climate": {"degrees": [1, 2, 3], "rows": clim_rows},
        "multiyear": {"lifespan_years": life, "rows": my_rows},
        "upgrade_economics": {"extra_cost_eur": extra, "lifespan_years": life,
                              "co2_factor_kg_kwh": co2, "rows": ue_rows},
    }

    # report_keys
    cm = {(d, cl): combos[(d, cl)] for d, cl in COMBO_ORDER}
    a3m = {a["dwelling"]: a for a in a3}
    villa_g = cm[("villa", "G")]; villa_a = cm[("villa", "A+++")]
    rk = {
        "headline_number": villa_g["season_eur"],
        "mono_appp_season_eur": cm[("mono", "A+++")]["season_eur"],
        "mono_g_season_eur": cm[("mono", "G")]["season_eur"],
        "apt_appp_season_eur": cm[("apt", "A+++")]["season_eur"],
        "apt_g_season_eur": cm[("apt", "G")]["season_eur"],
        "villa_appp_season_eur": villa_a["season_eur"],
        "villa_g_season_eur": villa_g["season_eur"],
        "mono_appp_kwh_season": cm[("mono", "A+++")]["el_kwh_season"],
        "mono_g_kwh_season": cm[("mono", "G")]["el_kwh_season"],
        "apt_appp_kwh_season": cm[("apt", "A+++")]["el_kwh_season"],
        "apt_g_kwh_season": cm[("apt", "G")]["el_kwh_season"],
        "villa_appp_kwh_season": villa_a["el_kwh_season"],
        "villa_g_kwh_season": villa_g["el_kwh_season"],
        "savings_appp_vs_g_pct": a3m["Villa"]["pct_cut"],
        "mono_savings_eur_season": a3m["Monolocale"]["eur_saved_season"],
        "apt_savings_eur_season": a3m["Appartamento"]["eur_saved_season"],
        "villa_savings_eur_season": a3m["Villa"]["eur_saved_season"],
        "mono_payback_years": a3m["Monolocale"]["payback_years"],
        "apt_payback_years": a3m["Appartamento"]["payback_years"],
        "villa_payback_years": a3m["Villa"]["payback_years"],
        "villa_kwh_saved": a3m["Villa"]["kwh_saved"],
        "villa_co2_saved_kg": a3m["Villa"]["co2_saved_kg"],
        "villa_g_vs_appp_ratio": R(villa_g["season_eur"] / villa_a["season_eur"], 1),
        "aptg_vs_villa_appp_ratio": next(p["ratio_eur"] for p in pairs if p["small"].startswith("Appartamento")),
        "monog_vs_apt_appp_ratio": next(p["ratio_eur"] for p in pairs if p["big"].startswith("Appartamento")),
        "villa_appp_eur_per_degree": villa_a["eur_per_degree"],
        "villa_g_eur_per_degree": villa_g["eur_per_degree"],
        "apt_g_eur_per_degree": cm[("apt", "G")]["eur_per_degree"],
        "mono_g_eur_per_degree": cm[("mono", "G")]["eur_per_degree"],
        "villa_g_plus1c_eur": next(r["+1C"] for r in clim_rows if r["combo"] == "Villa G"),
        "villa_g_plus2c_eur": next(r["+2C"] for r in clim_rows if r["combo"] == "Villa G"),
        "villa_g_plus3c_eur": next(r["+3C"] for r in clim_rows if r["combo"] == "Villa G"),
        "villa_g_season_eur_crisis": next(r[scen_labels[2]] for r in ps_rows if r["combo"] == "Villa G"),
        "villa_g_season_eur_stress20": next(r[scen_labels[3]] for r in ps_rows if r["combo"] == "Villa G"),
        "villa_g_cost_5yr": next(r["y5"] for r in my_rows if r["combo"] == "Villa G"),
        "villa_g_cost_12yr": next(r["y12_vida"] for r in my_rows if r["combo"] == "Villa G"),
        "villa_appp_cost_5yr": next(r["y5"] for r in my_rows if r["combo"] == "Villa A+++"),
        "villa_appp_cost_12yr": next(r["y12_vida"] for r in my_rows if r["combo"] == "Villa A+++"),
        "villa_lifetime_saving": a3m["Villa"]["saving_lifespan"],
        "price_eur_kwh": price,
        "price_crisis_eur_kwh": scen_prices[scen_labels[2]],
        "season_days": C["season_days"],
        "setpoint_c": C["setpoint_c"],
        # delta titolo: villa G da 26 a 20°C
        "villa_g_20c_eur": villa_g["sweep"][-1]["eur_stagione"],
        "villa_g_26to20_delta_eur": R(villa_g["sweep"][-1]["eur_stagione"] - villa_g["season_eur"], 2),
    }

    anchors = {
        "_meta": "Ancore reali mercato IT + assunzioni dichiarate. Iron rule: ogni numero ha fonte o e' assunzione trasparente. Fetch 2026-06-19.",
        "price_eur_kwh": {
            "value": price,
            "period": cfg["price_period"],
            "source": "ARERA — spesa per la materia energia, servizio di maggior tutela, fascia unica F0 (PE + dispacciamento + PCV), AL NETTO di IVA e oneri di sistema (componente energia della tariffa regolata)",
            "url": "https://www.arera.it/consumatori/valori-della-materia-energia-per-il-servizio-di-maggior-tutela",
            "series_materia_energia_eur_kwh": {"2022": 0.332, "2024": 0.119, "2026": price},
        },
        "seer": {
            "efficient": {"value": C["seer_Appp"], "class": "A+++",
                          "source": "Reg. UE 626/2011 (soglia A+++ = SEER >= 8,50); split inverter di fascia alta venduti in IT (es. SEER 8,5)",
                          "url": "https://eur-lex.europa.eu/legal-content/IT/TXT/?uri=CELEX:32011R0626"},
            "inefficient": {"value": C["seer_G"], "class": "G",
                            "source": "Reg. UE 626/2011 (classe G = SEER < 2,60); valore rappresentativo del parco installato datato in IT",
                            "url": "https://eur-lex.europa.eu/legal-content/IT/TXT/?uri=CELEX:32011R0626"},
            "spread": R(C["seer_Appp"] / C["seer_G"], 2),
        },
        "per_degree_pct_official": {
            "value": 0.07,
            "source": "ENEA: ogni grado in meno in raffrescamento aumenta il consumo del ~5-7% (regola pratica)",
            "url": "https://www.efficienzaenergetica.enea.it/",
            "use": "CROSS-CHECK del modello (regola empirica), NON input del motore termofisico",
        },
        "ac_penetration_pct": {
            "value": 48.8,
            "source": "ISTAT, Dotazioni energetiche delle famiglie — Anno 2024 (pubbl. ott 2025): 48,8% delle famiglie dispone di un sistema di climatizzazione estiva",
            "url": "https://www.istat.it/",
        },
        "projections_data": {
            "co2_factor_kg_kwh": {
                "value": co2,
                "source": "ISPRA — fattore di emissione per il CONSUMO di energia elettrica (location-based), 2023; serie nazionale fattori di emissione produzione/consumo",
                "url": "https://emissioni.sina.isprambiente.it/fattori-di-emissione-produzione-consumo-energia-elettrica/",
                "trend_note": "serie ISPRA consumo: 0,307 (2022) -> 0,256 (2023) -> in calo per crescita rinnovabili",
            },
            "unit_prices_eur": {
                "extra_cost_appp_vs_basic": extra,
                "extra_source": "mercato IT: un A+++ inverter costa ~200-300 EUR in piu' di un equipo base (punto medio 250 EUR)",
                "lifespan_years": life,
                "lifespan_source": "vita utile 10-15 anni; uso 12 anni",
            },
            "price_scenarios_eur_kwh": {
                "it_min_2024": cfg["scenarios"][scen_labels[0]],
                "it_actual_2026": cfg["scenarios"][scen_labels[1]],
                "it_crisis_2022": cfg["scenarios"][scen_labels[2]],
                "stress_plus20pct": cfg["scenarios"][scen_labels[3]],
                "source": "ARERA — spesa materia energia (media annua, pre-imposte): min. recente 2024 ~0,119; attuale II trim 2026 = 0,158; crisi 2022 (media annua) ~0,332. Stress +20% sull'attuale = 0,158x1,2 = 0,190.",
            },
            "climate_scenario": {
                "extra_degrees": [1, 2, 3],
                "source": "scenario 'estate N gradi piu' calda della media' = dT +N; costo extra = N x EUR/grado del modello (non prevede la data, solo il costo SE accade)",
            },
        },
        "constants_global": {
            "t_ext_c": {"value": C["t_ext_c"], "source": "base nazionale unica (no nord/sud): temperatura esterna di picco estivo tipica zone C-D (UNI 10349/10339), nelle ore di funzionamento AC"},
            "setpoint_c": {"value": C["setpoint_c"], "source": "ENEA raccomanda 26 gradi in raffrescamento per uso efficiente"},
            "season_days": {"value": C["season_days"], "source": "stagione di raffrescamento dichiarata (~meta' giu - meta' set)"},
            "hours_day": {"value": C["hours_day"], "source": "assunzione d'uso dichiarata, UGUALE per tutte le case (isola casa+SEER)"},
            "u_avg_w_m2k": {"value": C["u_avg"], "source": "assunzione trasparente, rappresentativa del parco edilizio IT esistente (DM requisiti minimi per il nuovo; stock antico peggiore) — UGUALE per tutte"},
            "ach_vol_h": {"value": C["ach"], "source": "assunzione infiltrazioni dichiarata — uguale per tutte"},
            "height_m": {"value": C["height_m"], "source": "standard residenziale"},
            "irradiance_w_m2": {"value": C["irradiance"], "source": "irraggiamento estivo medio effettivo sulle vetrate nelle ore di AC (assunzione dichiarata)"},
            "q_internal_w_m2": {"value": C["q_internal"], "source": "standard residenziale (persone+elettrodomestici+luci)"},
            "shgc_eff": {"value": C["shgc"], "source": "fattore solare effettivo (vetro x schermatura) — assunzione, uguale per tutte"},
        },
        "dwellings": [
            {"id": d["id"], "name": d["name"], "m2": d["m2"], "splits": d["splits"],
             "a_disp": d["a_disp"], "a_window": d["a_window"],
             "source": "geometria standardizzata dichiarata (archetipo, non media censuaria)"}
            for d in DWELLINGS
        ],
    }

    out = {
        "topic": "condizionatori-italia",
        "model": "termofisico (involucro + apporti) — mercato IT — motore tools/compute.py",
        "constants": constants, "params": params, "combos": combos_list,
        "a12_degree": a12, "a3_rating_impact": a3, "a5_big_house_paradox": {"ranking": ranking, "pairs": pairs},
        "projections": projections, "anchors": anchors, "report_keys": rk,
    }
    return out


# ---------------------------------------------------------------- selftest
def selftest():
    got = build(ES_CFG)
    es = json.loads(ES_NUMBERS.read_text(encoding="utf-8"))
    fails = []

    def cmp(path, a, b, tol=0.001):
        if a is None and b is None:
            return
        if isinstance(a, (int, float)) and isinstance(b, (int, float)):
            if abs(a - b) > tol:
                fails.append(f"{path}: got {a} want {b}")
        elif a != b:
            fails.append(f"{path}: got {a!r} want {b!r}")

    # combos core + sweep
    esc = {(c["dwelling_id"], c["class"]): c for c in es["combos"]}
    goc = {(c["dwelling_id"], c["class"]): c for c in got["combos"]}
    for k in esc:
        for f in ["power_w", "el_kwh_season", "season_eur", "eur_per_degree", "kwh_per_degree",
                  "pct_per_degree_model", "thermal_kwh_season", "pct_apporti"]:
            cmp(f"combo {k} {f}", goc[k][f], esc[k][f], 0.05)
        for i, (gs, es_s) in enumerate(zip(goc[k]["sweep"], esc[k]["sweep"])):
            cmp(f"combo {k} sweep{i} eur", gs["eur_stagione"], es_s["eur_stagione"], 0.02)
            cmp(f"combo {k} sweep{i} cum", gs["cumulato_progressivo_eur"], es_s["cumulato_progressivo_eur"], 0.03)
    # a3
    es3 = {a["dwelling"]: a for a in es["a3_rating_impact"]}
    go3 = {a["dwelling"]: a for a in got["a3_rating_impact"]}
    for d in es3:
        for f in ["eur_G", "eur_Appp", "eur_saved_season", "pct_cut", "kwh_saved", "co2_saved_kg",
                  "payback_years", "saving_lifespan", "cost_lifespan_G", "cost_lifespan_Appp"]:
            cmp(f"a3 {d} {f}", go3[d][f], es3[d][f], 0.6)
    # report_keys present in ES
    for k, v in es["report_keys"].items():
        if k in got["report_keys"] and isinstance(v, (int, float)):
            cmp(f"rk {k}", got["report_keys"][k], v, 0.05)

    if fails:
        print(f"SELFTEST FAIL ({len(fails)}):")
        for f in fails[:40]:
            print("  ", f)
        raise SystemExit(1)
    print(f"SELFTEST OK — motore IT riproduce numbers.json ES (combos+sweep+a3+report_keys).")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()
    if args.selftest:
        selftest()
        return
    selftest()  # always validate engine before emitting IT
    out = build(IT_CFG)
    p = HERE / "numbers.json"
    p.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    rk = out["report_keys"]
    print(f"OK -> {p}")
    print(f"  villa G stagione: {rk['villa_g_season_eur']} € | villa A+++: {rk['villa_appp_season_eur']} €")
    print(f"  titolo (villa G 26->20): +{rk['villa_g_26to20_delta_eur']} €")
    print(f"  risparmio % A+++ vs G: {rk['savings_appp_vs_g_pct']}% | villa €/°C G: {rk['villa_g_eur_per_degree']}")


if __name__ == "__main__":
    main()
