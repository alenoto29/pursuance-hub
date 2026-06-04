"""Stage 5 — build report-final.docx: deliverable pulito.

Apply feedback/draft2.md (season 15giu-15set=93gg already in numbers.json; fasce
2025 comparison; evening-F2 reframing of #10), add the fasce comparison chart,
REMOVE the appendix, final Italian proofread. Numbers ONLY from numbers.json.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOLS = HERE.parent / "tools"
sys.path.insert(0, str(TOOLS))
from docx_writer import build_report           # noqa: E402
from charts import render_chart                # noqa: E402

N = json.loads((HERE / "numbers.json").read_text(encoding="utf-8"))
A = json.loads((HERE / ".tmp" / "feeds" / "anchors.json").read_text(encoding="utf-8"))
S = {s["id"]: s for s in N["scenarios"]}
mono, tri, villa = S["mono"], S["tri"], S["villa"]
eff, g, c = N["efficiency_swap"], N["national_growth"], N["constants"]
nat, ctx, tou = N["national"], N["national_context"], N["tou"]
CH = HERE / "charts"


def eur(x):
    return f"{x:,.0f}".replace(",", ".")


# --- 4 branded charts (only computed numbers) ---
chart_cases = render_chart({
    "type": "bar", "title": "Quanto costa il condizionatore a stagione, per tipo di casa",
    "ylabel": "€ a stagione (15 giu - 15 set)", "xlabel": "",
    "series": [{"label": "€/stagione", "x": [mono["name"], tri["name"], villa["name"]],
                "y": [mono["season_eur"], tri["season_eur"], villa["season_eur"]]}],
    "source": "Stima papernest — bottom-up su tariffa ARERA 2026",
}, CH / "case_confronto.png", sidecar=True)

chart_degree = render_chart({
    "type": "line", "title": "Ogni grado in più si paga: costo extra del fresco per °C",
    "xlabel": "Gradi in più rispetto a un'estate normale (°C)", "ylabel": "€ extra a stagione",
    "series": [{"label": s["name"], "x": [1, 2, 3, 4, 5],
                "y": [s["degree_table_eur"][f"+{d}C"] for d in (1, 2, 3, 4, 5)]}
               for s in (mono, tri, villa)],
    "source": "Stima papernest — normalizzazione su gradi-giorno (Eurostat) x tariffa ARERA",
}, CH / "costo_grado.png", sidecar=True)

cdd = {int(k): v for k, v in A["cdd_italy"]["series"].items()}
years = [y for y in sorted(cdd) if y >= 2013]
chart_cdd = render_chart({
    "type": "line", "title": "L'Italia ha sempre più bisogno di fresco: gradi-giorno di raffrescamento",
    "xlabel": "Anno", "ylabel": "Gradi-giorno di raffrescamento (CDD)",
    "series": [{"label": "Italia", "x": years, "y": [cdd[y] for y in years]}],
    "source": "Eurostat nrg_chdd (CDD Italia, annuale)",
}, CH / "crescita_cdd.png", sidecar=True)

G25 = A["gme_fasce_2025"]
GME = A["gme_fasce"]
cats = ["Mag '25", "Giu '25", "Lug '25", "Ago '25", "Mag '26"]
m25 = [G25["maggio"], G25["giugno"], G25["luglio"], G25["agosto"]]
chart_fasce = render_chart({
    "type": "bar", "title": "L'energia per fascia oraria: la sera (F2) è sempre la più cara",
    "ylabel": "€/MWh", "xlabel": "",
    "series": [
        {"label": "F1 giorno (8-19)", "x": cats, "y": [m["f1"] for m in m25] + [GME["f1"]]},
        {"label": "F2 sera (19-23)", "x": cats, "y": [m["f2"] for m in m25] + [GME["f2"]]},
        {"label": "F3 notte", "x": cats, "y": [m["f3"] for m in m25] + [GME["f3"]]},
    ],
    "source": "GME — prezzo medio per fasce orarie",
}, CH / "fasce_confronto.png", sidecar=True)


model = {
    "title": f"Fino a {eur(villa['season_eur'])} € a stagione: quanto pesa davvero il condizionatore in bolletta",
    "subtitle": ("In una casa vecchia e non isolata il raffrescamento arriva a valere due terzi "
                 f"({villa['share_summer_bill_pct']:.0f}%) della bolletta elettrica estiva. E in dieci anni, "
                 "tra clima e diffusione, la domanda di fresco in Italia è più che triplicata."),
    "meta": {"data": "2026-06-01", "fonti": "ARERA · ISTAT · Eurostat · GME · ENEA", "tipo": "Report papernest"},
    "sections": [
        {"heading": "I numeri chiave", "level": 1, "bullets": [
            f"Raffrescare una villetta vecchia non isolata costa fino a {eur(villa['season_eur'])} € a "
            f"stagione (~{eur(villa['season_kwh'])} kWh, 15 giugno-15 settembre); un trilocale anni '90 "
            f"~{eur(tri['season_eur'])} €; un monolocale nuovo efficiente appena {eur(mono['season_eur'])} €.",
            f"Il condizionatore può pesare il {villa['share_summer_bill_pct']:.0f}% della bolletta elettrica "
            f"estiva nelle case peggiori ({tri['share_summer_bill_pct']:.0f}% in un trilocale tipo, "
            f"{mono['share_summer_bill_pct']:.0f}% in un monolocale efficiente).",
            f"Ogni grado in più d'estate vale da {mono['degree_table_eur']['+1C']:.0f} a "
            f"{villa['degree_table_eur']['+1C']:.0f} € a stagione; con cinque gradi in più si arriva a "
            f"{eur(villa['degree_table_eur']['+5C'])} € per una villetta vecchia.",
            f"Sostituire un vecchio split (EER ~2,6) con un A+++ (SEER 8,5) taglia il consumo del "
            f"{eff['tri']['pct_saved']:.0f}-{eff['villa']['pct_saved']:.0f}%: fino a "
            f"{eur(eff['villa']['eur_saved'])} € l'anno.",
            f"Spostare il condizionatore alla sera non conviene: la fascia serale F2 (19-23) è la più cara "
            f"dell'estate. Usarlo di sera invece che di giorno costa fino a "
            f"{eur(villa['tou_shift_to_evening_eur'])} € in più a stagione.",
            f"In Italia {nat['400']['ac_households_m']:.1f} milioni di famiglie hanno un condizionatore "
            f"(56%, quasi il doppio del 2013); la domanda potenziale di fresco è più che triplicata "
            f"(×{g['combined_multiplier']:.1f}) in dieci anni.",
            f"Stima papernest: {nat['300']['twh']:.1f}-{nat['500']['twh']:.1f} TWh per il fresco residenziale "
            f"ogni estate, {nat['300']['eur_bn']:.1f}-{nat['500']['eur_bn']:.1f} miliardi di € in bolletta "
            f"(il {ctx['ac_share_residential_pct_low']:.0f}-{ctx['ac_share_residential_pct_high']:.0f}% "
            "dell'elettricità delle case).",
        ]},
        {"heading": "Tre case, tre bollette diverse", "level": 1, "paragraphs": [
            "Quanto costa tenere il fresco non dipende dal caso: dipende da quanto è grande la casa, "
            "quanto è isolata e quanto è vecchio l'apparecchio. Lo abbiamo calcolato su tre famiglie tipo, "
            "su una stagione dal 15 giugno al 15 settembre.",
            f"Un monolocale nuovo da 40 m² con un climatizzatore A+++ consuma circa {eur(mono['season_kwh'])} "
            f"kWh: {eur(mono['season_eur'])} € in bolletta, meno del {mono['share_summer_bill_pct']:.0f}% "
            "della spesa elettrica estiva.",
            f"Un trilocale anni '90 da 90 m² sale a ~{eur(tri['season_kwh'])} kWh, cioè "
            f"{eur(tri['season_eur'])} € a stagione: quasi la metà ({tri['share_summer_bill_pct']:.0f}%) della "
            "bolletta elettrica estiva è solo condizionatore.",
            f"Una villetta vecchia non isolata da 140 m², con uno split datato, arriva a "
            f"~{eur(villa['season_kwh'])} kWh e {eur(villa['season_eur'])} € a stagione. Qui il fresco vale "
            f"{villa['share_summer_bill_pct']:.0f}% della bolletta estiva: è la voce che fa la differenza.",
        ], "charts": [str(chart_cases)]},
        {"heading": "Il prezzo di un grado in più", "level": 1, "paragraphs": [
            "Le estati italiane si scaldano, e ogni grado si sente in bolletta. Normalizzando il consumo sui "
            "gradi-giorno di raffrescamento, abbiamo stimato quanto pesa un'estate più calda, casa per casa.",
            "Il costo cresce con i gradi e con il tipo di abitazione. Ecco l'extra cumulato sulla stagione:",
        ], "bullets": [
            f"Monolocale nuovo: +1°C = {mono['degree_table_eur']['+1C']:.0f} €, "
            f"+3°C = {mono['degree_table_eur']['+3C']:.0f} €, +5°C = {mono['degree_table_eur']['+5C']:.0f} €.",
            f"Trilocale anni '90: +1°C = {tri['degree_table_eur']['+1C']:.0f} €, "
            f"+3°C = {tri['degree_table_eur']['+3C']:.0f} €, +5°C = {tri['degree_table_eur']['+5C']:.0f} €.",
            f"Villetta vecchia: +1°C = {villa['degree_table_eur']['+1C']:.0f} €, "
            f"+3°C = {eur(villa['degree_table_eur']['+3C'])} €, +5°C = {eur(villa['degree_table_eur']['+5C'])} €.",
        ], "charts": [str(chart_degree)]},
        {"heading": "Spostare l'aria condizionata di sera? Non conviene più", "level": 1, "paragraphs": [
            "Per anni il consiglio è stato: usa gli elettrodomestici di sera, quando l'energia costa meno. "
            "Con il condizionatore, e con la rete di oggi, non è più vero.",
            f"La sera è diventata la fascia più cara. Nella fascia F2 (19-23) l'energia all'ingrosso ha "
            "battuto sia il giorno sia la notte in ogni mese dell'estate 2025 e a maggio 2026: è l'ora in cui "
            "il fotovoltaico smette di produrre ma la domanda resta alta.",
            f"Il condizionatore, che gira di giorno (fascia F1, 8-19), è già nella fascia più conveniente: a "
            f"maggio 2026 {GME['f1']:.0f} €/MWh contro i {GME['f2']:.0f} della sera. Spostarlo alla sera "
            f"aggiungerebbe da {mono['tou_shift_to_evening_eur']:.0f} a {villa['tou_shift_to_evening_eur']:.0f} "
            "€ a stagione.",
            f"Rispetto all'estate 2025 i prezzi sono saliti su tutte le fasce: a maggio "
            f"+{tou['yoy_maggio_pct']['f1']:.0f}% il giorno, +{tou['yoy_maggio_pct']['f2']:.0f}% la sera. "
            f"Ma la notte è cresciuta di più (+{tou['yoy_maggio_pct']['f3']:.0f}%): l'energia notturna non è "
            "più l'occasione di un tempo.",
        ], "charts": [str(chart_fasce)]},
        {"heading": "Un fenomeno nazionale, non un capriccio", "level": 1, "paragraphs": [
            f"Il condizionatore non è più un lusso: {nat['400']['ac_households_m']:.1f} milioni di famiglie "
            "italiane ne hanno uno (il 56%, contro meno di una su tre nel 2013). E il clima spinge: i "
            f"gradi-giorno di raffrescamento sono cresciuti del {(g['cdd_ratio']-1)*100:.0f}% in un decennio.",
            f"Più case con l'aria condizionata e più caldo da smaltire hanno più che triplicato "
            f"(×{g['combined_multiplier']:.1f}) la domanda potenziale di raffrescamento dal 2013 a oggi. "
            f"In bolletta, stimiamo che il fresco residenziale valga tra {nat['300']['twh']:.1f} e "
            f"{nat['500']['twh']:.1f} TWh a stagione: {nat['300']['eur_bn']:.1f}-{nat['500']['eur_bn']:.1f} "
            f"miliardi di euro all'anno per le famiglie, il "
            f"{ctx['ac_share_residential_pct_low']:.0f}-{ctx['ac_share_residential_pct_high']:.0f}% di tutta "
            "l'elettricità che consumano in casa.",
        ], "charts": [str(chart_cdd)]},
        {"heading": "Perché conta", "level": 1, "paragraphs": [
            "Il condizionatore è ormai il principale motore della bolletta estiva, e il suo peso cresce con il "
            "clima. Ma la stessa cifra dice due cose opposte: per chi ha una casa efficiente è una spesa "
            "marginale, per chi ha una casa vecchia è la voce dominante. La leva non è spegnerlo: è "
            "l'efficienza dell'apparecchio e dell'edificio.",
        ]},
        {"heading": "Riuso dei dati e contatti", "level": 1, "paragraphs": [
            "I dati e le stime di questo report sono riutilizzabili citando papernest come fonte. "
            "Per richieste, dettagli metodologici o interviste, contattare Teresa Monaco (papernest).",
        ]},
    ],
    "methodology": (
        "Metodo bottom-up (unit energy consumption): consumo stagionale [kWh] = potenza frigorifera × ore "
        f"equivalenti a pieno carico ÷ SEER; costo = kWh × {c['tariff_eur_kwh']} €/kWh (prezzo famiglia tipo "
        f"ARERA, 2026, imposte incluse). Stagione: {c['season_days']} giorni (15 giugno-15 settembre). Quota "
        "bolletta = spesa AC su spesa elettrica estiva, con consumo annuo famiglia tipo "
        f"{eur(N['national_context']['annual_consumption_kwh'][0])}-"
        f"{eur(N['national_context']['annual_consumption_kwh'][1])} kWh riproporzionato sulla stagione. Costo "
        f"del grado: normalizzazione sui gradi-giorno di raffrescamento (CDD), Eurostat nrg_chdd Italia "
        f"{c['season_cdd_2024']:.0f} (2024), andamento lineare. Fasce orarie: prezzi medi per fascia GME, "
        "mesi 2025 e maggio 2026 (componente energia). Efficienza: stesso fabbisogno termico, EER ~2,6 "
        "(vecchio fisso) vs SEER 8,5 (A+++) — confronto indicativo, EER puntuale vs SEER stagionale. Scala "
        f"nazionale: {nat['400']['ac_households_m']:.1f} mln di famiglie con AC = 26,3 mln (ISTAT) × 56% "
        "(ISTAT, Dotazioni energetiche delle famiglie 2024); consumo medio per il fresco assunto 300-500 kWh "
        "(range). Crescita 2013→2024: diffusione ISTAT × CDD Eurostat (medie triennali). Assunzioni di "
        f"scenario: duty cycle {c['duty_cycle']:.0%}, potenze e ore per persona. Fonti: ARERA, ISTAT, "
        "Eurostat, GME, ENEA — dati al 1 giugno 2026. I parametri di scenario sono assunzioni trasparenti, "
        "non dati misurati."
    ),
    # NO appendix — deliverable finale pulito
}

out = build_report(model, HERE / "report-final.docx")
print(f"charts: {chart_cases.name}, {chart_degree.name}, {chart_cdd.name}, {chart_fasce.name}")
print(f"OK -> {out}")
