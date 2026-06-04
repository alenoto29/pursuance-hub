"""Topic driver — finale-champions-league, Angolo A + Angolo B.

MODELLO APPLIANCE BOTTOM-UP: consumo elettrico per guardare la Champions League.
P [W] × t [h] → kWh → €. Nessun LLM stima numeri — aritmetica pura su input
con provenienza esplicita.

ANGOLO A: 3 profili telespettatore (TV 65" F / 55" C / 43" A) × partita, finale,
          stagione; impatto PUN F2 sera (finale sabato ore 21:00); scala nazionale.
ANGOLO B: 4 dispositivi laptop/tablet × stessa durata; comparazione con
          elettrodomestici di riferimento (lavatrice, asciugacapelli, ferro).

Provenienza input (ANCHORS sourced, ASSUMPTIONS etichettate come tali):
  tariff ARERA 2026       → 0,3024 €/kWh  (condizionatori numbers.json stessa fonte)
  GME PUN maggio 2026     → F1=107,17 F2=131,44 €/MWh (idem)
  ISTAT famiglie 2023-24  → 26,3 mln
  ISTAT ICT penetrazione TV → 96% famiglie (ISTAT ICT famiglie 2023)
  Auditel stime finale CL → 7,0 mln households (scenario conservativo senza IT in finale)
                             10,0 mln (scenario finale con squadra italiana)
  Eurostat nrg_pc_204     → prezzi EU approssimativi H2 2024 (IT/ES/DE/FR)
  Device wattage          → ENEA database etichette EU + specifiche produttori (assunzioni trasparenti)
  Durate visione          → assunzioni scenario trasparenti (dichiarate in metodologia)
"""
from __future__ import annotations

import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent

# ──────────────────────────────────────────────────────────────────────────────
# SOURCED ANCHORS (espliciti — ogni numero ha provenienza)
# ──────────────────────────────────────────────────────────────────────────────

TARIFF_FLAT = 0.3024          # €/kWh ARERA 2026, tariff monorario tutela
PUN_F1 = 107.17 / 1000.0      # €/kWh wholesale GME maggio 2026, fascia giorno (08-19 lun-ven)
PUN_F2 = 131.44 / 1000.0      # €/kWh wholesale GME maggio 2026, fascia sera (19-23 + sab + festivi diurno)
F2_RETAIL_PREMIUM = 0.0243    # €/kWh: premium retail F2 vs flat (da condizionatori numbers.json 2026-06-02)
TARIFF_F2 = TARIFF_FLAT + F2_RETAIL_PREMIUM  # biorario cliente F2 serata

HOUSEHOLDS_IT = 26.3e6        # ISTAT 2023-24 famiglie
TV_PENETRATION = 0.96         # ISTAT ICT famiglie 2023: ~96% ha almeno 1 TV
FAMILIES_TV = HOUSEHOLDS_IT * TV_PENETRATION  # 25,25 mln

# Stime Auditel (riferimento 2022-25, dati medi storici finali UCL):
FINAL_VIEWERS_NO_IT = 7.0e6   # HH guardano finale senza squadra italiana
FINAL_VIEWERS_WITH_IT = 10.0e6  # HH guardano finale con squadra italiana
SEASON_VIEWERS = 15.0e6       # HH guardano almeno 1 partita CL a stagione (stima)

# Eurostat nrg_pc_204 H2 2024, famiglie, band DB (1000-2500 kWh/anno), IVA incl. (approssimativo)
EU_PRICES = {
    "Italia":    0.302,
    "Spagna":    0.188,
    "Germania":  0.392,
    "Francia":   0.228,
}

# Elettrodomestici di riferimento per confronto (Angolo B — assunzioni ENEA/CEI)
REFERENCE_APPLIANCES = {
    "Lavatrice 60°C (ciclo medio, 0,9 kWh)":  0.90,   # kWh/ciclo
    "Asciugacapelli 2kW (1 sessione 15min)":  0.50,   # kWh/uso
    "Ferro da stiro 2,2kW (1h)":              2.20,   # kWh/h
    "LED 10W (1 ora)":                        0.01,   # kWh/h
}

