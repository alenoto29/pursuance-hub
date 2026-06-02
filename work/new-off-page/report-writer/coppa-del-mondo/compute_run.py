"""Topic driver — coppa-del-mondo (Mondiali 2026), Angolo A.
   "Quanto costa guardare i Mondiali in bolletta" — modello appliance bottom-up.

IRON RULE: i numeri vengono da QUESTA aritmetica, mai da ragionamento LLM. Ogni input
e' o un ANCHOR sourced (.tmp/feeds/anchors.json, citato) o un'ASSUNZIONE-SCENARIO
trasparente (sotto, etichettata). Nessun risultato e' asserito: tutto e' P[W]xt[h] -> kWh -> EUR.

Decisioni lockate nel grill (vedi papers-references/coppa-del-mondo/brief.md, blocco grill):
  - Italia ASSENTE -> framing generico, niente scenario "con Italia".
  - Scenario visione: headline = 10 partite x 2,25h; range occasionale 5 / appassionato 25.
  - Analisi 3 = mappa fasce (direzione reale: F1 giorno piu' economica, F2 sera piu' cara,
    F3 notte intermedia). Fonte calendario: 69/104 kickoff 22:00-06:00 CEST -> 0 partite in F1.
  - Analisi 4 = co-consumo descrittivo "costo del comfort": solo-TV vs TV+AC, AC additivo
    solo se acceso. Finding: AC >> TV (~10x). Niente claim causale.
  - Headline = AC flip + totale nazionale EUR-milioni (NON il per-famiglia, troppo piccolo).

Analisi nel pick: 1 (costo TV/partita), 2 (costo torneo/famiglia), 3 (mappa fasce),
4 (costo del comfort AC), 10 (cross-country).
"""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ANCHORS = json.loads((HERE / ".tmp" / "feeds" / "anchors.json").read_text(encoding="utf-8"))

# ── SOURCED ANCHORS (ogni numero ha provenienza in anchors.json) ───────────────
TARIFF = ANCHORS["tariff_eur_kwh"]["value"]                 # 0,3024 EUR/kWh ARERA 2026
GME = ANCHORS["gme_fasce_2026"]
PUN_F1 = GME["f1"]; PUN_F2 = GME["f2"]; PUN_F3 = GME["f3"]   # EUR/MWh
H_F1, H_F2, H_F3 = GME["f1_hours"], GME["f2_hours"], GME["f3_hours"]
HOUSEHOLDS = ANCHORS["households_it"]["value"]              # 26,3M
TV_PEN = ANCHORS["tv_penetration"]["value"]                 # 0,96
AC_DIFF = ANCHORS["ac_diffusion"]["value"]                  # 0,56
EU = ANCHORS["eu_prices_2024h2"]
WC = ANCHORS["world_cup_2026"]
N_MATCHES = WC["matches_total"]                             # 104
N_NIGHT = WC["kickoff_2200_0600_cest_count"]               # 69 (kickoff 22:00-06:00 CEST -> F3)

FAMILIES_TV = HOUSEHOLDS * TV_PEN                           # ~25,25M

# ── ASSUNZIONI-SCENARIO (trasparenti — dichiarate qui, NON sourced) ────────────

# Durata visione per partita (grill-locked): gara 1,83h + ~25 min pre/post leggero
MATCH_H = 2.25

# Scenari spettatore (grill-locked, Italia assente): n. partite viste sul torneo
VIEWER_SCENARIOS = {"occasionale": 5, "tipo": 10, "appassionato": 25}

# Profili TV (ENEA etichette EU + spec produttori — assunzioni trasparenti, da champions)
TV_PROFILES = [
    {"id": "tv43_a",  "name": "TV 43\" LED classe A (efficiente 2024)",   "w": 38,
     "note": "ENEA 43\" LED classe A, range 35-42W"},
    {"id": "tv55_c",  "name": "TV 55\" LED classe C (media gamma)",        "w": 82,
     "note": "ENEA 55\" LED classe C, range 75-90W"},
    {"id": "tv65_f",  "name": "TV 65\" vecchia classe F + soundbar",       "w": 195,
     "note": "ENEA 65\" classe F 150-175W + soundbar 25-35W"},
]
# Mix realistico parco TV italiano (assunzione dichiarata, da champions)
TV_MIX = {"tv65_f": 0.20, "tv55_c": 0.45, "tv43_a": 0.35}
TV_TIPO_ID = "tv55_c"   # profilo rappresentativo per headline/nazionale

