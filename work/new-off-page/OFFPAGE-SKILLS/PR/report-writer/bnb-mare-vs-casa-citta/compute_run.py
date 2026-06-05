"""Deep deterministic model for bnb-mare-vs-casa-citta.

Angle A, analyses 1-5.

The model is intentionally bottom-up:
- BnB electricity = standby + guest operations + turnover + hot water + cooking + CDD cooling.
- City home = electricity + gas, with sensitivity by gas profile.
- Cooling is derived from envelope physics and cooling degree days, not a flat kWh input.

All outputs derive from explicit parameters and cited sources. Scenario inputs are
editable because public datasets do not expose a measured "typical Airbnb seaside
apartment" energy profile for Italy.
"""
from __future__ import annotations

import json
from pathlib import Path


HERE = Path(__file__).resolve().parent


SOURCES = {
    "istat_cef": {
        "name": "ISTAT, Consumi energetici delle famiglie 2020-2021",
        "url": "https://www.istat.it/comunicato-stampa/consumi-energetici-famiglie-anni-2020-2021/",
        "used_for": "household energy-spend sanity check and domestic-consumption survey scope",
        "retrieved": "2026-06-05",
        "notes": "ISTAT reports 1,411 EUR average annual household energy spend in 2020; 83.8% from electricity and methane.",
    },
    "arera_electricity_q1_2026": {
        "name": "ARERA, Maggior Tutela electricity Q1 2026",
        "url": "https://www.arera.it/fileadmin/allegati/com_stampa/25/Aggiornamento_clienti_vulnerabili_Maggior_Tutela_elett_I_trim_2026.pdf",
        "used_for": "all-inclusive domestic electricity price proxy",
        "retrieved": "2026-06-05",
        "notes": "ARERA reports 27.97 euro cents/kWh, taxes included, for the typical vulnerable electricity customer.",
    },
    "arera_gas_jan_2026": {
        "name": "ARERA, gas tutela vulnerabilita gennaio 2026",
        "url": "https://www.arera.it/fileadmin/allegati/com_stampa/26/Nota_CMEM_vulnerabili_gas_Gennaio_2026.pdf",
        "used_for": "domestic gas all-in reference price proxy",
        "retrieved": "2026-06-05",
        "notes": "ARERA reports 113.02 euro cents/Smc for the new typical gas customer in January 2026.",
    },
    "eurostat_cdd": {
        "name": "Eurostat nrg_chdd cooling/heating degree days",
        "url": "https://ec.europa.eu/eurostat/cache/metadata/en/nrg_chdd_esms.htm",
        "used_for": "cooling demand normalization",
        "retrieved": "2026-06-05",
        "notes": "Eurostat defines CDD as the weather-based index for air-conditioning requirements.",
    },
    "eupublicdata_cdd_2024": {
        "name": "Eurostat nrg_chdd_a snapshot via EU Public Data",
        "url": "https://eupublicdata.eu/data/indicators/cooling-degree-days/2024/",
        "used_for": "Italy CDD anchor",
        "retrieved": "2026-06-05",
        "notes": "Italy 2024 cooling degree days anchor used as national baseline; coastal profiles are scenario multipliers.",
    },
    "istat_tourism_2024": {
        "name": "ISTAT, I flussi turistici 2024",
        "url": "https://www.istat.it/comunicato-stampa/i-flussi-turistici-anno-2024/",
        "used_for": "tourism/short-rental seasonality context",
        "retrieved": "2026-06-05",
        "notes": "ISTAT reports 466.2 million presences in 2024 and first data release on private short-rental accommodations.",
    },
}


CONSTANTS = {
    "electricity_price_eur_kwh": 0.2797,
    "gas_price_eur_smc": 1.1302,
    "electricity_fixed_eur_year": 144.0,
    "italy_cdd_2024": 365.2,
    "u_avg_w_m2k": 1.35,
    "ach": 0.8,
    "height_m": 2.7,
    "rho_c_air_wh_m3k": 0.34,
    "seer_base": 3.2,
    "cooling_behavior_factor": 1.35,
    "turnover_avg_stay_nights": 3.8,
    "night_gross_margin_eur": 100.0,
}


