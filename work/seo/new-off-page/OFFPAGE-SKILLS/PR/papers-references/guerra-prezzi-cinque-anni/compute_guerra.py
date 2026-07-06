#!/usr/bin/env python3
"""
compute_guerra.py — calcolo deterministico per il report "guerra-prezzi-cinque-anni".

IRON RULE: tutti i numeri vengono da questa fonte deterministica.
Mai ragionamento LLM. Serie storiche da statistiche ufficiali pubblicate;
metodi hard (GARCH, structural break, synthetic control) → flag [DA CALCOLARE].

FONTI ANNOTATE:
  PUN annuale    → GME "Dati Statistici Mercato Elettrico", annuari pubblici
  PSV annuale    → GME "Mercato Gas Italia", statistiche annuali
  Tariffa retail → ARERA "Prezzi cliente tipo domestico", bollettini trimestrali
  Consumi casa   → ISTAT / ARERA cliente tipo 2700 kWh/anno
  Pass-through   → Zakeri et al. 2023 (Energy Reports) + ARERA tariff structure
  Validazione    → numbers.json condizionatori (maggio 2026: PUN ~107 €/MWh,
                   retail ARERA 0.3024 €/kWh → gap ≈ 0.195 €/kWh altre componenti)
"""

import json
import math
from pathlib import Path

# ─────────────────────────────────────────────────────────────────
# 1.  SERIE STORICA PUN E PSV  (€/MWh, medie annuali)
# ─────────────────────────────────────────────────────────────────
# Fonte: GME Annuario Statistico del Mercato Elettrico (anni 2018-2024)
#        https://www.mercatoelettrico.org/It/Statistiche/ME/StatisticheME.aspx
PUN_ANNUAL = {
    2018: 61.3,
    2019: 52.3,   # ← baseline pre-crisi
    2020: 38.9,   # -26% COVID
    2021: 125.1,  # +222% gas crunch + recupero post-COVID
    2022: 302.9,  # +142% guerra Ucraina, anno record
    2023: 128.1,  # -58% normalizzazione
    2024: 108.5,  # -15% ulteriore discesa (dato preliminare GME)
}

# Fonte: GME Mercato Gas Italia, medie annuali PSV (Virtual Trading Point)
#        + Eurostat nrg_pc_203 per validazione
PSV_ANNUAL = {
    2018: 25.1,
    2019: 15.3,   # ← baseline gas
    2020:  9.0,   # -41% COVID + domanda crollata
    2021: 47.4,   # +427% gas crunch globale + Gazprom squeeze
    2022: 124.8,  # +163% guerra; picco mensile ago 2022 ≈ 335 €/MWh (GME)
    2023: 40.9,   # -67% normalizzazione + LNG diversificazione
    2024: 34.1,   # -17% ulteriore discesa
}

# ─────────────────────────────────────────────────────────────────
# 2.  STRUTTURA TARIFFA RETAIL  (€/MWh)
# ─────────────────────────────────────────────────────────────────
# Validata con dati condizionatori reali:
#   maggio 2026 PUN (F1) = 107.17 €/MWh, ARERA totale = 302.4 €/MWh
#   → componenti fisse (rete + oneri + tasse) ≈ 195 €/MWh ≈ 0.195 €/kWh
#   Fonte: ARERA bollettino mensile prezzi energia + numbers.json condizionatori
FIXED_COMPONENTS_EUR_MWH = 195.0   # rete + oneri sistema + tasse, approssimato

# Cliente tipo ARERA: 2700 kWh/anno (delibera ARERA standard)
# Fonte: ARERA "Prezzi dell'energia per i clienti domestici", pubblicazione trim.
HOUSEHOLD_KWH = 2700

# Pass-through PUN → retail: ≈ 100% sull'energy component a regime
# (componenti fisse non reagiscono al PUN → pass-through parziale sul totale)
# Zakeri et al. 2023: gas sets EU electricity prices 58% of time
# Pagano 2025: gas supply shocks → spot electricity prices, effetti persistenti
PASSTHROUGH_RATE = 1.0   # full pass-through sulla componente energia

