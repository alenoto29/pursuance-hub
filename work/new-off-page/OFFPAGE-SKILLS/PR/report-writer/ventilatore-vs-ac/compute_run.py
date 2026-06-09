"""compute_run.py — ventilatore-vs-ac: motore numerico deterministico (stdlib only).

Iron rule: ogni numero qui = input dichiarato (con fonte) OPPURE formula su input.
Nessun valore "a mente". Gli stessi calcoli sono replicati come formule live in
build_xlsx.py (foglio Parametri editabile) e verificati cella-per-cella da
build_xlsx_verify.py con il motore `formulas`.

Pick gate: Angle A "La soglia nascosta" + analisi 1,2,3,4,5,6.
Profondità (fix gate 1, iter 1): 5 apparecchi × sweep ore × 4 scenari prezzo + ranking,
allineata al benchmark condizionatori-spagna.

Esegui: python3 compute_run.py
"""
from __future__ import annotations

import json
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

HERE = Path(__file__).resolve().parent


def r(x: float, n: int) -> float:
    """Round half-up a n decimali (mirror di ROUND di Excel/Sheets)."""
    q = Decimal(10) ** -n
    return float(Decimal(str(x)).quantize(q, rounding=ROUND_HALF_UP))


# ============================================================ INPUTS (parametri editabili)
INPUTS = {
    "p_el_eur_kwh": 0.15,    # prezzo energia retail all-in €/kWh (componente energia tipica IT)
    "season_days": 92,       # giugno+luglio+agosto = 30+31+31
    "prof_light_h": 4,
    "prof_heavy_h": 8,
    "fan_table_w": 45,
    "fan_stand_w": 60,
    "fan_ceil_w": 25,
    "ac_inv_w": 850,
    "ac_onoff_w": 1200,
    "fan_perceived_dc": 3.0,
    "fan_real_dc": 0.0,
    "ac_real_dc": 6.0,
    "ac_price_eur": 900,
    "ac_life_years": 12,
    "fan_coverage_m2": 4,
    "ac_coverage_m2": 25,
    "ac_time_min": 20,
    "fan_time_min": 0,
}
I = INPUTS

# 4 scenari prezzo (sensitivity), come le proyecciones del benchmark.
SCEN_PRICES = {
    "p_low": 0.10,    # PUN basso / fascia notte
    "p_now": 0.15,    # attuale (default)
    "p_high": 0.25,   # caro-energia
    "p_crisis": 0.40,  # crisi 2022
}
SCEN_LABELS = {
    "p_low": "Prezzo basso (0,10)", "p_now": "Attuale (0,15)",
    "p_high": "Caro-energia (0,25)", "p_crisis": "Crisi 2022 (0,40)",
}
SWEEP_HOURS = [2, 4, 6, 8, 10, 12]

# 5 apparecchi (le "combinazioni" del modello).
ENTITIES = [
    ("fan_table", "Ventilatore da tavolo", "fan_table_w"),
    ("fan_stand", "Ventilatore a piantana", "fan_stand_w"),
    ("fan_ceil", "Ventilatore a soffitto (DC)", "fan_ceil_w"),
    ("ac_inv", "AC split inverter", "ac_inv_w"),
    ("ac_onoff", "AC vecchio on/off", "ac_onoff_w"),
]


def eur_h(w, p=None):
    return r(w / 1000 * (I["p_el_eur_kwh"] if p is None else p), 4)


def season(eh, hours):
    return r(eh * hours * I["season_days"], 2)


# ============================================================ ANALISI 1 — €/ora
a1 = {f"{k}_eur_h": eur_h(I[wk]) for k, _label, wk in ENTITIES}

# ============================================================ ANALISI 2 — €/stagione (4h, 8h)
a2 = {}
for k, _label, wk in ENTITIES:
    a2[f"{k}_light_season_eur"] = season(a1[f"{k}_eur_h"], I["prof_light_h"])
    a2[f"{k}_heavy_season_eur"] = season(a1[f"{k}_eur_h"], I["prof_heavy_h"])

# ============================================================ SWEEP ore/giorno (curva costo)
sweep = {}  # appliance -> {hours: €/stagione}
for k, _label, wk in ENTITIES:
    eh = a1[f"{k}_eur_h"]
    sweep[k] = {h: season(eh, h) for h in SWEEP_HOURS}

