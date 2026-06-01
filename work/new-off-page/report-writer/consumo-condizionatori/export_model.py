"""Export the analysis model in a HUMAN-READABLE form:
  - modello_analisi.md   : plain-Italian model, formula in words + worked example
  - modello_analisi.csv  : same, machine-readable (readable formula + example columns)
  - dati_analisi.csv     : tidy long-format computed results (chartable)
  - charts/efficienza_confronto.png : the #8 chart
Numbers ONLY from numbers.json (no hand-typed results).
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
TARIFF, DAYS, DUTY, CDD = c["tariff_eur_kwh"], c["season_days"], c["duty_cycle"], c["season_cdd_2024"]
BASE = c["summer_base_eur"]


def e(x):  # euro/number with dot thousands
    return f"{x:,.0f}".replace(",", ".")


def d(x):  # decimal comma (2)
    return f"{x:.2f}".replace(".", ",")


def d1(x):  # decimal comma (1)
    return f"{x:.1f}".replace(".", ",")


# ---------- worked examples (intermediate steps from json) ----------
v = villa  # use the villetta as the running example (numbers most visible)
ex1 = (f"Potenza {d(v['p_cool_kw'])} kW × {v['hours_day']} ore × {DAYS} giorni × {d(DUTY)} (acceso a metà) "
       f"÷ {d(v['seer'])} (efficienza) = **{e(v['season_kwh'])} kWh**. "
       f"Costo = {e(v['season_kwh'])} kWh × {d(TARIFF)} € = **{e(v['season_eur'])} €**. "
       f"Peso = {e(v['season_eur'])} € ÷ ({e(v['season_eur'])} + {e(BASE)} di bolletta estiva senza AC) "
       f"= **{v['share_summer_bill_pct']:.0f}%**.")
eur_cdd_villa = v["eur_per_cdd"]
ex2 = (f"Costo di un grado-giorno = {e(v['season_kwh'])} kWh ÷ {e(CDD)} gradi-giorno × {d(TARIFF)} € "
       f"= **{d(eur_cdd_villa)} €**. Un grado in più per tutta la stagione = {DAYS} gradi-giorno in più. "
       f"Quindi +3 °C = {d(eur_cdd_villa)} € × {DAYS} × 3 = **{e(v['degree_table_eur']['+3C'])} €**.")
ev = eff["villa"]
ex8 = (f"Stesso fresco da produrre = {e(v['thermal_kwh'])} kWh termici. "
       f"Vecchio (efficienza {d(v['seer'])}): {e(v['thermal_kwh'])} ÷ {d(v['seer'])} = {e(ev['kwh_old'])} kWh. "
       f"A+++ (efficienza 8,5): {e(v['thermal_kwh'])} ÷ 8,5 = {e(ev['kwh_new'])} kWh. "
       f"Risparmio = ({e(ev['kwh_old'])} − {e(ev['kwh_new'])}) × {d(TARIFF)} € = **{e(ev['eur_saved'])} €/anno** "
       f"(−{ev['pct_saved']:.0f}%).")
premio = tou["evening_premium_eur_kwh_2026"]
ex10 = (f"La sera (fascia F2) costa {d(premio)} € in più per kWh ({tou['maggio2026']['f2']:.0f} − "
        f"{tou['maggio2026']['f1']:.0f} €/MWh). Spostare i {e(v['season_kwh'])} kWh dell'AC a quella fascia "
        f"= {e(v['season_kwh'])} × {d(premio)} € = **{e(v['tou_shift_to_evening_eur'])} € in più** a stagione.")
ex4 = (f"Famiglie con AC = 26,3 mln × 56% = **{d1(nat['400']['ac_households_m'])} mln**. "
       f"Energia = {d1(nat['400']['ac_households_m'])} mln × 400 kWh = **{d1(nat['400']['twh'])} TWh** "
       f"(spesa {d1(nat['400']['eur_bn'])} mld €). Crescita 10 anni = più diffusione "
       f"(×{d1(g['diffusion_ratio'])}) × più caldo (×{d1(g['cdd_ratio'])}) = **×{d1(g['combined_multiplier'])}**.")

ANALISI = [
    {"blocco": "MODELLO", "id": 2, "nome": "Temperatura — quanto costa un grado in più",
     "cosa": "Quanto si aggiunge in bolletta se l'estate è più calda, casa per casa.",
     "formula": "1) Costo di un grado-giorno = consumo stagione (kWh) ÷ gradi-giorno dell'anno × prezzo luce. "
                "2) Costo per +X°C = costo di un grado-giorno × giorni della stagione × X.",
     "esempio": ex2,
     "input": [("Consumo stagione per casa", "vedi #1", "calcolato"),
               ("Gradi-giorno Italia 2024 (CDD)", f"{e(CDD)}", "Eurostat nrg_chdd"),
               ("Giorni stagione", f"{DAYS} (15 giu-15 set)", "scelta"),
               ("Prezzo luce", f"{d(TARIFF)} €/kWh", "ARERA 2026")],
     "risultato": "€ extra per +1…+5 °C, cumulato sulla stagione (tabella sotto)."},
    {"blocco": "MODELLO", "id": 8, "nome": "Efficienza — vecchio split vs A+++",
     "cosa": "Quanto si risparmia a parità di fresco cambiando un apparecchio vecchio con uno A+++.",
     "formula": "1) Consumo = fresco da produrre (kWh termici) ÷ efficienza dell'apparecchio (SEER). "
                "2) Risparmio = (consumo vecchio − consumo nuovo) × prezzo luce.",
     "esempio": ex8,
     "input": [("Fresco da produrre per casa", "kWh termici", "calcolato"),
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
               ("Consumo AC per casa", "vedi #1", "calcolato")],
     "risultato": "premio sera (€/kWh), € in più a stagione se si sposta, confronto con estate 2025."},
    {"blocco": "ANGOLO", "id": 1, "nome": "Peso in bolletta (la singola famiglia)",
     "cosa": "Quanto consuma e costa il condizionatore in una stagione, e che fetta è della bolletta estiva.",
     "formula": "1) Consumo = potenza × ore al giorno × giorni × quota di accensione ÷ efficienza (SEER). "
                "2) Costo = consumo × prezzo luce. "
                "3) Peso = costo AC ÷ (costo AC + bolletta estiva senza AC).",
     "esempio": ex1,
     "input": [("Potenza / ore / efficienza", "per casa (mono/tri/villa)", "assunzioni scenario"),
               ("Quota di accensione (duty)", f"{d(DUTY)}", "assunzione"),
               ("Giorni stagione", f"{DAYS}", "scelta"),
               ("Consumo annuo famiglia", f"{e(ctx['annual_consumption_kwh'][0])}-{e(ctx['annual_consumption_kwh'][1])} kWh", "ARERA/famiglia tipo"),
               ("Prezzo luce", f"{d(TARIFF)} €/kWh", "ARERA 2026")],
     "risultato": "kWh/stagione, €/stagione, % della bolletta elettrica estiva."},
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
          "deterministico (mai stimati a mente). Costanti comuni: prezzo luce "
          f"**{d(TARIFF)} €/kWh** (ARERA 2026) · stagione **{DAYS} giorni** (15 giugno-15 settembre) · "
          f"bolletta estiva senza AC ≈ **{e(BASE)} €**.\n")
for blocco in ("MODELLO", "ANGOLO"):
    md.append(f"\n## {'Le 3 analisi del modello' if blocco == 'MODELLO' else 'Gli angoli (contesto)'}\n")
    for a in [x for x in ANALISI if x["blocco"] == blocco]:
        md.append(f"\n### #{a['id']} — {a['nome']}\n")
        md.append(f"**Cosa misura:** {a['cosa']}\n")
        md.append(f"\n**Come si calcola:** {a['formula']}\n")
        lab = "scala Italia" if a["id"] == 4 else "villetta vecchia"
        md.append(f"\n**Esempio concreto ({lab}):** {a['esempio']}\n")
        md.append("\n**Input e valori:**\n")
        md.append("\n| Cosa | Valore | Fonte |\n|---|---|---|")
        for nm, val, src in a["input"]:
            md.append(f"\n| {nm} | {val} | {src} |")
        md.append(f"\n\n**Cosa restituisce:** {a['risultato']}\n")

# result tables inline (the actual computed numbers)
md.append("\n## Tabelle dei risultati\n")
md.append("\n### #1 Peso in bolletta\n")
md.append("\n| Casa | kWh/stagione | €/stagione | % bolletta estiva |\n|---|---|---|---|")
for s in (mono, tri, villa):
    md.append(f"\n| {s['name']} | {e(s['season_kwh'])} | {e(s['season_eur'])} | {s['share_summer_bill_pct']:.0f}% |")
md.append("\n\n### #2 Temperatura — € extra per gradi in più (cumulato stagione)\n")
md.append("\n| Casa | +1°C | +2°C | +3°C | +4°C | +5°C |\n|---|---|---|---|---|---|")
for s in (mono, tri, villa):
    dt = s["degree_table_eur"]
    md.append(f"\n| {s['name']} | {e(dt['+1C'])} | {e(dt['+2C'])} | {e(dt['+3C'])} | {e(dt['+4C'])} | {e(dt['+5C'])} |")
md.append("\n\n### #8 Efficienza — vecchio vs A+++\n")
md.append("\n| Casa | kWh vecchio | kWh A+++ | taglio | risparmio |\n|---|---|---|---|---|")
for k in ("tri", "villa"):
    x = eff[k]
    md.append(f"\n| {x['name']} | {e(x['kwh_old'])} | {e(x['kwh_new'])} | −{x['pct_saved']:.0f}% | {e(x['eur_saved'])} €/anno |")
md.append("\n\n### #10 Fasce — prezzo energia per fascia (€/MWh)\n")
md.append("\n| Periodo | F1 giorno | F2 sera | F3 notte |\n|---|---|---|---|")
md.append(f"\n| Estate 2025 (media) | {d(tou['summer2025_avg']['f1'])} | **{d(tou['summer2025_avg']['f2'])}** | {d(tou['summer2025_avg']['f3'])} |")
md.append(f"\n| Maggio 2026 | {d(tou['maggio2026']['f1'])} | **{d(tou['maggio2026']['f2'])}** | {d(tou['maggio2026']['f3'])} |")
md.append(f"\n| Variazione vs 2025 | +{tou['yoy_maggio_pct']['f1']:.0f}% | +{tou['yoy_maggio_pct']['f2']:.0f}% | **+{tou['yoy_maggio_pct']['f3']:.0f}%** |")
md.append("\n\nCosto di spostare l'AC giorno → sera: " +
          " · ".join(f"{s['name'].split()[0]} +{e(s['tou_shift_to_evening_eur'])} €" for s in (mono, tri, villa)) + " a stagione.\n")
md.append("\n### #4 Scala nazionale\n")
md.append("\n| Voce | Valore |\n|---|---|")
md.append(f"\n| Famiglie con AC | {d1(nat['400']['ac_households_m'])} milioni (56% di 26,3 mln) |")
md.append(f"\n| Energia per il fresco | {d1(nat['300']['twh'])}-{d1(nat['500']['twh'])} TWh/stagione |")
md.append(f"\n| Spesa nazionale | {d1(nat['300']['eur_bn'])}-{d1(nat['500']['eur_bn'])} miliardi €/anno |")
md.append(f"\n| Crescita 2013→2024 | ×{d1(g['combined_multiplier'])} (+{g['pct_growth']:.0f}%) |")
md.append(f"\n| Quota su elettrico di casa | {ctx['ac_share_residential_pct_low']:.0f}-{ctx['ac_share_residential_pct_high']:.0f}% |")
md.append("\n\n## Fonti\nARERA (prezzi, consumo famiglia tipo) · ISTAT (famiglie, diffusione AC) · "
          "Eurostat nrg_chdd (gradi-giorno) · GME (prezzi per fascia) · ENEA / etichetta EU (efficienza SEER). "
          "Dati al 1 giugno 2026.\n")
(HERE / "modello_analisi.md").write_text("".join(md), encoding="utf-8")

# ---------- modello_analisi.csv (readable) ----------
with (HERE / "modello_analisi.csv").open("w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(["blocco", "id", "analisi", "cosa_misura", "come_si_calcola",
                "esempio_villetta", "input_e_valori", "fonti", "cosa_restituisce"])
    for a in ANALISI:
        inp = " ; ".join(f"{nm}={val}" for nm, val, _ in a["input"])
        src = " ; ".join(sorted({s for _, _, s in a["input"]}))
        ex_plain = a["esempio"].replace("**", "")
        w.writerow([a["blocco"], a["id"], a["nome"], a["cosa"], a["formula"],
                    ex_plain, inp, src, a["risultato"]])

# ---------- dati_analisi.csv (tidy results) ----------
rows = []
for s in (mono, tri, villa):
    rows += [("#1 peso bolletta", s["name"], "consumo stagione", s["season_kwh"], "kWh"),
             ("#1 peso bolletta", s["name"], "costo stagione", s["season_eur"], "EUR"),
             ("#1 peso bolletta", s["name"], "quota bolletta estiva", s["share_summer_bill_pct"], "%")]
for s in (mono, tri, villa):
    for dt in (1, 2, 3, 4, 5):
        rows.append(("#2 costo grado", s["name"], f"+{dt} gradi (cumulato stagione)", s["degree_table_eur"][f"+{dt}C"], "EUR"))
for k in ("tri", "villa"):
    x = eff[k]
    rows += [("#8 efficienza", x["name"], "kWh vecchio", x["kwh_old"], "kWh"),
             ("#8 efficienza", x["name"], "kWh A+++", x["kwh_new"], "kWh"),
             ("#8 efficienza", x["name"], "risparmio", x["eur_saved"], "EUR/anno"),
             ("#8 efficienza", x["name"], "taglio consumo", x["pct_saved"], "%")]
for lbl, key in (("maggio 2025", "maggio2025"), ("estate 2025 (media)", "summer2025_avg"), ("maggio 2026", "maggio2026")):
    for b in ("f1", "f2", "f3"):
        rows.append(("#10 fasce", lbl, f"{b.upper()} prezzo", tou[key][b], "EUR/MWh"))
for b in ("f1", "f2", "f3"):
    rows.append(("#10 fasce", "YoY maggio 25->26", f"{b.upper()} variazione", tou["yoy_maggio_pct"][b], "%"))
for s in (mono, tri, villa):
    rows.append(("#10 fasce", s["name"], "costo spostamento giorno->sera", s["tou_shift_to_evening_eur"], "EUR/stag"))
for avg in ("300", "400", "500"):
    rows += [("#4 nazionale", f"kWh medio {avg}", "energia per il fresco", nat[avg]["twh"], "TWh"),
             ("#4 nazionale", f"kWh medio {avg}", "spesa nazionale", nat[avg]["eur_bn"], "EUR mld")]
rows += [("#4 nazionale", "Italia", "famiglie con AC", nat["400"]["ac_households_m"], "milioni"),
         ("#4 nazionale", "Italia", "crescita 2013->2024", g["pct_growth"], "%"),
         ("#4 nazionale", "Italia", "moltiplicatore decennale", g["combined_multiplier"], "x"),
         ("#4 nazionale", "Italia", "AC su elettrico residenziale (min)", ctx["ac_share_residential_pct_low"], "%"),
         ("#4 nazionale", "Italia", "AC su elettrico residenziale (max)", ctx["ac_share_residential_pct_high"], "%")]
with (HERE / "dati_analisi.csv").open("w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(["analisi", "voce", "metrica", "valore", "unita"])
    w.writerows(rows)

# ---------- #8 chart ----------
chart_eff = render_chart({
    "type": "bar", "title": "Stesso fresco, meno consumo: vecchio split vs A+++",
    "ylabel": "kWh a stagione", "xlabel": "",
    "series": [{"label": "Apparecchio vecchio", "x": [eff["tri"]["name"], eff["villa"]["name"]],
                "y": [eff["tri"]["kwh_old"], eff["villa"]["kwh_old"]]},
               {"label": "A+++ (SEER 8,5)", "x": [eff["tri"]["name"], eff["villa"]["name"]],
                "y": [eff["tri"]["kwh_new"], eff["villa"]["kwh_new"]]}],
    "source": "Stima papernest — stesso fabbisogno termico, SEER da etichetta EU",
}, HERE / "charts" / "efficienza_confronto.png", sidecar=True)

print("OK -> modello_analisi.md + modello_analisi.csv + dati_analisi.csv (", len(rows), "righe ) +", chart_eff.name)