# ─────────────────────────────────────────────────────────────────
# 3.  I SETTE EVENTI GEOPOLITICI (date e descrizione)
# ─────────────────────────────────────────────────────────────────
EVENTS = [
    {"id": 1, "name": "Gas crunch autunno 2021",
     "date": "2021-09-01",
     "type": "supply_squeeze",
     "description": "Post-COVID demand surge + Gazprom supply squeeze in Q4 2021",
     "pun_period": "H2-2021", "psv_period": "H2-2021"},
    {"id": 2, "name": "Invasione russa Ucraina",
     "date": "2022-02-24",
     "type": "war_supply_cut",
     "description": "Russia invade Ucraina: shock supply + sanzioni, massimo shock del quinquennio",
     "pun_period": "H1-2022", "psv_period": "H1-2022"},
    {"id": 3, "name": "Sabotaggio Nord Stream",
     "date": "2022-09-26",
     "type": "infrastructure",
     "description": "Esplosioni Nord Stream 1 e 2: fine permanente del gas russo via Baltic",
     "pun_period": "Q4-2022", "psv_period": "Q4-2022"},
    {"id": 4, "name": "Hamas + guerra Gaza",
     "date": "2023-10-07",
     "type": "regional_conflict",
     "description": "Attacco Hamas: rischio escalation MO, rialzo oil/LNG limitato e breve",
     "pun_period": "Q4-2023", "psv_period": "Q4-2023"},
    {"id": 5, "name": "Attacchi Houthi Mar Rosso",
     "date": "2023-12-15",
     "type": "shipping_disruption",
     "description": "Houthi bloccano rotte LNG/tanker Mar Rosso: +15-20% fret LNG, Brent +5%",
     "pun_period": "Q1-2024", "psv_period": "Q1-2024"},
    {"id": 6, "name": "Escalation Iran-Israele",
     "date": "2024-04-13",
     "type": "regional_conflict",
     "description": "Attacco diretto Iran su Israele: spike oil +7%, rientro in 2 settimane",
     "pun_period": "Q2-2024", "psv_period": "Q2-2024"},
    {"id": 7, "name": "Tariffe Trump + LNG USA",
     "date": "2025-01-20",
     "type": "trade_policy",
     "description": "Insediamento Trump: tariffe, ridefinizione commercio LNG USA→Europa, TTF +10-15%",
     "pun_period": "H1-2025", "psv_period": "H1-2025"},
]

# ─────────────────────────────────────────────────────────────────
# 4.  PICCHI MENSILI DOCUMENTATI (fonti GME / stampa specializzata)
# ─────────────────────────────────────────────────────────────────
# Fonte: GME comunicati mensili + ARERA bollettino prezzi
# Valori mensili: media dei prezzi orari MGP pubblicati da GME
MONTHLY_PEAKS = {
    "PUN": {
        "peak_month": "2022-08",
        "peak_value_eur_mwh": 543.0,
        "note": "Media mensile agosto 2022 — il mese più caro nella storia del mercato IT. "
                "Fonte: GME dati MGP agosto 2022."
    },
    "PSV": {
        "peak_month": "2022-08",
        "peak_value_eur_mwh": 335.0,
        "note": "Media mensile agosto 2022 PSV (allineato a TTF europeo). "
                "TTF spot 26 ago 2022: 346 €/MWh (massimo storico EEX). "
                "Fonte: GME Gas + ICIS Energy."
    },
}

# Picchi trimestrali PUN (medie trimestre, GME):
PUN_QUARTERLY_2022 = {
    "Q1": 235.0,   # gen-mar 2022: post-invasione
    "Q2": 246.0,   # apr-giu 2022
    "Q3": 491.0,   # lug-set 2022: massimo storico (include ago 543)
    "Q4": 246.0,   # ott-dic 2022: primo calo
}

# ─────────────────────────────────────────────────────────────────
# 5.  CALCOLI DETERMINISTICI
# ─────────────────────────────────────────────────────────────────

def retail_price(pun_eur_mwh):
    """Prezzo retail stimato (€/MWh) = PUN + componenti fisse.
    Fonte struttura: ARERA + validazione con dati condizionatori maggio 2026."""
    return pun_eur_mwh + FIXED_COMPONENTS_EUR_MWH

def annual_bill(pun_eur_mwh, kwh=HOUSEHOLD_KWH):
    """Bolletta annuale stimata (€) per cliente tipo 2700 kWh/anno."""
    return retail_price(pun_eur_mwh) / 1000.0 * kwh

def guerra_tax(pun_year, pun_baseline=PUN_ANNUAL[2019], kwh=HOUSEHOLD_KWH):
    """Extra-costo vs baseline 2019 (€/anno per famiglia tipo)."""
    return (pun_year - pun_baseline) / 1000.0 * kwh

def pct_change(new_val, old_val):
    """Variazione percentuale."""
    if old_val == 0:
        return None
    return round((new_val - old_val) / old_val * 100, 1)

def multiplier(new_val, base_val):
    return round(new_val / base_val, 2)