# ============================================================ SCENARI prezzo (€/stagione 8h)
scenarios = {}  # appliance -> {scen: €/stagione 8h}
for k, _label, wk in ENTITIES:
    scenarios[k] = {sc: season(eur_h(I[wk], p), I["prof_heavy_h"]) for sc, p in SCEN_PRICES.items()}

# ============================================================ RANKING €/stagione (8h) + €/m²
COVERAGE = {"fan_table": I["fan_coverage_m2"], "fan_stand": I["fan_coverage_m2"],
            "fan_ceil": I["fan_coverage_m2"], "ac_inv": I["ac_coverage_m2"],
            "ac_onoff": I["ac_coverage_m2"]}
ranking = []
for k, label, wk in ENTITIES:
    s8 = a2[f"{k}_heavy_season_eur"]
    ranking.append({"key": k, "label": label, "season8_eur": s8,
                    "eur_per_m2": r(s8 / COVERAGE[k], 2)})
ranking.sort(key=lambda x: x["season8_eur"], reverse=True)

# ============================================================ ANALISI 3 — break-even
savings_eur = r(a2["ac_inv_heavy_season_eur"] - a2["fan_stand_heavy_season_eur"], 2)
savings_pct = r((1 - a2["fan_stand_heavy_season_eur"] / a2["ac_inv_heavy_season_eur"]) * 100, 1)
hour_ratio = r(a1["ac_inv_eur_h"] / a1["fan_stand_eur_h"], 1)
breakeven_hours = r(100 / a1["ac_inv_eur_h"] / I["season_days"], 1)
a3 = {
    "savings_fan_vs_acinv_heavy_eur": savings_eur,
    "savings_fan_vs_acinv_heavy_pct": savings_pct,
    "acinv_vs_fanstand_hour_ratio": hour_ratio,
    "breakeven_acinv_100eur_hours": breakeven_hours,
}

# ============================================================ ANALISI 4 — payback / proprietà
annual_saving = r(a2["ac_onoff_heavy_season_eur"] - a2["ac_inv_heavy_season_eur"], 2)
payback_years = r(I["ac_price_eur"] / annual_saving, 1)
ac_allin_season = r(I["ac_price_eur"] / I["ac_life_years"] + a2["ac_inv_heavy_season_eur"], 2)
allin_vs_fan_ratio = r(ac_allin_season / a2["fan_stand_heavy_season_eur"], 1)
a4 = {
    "acinv_vs_onoff_annual_saving_eur": annual_saving,
    "payback_inverter_vs_onoff_years": payback_years,
    "ac_allin_season_eur": ac_allin_season,
    "ac_allin_vs_fan_ratio": allin_vs_fan_ratio,
}

# ============================================================ ANALISI 5 — Indice €/°C (sistemato)
# Costo per grado: ventilatore = per grado PERCEPITO (wind-chill), AC = per grado REALE.
fan_eur_deg = r(a1["fan_stand_eur_h"] / I["fan_perceived_dc"], 4)
ac_eur_deg = r(a1["ac_inv_eur_h"] / I["ac_real_dc"], 4)
deg_ratio = r(ac_eur_deg / fan_eur_deg, 1)
# Costo per grado REALE: il ventilatore abbatte 0 °C reali → costo per grado reale = ∞
# (non calcolabile). Lo esplicitiamo come flag, non come numero finto.
# Comfort-equivalente: a quanti €/h di AC equivale l'effetto percepito del ventilatore?
# (AC che porti -3 °C reali ≈ effetto percepito ventilatore). Quota di AC "sostituita".
ac_eur_h_for_3dc = r(a1["ac_inv_eur_h"] * (I["fan_perceived_dc"] / I["ac_real_dc"]), 4)
fan_vs_acequiv_ratio = r(ac_eur_h_for_3dc / a1["fan_stand_eur_h"], 1)
a5 = {
    "fan_stand_eur_per_degree": fan_eur_deg,       # per grado PERCEPITO
    "ac_inv_eur_per_degree": ac_eur_deg,           # per grado REALE
    "acinv_vs_fan_degree_ratio": deg_ratio,
    "ac_inv_eur_h_for_3dc_equiv": ac_eur_h_for_3dc,  # €/h di AC per -3 °C reali (= effetto percepito vent.)
    "fan_vs_acequiv_3dc_ratio": fan_vs_acequiv_ratio,  # vent. costa Nx meno per pari effetto percepito
    "fan_real_cooling_dc": I["fan_real_dc"],
    "fan_perceived_cooling_dc": I["fan_perceived_dc"],
    "ac_real_cooling_dc": I["ac_real_dc"],
}

