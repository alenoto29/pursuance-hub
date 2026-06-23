"""Deep deterministic model for mondiali-calcio-energia.

Angle A, analyses 1, 3, 4, 5, 8.

Calculates and compares energy consumption, costs (EIA/ARERA), and CO2 footprints
for a single World Cup match in the USA vs a Serie A match in Italy.
"""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent

SOURCES = {
    "arera_electricity_q1_2026": {
        "name": "ARERA, Maggior Tutela electricity Q1 2026",
        "url": "https://www.arera.it/fileadmin/allegati/com_stampa/25/Aggiornamento_clienti_vulnerabili_Maggior_Tutela_elett_I_trim_2026.pdf",
        "used_for": "domestic electricity tariff reference (Italy)",
        "retrieved": "2026-06-23",
        "notes": "Typical household electricity price: 27.97 euro cents/kWh."
    },
    "arera_commercial_tariff": {
        "name": "ARERA microenterprise/non-domestic standard tariff",
        "url": "https://www.arera.it/",
        "used_for": "stadium operation electricity tariff in Italy",
        "retrieved": "2026-06-23",
        "notes": "Standard commercial microenterprise electricity price: 20.00 euro cents/kWh."
    },
    "eia_commercial_nj_2026": {
        "name": "U.S. Energy Information Administration (EIA), Commercial Electricity Prices",
        "url": "https://www.eia.gov/electricity/monthly/epm_table_grapher.php?t=epmt_5_6_a",
        "used_for": "stadium operation electricity tariff in the USA (New Jersey)",
        "retrieved": "2026-06-23",
        "notes": "USA NJ average commercial rate: 12.00 U.S. cents/kWh (converted directly to 0.12 €/kWh)."
    },
    "stadium_lighting_specs": {
        "name": "Musco Lighting LED Stadium Specs",
        "url": "https://www.musco.com/sports-lighting-solutions/",
        "used_for": "stadium field lighting power specifications",
        "retrieved": "2026-06-23",
        "notes": "Modern sports stadium LED lighting arrays consume between 500 kW and 600 kW at full capacity."
    },
    "epa_egrid_2026": {
        "name": "U.S. EPA eGRID emission factors",
        "url": "https://www.epa.gov/egrid",
        "used_for": "USA electricity mix carbon footprint factor",
        "retrieved": "2026-06-23",
        "notes": "Average grid emission factor in the USA: 0.370 kg CO2 / kWh."
    },
    "terna_emission_factor_2025": {
        "name": "Terna, Rapporto di Sostenibilità ed emissioni mix elettrico italiano",
        "url": "https://www.terna.it/",
        "used_for": "Italy electricity mix carbon footprint factor",
        "retrieved": "2026-06-23",
        "notes": "Average grid emission factor in Italy: 0.240 kg CO2 / kWh."
    }
}

CONSTANTS = {
    "italy_domestic_price_eur_kwh": 0.27,
    "italy_commercial_price_eur_kwh": 0.20,
    "usa_commercial_price_eur_kwh": 0.12,
    "family_annual_consumption_kwh": 2700,
    
    # Grid emissions (kg CO2 / kWh)
    "usa_grid_co2_factor": 0.37,
    "italy_grid_co2_factor": 0.24,
    
    # Runtimes in hours
    "match_duration_h": 1.5,
    "lighting_runtime_h": 3.0,
    "screens_runtime_h": 3.0,
    "hvac_runtime_h": 4.0,
    "aux_runtime_h": 3.0,
    
    # USA Stadium (Mondiale) loads in kW
    "usa_stadium_lighting_kw": 600,
    "usa_stadium_screens_kw": 200,
    "usa_stadium_hvac_kw": 3000,
    "usa_stadium_aux_kw": 400,
    
    # Italy Stadium (Serie A) loads in kW
    "italy_stadium_lighting_kw": 500,
    "italy_stadium_screens_kw": 50,
    "italy_stadium_hvac_kw": 100,  # no bowl cooling
    "italy_stadium_aux_kw": 200
}

def eur(v: float) -> float:
    return round(v, 2)

def pct(v: float) -> float:
    return round(v * 100, 1)