BNB_PROFILES = [
    {
        "id": "conservative",
        "name": "BnB mare prudente",
        "m2": 65,
        "guests": 2.6,
        "occupied_nights": 80,
        "cdd": 330,
        "standby_kwh_year": 650,
        "guest_ops_kwh_night": 7.0,
        "hot_water_kwh_guest_night": 1.4,
        "cooking_kwh_night": 0.8,
        "turnover_kwh": 7.0,
        "envelope_area_factor": 2.0,
        "summer_share_non_cooling": 0.62,
    },
    {
        "id": "base",
        "name": "BnB mare base",
        "m2": 75,
        "guests": 3.2,
        "occupied_nights": 115,
        "cdd": 430,
        "standby_kwh_year": 850,
        "guest_ops_kwh_night": 10.5,
        "hot_water_kwh_guest_night": 1.9,
        "cooking_kwh_night": 1.1,
        "turnover_kwh": 9.0,
        "envelope_area_factor": 2.2,
        "summer_share_non_cooling": 0.72,
    },
    {
        "id": "high_use",
        "name": "BnB mare alta occupazione",
        "m2": 85,
        "guests": 4.0,
        "occupied_nights": 145,
        "cdd": 540,
        "standby_kwh_year": 950,
        "guest_ops_kwh_night": 12.5,
        "hot_water_kwh_guest_night": 2.2,
        "cooking_kwh_night": 1.25,
        "turnover_kwh": 10.5,
        "envelope_area_factor": 2.35,
        "summer_share_non_cooling": 0.78,
    },
]


CITY_PROFILES = [
    {
        "id": "low_gas",
        "name": "Casa citta appartamento efficiente",
        "electricity_kwh": 2000,
        "gas_smc": 350,
    },
    {
        "id": "base",
        "name": "Casa citta base",
        "electricity_kwh": 2200,
        "gas_smc": 450,
    },
    {
        "id": "high_gas",
        "name": "Casa citta gas alta",
        "electricity_kwh": 2700,
        "gas_smc": 600,
    },
]


def eur(v: float) -> float:
    return round(v, 2)


def pct(v: float) -> float:
    return round(v * 100, 1)


def cooling(profile: dict, c: dict) -> dict:
    volume = profile["m2"] * c["height_m"]
    envelope_area = profile["m2"] * profile["envelope_area_factor"]
    k_cond = c["u_avg_w_m2k"] * envelope_area
    k_inf = c["rho_c_air_wh_m3k"] * c["ach"] * volume
    k_tot = k_cond + k_inf
    thermal_kwh = k_tot * profile["cdd"] * 24 / 1000
    electric_kwh = thermal_kwh / c["seer_base"] * c["cooling_behavior_factor"]
    return {
        "volume_m3": eur(volume),
        "envelope_area_m2": eur(envelope_area),
        "k_cond_w_k": eur(k_cond),
        "k_inf_w_k": eur(k_inf),
        "k_tot_w_k": eur(k_tot),
        "thermal_kwh": eur(thermal_kwh),
        "electric_kwh": eur(electric_kwh),
    }


def bnb_profile(profile: dict, c: dict) -> dict:
    cool = cooling(profile, c)
    turnovers = profile["occupied_nights"] / c["turnover_avg_stay_nights"]
    guest_ops = profile["guest_ops_kwh_night"] * profile["occupied_nights"]
    hot_water = profile["hot_water_kwh_guest_night"] * profile["guests"] * profile["occupied_nights"]
    cooking = profile["cooking_kwh_night"] * profile["occupied_nights"]
    turnover = profile["turnover_kwh"] * turnovers
    standby = profile["standby_kwh_year"]
    non_cooling = standby + guest_ops + hot_water + cooking + turnover
    total_kwh = round(non_cooling + cool["electric_kwh"], 1)
    bill = total_kwh * c["electricity_price_eur_kwh"] + c["electricity_fixed_eur_year"]
    summer_non_cooling_kwh = non_cooling * profile["summer_share_non_cooling"]
    summer_kwh = round(summer_non_cooling_kwh + cool["electric_kwh"], 1)
    summer_bill = summer_kwh * c["electricity_price_eur_kwh"]
    return {
        **profile,
        **cool,
        "turnovers": eur(turnovers),
        "standby_kwh": eur(standby),
        "guest_ops_kwh": eur(guest_ops),
        "hot_water_kwh": eur(hot_water),
        "cooking_kwh": eur(cooking),
        "turnover_kwh_total": eur(turnover),
        "non_cooling_kwh": eur(non_cooling),
        "cooling_kwh": cool["electric_kwh"],
        "total_kwh": eur(total_kwh),
        "total_bill_eur": eur(bill),
        "summer_kwh": eur(summer_kwh),
        "summer_bill_eur": eur(summer_bill),
        "summer_share_pct": pct(summer_bill / bill),
        "cooling_bill_eur": eur(cool["electric_kwh"] * c["electricity_price_eur_kwh"]),
        "cooling_share_pct": pct((cool["electric_kwh"] * c["electricity_price_eur_kwh"]) / bill),
        "fixed_share_pct": pct(c["electricity_fixed_eur_year"] / bill),
        "eur_per_occupied_night": eur(bill / profile["occupied_nights"]),
        "break_even_nights_at_100eur": eur(bill / c["night_gross_margin_eur"]),
    }


def city_profile(profile: dict, c: dict) -> dict:
    electricity_bill = profile["electricity_kwh"] * c["electricity_price_eur_kwh"]
    gas_bill = profile["gas_smc"] * c["gas_price_eur_smc"]
    total = electricity_bill + gas_bill
    return {
        **profile,
        "electricity_bill_eur": eur(electricity_bill),
        "gas_bill_eur": eur(gas_bill),
        "total_bill_eur": eur(total),
    }