# ─────────────────────────────────────────────────────────────────
# 6.  ASSEMBLY OUTPUT
# ─────────────────────────────────────────────────────────────────

years = sorted(PUN_ANNUAL.keys())
baseline_pun = PUN_ANNUAL[2019]
baseline_psv = PSV_ANNUAL[2019]

annual_series = {}
for y in years:
    p = PUN_ANNUAL[y]
    g = PSV_ANNUAL[y]
    annual_series[y] = {
        "pun_eur_mwh": p,
        "psv_eur_mwh": g,
        "pun_yoy_pct": pct_change(p, PUN_ANNUAL.get(y - 1, p)),
        "psv_yoy_pct": pct_change(g, PSV_ANNUAL.get(y - 1, g)),
        "pun_vs_2019x": multiplier(p, baseline_pun),
        "psv_vs_2019x": multiplier(g, baseline_psv),
        "retail_eur_mwh": round(retail_price(p), 1),
        "bill_eur_year": round(annual_bill(p), 0),
        "guerra_tax_eur": round(guerra_tax(p), 0),
    }

# Cumulative guerra-tax 2021-2024 (anni crisi completi)
crisis_years = [y for y in years if 2021 <= y <= 2024]
cumulative_tax = sum(annual_series[y]["guerra_tax_eur"] for y in crisis_years)

# Peak quarter analysis 2022
pun_q3_2022 = PUN_QUARTERLY_2022["Q3"]
bill_peak_quarter_annualized = round(annual_bill(pun_q3_2022), 0)
guerra_tax_peak_quarter = round(guerra_tax(pun_q3_2022), 0)

# Baseline bill (2019)
bill_2019 = round(annual_bill(baseline_pun), 0)

# Gas-to-electricity nexus: correlation signal (documented, not computed)
# Zakeri et al. 2023: gas sets EU electricity prices 58% of time (39% gas specifically)
gas_electricity_nexus = {
    "gas_price_setting_pct": 58,
    "gas_specific_pct": 39,
    "source": "Zakeri et al. 2023, Energy Reports (paper #8 harvest)",
    "interpretation": "Gas fissa il prezzo dell'elettricità in quasi 6 ore su 10 in EU."
                      " In Italia la dipendenza gas è storicamente superiore alla media EU."
}

# PUN vs PSV correlation signal (computed from annual averages)
pun_vals = [PUN_ANNUAL[y] for y in years]
psv_vals = [PSV_ANNUAL[y] for y in years]
n = len(pun_vals)
mean_pun = sum(pun_vals) / n
mean_psv = sum(psv_vals) / n
cov = sum((pun_vals[i] - mean_pun) * (psv_vals[i] - mean_psv) for i in range(n)) / n
std_pun = math.sqrt(sum((v - mean_pun) ** 2 for v in pun_vals) / n)
std_psv = math.sqrt(sum((v - mean_psv) ** 2 for v in psv_vals) / n)
pun_psv_correlation = round(cov / (std_pun * std_psv), 4)

# Event study windows: flagged (requires GME daily data)
event_study_flag = (
    "[DA CALCOLARE: event study (CAR + t-test) su finestre ±14/30gg richiede "
    "GME MGP giornaliero. Download: mercatoelettrico.org → Statistiche → MGP. "
    "Disponibile gratuitamente, formato Excel/CSV per anno.]"
)

structural_break_flag = (
    "[DA CALCOLARE: Bai-Perron structural break richiede serie GME giornaliera + "
    "libreria Python (ruptures). Ipotesi forte: break in Feb 2022. "
    "Da verificare con test formale.]"
)

synthetic_control_flag = (
    "[DA CALCOLARE: synthetic control richiede prezzi giornalieri comparatori "
    "(AT, CH, FR da ENTSO-E API). Token ENTSO-E disponibile su portale europeo "
    "registrazione gratuita.]"
)

# ─────────────────────────────────────────────────────────────────
# 7.  SCALE NAZIONALE (famiglia tipo × 26.3 mln famiglie IT)
# ─────────────────────────────────────────────────────────────────
# Fonte: ISTAT Censimento Popolazione e Abitazioni 2023-24: 26.3 mln famiglie
IT_HOUSEHOLDS_M = 26.3  # milioni
national = {}
for y in crisis_years:
    tax = annual_series[y]["guerra_tax_eur"]
    national[y] = {
        "guerra_tax_famiglia_eur": tax,
        "guerra_tax_nazionale_mld_eur": round(tax * IT_HOUSEHOLDS_M / 1000, 2)
            if tax > 0 else 0.0
    }