# ──────────────────────────────────────────────────────────────────────────────
# ASSUNZIONI DI SCENARIO (trasparenti — dichiarate qui, non sourced)
# ──────────────────────────────────────────────────────────────────────────────

# Device wattage — ENEA database etichette EU + spec. produttori (assunzioni trasparenti)
# Angolo A: TV
TV_SCENARIOS = [
    {
        "id": "tv43_a",
        "name": "TV 43\" smart LED classe A (efficiente 2024)",
        "w": 38,
        "source_note": "ENEA prod. 43\" LED classe A EU 2021, range 35-42W",
    },
    {
        "id": "tv55_c",
        "name": "TV 55\" smart LED classe C (media gamma 2022)",
        "w": 82,
        "source_note": "ENEA prod. 55\" LED classe C, range 75-90W",
    },
    {
        "id": "tv65_f_soundbar",
        "name": "TV 65\" vecchia classe F + soundbar 30W",
        "w": 195,   # 165W TV + 30W soundbar
        "source_note": "ENEA prod. 65\" classe F (ex A+ pre-2021), range 150-175W + soundbar 25-35W",
    },
]

# Angolo B: laptop / tablet
DEVICE_SCENARIOS_B = [
    {
        "id": "tablet_10",
        "name": "Tablet 10\" (streaming, es. iPad / Samsung Tab)",
        "w": 6,
        "source_note": "Spec. Apple iPad / Samsung Tab: batteria ~30Wh, autonomia ~5h = 6W medi",
    },
    {
        "id": "laptop_ultra",
        "name": "Laptop ultrabook 13\" (es. MacBook Air M2)",
        "w": 18,
        "source_note": "Apple energy report MacBook Air M2: ~18W durante riproduzione video",
    },
    {
        "id": "laptop_std",
        "name": "Laptop standard 15\" (business / studenti)",
        "w": 35,
        "source_note": "Spec. generiche laptop Intel/AMD 15\", carico medio streaming: 30-40W",
    },
    {
        "id": "laptop_gaming",
        "name": "Laptop gaming 15\" in streaming (es. ASUS ROG, MSI)",
        "w": 110,
        "source_note": "Misurato in streaming: GPU attiva HW-decode + display 144Hz + fans = 90-130W; uso 110W",
    },
]

# Durate visione (assunzioni scenario)
MATCH_H = 110 / 60.0   # 90 min gara + 15 min HT + 5 min recupero medio = 1,83h
FULL_VIEWING_H = 3.0   # con pre-partita e post: 1h pre + 1,83 gara + 17 min post ≈ 3h
FINAL_VIEWING_H = 3.5  # finale: pre più lungo + eventuale tempo extra + premiazione

# Champions League stagione (punto di vista spettatore italiano)
SEASON_MATCHES = 8     # partite viste in media dallo spettatore italiano / stagione UCL
HARDCORE_MATCHES = 13  # tifoso che segue la squadra italiana fino alla finale

# ──────────────────────────────────────────────────────────────────────────────
# FUNZIONI DI CALCOLO (pura aritmetica)
# ──────────────────────────────────────────────────────────────────────────────

def kwh(w, h):
    """Consumo [kWh] = potenza [W] / 1000 × ore [h]."""
    return round(float(w) / 1000.0 * float(h), 4)

def eur(kwh_val, tariff):
    """Costo [€] = kWh × tariffa."""
    return round(float(kwh_val) * float(tariff), 4)

def pct_diff(a, b):
    """(a - b) / |b| × 100."""
    return round((float(a) - float(b)) / abs(float(b)) * 100.0, 1)