def compute() -> dict:
    c = CONSTANTS
    bnb_profiles = [bnb_profile(p, c) for p in BNB_PROFILES]
    city_profiles = [city_profile(p, c) for p in CITY_PROFILES]
    bnb_base = next(p for p in bnb_profiles if p["id"] == "base")
    city_base = next(p for p in city_profiles if p["id"] == "base")

    matrix = []
    for b in bnb_profiles:
        for city in city_profiles:
            delta = b["total_bill_eur"] - city["total_bill_eur"]
            matrix.append({
                "bnb_id": b["id"],
                "city_id": city["id"],
                "delta_eur": eur(delta),
                "delta_pct": pct(delta / city["total_bill_eur"]),
            })

    delta = bnb_base["total_bill_eur"] - city_base["total_bill_eur"]
    report_keys = {
        "headline_number": eur(delta),
        "bnb_base_total_bill_eur_year": bnb_base["total_bill_eur"],
        "city_base_total_bill_eur_year": city_base["total_bill_eur"],
        "bnb_vs_city_base_delta_eur_year": eur(delta),
        "bnb_vs_city_base_delta_pct": pct(delta / city_base["total_bill_eur"]),
        "bnb_base_total_kwh_year": bnb_base["total_kwh"],
        "city_base_electricity_kwh_year": city_base["electricity_kwh"],
        "city_base_gas_smc_year": city_base["gas_smc"],
        "bnb_base_summer_bill_eur": bnb_base["summer_bill_eur"],
        "bnb_base_summer_kwh": bnb_base["summer_kwh"],
        "bnb_base_summer_share_pct": bnb_base["summer_share_pct"],
        "bnb_base_cooling_bill_eur": bnb_base["cooling_bill_eur"],
        "bnb_base_cooling_kwh": bnb_base["cooling_kwh"],
        "bnb_base_cooling_share_pct": bnb_base["cooling_share_pct"],
        "bnb_base_fixed_eur_year": c["electricity_fixed_eur_year"],
        "bnb_base_fixed_share_pct": bnb_base["fixed_share_pct"],
        "bnb_base_eur_per_occupied_night": bnb_base["eur_per_occupied_night"],
        "bnb_base_break_even_nights_at_100eur": bnb_base["break_even_nights_at_100eur"],
        "bnb_base_occupied_nights": bnb_base["occupied_nights"],
        "bnb_conservative_delta_vs_city_base_eur": eur(next(p for p in bnb_profiles if p["id"] == "conservative")["total_bill_eur"] - city_base["total_bill_eur"]),
        "bnb_high_use_delta_vs_city_base_eur": eur(next(p for p in bnb_profiles if p["id"] == "high_use")["total_bill_eur"] - city_base["total_bill_eur"]),
        "electricity_price_eur_kwh": c["electricity_price_eur_kwh"],
        "gas_price_eur_smc": c["gas_price_eur_smc"],
        "italy_cdd_2024": c["italy_cdd_2024"],
    }

    return {
        "topic": "bnb-mare-vs-casa-citta",
        "model": "bottom-up energy bill model: seaside BnB vs urban home, Angle A analyses 1-5",
        "sources": SOURCES,
        "constants": c,
        "bnb_profiles": bnb_profiles,
        "city_profiles": city_profiles,
        "scenario_matrix": matrix,
        "analyses": {
            "a1_delta_total_bill": {"computed": True, "value_eur": report_keys["bnb_vs_city_base_delta_eur_year"]},
            "a2_summer_weight": {"computed": True, "value_eur": report_keys["bnb_base_summer_bill_eur"], "share_pct": report_keys["bnb_base_summer_share_pct"]},
            "a3_cooling_extra": {"computed": True, "value_eur": report_keys["bnb_base_cooling_bill_eur"], "kwh": report_keys["bnb_base_cooling_kwh"]},
            "a4_fixed_costs": {"computed": True, "value_eur": report_keys["bnb_base_fixed_eur_year"], "share_pct": report_keys["bnb_base_fixed_share_pct"]},
            "a5_occupancy_break_even": {"computed": True, "eur_per_night": report_keys["bnb_base_eur_per_occupied_night"], "break_even_nights": report_keys["bnb_base_break_even_nights_at_100eur"]},
        },
        "method_notes": [
            "BnB profile is a transparent scenario, not a measured Airbnb listing dataset.",
            "Cooling uses CDD x envelope physics: k_tot * CDD * 24 / 1000 / SEER x behavior factor.",
            "Sensitivity matrix is mandatory because the strong claim depends on occupancy, cooling climate and city gas profile.",
        ],
        "report_keys": report_keys,
    }


def main() -> None:
    (HERE / "numbers.json").write_text(
        json.dumps(compute(), indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print("OK — numbers.json scritto")


if __name__ == "__main__":
    main()