# ============================================================ ANALISI 6 — efficacia / spazio
fan_eur_m2 = r(a2["fan_stand_heavy_season_eur"] / I["fan_coverage_m2"], 2)
ac_eur_m2 = r(a2["ac_inv_heavy_season_eur"] / I["ac_coverage_m2"], 2)
a6 = {
    "fan_stand_eur_per_m2": fan_eur_m2,
    "ac_inv_eur_per_m2": ac_eur_m2,
    "fan_coverage_m2": I["fan_coverage_m2"],
    "ac_coverage_m2": I["ac_coverage_m2"],
    "ac_time_to_cool_min": I["ac_time_min"],
    "fan_time_to_cool_min": I["fan_time_min"],
}

# ============================================================ PERCENTUALI (unificazione rapporti)
# Tutto espresso in % per il taglio editoriale: gradi reali, superficie, effetto percepito.
pct = {
    # Costo: quanto MENO costa il ventilatore (per ora = per stagione, rapporto costante).
    "fan_vs_acinv_hour_cheaper_pct": r((1 - a1["fan_stand_eur_h"] / a1["ac_inv_eur_h"]) * 100, 1),
    # Gradi REALI abbattuti dal ventilatore in % di quelli dell'AC (0 °C / 6 °C = 0%).
    "fan_real_dc_pct_of_ac": r(I["fan_real_dc"] / I["ac_real_dc"] * 100, 1),
    # Effetto PERCEPITO ventilatore in % dell'abbattimento reale AC (3 °C / 6 °C = 50%).
    "fan_perceived_pct_of_ac_real": r(I["fan_perceived_dc"] / I["ac_real_dc"] * 100, 1),
    # Superficie effettivamente raffrescata: ventilatore in % dell'area servita dall'AC.
    "fan_coverage_pct_of_ac": r(I["fan_coverage_m2"] / I["ac_coverage_m2"] * 100, 1),
    # A pari effetto percepito (-3 °C): quanto MENO costa il ventilatore.
    "fan_vs_acequiv_cheaper_pct": r((1 - a1["fan_stand_eur_h"] / ac_eur_h_for_3dc) * 100, 1),
}

# Serie sweep (per il line chart del grapher — risolte da report_keys, no recompute).
sweep_keys = {f"{app}_season_{h}h_eur": sweep[app][h]
              for app in ("fan_stand", "ac_inv", "ac_onoff") for h in SWEEP_HOURS}

# ============================================================ REPORT_KEYS (flat SSOT)
report_keys = {
    "headline_number": a3["savings_fan_vs_acinv_heavy_eur"],  # titolo: "87 € a estate"
    "p_el_eur_kwh": I["p_el_eur_kwh"],
    "season_days": I["season_days"],
    **a1, **a2, **a3, **a4, **a5, **a6, **pct, **sweep_keys,
    # scenari prezzo (endpoint citabili)
    "ac_inv_season_plow_eur": scenarios["ac_inv"]["p_low"],
    "ac_inv_season_pcrisis_eur": scenarios["ac_inv"]["p_crisis"],
    "fan_stand_season_pcrisis_eur": scenarios["fan_stand"]["p_crisis"],
    "acinv_crisis_vs_now_extra_eur": r(scenarios["ac_inv"]["p_crisis"] - scenarios["ac_inv"]["p_now"], 2),
    # sweep endpoint (12h)
    "ac_inv_season_12h_eur": sweep["ac_inv"][12],
    "fan_stand_season_12h_eur": sweep["fan_stand"][12],
}

