"""Export del modello di analisi in forma LEGGIBILE:
  - modello_analisi.md   : modello in italiano, formula a parole + esempio svolto
  - modello_analisi.csv  : stesso, machine-readable
  - dati_analisi.csv     : risultati calcolati in formato tidy (con dimensione zona)
  - charts/efficienza_confronto.png : grafico #8
MODELLO TERMOFISICO v2 (involucro + apporti solari). Numeri SOLO da numbers.json.
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOLS = HERE.parent / "tools"
sys.path.insert(0, str(TOOLS))
from charts import render_chart  # noqa: E402

N = json.loads((HERE / "numbers.json").read_text(encoding="utf-8"))
S = {s["id"]: s for s in N["scenarios"]}
mono, tri, villa = S["mono"], S["tri"], S["villa"]
eff, g, c, nat, ctx, tou = (N["efficiency_swap"], N["national_growth"], N["constants"],
                            N["national"], N["national_context"], N["tou"])
TARIFF, DAYS, TINT = c["tariff_eur_kwh"], c["season_days"], c["t_int_setpoint"]
IRR, QINT, BASE = c["irradiance_w_m2"], c["q_internal_w_m2"], c["summer_base_eur"]
ZONES = c["zones"]                                  # {calda:{label,t_ext}, temperata:{...}}
ZK = ["calda", "temperata"]
TCALDA, TTEMP = ZONES["calda"]["t_ext"], ZONES["temperata"]["t_ext"]


def e(x):  # intero, migliaia col punto
    return f"{x:,.0f}".replace(",", ".")


def d(x):  # decimale con virgola (2)
    return f"{x:.2f}".replace(".", ",")


def d1(x):  # decimale con virgola (1)
    return f"{x:.1f}".replace(".", ",")


# ---------- esempi svolti (villetta, zona calda = numeri più visibili) ----------
v = villa
vc = v["zones"]["calda"]
ex_motore = (
    f"Involucro: K_tot = {d1(v['k_cond'])} + {d1(v['k_inf'])} = **{d1(v['k_tot'])} W/K**. "
    f"In zona calda (esterno {TCALDA}°C, interno {TINT}°C) il salto è ΔT = {vc['delta_T']:.0f}°C → "
    f"dispersione involucro = {d1(v['k_tot'])} × {vc['delta_T']:.0f} = **{e(vc['power_envelope_w'])} W**. "
    f"Apporti gratuiti (sole {e(v['q_solar'])} W + interni {e(v['q_internal'])} W) = **{e(v['q_gain'])} W**. "
    f"Carico totale = **{e(vc['power_w'])} W**. Per {v['hours_day']} ore × {DAYS} giorni = "
    f"**{e(vc['thermal_kwh'])} kWh termici** da smaltire. Con un AC vecchio (SEER {d(v['seer'])}): "
    f"{e(vc['thermal_kwh'])} ÷ {d(v['seer'])} = **{e(vc['season_kwh'])} kWh elettrici** → costo "
    f"{e(vc['season_kwh'])} × {d(TARIFF)} € = **{e(vc['season_eur'])} €**."
)
ex1 = (
    f"In zona calda la villetta brucia {e(vc['season_kwh'])} kWh = **{e(vc['season_eur'])} €** a stagione. "
    f"Peso = {e(vc['season_eur'])} ÷ ({e(vc['season_eur'])} + {e(BASE)} di bolletta estiva senza AC) "
    f"= **{vc['share_summer_bill_pct']:.0f}%** della bolletta elettrica d'estate."
)
ex2 = (
    f"Un grado pesa solo sull'involucro (gli apporti solari non cambiano col termostato). "
    f"+1°C di ΔT = +{d1(v['k_tot'])} W → × {v['hours_day']} ore × {DAYS} giorni ÷ {d(v['seer'])} (SEER) "
    f"× {d(TARIFF)} € = **{d(v['eur_per_degree_season'])} €**. Quindi alzare il termostato di 3°C "
    f"(o un'estate 3°C più calda) = 3 × {d(v['eur_per_degree_season'])} = **{e(v['degree_table_eur']['+3C'])} €**."
)
evc = eff["villa"]["zones"]["calda"]
ex8 = (
    f"Stesso fresco da smaltire (zona calda) = {e(vc['thermal_kwh'])} kWh termici. "
    f"Vecchio (SEER {d(v['seer'])}): {e(vc['thermal_kwh'])} ÷ {d(v['seer'])} = {e(evc['kwh_old'])} kWh. "
    f"A+++ (SEER 8,5): {e(vc['thermal_kwh'])} ÷ 8,5 = {e(evc['kwh_new'])} kWh. "
    f"Risparmio = ({e(evc['kwh_old'])} − {e(evc['kwh_new'])}) × {d(TARIFF)} € = **{e(evc['eur_saved'])} €/anno** "
    f"(−{evc['pct_saved']:.0f}%)."
)
premio = tou["evening_premium_eur_kwh_2026"]
shift_villa = tou["per_scenario_shift_to_evening_eur"]["villa"]
ex10 = (
    f"La sera (fascia F2) costa {d(premio)} € in più per kWh ({tou['maggio2026']['f2']:.0f} − "
    f"{tou['maggio2026']['f1']:.0f} €/MWh). Spostare i {e(vc['season_kwh'])} kWh dell'AC (zona calda) "
    f"a quella fascia = {e(vc['season_kwh'])} × {d(premio)} € = **{e(shift_villa)} € in più** a stagione."
)
ex4 = (
    f"Famiglie con AC = 26,3 mln × 56% = **{d1(nat['400']['ac_households_m'])} mln**. "
    f"Energia = {d1(nat['400']['ac_households_m'])} mln × 400 kWh = **{d1(nat['400']['twh'])} TWh** "
    f"(spesa {d1(nat['400']['eur_bn'])} mld €). Crescita 10 anni = più diffusione "
    f"(×{d1(g['diffusion_ratio'])}) × più caldo (×{d1(g['cdd_ratio'])}) = **×{d1(g['combined_multiplier'])}**."
)

ANALISI = [
    {"blocco": "MOTORE", "id": 0, "nome": "Come calcoliamo il fresco (il motore termofisico)",
     "cosa": "Quanta energia termica deve smaltire il condizionatore in una stagione, casa per casa.",
     "formula": "Carico (W) = involucro + apporti. 1) Involucro = K_tot × ΔT, con "
                "K_tot = K_cond (conduzione: U medio × superficie disperdente) + K_inf "
                "(infiltrazioni: 0,34 × ricambi d'aria/h × volume) e ΔT = T_esterna − T_interna. "
                "2) Apporti gratuiti estivi = sole (vetrate × irraggiamento × fattore solare) + "
                "interni (4 W/m²). 3) kWh termici = carico × ore × giorni; kWh elettrici = termici ÷ SEER.",
     "esempio": ex_motore,
     "input": [("Trasmittanza U (W/m²K)", "1,30 villa / 0,90 tri / 0,30 mono", "fisica tecnica / classi energetiche"),
               ("Ricambi d'aria (vol/h)", "0,8 / 0,6 / 0,4", "UNI 10339 / assunzione tenuta infissi"),
               ("Irraggiamento estivo vetrate", f"{IRR} W/m² (ore di funzionamento)", "assunzione (orientamento misto)"),
               ("Fattore solare effettivo", "0,55 / 0,45 / 0,30 (vetro × tende)", "assunzione (schermatura)"),
               ("Apporti interni", f"{QINT} W/m²", "standard residenziale"),
               ("0,34 Wh/(m³·K)", "capacità termica dell'aria", "costante fisica (UNI/ISO 13789)")],
     "risultato": "K_cond/K_inf/K_tot (W/K), apporti (W), kWh termici da smaltire per casa e zona."},
    {"blocco": "MODELLO", "id": 2, "nome": "Temperatura — quanto costa un grado in più",
     "cosa": "Quanto si aggiunge in bolletta per ogni grado di termostato in meno (o di estate più calda).",
     "formula": "Un grado agisce SOLO sull'involucro (gli apporti solari non dipendono dal ΔT). "
                "€/°C = K_tot × 1°C × ore × giorni ÷ SEER × prezzo luce. È identico per zona calda e "
                "temperata: dipende solo dall'involucro della casa, non da quanto fa caldo fuori.",
     "esempio": ex2,
     "input": [("K_tot della casa", "29,7 / 184,6 / 492,8 W/K", "calcolato (motore)"),
               ("Ore AC al giorno", "6 / 8 / 10", "assunzione intensità d'uso"),
               ("Giorni stagione", f"{DAYS} (15 giu-15 set)", "scelta"),
               ("Efficienza (SEER)", "8,5 / 3,2 / 2,6", "etichetta EU / ENEA"),
               ("Prezzo luce", f"{d(TARIFF)} €/kWh", "ARERA 2026")],
     "risultato": "€ extra per +1…+5 °C, cumulato sulla stagione (uguale nelle due zone)."},
    {"blocco": "MODELLO", "id": 8, "nome": "Efficienza — vecchio split vs A+++",
     "cosa": "Quanto si risparmia a parità di fresco cambiando un apparecchio vecchio con uno A+++.",
     "formula": "1) Consumo = fresco da smaltire (kWh termici, dal motore) ÷ efficienza (SEER). "
                "2) Risparmio = (consumo vecchio − consumo nuovo) × prezzo luce. Il taglio % dipende "
                "solo dal rapporto fra i SEER, quindi è uguale nelle due zone.",
     "esempio": ex8,
     "input": [("Fresco da smaltire", "kWh termici per casa e zona", "calcolato (motore)"),
               ("Efficienza vecchio (SEER)", "2,6 villetta / 3,2 trilocale", "etichetta EU / ENEA"),
               ("Efficienza A+++ (SEER)", "8,5", "etichetta EU / ENEA"),
               ("Prezzo luce", f"{d(TARIFF)} €/kWh", "ARERA 2026")],
     "risultato": "kWh prima/dopo, € risparmiati all'anno, % di consumo tagliato."},
    {"blocco": "MODELLO", "id": 10, "nome": "Fasce — conviene spostare l'AC di sera?",
     "cosa": "Se accendere il condizionatore di sera invece che di giorno fa risparmiare (oggi no).",
     "formula": "1) Premio sera = prezzo fascia sera (F2) − prezzo fascia giorno (F1). "
                "2) Costo dello spostamento = consumo AC (kWh) × premio sera.",
     "esempio": ex10,
     "input": [("Prezzo per fascia F1/F2/F3", "GME, €/MWh", "GME (mag 2025-mag 2026)"),
               ("Consumo AC per casa", "vedi #1 (zona calda)", "calcolato")],
     "risultato": "premio sera (€/kWh), € in più a stagione se si sposta, confronto con estate 2025."},
    {"blocco": "ANGOLO", "id": 1, "nome": "Peso in bolletta (la singola famiglia)",
     "cosa": "Quanto costa il condizionatore in una stagione, e che fetta è della bolletta estiva.",
     "formula": "1) Consumo e costo dal motore termofisico (involucro + apporti, ÷ SEER × prezzo). "
                "2) Peso = costo AC ÷ (costo AC + bolletta estiva senza AC). Calcolato per le due zone.",
     "esempio": ex1,
     "input": [("Involucro + apporti per casa", "vedi #0 (motore)", "calcolato"),
               ("Zona climatica (T esterna)", f"calda {TCALDA}°C / temperata {TTEMP}°C", "assunzione (giornata estiva tipo)"),
               ("Setpoint interno", f"{TINT}°C", "comfort raccomandato"),
               ("Bolletta estiva senza AC", f"≈ {e(BASE)} €", "ARERA/famiglia tipo × frazione stagione"),
               ("Prezzo luce", f"{d(TARIFF)} €/kWh", "ARERA 2026")],
     "risultato": "kWh/stagione, €/stagione, % della bolletta elettrica estiva, per zona."},
    {"blocco": "ANGOLO", "id": 4, "nome": "Scala nazionale + crescita in 10 anni",
     "cosa": "Quanta elettricità (e spesa) il raffrescamento vale in tutta Italia, e quanto è cresciuto.",
     "formula": "1) Famiglie con AC = famiglie italiane × % che ha l'AC. "
                "2) Energia = famiglie con AC × consumo medio per famiglia. "
                "3) Crescita = (più diffusione: oggi/2013) × (più caldo: CDD oggi/2013).",
     "esempio": ex4,
     "input": [("Famiglie italiane", "26,3 mln", "ISTAT 2023-24"),
               ("% con AC (diffusione)", "56% (2024), 29,4% (2013)", "ISTAT Dotazioni energetiche 2024"),
               ("Consumo medio per il fresco", "300-500 kWh (range assunto)", "assunzione"),
               ("Gradi-giorno (CDD)", "medie 2013-15 vs 2022-24", "Eurostat")],
     "risultato": "milioni di famiglie con AC, TWh, mld €, ×crescita, % su elettrico di casa."},
]

# ---------- modello_analisi.md ----------
md = []
md.append("# Modello di analisi — Consumo condizionatori\n")
md.append("> Come si arriva a ogni numero, passo per passo. Tutti i numeri sono calcolati da uno script "
          "deterministico (mai stimati a mente). **Modello termofisico**: il condizionatore smaltisce il "
          "calore che entra dall'involucro (conduzione + infiltrazioni, dipende dal ΔT) più gli apporti "
          "gratuiti estivi (sole + interni, dominanti d'estate). È lo stesso schema del foglio di calcolo "
          "riscaldamento papernest, qui applicato al fresco. Costanti comuni: prezzo luce "
          f"**{d(TARIFF)} €/kWh** (ARERA 2026) · stagione **{DAYS} giorni** (15 giu-15 set) · setpoint interno "
          f"**{TINT}°C** · due zone (calda {TCALDA}°C / temperata {TTEMP}°C) · bolletta estiva senza AC "
          f"≈ **{e(BASE)} €**.\n")
for blocco, titolo in (("MOTORE", "Il motore termofisico"),
                       ("MODELLO", "Le 3 analisi del modello"),
                       ("ANGOLO", "Gli angoli (contesto)")):
    md.append(f"\n## {titolo}\n")
    for a in [x for x in ANALISI if x["blocco"] == blocco]:
        tag = "" if a["id"] == 0 else f"#{a['id']} — "
        md.append(f"\n### {tag}{a['nome']}\n")
        md.append(f"**Cosa misura:** {a['cosa']}\n")
        md.append(f"\n**Come si calcola:** {a['formula']}\n")
        lab = "scala Italia" if a["id"] == 4 else "villetta vecchia, zona calda"
        md.append(f"\n**Esempio concreto ({lab}):** {a['esempio']}\n")
        md.append("\n**Input e valori:**\n")
        md.append("\n| Cosa | Valore | Fonte |\n|---|---|---|")
        for nm, val, src in a["input"]:
            md.append(f"\n| {nm} | {val} | {src} |")
        md.append(f"\n\n**Cosa restituisce:** {a['risultato']}\n")

# tabelle dei risultati (i numeri calcolati)
md.append("\n## Tabelle dei risultati\n")

md.append("\n### #0 Involucro + apporti (il motore)\n")
md.append("\n| Casa | K_cond | K_inf | K_tot (W/K) | Q sole | Q interni | Q apporti (W) |\n|---|---|---|---|---|---|---|")
for s in (mono, tri, villa):
    md.append(f"\n| {s['name']} | {e(s['k_cond'])} | {e(s['k_inf'])} | **{e(s['k_tot'])}** | "
              f"{e(s['q_solar'])} | {e(s['q_internal'])} | **{e(s['q_gain'])}** |")

md.append("\n\n### #1 Peso in bolletta — Zona calda (Centro-Sud)\n")
md.append("\n| Casa | kWh/stagione | €/stagione | % bolletta estiva |\n|---|---|---|---|")
for s in (mono, tri, villa):
    z = s["zones"]["calda"]
    md.append(f"\n| {s['name']} | {e(z['season_kwh'])} | {e(z['season_eur'])} | {z['share_summer_bill_pct']:.0f}% |")
md.append("\n\n### #1 Peso in bolletta — Zona temperata (Nord)\n")
md.append("\n| Casa | kWh/stagione | €/stagione | % bolletta estiva |\n|---|---|---|---|")
for s in (mono, tri, villa):
    z = s["zones"]["temperata"]
    md.append(f"\n| {s['name']} | {e(z['season_kwh'])} | {e(z['season_eur'])} | {z['share_summer_bill_pct']:.0f}% |")

md.append("\n\n### #2 Temperatura — € extra per gradi in più (cumulato stagione, uguale nelle due zone)\n")
md.append("\n| Casa | +1°C | +2°C | +3°C | +4°C | +5°C |\n|---|---|---|---|---|---|")
for s in (mono, tri, villa):
    dt = s["degree_table_eur"]
    md.append(f"\n| {s['name']} | {e(dt['+1C'])} | {e(dt['+2C'])} | {e(dt['+3C'])} | {e(dt['+4C'])} | {e(dt['+5C'])} |")

md.append("\n\n### #8 Efficienza — vecchio vs A+++ (zona calda)\n")
md.append("\n| Casa | kWh vecchio | kWh A+++ | taglio | risparmio |\n|---|---|---|---|---|")
for k in ("tri", "villa"):
    x = eff[k]["zones"]["calda"]
    md.append(f"\n| {eff[k]['name']} | {e(x['kwh_old'])} | {e(x['kwh_new'])} | −{x['pct_saved']:.0f}% | {e(x['eur_saved'])} €/anno |")

md.append("\n\n### #10 Fasce — prezzo energia per fascia (€/MWh)\n")
md.append("\n| Periodo | F1 giorno | F2 sera | F3 notte |\n|---|---|---|---|")
md.append(f"\n| Estate 2025 (media) | {d(tou['summer2025_avg']['f1'])} | **{d(tou['summer2025_avg']['f2'])}** | {d(tou['summer2025_avg']['f3'])} |")
md.append(f"\n| Maggio 2026 | {d(tou['maggio2026']['f1'])} | **{d(tou['maggio2026']['f2'])}** | {d(tou['maggio2026']['f3'])} |")
md.append(f"\n| Variazione vs 2025 | +{tou['yoy_maggio_pct']['f1']:.0f}% | +{tou['yoy_maggio_pct']['f2']:.0f}% | **+{tou['yoy_maggio_pct']['f3']:.0f}%** |")
sh = tou["per_scenario_shift_to_evening_eur"]
md.append("\n\nCosto di spostare l'AC giorno → sera (zona calda): " +
          " · ".join(f"{s['name'].split()[0]} +{e(sh[s['id']])} €" for s in (mono, tri, villa)) + " a stagione.\n")

md.append("\n### #4 Scala nazionale\n")
md.append("\n| Voce | Valore |\n|---|---|")
md.append(f"\n| Famiglie con AC | {d1(nat['400']['ac_households_m'])} milioni (56% di 26,3 mln) |")
md.append(f"\n| Energia per il fresco | {d1(nat['300']['twh'])}-{d1(nat['500']['twh'])} TWh/stagione |")
md.append(f"\n| Spesa nazionale | {d1(nat['300']['eur_bn'])}-{d1(nat['500']['eur_bn'])} miliardi €/anno |")
md.append(f"\n| Crescita 2013→2024 | ×{d1(g['combined_multiplier'])} (+{g['pct_growth']:.0f}%) |")
md.append(f"\n| Quota su elettrico di casa | {ctx['ac_share_residential_pct_low']:.0f}-{ctx['ac_share_residential_pct_high']:.0f}% |")

md.append("\n\n## Fonti\nARERA (prezzi, consumo famiglia tipo) · ISTAT (famiglie, diffusione AC) · "
          "Eurostat nrg_chdd (gradi-giorno) · GME (prezzi per fascia) · ENEA / etichetta EU (efficienza SEER) · "
          "UNI/ISO 13789 e fisica tecnica (trasmittanze, ricambi d'aria, capacità termica dell'aria). "
          "Parametri d'involucro e apporti = assunzioni di scenario trasparenti. Dati al 2 giugno 2026.\n")
(HERE / "modello_analisi.md").write_text("".join(md), encoding="utf-8")

# ---------- modello_analisi.csv (leggibile) ----------
with (HERE / "modello_analisi.csv").open("w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(["blocco", "id", "analisi", "cosa_misura", "come_si_calcola",
                "esempio_villetta_zona_calda", "input_e_valori", "fonti", "cosa_restituisce"])
    for a in ANALISI:
        inp = " ; ".join(f"{nm}={val}" for nm, val, _ in a["input"])
        src = " ; ".join(sorted({s for _, _, s in a["input"]}))
        ex_plain = a["esempio"].replace("**", "")
        w.writerow([a["blocco"], a["id"], a["nome"], a["cosa"], a["formula"],
                    ex_plain, inp, src, a["risultato"]])

# ---------- dati_analisi.csv (tidy, con dimensione zona) ----------
rows = []
# #0 motore (involucro + apporti), zona "-"
for s in (mono, tri, villa):
    rows += [("#0 involucro", s["name"], "-", "K_cond", s["k_cond"], "W/K"),
             ("#0 involucro", s["name"], "-", "K_inf", s["k_inf"], "W/K"),
             ("#0 involucro", s["name"], "-", "K_tot", s["k_tot"], "W/K"),
             ("#0 involucro", s["name"], "-", "apporti solari", s["q_solar"], "W"),
             ("#0 involucro", s["name"], "-", "apporti interni", s["q_internal"], "W")]
# #1 peso bolletta, per zona
for s in (mono, tri, villa):
    for zk in ZK:
        z = s["zones"][zk]
        rows += [("#1 peso bolletta", s["name"], zk, "consumo stagione", z["season_kwh"], "kWh"),
                 ("#1 peso bolletta", s["name"], zk, "costo stagione", z["season_eur"], "EUR"),
                 ("#1 peso bolletta", s["name"], zk, "quota bolletta estiva", z["share_summer_bill_pct"], "%")]
# #2 costo grado, zona "-" (indipendente dalla zona)
for s in (mono, tri, villa):
    rows.append(("#2 costo grado", s["name"], "-", "costo per +1 grado", s["eur_per_degree_season"], "EUR"))
    for dt in (1, 2, 3, 4, 5):
        rows.append(("#2 costo grado", s["name"], "-", f"+{dt} gradi (cumulato stagione)",
                     s["degree_table_eur"][f"+{dt}C"], "EUR"))
# #8 efficienza, per zona
for k in ("tri", "villa"):
    for zk in ZK:
        x = eff[k]["zones"][zk]
        rows += [("#8 efficienza", eff[k]["name"], zk, "kWh vecchio", x["kwh_old"], "kWh"),
                 ("#8 efficienza", eff[k]["name"], zk, "kWh A+++", x["kwh_new"], "kWh"),
                 ("#8 efficienza", eff[k]["name"], zk, "risparmio", x["eur_saved"], "EUR/anno"),
                 ("#8 efficienza", eff[k]["name"], zk, "taglio consumo", x["pct_saved"], "%")]
# #10 fasce
for lbl, key in (("maggio 2025", "maggio2025"), ("estate 2025 (media)", "summer2025_avg"), ("maggio 2026", "maggio2026")):
    for b in ("f1", "f2", "f3"):
        rows.append(("#10 fasce", lbl, "-", f"{b.upper()} prezzo", tou[key][b], "EUR/MWh"))
for b in ("f1", "f2", "f3"):
    rows.append(("#10 fasce", "YoY maggio 25->26", "-", f"{b.upper()} variazione", tou["yoy_maggio_pct"][b], "%"))
for s in (mono, tri, villa):
    rows.append(("#10 fasce", s["name"], "calda", "costo spostamento giorno->sera",
                 tou["per_scenario_shift_to_evening_eur"][s["id"]], "EUR/stag"))
# #4 nazionale
for avg in ("300", "400", "500"):
    rows += [("#4 nazionale", f"kWh medio {avg}", "-", "energia per il fresco", nat[avg]["twh"], "TWh"),
             ("#4 nazionale", f"kWh medio {avg}", "-", "spesa nazionale", nat[avg]["eur_bn"], "EUR mld")]
rows += [("#4 nazionale", "Italia", "-", "famiglie con AC", nat["400"]["ac_households_m"], "milioni"),
         ("#4 nazionale", "Italia", "-", "crescita 2013->2024", g["pct_growth"], "%"),
         ("#4 nazionale", "Italia", "-", "moltiplicatore decennale", g["combined_multiplier"], "x"),
         ("#4 nazionale", "Italia", "-", "AC su elettrico residenziale (min)", ctx["ac_share_residential_pct_low"], "%"),
         ("#4 nazionale", "Italia", "-", "AC su elettrico residenziale (max)", ctx["ac_share_residential_pct_high"], "%")]
with (HERE / "dati_analisi.csv").open("w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(["analisi", "voce", "zona", "metrica", "valore", "unita"])
    w.writerows(rows)

# ---------- grafico #8 (zona calda) ----------
chart_eff = render_chart({
    "type": "bar", "title": "Stesso fresco, meno consumo: vecchio split vs A+++ (zona calda)",
    "ylabel": "kWh a stagione", "xlabel": "",
    "series": [{"label": "Apparecchio vecchio", "x": [eff["tri"]["name"], eff["villa"]["name"]],
                "y": [eff["tri"]["zones"]["calda"]["kwh_old"], eff["villa"]["zones"]["calda"]["kwh_old"]]},
               {"label": "A+++ (SEER 8,5)", "x": [eff["tri"]["name"], eff["villa"]["name"]],
                "y": [eff["tri"]["zones"]["calda"]["kwh_new"], eff["villa"]["zones"]["calda"]["kwh_new"]]}],
    "source": "Stima papernest — stesso fabbisogno termico, SEER da etichetta EU",
}, HERE / "charts" / "efficienza_confronto.png", sidecar=True)

print("OK -> modello_analisi.md + modello_analisi.csv + dati_analisi.csv (", len(rows), "righe ) +", chart_eff.name)