# Profili condizionatore: POTENZA ELETTRICA MEDIA assorbita mentre l'AC gira (kW).
# Assunzione trasparente derivata da potenza elettrica nominale EU energy-label / SEER:
# split inverter A+++ modula basso; fisso vecchio gira a pieno. NON il P_cooling (resa).
AC_PROFILES = [
    {"id": "ac_eff",  "name": "Split inverter A+++ (efficiente)", "kw": 0.50,
     "note": "resa ~2,5 kW / SEER 8,5, modulazione part-load -> ~0,5 kW elettrici medi"},
    {"id": "ac_tipo", "name": "Split medio (tipico parco IT)",     "kw": 0.80,
     "note": "resa ~2,6 kW / SEER ~4-5 -> ~0,8 kW elettrici medi"},
    {"id": "ac_old",  "name": "Climatizzatore fisso vecchio",      "kw": 1.10,
     "note": "resa ~2,5 kW / EER 2,6, gira a pieno carico -> ~1,1 kW elettrici"},
]
AC_TIPO_ID = "ac_tipo"

# Scenari di audience nazionale (assunzione dichiarata, Italia assente = audience contenuta).
# Range, non punto (stile condizionatori). HH che seguono il torneo (>= scenario "tipo").
NATIONAL_HH = [6_000_000, 8_000_000, 10_000_000]
NATIONAL_HH_CENTRAL = 8_000_000

# ── FUNZIONI (pura aritmetica) ─────────────────────────────────────────────────

def kwh(w_or_kw_is_w, h):
    """kWh = W/1000 x h."""
    return float(w_or_kw_is_w) / 1000.0 * float(h)

def kwh_kw(kw, h):
    """kWh = kW x h (per AC, gia' in kW)."""
    return float(kw) * float(h)

def eur(k, tariff):
    return float(k) * float(tariff)

def pct_gap(a, b):
    return (float(a) - float(b)) / abs(float(b)) * 100.0

def r(x, n=4):
    return round(float(x), n)

# Fasce retail: la tariffa flat ~ paga la PUN media (ore-pesata); chi ha la trioraria
# paga la PUN della fascia. Il delta passa ~1:1 alla componente energia. (resto bolletta
# = rete/oneri/imposte = fascia-indipendente). retail_fascia = flat + (PUN_fascia - PUN_avg)/1000.
PUN_AVG = (PUN_F1 * H_F1 + PUN_F2 * H_F2 + PUN_F3 * H_F3) / (H_F1 + H_F2 + H_F3)
RETAIL_F1 = TARIFF + (PUN_F1 - PUN_AVG) / 1000.0
RETAIL_F2 = TARIFF + (PUN_F2 - PUN_AVG) / 1000.0
RETAIL_F3 = TARIFF + (PUN_F3 - PUN_AVG) / 1000.0