dashboard_order = [
    "headline_number",
    "fan_table_eur_h", "fan_stand_eur_h", "fan_ceil_eur_h", "ac_inv_eur_h", "ac_onoff_eur_h",
    "fan_stand_light_season_eur", "fan_stand_heavy_season_eur",
    "ac_inv_light_season_eur", "ac_inv_heavy_season_eur", "ac_onoff_heavy_season_eur",
    "savings_fan_vs_acinv_heavy_eur", "savings_fan_vs_acinv_heavy_pct",
    "acinv_vs_fanstand_hour_ratio", "breakeven_acinv_100eur_hours",
    "acinv_vs_onoff_annual_saving_eur", "payback_inverter_vs_onoff_years",
    "ac_allin_season_eur", "ac_allin_vs_fan_ratio",
    "fan_stand_eur_per_degree", "ac_inv_eur_per_degree", "acinv_vs_fan_degree_ratio",
    "ac_inv_eur_h_for_3dc_equiv", "fan_vs_acequiv_3dc_ratio",
    "fan_stand_eur_per_m2", "ac_inv_eur_per_m2",
    "ac_inv_season_plow_eur", "ac_inv_season_pcrisis_eur", "fan_stand_season_pcrisis_eur",
    "acinv_crisis_vs_now_extra_eur", "ac_inv_season_12h_eur", "fan_stand_season_12h_eur",
    "fan_vs_acinv_hour_cheaper_pct", "fan_real_dc_pct_of_ac", "fan_perceived_pct_of_ac_real",
    "fan_coverage_pct_of_ac", "fan_vs_acequiv_cheaper_pct",
]

sources = [
    {"input": "p_el_eur_kwh", "value": I["p_el_eur_kwh"],
     "source": "Prezzo energia retail all-in famiglia tipo IT (componente energia ~0,15 €/kWh). Parametro editabile; 4 scenari sensitivity 0,10–0,40."},
    {"input": "fan_*_w / ac_*_w", "value": "45/60/25/850/1200 W",
     "source": "Schede tecniche tipiche; ventilatore soffitto DC 2-30 W da Miller et al. 2021 (Energy and Buildings)."},
    {"input": "fan_perceived_dc", "value": I["fan_perceived_dc"],
     "source": "Miller et al. 2021: effetto percepito ventilatore 2-4 °C (wind-chill)."},
    {"input": "fan_real_dc", "value": 0.0,
     "source": "Fisica: il ventilatore muove l'aria, non la raffredda — 0 °C reali sul termometro."},
    {"input": "ac_real_dc", "value": I["ac_real_dc"],
     "source": "Abbattimento reale tipico setpoint vs esterno estivo."},
    {"input": "ac_price_eur / ac_life_years", "value": "900 € / 12 anni",
     "source": "Range pubblico acquisto+installazione split medio 600-1200 €; vita utile tipica."},
    {"input": "coverage / time", "value": "fan 4 m² · AC 25 m² · 20 min",
     "source": "Copertura zona-persona ventilatore vs area split 9000 BTU; tempo a setpoint stanza tipo."},
    {"input": "season_days", "value": I["season_days"],
     "source": "Giugno+luglio+agosto = 92 giorni."},
]

numbers = {
    "topic": "ventilatore-vs-ac",
    "model": "Bottom-up costo raffrescamento estate IT: 5 apparecchi × €/ora → €/stagione, "
             "sweep ore/giorno, 4 scenari prezzo, ranking €/m², break-even, payback, indice €/°C "
             "(percepito vs reale + comfort-equivalente), efficacia. Angle A 'La soglia nascosta'.",
    "angle": "A — La soglia nascosta",
    "analyses_pick": [1, 2, 3, 4, 5, 6],
    "inputs": INPUTS,
    "scen_prices": SCEN_PRICES,
    "scen_labels": SCEN_LABELS,
    "sweep_hours": SWEEP_HOURS,
    "entities": [{"key": k, "label": l, "w_key": wk} for k, l, wk in ENTITIES],
    "a1_hourly": a1,
    "a2_season": a2,
    "sweep": sweep,
    "scenarios": scenarios,
    "ranking": ranking,
    "a3_breakeven": a3,
    "a4_payback": a4,
    "a5_degree_index": a5,
    "a6_efficacy": a6,
    "report_keys": report_keys,
    "dashboard_order": dashboard_order,
    "sources": sources,
}

if __name__ == "__main__":
    (HERE / "numbers.json").write_text(json.dumps(numbers, ensure_ascii=False, indent=2), encoding="utf-8")
    print("numbers.json scritto.")
    print(f"headline_number (AC inverter / ventilatore, €/ora) = {report_keys['headline_number']}x")
    print(f"prezzo luce = {I['p_el_eur_kwh']} €/kWh · report_keys: {len(report_keys)} · dashboard: {len(dashboard_order)}")
