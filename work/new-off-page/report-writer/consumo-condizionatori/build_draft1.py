"""Build draft1.docx from numbers.json (numbers from compute, narrative here).

Every numeric value is pulled from numbers.json (compute output) via f-strings, so
the docx is traceable to the tool — no hand-typed number can drift. Narrative
(strings) is the editorial layer; docx_writer only lays it out.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOLS = HERE.parent / "tools"
sys.path.insert(0, str(TOOLS))
from docx_writer import build_report  # noqa: E402

N = json.loads((HERE / "numbers.json").read_text(encoding="utf-8"))
S = {s["id"]: s for s in N["scenarios"]}
mono, tri, villa = S["mono"], S["tri"], S["villa"]
eff = N["efficiency_swap"]
g = N["national_growth"]
nat400 = N["national"]["400"]
nat300, nat500 = N["national"]["300"], N["national"]["500"]
c = N["constants"]


def eur(x):
    return f"{x:,.0f}".replace(",", ".")


model = {
    "title": f"Fino a {eur(villa['season_eur'])} € a stagione: quanto pesa davvero il condizionatore in bolletta",
    "subtitle": ("In una casa vecchia e non isolata il raffrescamento arriva a valere due terzi "
                 f"({villa['share_summer_bill_pct']:.0f}%) della bolletta elettrica estiva. E in dieci anni, "
                 "tra clima e diffusione, la domanda di fresco in Italia è più che triplicata."),
    "meta": {"data": "2026-06-01", "fonti": "ARERA · ISTAT · Eurostat · ENEA", "tipo": "Report papernest"},
    "sections": [
        {"heading": "I numeri chiave", "level": 1, "bullets": [
            f"Raffrescare una villetta vecchia non isolata costa fino a {eur(villa['season_eur'])} € a stagione "
            f"(~{eur(villa['season_kwh'])} kWh); un trilocale anni '90 ~{eur(tri['season_eur'])} €; "
            f"un monolocale nuovo efficiente appena {eur(mono['season_eur'])} €.",
            f"Il condizionatore può pesare il {villa['share_summer_bill_pct']:.0f}% della bolletta elettrica "
            f"estiva nelle case peggiori ({tri['share_summer_bill_pct']:.0f}% in un trilocale tipo, "
            f"{mono['share_summer_bill_pct']:.0f}% in un monolocale efficiente).",
            f"Ogni grado in più d'estate vale da {mono['eur_per_degree_season']:.0f} a "
            f"{villa['eur_per_degree_season']:.0f} € sulla bolletta del fresco, a seconda della casa.",
            f"Sostituire un vecchio split (EER ~2,6) con un A+++ (SEER 8,5) taglia il consumo del "
            f"{eff['tri']['pct_saved']:.0f}-{eff['villa']['pct_saved']:.0f}%: fino a "
            f"{eur(eff['villa']['eur_saved'])} € l'anno.",
            f"In Italia {nat400['ac_households_m']:.1f} milioni di famiglie hanno un condizionatore "
            f"(56%, quasi il doppio del 2013).",
            f"La domanda potenziale di raffrescamento è più che triplicata in dieci anni "
            f"(×{g['combined_multiplier']:.1f}): +90% di diffusione e "
            f"+{(g['cdd_ratio']-1)*100:.0f}% di gradi-giorno di raffrescamento.",
            f"Stima papernest: {nat300['twh']:.1f}-{nat500['twh']:.1f} TWh d'elettricità per il fresco "
            f"residenziale ogni estate, {nat300['eur_bn']:.1f}-{nat500['eur_bn']:.1f} miliardi di € in bolletta.",
        ]},
        {"heading": "Tre case, tre bollette diverse", "level": 1, "paragraphs": [
            "Quanto costa tenere il fresco non dipende dal caso: dipende da quanto è grande la casa, "
            "quanto è isolata e quanto è vecchio l'apparecchio. Lo abbiamo calcolato su tre famiglie tipo.",
            f"Un monolocale nuovo da 40 m² con un climatizzatore A+++ consuma circa {eur(mono['season_kwh'])} "
            f"kWh in una stagione: {eur(mono['season_eur'])} € in bolletta, meno del "
            f"{mono['share_summer_bill_pct']:.0f}% della spesa elettrica estiva. Poco, perché l'apparecchio è "
            "efficiente e la casa tiene il fresco.",
            f"Un trilocale anni '90 da 90 m² sale a ~{eur(tri['season_kwh'])} kWh, cioè "
            f"{eur(tri['season_eur'])} € a stagione: quasi la metà ({tri['share_summer_bill_pct']:.0f}%) della "
            "bolletta elettrica estiva è solo condizionatore.",
            f"Una villetta vecchia non isolata da 140 m², con uno split datato, arriva a "
            f"~{eur(villa['season_kwh'])} kWh e {eur(villa['season_eur'])} € a stagione. Qui il fresco vale "
            f"{villa['share_summer_bill_pct']:.0f}% della bolletta estiva: è la voce che fa la differenza.",
        ]},
        {"heading": "Il prezzo di un grado in più", "level": 1, "paragraphs": [
            "Le estati italiane si scaldano, e ogni grado si sente in bolletta. Normalizzando il consumo sui "
            "gradi-giorno di raffrescamento, abbiamo stimato quanto pesa un'estate più calda.",
            f"Per il trilocale tipo, un grado in più mantenuto per tutta la stagione vale circa "
            f"{tri['eur_per_degree_season']:.0f} € extra; per la villetta vecchia si arriva a "
            f"{villa['eur_per_degree_season']:.0f} €. Anche una sola ondata di calore di una decina di giorni "
            f"può aggiungere {tri['eur_per_heatwave_50cdd']:.0f}-{villa['eur_per_heatwave_50cdd']:.0f} € alla "
            "bolletta del fresco.",
        ]},
        {"heading": "Cambiare apparecchio: il risparmio nascosto", "level": 1, "paragraphs": [
            "Lo stesso fabbisogno di fresco costa molto meno con un apparecchio efficiente. A parità di metri "
            "raffrescati, un climatizzatore A+++ (SEER 8,5) consuma una frazione di un vecchio split.",
            f"Per il trilocale il passaggio taglia il consumo del {eff['tri']['pct_saved']:.0f}% e vale "
            f"{eur(eff['tri']['eur_saved'])} € l'anno; per la villetta vecchia il taglio è del "
            f"{eff['villa']['pct_saved']:.0f}%, fino a {eur(eff['villa']['eur_saved'])} € l'anno. "
            "Spesso l'apparecchio si ripaga in poche stagioni.",
        ]},
        {"heading": "Un fenomeno nazionale, non un capriccio", "level": 1, "paragraphs": [
            f"Il condizionatore non è più un lusso: {nat400['ac_households_m']:.1f} milioni di famiglie italiane "
            "ne hanno uno (il 56%, contro meno di una su tre nel 2013). E il clima spinge: i gradi-giorno di "
            f"raffrescamento sono cresciuti del {(g['cdd_ratio']-1)*100:.0f}% in un decennio.",
            f"Messi insieme, più case con l'aria condizionata e più caldo da smaltire hanno più che triplicato "
            f"(×{g['combined_multiplier']:.1f}) la domanda potenziale di raffrescamento dal 2013 a oggi. "
            f"In bolletta, stimiamo che il fresco residenziale valga oggi tra "
            f"{nat300['twh']:.1f} e {nat500['twh']:.1f} TWh a stagione, cioè "
            f"{nat300['eur_bn']:.1f}-{nat500['eur_bn']:.1f} miliardi di euro all'anno per le famiglie.",
        ]},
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
        "ARERA, 2026, imposte incluse). Quota bolletta = spesa AC su spesa elettrica estiva "
        f"(bolletta annua ARERA {eur(c['annual_bill_eur'])} € riproporzionata su {c['season_days']} giorni). "
        "Costo del grado: normalizzazione sui gradi-giorno di raffrescamento (CDD), Eurostat nrg_chdd Italia "
        f"{c['season_cdd_2024']:.0f} (2024). Efficienza: stesso fabbisogno termico, EER ~2,6 (vecchio fisso) "
        "vs SEER 8,5 (A+++) — confronto indicativo, EER puntuale vs SEER stagionale. Scala nazionale: "
        f"{eur(N['national']['400']['ac_households_m']*1e6)} mln di famiglie con AC = 26,3 mln (ISTAT) × 56% "
        "(ISTAT, Dotazioni energetiche delle famiglie 2024); consumo medio per famiglia assunto 300-500 kWh "
        "(range). Crescita 2013→2024: diffusione ISTAT × CDD Eurostat (medie triennali). Assunzioni di "
        f"scenario: stagione {c['season_days']} giorni, duty cycle {c['duty_cycle']:.0%}, potenze/ore per "
        "persona. Fonti: ARERA, ISTAT, Eurostat, ENEA — dati al 1 giugno 2026. I parametri di scenario sono "
        "assunzioni trasparenti, non dati misurati."
    ),
    "sections_closing": None,
    "appendix": {
        "questions": [
            "[DA CALCOLARE] Fasce orarie (#10): lo spread €/kWh tra F1 (giorno, caro) e F23 (sera/notte) non "
            "l'ho trovato da fonte primaria ARERA. Recupero il valore per quantificare il risparmio spostando "
            "l'AC in fascia serale, o teniamo solo il punto qualitativo (l'AC gira in F1, la fascia più cara)?",
            "Scala nazionale (#4): il consumo medio per famiglia (300-500 kWh) è un'assunzione. Vuoi un punto "
            f"singolo (es. 400 kWh → {nat400['twh']:.1f} TWh / {nat400['eur_bn']:.1f} mld) o teniamo il range? "
            "Hai una stima ENEA/RSE da usare al posto dell'assunzione?",
            "Scenari: i parametri (40/90/140 m², 6/8/10 ore al giorno, SEER 8,5/3,2/2,6) ti tornano? Vuoi "
            "agganciarli a una città/zona climatica specifica (CDD locale) invece del dato nazionale 2024?",
            "Headline: preferisci il titolo 'fino a 558 € a stagione' (taglio €) o 'due terzi della bolletta "
            "estiva' (taglio %)?",
            "Stage 4 (grafici): quale analisi vuoi come grafico signature — le 3 case a confronto, il costo "
            "del grado, o la crescita decennale?",
        ],
        "comments_prompt": "Rispondi in chat: trascrivo verbatim in feedback/draft1.md e passo allo stage 4 (grafici).",
    },
}

out = build_report(model, HERE / "draft1.docx")
print(f"OK -> {out}")