def device_match_analysis(device, viewing_h, tariff_flat, tariff_f2):
    """Singola partita/serata per un dispositivo a due tariffe."""
    k = kwh(device["w"], viewing_h)
    return {
        "kwh": k,
        "eur_flat": eur(k, tariff_flat),
        "eur_f2":   eur(k, tariff_f2),
        "eur_f2_premium": round(eur(k, tariff_f2) - eur(k, tariff_flat), 4),
    }

def season_analysis(per_match_kwh, n_matches, tariff_flat, tariff_f2):
    """Stagione = n_matches × per_match."""
    k = round(per_match_kwh * n_matches, 4)
    return {
        "kwh": k,
        "eur_flat": eur(k, tariff_flat),
        "eur_f2":   eur(k, tariff_f2),
        "matches": n_matches,
    }

def national_aggregate(households, per_hh_kwh, tariff):
    """Aggregato nazionale = HH × kWh/HH × tariffa."""
    total_kwh = float(households) * float(per_hh_kwh)
    return {
        "households_m": round(float(households) / 1e6, 1),
        "total_kwh": round(total_kwh, 0),
        "total_mwh": round(total_kwh / 1000.0, 1),
        "total_gwh": round(total_kwh / 1e6, 3),
        "total_eur": round(total_kwh * float(tariff), 0),
        "total_eur_k": round(total_kwh * float(tariff) / 1000.0, 1),
    }

def eu_comparison(kwh_val, eu_prices):
    """Costo dello stesso kWh in diversi paesi EU."""
    return {c: round(float(kwh_val) * p, 4) for c, p in eu_prices.items()}

def appliance_comparison(device_kwh_season, ref_appliances):
    """Equivalenze con elettrodomestici di riferimento."""
    out = {}
    for name, kwh_ref in ref_appliances.items():
        out[name] = round(float(device_kwh_season) / float(kwh_ref), 2)
    return out


# ──────────────────────────────────────────────────────────────────────────────
# MAIN
# ──────────────────────────────────────────────────────────────────────────────

