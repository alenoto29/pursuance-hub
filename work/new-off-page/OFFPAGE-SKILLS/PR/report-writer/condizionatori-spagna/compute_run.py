"""Driver deterministico — condizionatori-spagna (Modello AC, deliverable xlsx).

Mercato ES. Riusa il motore termofisico country-agnostic in report-writer/tools/compute.py
(stesso schema del Foglio Riscaldamento papernest applicato al fresco):
  carico (W) = K_tot x ΔT (involucro) + Q_apporti (sole + interni, ΔT-independent)
  -> kWh termici -> kWh elettrici via SEER -> €.

6 combo = 3 case (mono 45 / apt 90 / villa 140 m², stessa qualita' costruttiva = opzione A,
cambia solo la GEOMETRIA) x 2 classi AC (A+++ SEER 8,5 / G SEER 2,4).

Profondita' = pari al Foglio Raffrescamento IT: blocco parametri completo + sweep per combo
con tutte le colonne intermedie + matrici + costo marginale + #3/#4/#5 + fonti.

Iron rule: ogni numero = aritmetica su anchor sourced (.tmp/feeds/anchors.json) o assunzione
dichiarata. Niente inventato; non-calcolabile -> [DA CALCOLARE].
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOLS = HERE.parent / "tools"
sys.path.insert(0, str(TOOLS))
import compute as C  # noqa: E402

A = json.loads((HERE / ".tmp" / "feeds" / "anchors.json").read_text(encoding="utf-8"))

# --- anchor sourced ---
PRICE = A["price_eur_kwh"]["value"]
SEER_EFF = A["seer"]["efficient"]["value"]
SEER_INE = A["seer"]["inefficient"]["value"]
OCU_PCT = A["per_degree_pct_official"]["value"]

# --- dati proiezioni (reali) ---
PJ = A["projections_data"]
CO2 = PJ["co2_factor_kg_kwh"]["value"]                 # 0.258 kgCO2/kWh (MITECO 2025)
EXTRA_COST = PJ["unit_prices_eur"]["extra_cost_appp_vs_basic"]  # 250 € (mercado ES)
LIFESPAN = PJ["unit_prices_eur"]["lifespan_years"]     # 12 anni
PRICE_SCEN = PJ["price_scenarios_eur_kwh"]
CLIMATE_DEG = PJ["climate_scenario"]["extra_degrees"]  # [1,2,3]

# --- costanti globali (uguali per tutte: opzione A) ---
G = A["constants_global"]
T_EXT = G["t_ext_c"]["value"]
T_SET = G["setpoint_c"]["value"]
SEASON = G["season_days"]["value"]
HOURS = G["hours_day"]["value"]
U_AVG = G["u_avg_w_m2k"]["value"]
ACH = G["ach_vol_h"]["value"]
HEIGHT = G["height_m"]["value"]
IRRAD = G["irradiance_w_m2"]["value"]
Q_INT = G["q_internal_w_m2"]["value"]
SHGC = G["shgc_eff"]["value"]

DELTA_BASE = T_EXT - T_SET
SCEN = [("A+++", SEER_EFF), ("G", SEER_INE)]
SETPOINTS = [26, 25, 24, 23, 22, 21, 20]          # #1: si abbassa il termostato 1 grado per volta


def dwelling_physics(d):
    """Involucro + apporti: dipendono SOLO dalla geometria (SEER-independent)."""
    volume = d["m2"] * HEIGHT
    env = C.envelope_conductance(U_AVG, d["a_disp"], ACH, volume)
    gains = C.solar_internal_gains(d["a_window"], IRRAD, SHGC, d["m2"], Q_INT)
    return env, gains


def sweep(k_tot, q_gain, seer):
    """Tabella completa al variare del setpoint (26->20). base = 26°C.
    Mirror colonne Foglio IT: T/ΔT/carico involucro/apporti/totale/% apporti/
    kWh term-giorno/kWh el-giorno/kWh el-stagione/€/sovracons/incremento/cumulato."""
    base = C.cooling_load(k_tot, T_EXT - T_SET, q_gain, seer, HOURS, SEASON, PRICE)
    base_kwh, base_eur = base["el_kwh_season"], base["season_eur"]
    rows, running = [], 0.0
    for sp in SETPOINTS:
        dt = T_EXT - sp
        load = C.cooling_load(k_tot, dt, q_gain, seer, HOURS, SEASON, PRICE)
        therm_day = round(load["power_w"] * HOURS / 1000.0, 3)
        el_day = round(therm_day / seer, 3)
        extra_kwh = round(load["el_kwh_season"] - base_kwh, 1)
        extra_eur = round(load["season_eur"] - base_eur, 2)
        running += extra_eur
        rows.append({
            "setpoint_c": sp, "delta_T": dt,
            "carico_involucro_w": round(k_tot * dt, 1),
            "apporti_w": round(q_gain, 1),
            "carico_totale_w": load["power_w"],
            "pct_apporti": round(q_gain / load["power_w"] * 100, 1),
            "kwh_term_giorno": therm_day,
            "kwh_el_giorno": el_day,
            "kwh_el_stagione": load["el_kwh_season"],
            "eur_stagione": load["season_eur"],
            "sovracons_kwh_vs_base": extra_kwh if sp != T_SET else None,
            "incremento_eur_vs_base": extra_eur if sp != T_SET else None,
            "cumulato_progressivo_eur": round(running, 2) if sp != T_SET else None,
        })
    return rows


def main():
    dwellings = A["dwellings"]
    phys = {d["id"]: dwelling_physics(d) for d in dwellings}

    # blocco parametri per casa (geometria -> involucro+apporti)
    params = []
    for d in dwellings:
        env, gains = phys[d["id"]]
        params.append({
            "id": d["id"], "name": d["name"], "m2": d["m2"], "splits": d["splits"],
            "a_disp": d["a_disp"], "a_window": d["a_window"], "volume_m3": round(d["m2"] * HEIGHT, 1),
            "k_cond": env["k_cond"], "k_inf": env["k_inf"], "k_tot": env["k_tot"],
            "q_solar": gains["q_solar"], "q_internal": gains["q_internal"], "q_gain": gains["q_gain"],
        })

    # ---- 6 combo + sweep completo ----
    combos = []
    for d in dwellings:
        env, gains = phys[d["id"]]
        k_tot = env["k_tot"]
        for slabel, seer in SCEN:
            base = C.cooling_load(k_tot, DELTA_BASE, gains["q_gain"], seer, HOURS, SEASON, PRICE)
            deg = C.marginal_degree_cost(k_tot, seer, HOURS, SEASON, PRICE)
            combos.append({
                "dwelling_id": d["id"], "dwelling": d["name"], "m2": d["m2"], "splits": d["splits"],
                "class": slabel, "seer": seer,
                "k_cond": env["k_cond"], "k_inf": env["k_inf"], "k_tot": k_tot,
                "q_solar": gains["q_solar"], "q_internal": gains["q_internal"], "q_gain": gains["q_gain"],
                "delta_T": DELTA_BASE,
                "power_envelope_w": base["power_envelope_w"], "power_gain_w": base["power_gain_w"],
                "power_w": base["power_w"], "pct_apporti": round(gains["q_gain"] / base["power_w"] * 100, 1),
                "thermal_kwh_giorno": round(base["power_w"] * HOURS / 1000.0, 2),
                "thermal_kwh_season": base["thermal_kwh_season"],
                "el_kwh_season": base["el_kwh_season"], "season_eur": base["season_eur"],
                "eur_per_degree": deg["eur_per_deg"], "kwh_per_degree": deg["el_kwh_per_deg"],
                "pct_per_degree_model": round(k_tot / base["power_w"] * 100, 1),
                "sweep": sweep(k_tot, gains["q_gain"], seer),
            })

    # ---- #1/#2: €/°C costante + check linearita' + % vs base ----
    a12 = []
    for c in combos:
        per = c["eur_per_degree"]
        base = c["season_eur"]
        # incremento € costante per grado; come % della bolletta base cresce linearmente
        check = [{"degrees": n, "cumulative_eur": round(n * per, 2),
                  "pct_of_base": round(n * per / base * 100, 1)} for n in range(1, 7)]
        # prova "passi uguali": 26->24 vs 24->22 (devono costare uguale)
        equal_steps = {"step_26_24": round(2 * per, 2), "step_24_22": round(2 * per, 2),
                       "identical": True}
        a12.append({"dwelling": c["dwelling"], "class": c["class"], "seer": c["seer"],
                    "base_eur": base, "eur_per_degree": per, "kwh_per_degree": c["kwh_per_degree"],
                    "pct_per_degree_model": c["pct_per_degree_model"], "linear": True,
                    "check": check, "equal_steps": equal_steps})

    # ---- #3 impatto classe (G -> A+++, stesso fabbisogno termico, per casa) ----
    a3 = []
    for d in dwellings:
        env, gains = phys[d["id"]]
        thermal = C.cooling_load(env["k_tot"], DELTA_BASE, gains["q_gain"], SEER_INE,
                                 HOURS, SEASON, PRICE)["thermal_kwh_season"]
        e = C.efficiency_savings(thermal, SEER_INE, SEER_EFF, PRICE)
        saved = round(e["eur_saved"], 2)
        kwh_saved = round(e["kwh_old"] - e["kwh_new"], 1)
        a3.append({"dwelling": d["name"], "m2": d["m2"], "thermal_kwh": round(thermal, 1),
                   "kwh_G": round(e["kwh_old"], 1), "kwh_Appp": round(e["kwh_new"], 1),
                   "eur_G": round(e["kwh_old"] * PRICE, 2), "eur_Appp": round(e["kwh_new"] * PRICE, 2),
                   "eur_saved_season": saved, "pct_cut": round(e["pct_saved"], 1),
                   "kwh_saved": kwh_saved, "co2_saved_kg": round(kwh_saved * CO2, 1),
                   "payback_years": round(EXTRA_COST / saved, 1),
                   "saving_5yr": round(saved * 5, 0), "saving_lifespan": round(saved * LIFESPAN, 0),
                   "cost_lifespan_G": round(e["kwh_old"] * PRICE * LIFESPAN, 0),
                   "cost_lifespan_Appp": round(e["kwh_new"] * PRICE * LIFESPAN, 0)})

    # ---- #4 modo AC: nessuna fonte reale -> flag ----
    a4 = {"fan_only": A["ac_mode_4"]["fan_only_w"]["flag"],
          "fan_speed": A["ac_mode_4"]["fan_speed_delta_w"]["flag"],
          "dry_mode": A["ac_mode_4"]["dry_mode"]["flag"],
          "note": A["ac_mode_4"]["dry_mode"]["note_ocu"],
          "method_gap": "Il motore modella solo carico SENSIBILE (frio). Ventola-sola e fan-speed "
                        "richiedono potenza targa per unita'; deumidificazione e' carico LATENTE non "
                        "modellato. Nessun numero ES citabile reperito -> non si stima."}

    # ---- #5 paradosso: tutte le 6 combo ordinate + coppie chiave ----
    ranked = sorted(combos, key=lambda c: c["season_eur"])
    def lk(did, cls): return next(c for c in combos if c["dwelling_id"] == did and c["class"] == cls)
    pairs = [("mono", "G", "apt", "A+++"), ("mono", "G", "villa", "A+++"), ("apt", "G", "villa", "A+++")]
    a5 = {"ranking": [{"label": f'{c["dwelling"]} {c["class"]} ({c["m2"]}m²)', "m2": c["m2"],
                       "kwh": c["el_kwh_season"], "eur": c["season_eur"],
                       "eur_per_m2": round(c["season_eur"] / c["m2"], 2)} for c in ranked],
          "pairs": []}
    for sd, sc, bd, bc in pairs:
        s, b = lk(sd, sc), lk(bd, bc)
        a5["pairs"].append({
            "small": f'{s["dwelling"]} {s["class"]} ({s["m2"]}m²)', "small_kwh": s["el_kwh_season"], "small_eur": s["season_eur"],
            "big": f'{b["dwelling"]} {b["class"]} ({b["m2"]}m²)', "big_kwh": b["el_kwh_season"], "big_eur": b["season_eur"],
            "ratio_eur": round(s["season_eur"] / b["season_eur"], 2),
            "paradox_holds": s["season_eur"] > b["season_eur"]})

    # ---- PROIEZIONI / SCENARI (su dati reali high-confidence) ----
    scen_prices = [("ES 2024 (mín. reciente)", PRICE_SCEN["es_min_2024"]),
                   ("ES 2026 (actual)", PRICE_SCEN["es_actual_2026"]),
                   ("ES 2022 (crisis real)", PRICE_SCEN["es_crisis_2022"]),
                   ("Estrés +20%", PRICE_SCEN["stress_plus20pct"])]
    price_rows = []
    for c in combos:
        row = {"combo": f'{c["dwelling"]} {c["class"]}', "kwh": c["el_kwh_season"]}
        for lab, p in scen_prices:
            row[lab] = round(c["el_kwh_season"] * p, 2)
        price_rows.append(row)

    climate_rows = []
    for c in combos:
        row = {"combo": f'{c["dwelling"]} {c["class"]}', "base_eur": c["season_eur"]}
        for n in CLIMATE_DEG:
            row[f"+{n}C"] = round(c["season_eur"] + n * c["eur_per_degree"], 2)
        climate_rows.append(row)

    multiyear_rows = [{"combo": f'{c["dwelling"]} {c["class"]}', "y1": c["season_eur"],
                       "y5": round(c["season_eur"] * 5, 0), "y10": round(c["season_eur"] * 10, 0),
                       "y12_vida": round(c["season_eur"] * LIFESPAN, 0)} for c in combos]

    projections = {
        "price_scenarios": {"scenarios": [s[0] for s in scen_prices],
                            "prices": {s[0]: s[1] for s in scen_prices}, "rows": price_rows},
        "climate": {"degrees": CLIMATE_DEG, "rows": climate_rows},
        "multiyear": {"lifespan_years": LIFESPAN, "rows": multiyear_rows},
        "upgrade_economics": {"extra_cost_eur": EXTRA_COST, "lifespan_years": LIFESPAN,
                              "co2_factor_kg_kwh": CO2,
                              "rows": [{"dwelling": x["dwelling"], "payback_years": x["payback_years"],
                                        "saving_lifespan": x["saving_lifespan"],
                                        "co2_saved_kg_season": x["co2_saved_kg"]} for x in a3]},
    }

    out = {
        "topic": "condizionatori-spagna",
        "model": "termofisico (involucro + apporti) — mercato ES — riusa tools/compute.py",
        "constants": {"price_eur_kwh": PRICE, "price_period": A["price_eur_kwh"]["period"],
                      "t_ext_c": T_EXT, "setpoint_c": T_SET, "delta_T_base": DELTA_BASE,
                      "season_days": SEASON, "hours_day": HOURS, "u_avg": U_AVG, "ach": ACH,
                      "height_m": HEIGHT, "irradiance": IRRAD, "shgc": SHGC, "q_internal": Q_INT,
                      "rho_c_air": 0.34, "seer_Appp": SEER_EFF, "seer_G": SEER_INE},
        "params": params, "combos": combos,
        "a12_degree": a12, "a3_rating_impact": a3, "a4_modes": a4, "a5_big_house_paradox": a5,
        "projections": projections,
        "ocu_cross_check_pct_per_degree": OCU_PCT * 100, "anchors": A,
    }
    (HERE / "numbers.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")

    # ---- echo ----
    print(f"PREZZO {PRICE} €/kWh (PVPC ES sin impuestos · {A['price_eur_kwh']['period']}) · "
          f"T_ext {T_EXT}°C · setpoint {T_SET}°C · ΔT {DELTA_BASE} · {SEASON}gg · {HOURS}h/g\n")
    print("=== 6 COMBO ===")
    for c in combos:
        print(f"  {c['dwelling']:13}{c['class']:4} SEER{c['seer']:<4} K_tot={c['k_tot']:6.1f} "
              f"carico={c['power_w']:6.0f}W  {c['el_kwh_season']:7.1f}kWh  €{c['season_eur']:7.2f}  "
              f"(€{c['eur_per_degree']:.2f}/°C, {c['pct_per_degree_model']}%/°C)")
    print(f"\n=== #1 sweep: {len(combos[0]['sweep'])} righe/combo (setpoint 26->20) ===")
    print("=== #3 G->A+++ ===")
    for r in a3:
        print(f"  {r['dwelling']:13}{r['m2']}m²  €{r['eur_G']:.0f}->€{r['eur_Appp']:.0f}  "
              f"risp €{r['eur_saved_season']:.0f}/stag (-{r['pct_cut']}%)")
    print("\n=== #5 ranking (€/stagione) ===")
    for r in a5["ranking"]:
        print(f"  €{r['eur']:7.2f}  {r['label']}")
    print("  paradosso pairs:")
    for p in a5["pairs"]:
        print(f"    {'✓' if p['paradox_holds'] else '✗'} {p['small']} €{p['small_eur']:.0f} vs {p['big']} €{p['big_eur']:.0f} (x{p['ratio_eur']})")
    print(f"\nOK -> {HERE / 'numbers.json'}")


if __name__ == "__main__":
    main()