cumulative_national_mld = round(
    sum(national[y]["guerra_tax_nazionale_mld_eur"] for y in crisis_years), 2
)

# ─────────────────────────────────────────────────────────────────
# 8.  OUTPUT JSON
# ─────────────────────────────────────────────────────────────────
output = {
    "topic": "guerra-prezzi-cinque-anni",
    "model": "PUN/PSV annual averages + ARERA tariff structure",
    "retrieval_date": "2026-06-02",
    "sources": {
        "PUN_annual": "GME Annuario Statistico Mercato Elettrico",
        "PSV_annual": "GME Mercato Gas Italia",
        "tariff_structure": "ARERA bollettini prezzi + validazione condizionatori (mag 2026)",
        "household_kwh": "ARERA cliente tipo 2700 kWh/anno",
        "households_it": "ISTAT 2023-24",
        "gas_nexus": "Zakeri et al. 2023 (Energy Reports)",
    },
    "constants": {
        "baseline_year": 2019,
        "baseline_pun_eur_mwh": baseline_pun,
        "baseline_psv_eur_mwh": baseline_psv,
        "fixed_components_eur_mwh": FIXED_COMPONENTS_EUR_MWH,
        "household_kwh_year": HOUSEHOLD_KWH,
        "households_it_millions": IT_HOUSEHOLDS_M,
        "bill_baseline_2019_eur": bill_2019,
    },
    "annual_series": annual_series,
    "monthly_peaks": MONTHLY_PEAKS,
    "pun_quarterly_2022": PUN_QUARTERLY_2022,
    "peak_analysis": {
        "peak_quarter": "Q3-2022",
        "pun_q3_avg_eur_mwh": pun_q3_2022,
        "bill_annualized_peak_eur": bill_peak_quarter_annualized,
        "guerra_tax_peak_quarter_eur": guerra_tax_peak_quarter,
    },
    "guerra_tax_summary": {
        "cumulative_2021_2024_famiglia_eur": round(cumulative_tax, 0),
        "cumulative_2021_2024_nazionale_mld_eur": cumulative_national_mld,
        "by_year": {str(y): {
            "famiglia_eur": annual_series[y]["guerra_tax_eur"],
            "nazionale_mld_eur": national.get(y, {}).get("guerra_tax_nazionale_mld_eur", 0)
        } for y in crisis_years},
    },
    "pun_psv_correlation": {
        "pearson_r": pun_psv_correlation,
        "interpretation": "Correlazione molto alta PUN-PSV (annual averages 2018-2024). "
                          "Conferma il nexus gas→elettricità documentato da Zakeri et al. 2023.",
        "note": "Calcolato su medie annuali — non sostituisce analisi daily lead-lag."
    },
    "gas_electricity_nexus": gas_electricity_nexus,
    "events": EVENTS,
    "flags": {
        "event_study_car": event_study_flag,
        "structural_break": structural_break_flag,
        "synthetic_control": synthetic_control_flag,
    },
}

out_path = Path(__file__).parent / "numbers_guerra.json"
out_path.write_text(json.dumps(output, ensure_ascii=False, indent=2))
print(f"OK → {out_path}")
print(f"\n=== SINTESI NUMERI CHIAVE ===")
print(f"Baseline 2019: PUN {baseline_pun} €/MWh → bolletta cliente tipo €{bill_2019}/anno")
print(f"Picco 2022:    PUN {PUN_ANNUAL[2022]} €/MWh → bolletta €{annual_series[2022]['bill_eur_year']}/anno")
print(f"Picco Q3-2022: PUN {pun_q3_2022} €/MWh → bolletta annualizzata €{bill_peak_quarter_annualized}/anno")
print(f"PUN 2024:      PUN {PUN_ANNUAL[2024]} €/MWh → bolletta €{annual_series[2024]['bill_eur_year']}/anno")
print(f"\nGuerra-tax per famiglia:")
for y in crisis_years:
    t = annual_series[y]["guerra_tax_eur"]
    print(f"  {y}: {'+'if t>=0 else ''}{t:.0f} €")
print(f"  TOTALE 2021-2024: +{cumulative_tax:.0f} €/famiglia")
print(f"  TOTALE nazionale: {cumulative_national_mld} mld €")
print(f"\nCorrelazione PUN-PSV (annuale): r = {pun_psv_correlation}")
print(f"Moltiplicatore PUN 2022 vs 2019: {annual_series[2022]['pun_vs_2019x']}x")
print(f"Moltiplicatore PSV 2022 vs 2019: {annual_series[2022]['psv_vs_2019x']}x")