def main():
    out = {
        "topic": "coppa-del-mondo",
        "model": "appliance bottom-up (W x h = kWh x tariffa) — Angolo A, Mondiali 2026",
        "constants": {
            "tariff_flat_eur_kwh": TARIFF,
            "pun_f1_f2_f3_eur_mwh": [PUN_F1, PUN_F2, PUN_F3],
            "pun_avg_hours_weighted_eur_mwh": r(PUN_AVG, 2),
            "retail_f1_eur_kwh": r(RETAIL_F1),
            "retail_f2_eur_kwh": r(RETAIL_F2),
            "retail_f3_eur_kwh": r(RETAIL_F3),
            "households_it_m": r(HOUSEHOLDS / 1e6, 1),
            "families_tv_m": r(FAMILIES_TV / 1e6, 2),
            "ac_diffusion": AC_DIFF,
            "match_h": MATCH_H,
            "viewer_scenarios": VIEWER_SCENARIOS,
            "tv_mix": TV_MIX,
            "national_hh": NATIONAL_HH,
            "wc_matches": N_MATCHES,
            "wc_night_matches_f3": N_NIGHT,
        },
    }

    # ── #1 — Costo TV per partita (per profilo, a flat + per fascia) ───────────
    a1 = []
    for tv in TV_PROFILES:
        k = kwh(tv["w"], MATCH_H)
        a1.append({
            "id": tv["id"], "name": tv["name"], "w": tv["w"], "note": tv["note"],
            "kwh_match": r(k),
            "eur_flat": r(eur(k, TARIFF)),
            "eur_f1": r(eur(k, RETAIL_F1)),
            "eur_f2": r(eur(k, RETAIL_F2)),
            "eur_f3": r(eur(k, RETAIL_F3)),
        })
    out["a1_tv_per_match"] = a1

    # ── #2 — Costo TV per torneo (per scenario x profilo) + headline (mix) ─────
    a2 = {"per_profile": {}, "headline": {}}
    for tv in TV_PROFILES:
        k_match = kwh(tv["w"], MATCH_H)
        rows = {}
        for sc, n in VIEWER_SCENARIOS.items():
            k = k_match * n
            rows[sc] = {"n_matches": n, "kwh": r(k), "eur_flat": r(eur(k, TARIFF))}
        a2["per_profile"][tv["id"]] = {"name": tv["name"], "scenarios": rows}
    # headline: spettatore "tipo" (10 partite) sul mix realistico del parco TV
    mix_kwh_match = sum(TV_MIX[tv["id"]] * kwh(tv["w"], MATCH_H) for tv in TV_PROFILES)
    for sc, n in VIEWER_SCENARIOS.items():
        k = mix_kwh_match * n
        a2["headline"][sc] = {"n_matches": n, "kwh_mix": r(k), "eur_flat": r(eur(k, TARIFF))}
    a2["mix_assumption"] = "20% 65\"F / 45% 55\"C / 35% 43\"A"
    out["a2_tv_per_tournament"] = a2

    # ── #3 — Mappa fasce orarie: dove cadono le 104 partite + costo per fascia ──
    n_f3 = N_NIGHT                 # 69 kickoff 22:00-06:00 CEST -> notte F3
    n_f2 = N_MATCHES - N_NIGHT     # 35 kickoff <22:00 (sera) -> F2 (la piu' cara)
    n_f1 = 0                       # earliest slot 18:00 CEST -> nessuna partita in F1 giorno
    tv_tipo = next(t for t in TV_PROFILES if t["id"] == TV_TIPO_ID)
    k_tipo = kwh(tv_tipo["w"], MATCH_H)
    a3 = {
        "wholesale_eur_mwh": {"F1": PUN_F1, "F2": PUN_F2, "F3": PUN_F3},
        "hours": {"F1": H_F1, "F2": H_F2, "F3": H_F3},
        "pun_avg_eur_mwh": r(PUN_AVG, 2),
        "retail_eur_kwh": {"F1": r(RETAIL_F1), "F2": r(RETAIL_F2), "F3": r(RETAIL_F3)},
        "match_distribution": {
            "F1_giorno": n_f1, "F2_sera": n_f2, "F3_notte": n_f3,
            "F1_pct": r(n_f1 / N_MATCHES * 100, 1),
            "F2_pct": r(n_f2 / N_MATCHES * 100, 1),
            "F3_pct": r(n_f3 / N_MATCHES * 100, 1),
        },
        # costo della stessa partita (TV tipo 55"C) in ciascuna fascia
        "eur_per_match_tipo": {
            "F1": r(eur(k_tipo, RETAIL_F1)),
            "F2": r(eur(k_tipo, RETAIL_F2)),
            "F3": r(eur(k_tipo, RETAIL_F3)),
        },
        # spread sera (F2) vs notte (F3): guardare alle 21 costa piu' che a mezzanotte
        "f2_vs_f3_pct_wholesale": r(pct_gap(PUN_F2, PUN_F3), 1),
        "f2_vs_f1_pct_wholesale": r(pct_gap(PUN_F2, PUN_F1), 1),
        "finding": "0 partite in F1 (giorno, la fascia piu' economica 2026); il fuso USA spinge tutto in F2 (sera, piu' cara) e F3 (notte).",
    }
    out["a3_fasce"] = a3

    # ── #4 — Costo del comfort: solo-TV vs TV+AC (co-consumo) ──────────────────
    # per partita: TV tipo vs ogni profilo AC; per torneo (scenario tipo, 10 partite)
    n_tipo = VIEWER_SCENARIOS["tipo"]
    tv_k_match = kwh(tv_tipo["w"], MATCH_H)
    a4 = {
        "tv_ref": {"id": tv_tipo["id"], "name": tv_tipo["name"], "w": tv_tipo["w"],
                   "kwh_match": r(tv_k_match), "eur_match_flat": r(eur(tv_k_match, TARIFF))},
        "per_ac_profile": {},
        "national": {},
    }
    for ac in AC_PROFILES:
        ac_k_match = kwh_kw(ac["kw"], MATCH_H)
        ratio = ac_k_match / tv_k_match
        # torneo (10 partite)
        tv_k_tour = tv_k_match * n_tipo
        ac_k_tour = ac_k_match * n_tipo
        a4["per_ac_profile"][ac["id"]] = {
            "name": ac["name"], "kw": ac["kw"], "note": ac["note"],
            "kwh_match_ac": r(ac_k_match), "eur_match_ac_flat": r(eur(ac_k_match, TARIFF)),
            "ac_vs_tv_ratio": r(ratio, 1),
            "tournament_tipo": {
                "n_matches": n_tipo,
                "tv_kwh": r(tv_k_tour), "tv_eur": r(eur(tv_k_tour, TARIFF)),
                "ac_kwh": r(ac_k_tour), "ac_eur": r(eur(ac_k_tour, TARIFF)),
                "tot_kwh": r(tv_k_tour + ac_k_tour), "tot_eur": r(eur(tv_k_tour + ac_k_tour, TARIFF)),
                "ac_share_pct": r(ac_k_tour / (tv_k_tour + ac_k_tour) * 100, 1),
            },
        }
    # nazionale (AC tipico): HH guardano x [TV tutti] + [AC solo chi ce l'ha: x AC_DIFF]
    ac_tipo = next(a for a in AC_PROFILES if a["id"] == AC_TIPO_ID)
    tv_k_tour = tv_k_match * n_tipo
    ac_k_tour = kwh_kw(ac_tipo["kw"], MATCH_H) * n_tipo
    for hh in NATIONAL_HH:
        tv_kwh = hh * tv_k_tour
        ac_kwh = hh * AC_DIFF * ac_k_tour       # solo il 56% che ha l'AC lo accende
        tv_eur = eur(tv_kwh, TARIFF)
        ac_eur = eur(ac_kwh, TARIFF)
        tot_eur = tv_eur + ac_eur
        a4["national"][str(hh)] = {
            "hh_m": r(hh / 1e6, 1),
            "tv_gwh": r(tv_kwh / 1e6, 3), "ac_gwh": r(ac_kwh / 1e6, 3),
            "tot_gwh": r((tv_kwh + ac_kwh) / 1e6, 3),
            "tv_eur_m": r(tv_eur / 1e6, 2), "ac_eur_m": r(ac_eur / 1e6, 2),
            "tot_eur_m": r(tot_eur / 1e6, 2),
            "ac_share_pct": r(ac_eur / tot_eur * 100, 1),
        }
    a4["national_assumption"] = (f"HH guardano torneo (scenario tipo, {n_tipo} partite x {MATCH_H}h); "
                                 f"AC acceso solo dal {AC_DIFF*100:.0f}% con AC (ISTAT); AC tipico {ac_tipo['kw']} kW")
    out["a4_comfort_ac"] = a4

    # ── #10 — Cross-country: stesso torneo (TV tipo + AC tipico) a prezzi EU ────
    tour_kwh_tvac = tv_k_match * n_tipo + kwh_kw(ac_tipo["kw"], MATCH_H) * n_tipo
    tour_kwh_tv = tv_k_match * n_tipo
    countries = ["Italia", "Spagna", "Francia", "Germania"]
    a10 = {"tournament_kwh_tv_only": r(tour_kwh_tv), "tournament_kwh_tv_ac": r(tour_kwh_tvac),
           "per_country": {}}
    for c in countries:
        p = EU[c]
        a10["per_country"][c] = {
            "price_eur_kwh": p,
            "eur_tv_only": r(eur(tour_kwh_tv, p), 2),
            "eur_tv_ac": r(eur(tour_kwh_tvac, p), 2),
            "vs_italia_pct": r(pct_gap(EU["Italia"], p), 1) if c != "Italia" else 0.0,
        }
    a10["it_vs_es_pct"] = r(pct_gap(EU["Italia"], EU["Spagna"]), 1)
    a10["note"] = "Italia paga di piu' e nemmeno gioca; Spagna qualificata paga meno per guardarne di piu'."
    out["a10_cross_country"] = a10

    # ── WRITE ──────────────────────────────────────────────────────────────────
    (HERE / "numbers.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")

    # ── ECHO ─────────────────────────────────────────────────────────────────
    print("=== COSTANTI (reali) ===")
    print(f"  flat {TARIFF} EUR/kWh | PUN F1/F2/F3 {PUN_F1}/{PUN_F2}/{PUN_F3} EUR/MWh | PUN avg {PUN_AVG:.2f}")
    print(f"  retail F1/F2/F3 {RETAIL_F1:.4f}/{RETAIL_F2:.4f}/{RETAIL_F3:.4f} EUR/kWh")
    print(f"  famiglie {HOUSEHOLDS/1e6:.1f}M | TV {FAMILIES_TV/1e6:.2f}M | AC diff {AC_DIFF}")

    print("\n=== #1 COSTO TV / PARTITA (2,25h) ===")
    for t in a1:
        print(f"  {t['name']:40} {t['w']:3d}W  {t['kwh_match']:.3f} kWh  EUR{t['eur_flat']:.3f} flat  (F2 EUR{t['eur_f2']:.3f} / F3 EUR{t['eur_f3']:.3f})")

    print("\n=== #2 COSTO TORNEO / FAMIGLIA (headline mix) ===")
    for sc, d in a2["headline"].items():
        print(f"  {sc:13} {d['n_matches']:2d} partite  {d['kwh_mix']:.3f} kWh  EUR{d['eur_flat']:.3f}")

    print("\n=== #3 MAPPA FASCE (104 partite) ===")
    md = a3["match_distribution"]
    print(f"  F1 giorno: {md['F1_giorno']} ({md['F1_pct']}%)  F2 sera: {md['F2_sera']} ({md['F2_pct']}%)  F3 notte: {md['F3_notte']} ({md['F3_pct']}%)")
    print(f"  retail F1/F2/F3 = {a3['retail_eur_kwh']}  | F2 vs F3 wholesale +{a3['f2_vs_f3_pct_wholesale']}%")
    print(f"  -> {a3['finding']}")

    print("\n=== #4 COSTO DEL COMFORT (TV+AC, torneo 10 partite) ===")
    for ac_id, d in a4["per_ac_profile"].items():
        tt = d["tournament_tipo"]
        print(f"  {d['name']:32} {d['kw']}kW  AC/TV x{d['ac_vs_tv_ratio']}  | torneo TV EUR{tt['tv_eur']:.2f} + AC EUR{tt['ac_eur']:.2f} = EUR{tt['tot_eur']:.2f} (AC {tt['ac_share_pct']}%)")
    print("  Nazionale (AC tipico):")
    for hh, d in a4["national"].items():
        print(f"    {d['hh_m']}M HH -> {d['tot_gwh']:.2f} GWh  EUR{d['tot_eur_m']:.1f}M  (AC EUR{d['ac_eur_m']:.1f}M = {d['ac_share_pct']}%)")

    print("\n=== #10 CROSS-COUNTRY (torneo TV+AC) ===")
    for c, d in a10["per_country"].items():
        print(f"  {c:10} {d['price_eur_kwh']:.3f} EUR/kWh  EUR{d['eur_tv_ac']:.2f} torneo  (vs IT {d['vs_italia_pct']:+.1f}%)")
    print(f"  Italia vs Spagna: +{a10['it_vs_es_pct']}%")

    print(f"\nOK -> {HERE / 'numbers.json'}")


if __name__ == "__main__":
    main()