def compute() -> dict:
    c = CONSTANTS
    
    # USA match computations
    usa_lighting_kwh = c["usa_stadium_lighting_kw"] * c["lighting_runtime_h"]
    usa_screens_kwh = c["usa_stadium_screens_kw"] * c["screens_runtime_h"]
    usa_hvac_kwh = c["usa_stadium_hvac_kw"] * c["hvac_runtime_h"]
    usa_aux_kwh = c["usa_stadium_aux_kw"] * c["aux_runtime_h"]
    
    usa_total_kwh = usa_lighting_kwh + usa_screens_kwh + usa_hvac_kwh + usa_aux_kwh
    usa_total_eur = usa_total_kwh * c["usa_commercial_price_eur_kwh"]
    usa_total_it_eur = usa_total_kwh * c["italy_commercial_price_eur_kwh"]
    
    usa_lighting_eur = usa_lighting_kwh * c["italy_commercial_price_eur_kwh"]
    usa_screens_eur = usa_screens_kwh * c["italy_commercial_price_eur_kwh"]
    usa_hvac_eur = usa_hvac_kwh * c["italy_commercial_price_eur_kwh"]
    usa_aux_eur = usa_aux_kwh * c["italy_commercial_price_eur_kwh"]
    
    usa_co2_kg = usa_total_kwh * c["usa_grid_co2_factor"]
    
    # Italy match computations
    italy_lighting_kwh = c["italy_stadium_lighting_kw"] * c["lighting_runtime_h"]
    italy_screens_kwh = c["italy_stadium_screens_kw"] * c["screens_runtime_h"]
    italy_hvac_kwh = c["italy_stadium_hvac_kw"] * c["hvac_runtime_h"]
    italy_aux_kwh = c["italy_stadium_aux_kw"] * c["aux_runtime_h"]
    
    italy_total_kwh = italy_lighting_kwh + italy_screens_kwh + italy_hvac_kwh + italy_aux_kwh
    italy_total_eur = italy_total_kwh * c["italy_commercial_price_eur_kwh"]
    
    italy_lighting_eur = italy_lighting_kwh * c["italy_commercial_price_eur_kwh"]
    italy_screens_eur = italy_screens_kwh * c["italy_commercial_price_eur_kwh"]
    italy_hvac_eur = italy_hvac_kwh * c["italy_commercial_price_eur_kwh"]
    italy_aux_eur = italy_aux_kwh * c["italy_commercial_price_eur_kwh"]
    
    italy_co2_kg = italy_total_kwh * c["italy_grid_co2_factor"]
    
    # Comparisons
    usa_vs_italy_kwh_ratio = round(usa_total_kwh / italy_total_kwh, 2)
    usa_vs_italy_eur_ratio = round(usa_total_it_eur / italy_total_eur, 2)
    usa_vs_italy_co2_ratio = round(usa_co2_kg / italy_co2_kg, 2)
    
    # Family equivalencies
    usa_family_years = round(usa_total_kwh / c["family_annual_consumption_kwh"], 2)
    italy_family_years = round(italy_total_kwh / c["family_annual_consumption_kwh"], 2)
    
    report_keys = {
        "headline_number": int(usa_total_kwh),
        "usa_match_total_kwh": int(usa_total_kwh),
        "seriea_match_total_kwh": int(italy_total_kwh),
        "usa_vs_seriea_kwh_ratio": usa_vs_italy_kwh_ratio,
        
        "usa_match_total_eur": eur(usa_total_eur),
        "usa_match_total_it_eur": eur(usa_total_it_eur),
        "seriea_match_total_eur": eur(italy_total_eur),
        "usa_vs_seriea_eur_ratio": usa_vs_italy_eur_ratio,
        
        "usa_lighting_kwh": int(usa_lighting_kwh),
        "usa_lighting_eur": eur(usa_lighting_eur),
        "seriea_lighting_kwh": int(italy_lighting_kwh),
        "seriea_lighting_eur": eur(italy_lighting_eur),
        
        "usa_screens_kwh": int(usa_screens_kwh),
        "usa_screens_eur": eur(usa_screens_eur),
        "seriea_screens_kwh": int(italy_screens_kwh),
        "seriea_screens_eur": eur(italy_screens_eur),
        
        "usa_hvac_kwh": int(usa_hvac_kwh),
        "usa_hvac_eur": eur(usa_hvac_eur),
        "seriea_hvac_kwh": int(italy_hvac_kwh),
        "seriea_hvac_eur": eur(italy_hvac_eur),
        
        "usa_aux_kwh": int(usa_aux_kwh),
        "usa_aux_eur": eur(usa_aux_eur),
        "seriea_aux_kwh": int(italy_aux_kwh),
        "seriea_aux_eur": eur(italy_aux_eur),
        
        "family_annual_kwh": c["family_annual_consumption_kwh"],
        "usa_match_family_years": usa_family_years,
        "seriea_match_family_years": italy_family_years,
        
        "usa_match_co2_kg": eur(usa_co2_kg),
        "seriea_match_co2_kg": eur(italy_co2_kg),
        "usa_vs_seriea_co2_ratio": usa_vs_italy_co2_ratio
    }
    
    return {
        "topic": "mondiali-calcio-energia",
        "model": "stadium match energy consumption model: USA World Cup vs Italy Serie A, Angle A",
        "sources": SOURCES,
        "constants": c,
        "analyses": {
            "a1_field_lighting": {"computed": True, "usa_kwh": usa_lighting_kwh, "italy_kwh": italy_lighting_kwh},
            "a3_led_screens": {"computed": True, "usa_kwh": usa_screens_kwh, "italy_kwh": italy_screens_kwh},
            "a4_total_usa_match": {"computed": True, "kwh": usa_total_kwh, "eur_at_it_rate": usa_total_it_eur},
            "a5_total_seriea_match": {"computed": True, "kwh": italy_total_kwh, "eur": italy_total_eur},
            "a8_carbon_footprint": {"computed": True, "usa_co2_kg": usa_co2_kg, "italy_co2_kg": italy_co2_kg}
        },
        "method_notes": [
            "Bottom-up appliance calculations based on stadium components specs.",
            "Energy rates are official averages from ARERA and EIA.",
            "Emissions based on EPA eGRID and Terna grid factors."
        ],
        "report_keys": report_keys
    }

def main() -> None:
    (HERE / "numbers.json").write_text(
        json.dumps(compute(), indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print("OK — numbers.json scritto")

if __name__ == "__main__":
    main()