def main():
    out = {
        "topic": "finale-champions-league",
        "model": "appliance bottom-up v1 (W x h = kWh x tariffa)",
        "constants": {
            "tariff_flat_eur_kwh":  TARIFF_FLAT,
            "tariff_f2_eur_kwh":    round(TARIFF_F2, 4),
            "f2_premium_eur_kwh":   F2_RETAIL_PREMIUM,
            "pun_f1_eur_kwh":       round(PUN_F1, 5),
            "pun_f2_eur_kwh":       round(PUN_F2, 5),
            "households_it_m":      round(HOUSEHOLDS_IT / 1e6, 1),
            "families_tv_m":        round(FAMILIES_TV / 1e6, 2),
            "final_viewers_no_it_m":   FINAL_VIEWERS_NO_IT / 1e6,
            "final_viewers_with_it_m": FINAL_VIEWERS_WITH_IT / 1e6,
            "season_viewers_m":     SEASON_VIEWERS / 1e6,
            "match_duration_h":     round(MATCH_H, 3),
            "full_viewing_h":       FULL_VIEWING_H,
            "final_viewing_h":      FINAL_VIEWING_H,
            "season_matches_avg":   SEASON_MATCHES,
            "season_matches_hardcore": HARDCORE_MATCHES,
        },
    }

    # ── ANGOLO A: profili TV ──────────────────────────────────────────────────
    angle_a = []
    for tv in TV_SCENARIOS:
        # per partita (full viewing 3h, pre+match+post)
        full = device_match_analysis(tv, FULL_VIEWING_H, TARIFF_FLAT, TARIFF_F2)
        # solo la gara (match ufficiale 110 min)
        match_only = device_match_analysis(tv, MATCH_H, TARIFF_FLAT, TARIFF_F2)
        # finale (3,5h)
        final = device_match_analysis(tv, FINAL_VIEWING_H, TARIFF_FLAT, TARIFF_F2)
        # stagione 8 partite (full viewing)
        season8 = season_analysis(full["kwh"], SEASON_MATCHES, TARIFF_FLAT, TARIFF_F2)
        # stagione hardcore 13 partite
        season13 = season_analysis(full["kwh"], HARDCORE_MATCHES, TARIFF_FLAT, TARIFF_F2)

        # confronto EU per la finale
        eu_finale = eu_comparison(final["kwh"], EU_PRICES)
        # delta IT vs ES sulla finale
        delta_it_es = pct_diff(eu_finale["Italia"], eu_finale["Spagna"])

        angle_a.append({
            "id":        tv["id"],
            "name":      tv["name"],
            "w":         tv["w"],
            "source_note": tv["source_note"],
            "match_only":  match_only,
            "full_viewing": full,
            "final":     final,
            "season_8":  season8,
            "season_13": season13,
            "eu_finale": eu_finale,
            "delta_it_es_pct": delta_it_es,
        })

    out["angle_a_tv"] = angle_a

    # ── ANGOLO A: PUN analysis (finale, tutti i profili) ─────────────────────
    # La finale è sabato sera 21:00 → fascia F2
    # Quanto costa il F2 premium per 7M / 10M HH sulla serata finale
    pun_analysis = {
        "pun_f2_eur_mwh":    131.44,
        "pun_f1_eur_mwh":    107.17,
        "f2_premium_eur_kwh": F2_RETAIL_PREMIUM,
        "f2_vs_f1_pct":      pct_diff(131.44, 107.17),
        "finale_fascia":     "F2 (sabato ore 21:00)",
        "per_profile": {},
        "national_f2_premium": {},
    }
    for tv in angle_a:
        k_finale = tv["final"]["kwh"]
        pun_analysis["per_profile"][tv["id"]] = {
            "kwh_finale": k_finale,
            "eur_flat": tv["final"]["eur_flat"],
            "eur_f2":   tv["final"]["eur_f2"],
            "premium_eur": tv["final"]["eur_f2_premium"],
            "premium_pct": pct_diff(tv["final"]["eur_f2"], tv["final"]["eur_flat"]),
        }
    # Aggregato nazionale F2 premium (vs flat) per 7M HH usando profilo tipo (55" C)
    tv_tipo = next(t for t in angle_a if t["id"] == "tv55_c")
    for label, hh in [("finale_no_it", FINAL_VIEWERS_NO_IT), ("finale_with_it", FINAL_VIEWERS_WITH_IT)]:
        kwh_finale_tipo = tv_tipo["final"]["kwh"]
        extra_eur = round(hh * kwh_finale_tipo * F2_RETAIL_PREMIUM, 0)
        pun_analysis["national_f2_premium"][label] = {
            "households_m": round(hh / 1e6, 1),
            "extra_eur_vs_flat": extra_eur,
            "extra_eur_k": round(extra_eur / 1000.0, 1),
        }
    out["pun_analysis"] = pun_analysis

    # ── ANGOLO A: scala nazionale ─────────────────────────────────────────────
    national = {}
    for label, hh in [("finale_no_it", FINAL_VIEWERS_NO_IT),
                      ("finale_with_it", FINAL_VIEWERS_WITH_IT),
                      ("season_all", SEASON_VIEWERS)]:
        national[label] = {}
        for tv in angle_a:
            if label == "season_all":
                k = tv["season_8"]["kwh"]
            else:
                k = tv["final"]["kwh"]
            agg = national_aggregate(hh, k, TARIFF_FLAT)
            national[label][tv["id"]] = agg

    # Mix realistico TV italiane (assunzione): 20% 65"F, 45% 55"C, 35% 43"A
    tv_mix = {"tv65_f_soundbar": 0.20, "tv55_c": 0.45, "tv43_a": 0.35}
    for label, hh in [("finale_no_it", FINAL_VIEWERS_NO_IT),
                      ("finale_with_it", FINAL_VIEWERS_WITH_IT),
                      ("season_all", SEASON_VIEWERS)]:
        mixed_kwh = 0.0
        for tv in angle_a:
            w = tv_mix.get(tv["id"], 0.0)
            k = tv["season_8"]["kwh"] if label == "season_all" else tv["final"]["kwh"]
            mixed_kwh += w * k
        agg_mix = national_aggregate(hh, mixed_kwh, TARIFF_FLAT)
        agg_mix["mix_assumption"] = "20% 65\"F+soundbar / 45% 55\"C / 35% 43\"A"
        national[label]["mix_realistico"] = agg_mix

    out["national"] = national

    # ── ANGOLO B: dispositivi laptop/tablet ───────────────────────────────────
    angle_b = []
    for dev in DEVICE_SCENARIOS_B:
        full    = device_match_analysis(dev, FULL_VIEWING_H, TARIFF_FLAT, TARIFF_F2)
        final   = device_match_analysis(dev, FINAL_VIEWING_H, TARIFF_FLAT, TARIFF_F2)
        season8 = season_analysis(full["kwh"], SEASON_MATCHES, TARIFF_FLAT, TARIFF_F2)
        season13= season_analysis(full["kwh"], HARDCORE_MATCHES, TARIFF_FLAT, TARIFF_F2)
        eu_fin  = eu_comparison(final["kwh"], EU_PRICES)

        # Equivalenze con elettrodomestici (stagione 8 partite)
        equiv = appliance_comparison(season8["kwh"], REFERENCE_APPLIANCES)

        angle_b.append({
            "id":         dev["id"],
            "name":       dev["name"],
            "w":          dev["w"],
            "source_note": dev["source_note"],
            "full_viewing": full,
            "final":      final,
            "season_8":   season8,
            "season_13":  season13,
            "eu_finale":  eu_fin,
            "appliance_equiv_season8": equiv,
        })

    out["angle_b_devices"] = angle_b

    # ── ANGOLO B: confronto gaming laptop vs smart TV 43"A ────────────────────
    gaming = next(d for d in angle_b if d["id"] == "laptop_gaming")
    tablet = next(d for d in angle_b if d["id"] == "tablet_10")
    tv_eff = next(t for t in angle_a if t["id"] == "tv43_a")

    out["angle_b_comparisons"] = {
        "gaming_vs_tv43a": {
            "gaming_kwh_season8":  gaming["season_8"]["kwh"],
            "tv43a_kwh_season8":   tv_eff["season_8"]["kwh"],
            "multiplier":          round(gaming["season_8"]["kwh"] / tv_eff["season_8"]["kwh"], 2),
            "delta_eur_season8":   round(gaming["season_8"]["eur_flat"] - tv_eff["season_8"]["eur_flat"], 4),
        },
        "gaming_vs_tablet": {
            "gaming_kwh_season8":  gaming["season_8"]["kwh"],
            "tablet_kwh_season8":  tablet["season_8"]["kwh"],
            "multiplier":          round(gaming["season_8"]["kwh"] / tablet["season_8"]["kwh"], 1),
            "delta_eur_season8":   round(gaming["season_8"]["eur_flat"] - tablet["season_8"]["eur_flat"], 4),
        },
        "national_switch_gaming_to_tablet": {
            # Se 1M italiani che guardano su gaming laptop passassero a tablet
            "households_m":        1.0,
            "delta_kwh_season":    round((gaming["season_8"]["kwh"] - tablet["season_8"]["kwh"]) * 1e6, 0),
            "delta_eur_season":    round((gaming["season_8"]["eur_flat"] - tablet["season_8"]["eur_flat"]) * 1e6, 0),
        },
    }

    # ── WRITE ─────────────────────────────────────────────────────────────────
    (HERE / "numbers.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    # ── ECHO LEGGIBILE ────────────────────────────────────────────────────────
    print("=== ANGOLO A — TV per partita (3h visione, tariff flat) ===")
    for tv in angle_a:
        s = tv["full_viewing"]
        print(f"  {tv['name']:45} {tv['w']:3d}W  {s['kwh']:.3f} kWh  €{s['eur_flat']:.3f}/partita  €{s['eur_f2']:.3f}/partita F2")

    print("\n=== ANGOLO A — TV per stagione (8 partite × 3h, flat) ===")
    for tv in angle_a:
        s = tv["season_8"]
        print(f"  {tv['name']:45} {s['kwh']:.3f} kWh/stagione  €{s['eur_flat']:.3f}/stagione")

    print("\n=== PUN F2 PREMIUM — finale sabato sera ===")
    print(f"  F2 premium retail: +{F2_RETAIL_PREMIUM} €/kWh ({pct_diff(TARIFF_F2, TARIFF_FLAT):.1f}% vs flat)")
    for prof_id, p in out["pun_analysis"]["per_profile"].items():
        print(f"  {prof_id}: flat €{p['eur_flat']:.3f} → F2 €{p['eur_f2']:.3f} (+€{p['premium_eur']:.4f}, +{p['premium_pct']:.1f}%)")
    nat_f2 = out["pun_analysis"]["national_f2_premium"]
    print(f"  Nazionale 7M HH (TV tipo): +€{nat_f2['finale_no_it']['extra_eur_vs_flat']:,.0f} extra vs flat")
    print(f"  Nazionale 10M HH (IT in finale): +€{nat_f2['finale_with_it']['extra_eur_vs_flat']:,.0f} extra vs flat")

    print("\n=== NAZIONALE — finale senza IT (7M HH, mix realistico) ===")
    mix_fin = out["national"]["finale_no_it"]["mix_realistico"]
    print(f"  {mix_fin['total_gwh']:.3f} GWh  €{mix_fin['total_eur_k']:.0f}k  ({mix_fin['mix_assumption']})")
    mix_s = out["national"]["season_all"]["mix_realistico"]
    print(f"  Stagione 15M HH: {mix_s['total_gwh']:.3f} GWh  €{mix_s['total_eur_k']:.0f}k")

    print("\n=== ANGOLO B — dispositivi (3h visione, flat) ===")
    for d in angle_b:
        s = d["full_viewing"]
        s8 = d["season_8"]
        print(f"  {d['name']:50} {d['w']:3d}W  {s['kwh']:.3f} kWh/match  €{s['eur_flat']:.4f}  stagione: {s8['kwh']:.3f} kWh €{s8['eur_flat']:.4f}")

    cmp = out["angle_b_comparisons"]
    print(f"\n=== ANGOLO B — confronto chiave ===")
    print(f"  Gaming vs TV 43\"A: ×{cmp['gaming_vs_tv43a']['multiplier']} consumo/stagione  delta €{cmp['gaming_vs_tv43a']['delta_eur_season8']:.4f}")
    print(f"  Gaming vs Tablet:  ×{cmp['gaming_vs_tablet']['multiplier']} consumo/stagione  delta €{cmp['gaming_vs_tablet']['delta_eur_season8']:.4f}")
    sw = cmp["national_switch_gaming_to_tablet"]
    print(f"  1M HH gaming→tablet: risparmio stagionale {sw['delta_kwh_season']:,.0f} kWh  €{sw['delta_eur_season']:,.0f}")

    print("\n=== ANGOLO B — equivalenze elettrodomestici (stagione 8 partite) ===")
    for d in angle_b:
        print(f"  {d['name']:50} stagione={d['season_8']['kwh']:.3f} kWh:")
        for app, n in d["appliance_equiv_season8"].items():
            print(f"      {n:5.1f}× '{app}'")

    print(f"\nOK → {HERE / 'numbers.json'}")


if __name__ == "__main__":
    main()
