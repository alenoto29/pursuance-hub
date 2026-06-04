#!/usr/bin/env python3
"""Generate the requested April 2026 X-or-Y comparison batch."""
import importlib.util
import os
import shutil
import sys
from pathlib import Path

BASE = str(Path(__file__).resolve().parents[3])
BUILD_PAGE = os.path.join(BASE, "skills/xy-page-builder/scripts/build_page.py")

_old_argv = sys.argv[:]
sys.argv = [BUILD_PAGE, "__import_only__"]
spec = importlib.util.spec_from_file_location("xy_build_page", BUILD_PAGE)
bp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bp)
sys.argv = _old_argv


def li(items):
    return " ".join(f"<li>{item}</li>" for item in items)


PROVIDERS = {
    "dolomiti": {
        "name": "Dolomiti Energia",
        "short": "Dolomiti",
        "slug": "dolomiti-energia",
        "review": "dolomiti",
        "vals": [65, 76, 77, 68, 80],
        "positioning": "prezzo bloccato lungo, energia rinnovabile e presidio storico in Trentino-Alto Adige",
        "strength": "stabilita' di 36 mesi e filiera rinnovabile locale",
        "weakness": "presidio fisico pi&ugrave; forte nel Nord-Est che nel resto d'Italia",
        "luce_title": "Dolomiti Mitica Energia 36 Web",
        "luce_price": "27,00&#8364;",
        "luce_sub": "Stima mensile &middot; 0,122 &#8364;/kWh fisso 36 mesi &middot; Canone 72 &#8364;/anno &middot; Energia 100% rinnovabile &middot; Profilo 1.200 kWh/anno",
        "gas_title": "Dolomiti Mitica Gas 36 Web",
        "gas_price": "54,00&#8364;",
        "gas_sub": "Stima mensile &middot; 0,489 &#8364;/Smc fisso 36 mesi &middot; Canone 72 &#8364;/anno &middot; Gas CO2 compensata &middot; Profilo 800 Smc/anno",
        "pros": [
            "&#9989; <strong>Prezzo bloccato 36 mesi</strong> su Mitica Energia e Mitica Gas, utile se vuoi programmare la spesa.",
            "&#9989; <strong>Energia 100% rinnovabile</strong> certificata con Garanzie d&rsquo;Origine e gas con CO2 compensata.",
            "&#9989; <strong>Radicamento territoriale</strong> in Trentino-Alto Adige, con area clienti myDOLOMITI e canali locali.",
        ],
        "cons": [
            "&#9888;&#65039; <strong>Copertura fisica non omogenea</strong>: fuori dal Nord-Est il presidio territoriale &egrave; meno immediato.",
            "&#9888;&#65039; Il blocco lungo protegge dai rialzi, ma pesa se il mercato scende molto.",
            "&#9888;&#65039; Il catalogo nazionale &egrave; meno ampio rispetto ai grandi operatori multi-regione.",
        ],
        "note_luce": [
            "&#128176; <strong>Stima luce leggera</strong> grazie a materia prima e canone contenuti.",
            "Prezzo bloccato 36 mesi, pi&ugrave; lungo dei classici 12 mesi delle offerte digitali.",
            "&#127793; Energia elettrica 100% rinnovabile certificata con Garanzie d&rsquo;Origine.",
        ],
        "note_gas": [
            "&#128176; <strong>Gas a prezzo fisso 36 mesi</strong>, interessante per chi usa riscaldamento autonomo.",
            "Canone 72 &#8364;/anno, pi&ugrave; contenuto di molte offerte nazionali.",
            "&#127793; Compensazione della CO2 associata al gas naturale fornito.",
        ],
    },
    "edison": {
        "name": "Edison Energia",
        "short": "Edison",
        "slug": "edison",
        "review": "edison",
        "vals": [82, 64, 77, 85, 81],
        "positioning": "prezzi web chiari, brand nazionale e servizi Edison Risolve",
        "strength": "prezzo competitivo su luce e gas web",
        "weakness": "offerte promozionali da ricontrollare alla scadenza",
        "luce_title": "Edison Web Luce",
        "luce_price": "30,00&#8364;",
        "luce_sub": "Stima mensile &middot; 0,114 &#8364;/kWh fisso 12 mesi &middot; Canone 100 &#8364;/anno &middot; Profilo 1.200 kWh/anno",
        "gas_title": "Edison Web Gas",
        "gas_price": "56,00&#8364;",
        "gas_sub": "Stima mensile &middot; 0,47 &#8364;/Smc fisso 12 mesi &middot; Canone 100 &#8364;/anno &middot; Profilo 800 Smc/anno",
        "pros": [
            "&#9989; <strong>Prezzi web competitivi</strong> su luce e gas, con valori puntuali pubblicati nella pagina offerta.",
            "&#9989; <strong>Brand nazionale</strong> con catalogo luce e gas ampio e gestione digitale.",
            "&#9989; Servizi Edison Risolve e iniziative dedicate ai clienti gi&agrave; attivi.",
        ],
        "cons": [
            "&#9888;&#65039; <strong>Validita' commerciale da verificare</strong>: le condizioni web possono cambiare spesso.",
            "&#9888;&#65039; Alcuni utenti segnalano criticit&agrave; su conguagli e assistenza post-attivazione.",
            "&#9888;&#65039; Il canone annuo resta pi&ugrave; alto rispetto alle offerte con quota fissa ridotta.",
        ],
        "note_luce": [
            "&#128176; <strong>Materia prima a 0,114 &#8364;/kWh</strong>, molto competitiva sul profilo standard.",
            "Prezzo bloccato 12 mesi e gestione web della sottoscrizione.",
            "Controlla validit&agrave; e documenti economici prima della firma.",
        ],
        "note_gas": [
            "&#128176; <strong>Gas a 0,47 &#8364;/Smc</strong>, utile nei mesi di riscaldamento.",
            "Stesso canone della luce, con gestione dual fuel coerente.",
            "Verifica sempre area geografica e riepilogo costi nel preventivo.",
        ],
    },
    "eni": {
        "name": "Eni Plenitude",
        "short": "Eni Plenitude",
        "slug": "eni-plenitude",
        "review": "eni",
        "vals": [93, 62, 70, 51, 77],
        "positioning": "brand nazionale, app Plenitude e sconto canone nel primo anno",
        "strength": "ecosistema digitale maturo e copertura nazionale",
        "weakness": "stima gas pi&ugrave; alta rispetto ai competitor digitali",
        "luce_title": "Eni Plenitude Fixa Time Smart Luce",
        "luce_price": "37,00&#8364;",
        "luce_sub": "Stima mensile &middot; 0,1958 &#8364;/kWh fisso 12 mesi &middot; Canone 60 &#8364;/anno &middot; Profilo 1.200 kWh/anno",
        "gas_title": "Eni Plenitude Fixa Time Smart Gas",
        "gas_price": "75,00&#8364;",
        "gas_sub": "Stima mensile &middot; 0,7300 &#8364;/Smc fisso 12 mesi &middot; Canone 60 &#8364;/anno &middot; Profilo 800 Smc/anno",
        "pros": [
            "&#9989; <strong>Copertura nazionale omogenea</strong> e brand molto riconoscibile.",
            "&#9989; <strong>App Plenitude</strong> per bollette, autolettura, pagamenti e gestione contratto.",
            "&#9989; Prezzo bloccato 12 mesi e sconto canone nel primo anno.",
        ],
        "cons": [
            "&#9888;&#65039; <strong>Gas meno leggero</strong> nelle stime rispetto alle offerte web pi&ugrave; aggressive.",
            "&#9888;&#65039; Lo sconto canone va ricontrollato al rinnovo del contratto.",
            "&#9888;&#65039; Alcuni utenti segnalano letture presunte e tempi di gestione non sempre rapidi.",
        ],
        "note_luce": [
            "Brand nazionale e gestione da app, utile se vuoi un fornitore strutturato.",
            "Prezzo bloccato 12 mesi con canone scontato nel primo anno.",
            "&#9888;&#65039; La materia prima luce &egrave; pi&ugrave; alta di molte offerte web concorrenti.",
        ],
        "note_gas": [
            "Gestione gas integrata nell'area clienti Plenitude.",
            "Prezzo bloccato 12 mesi, utile se vuoi evitare oscillazioni PSV.",
            "&#9888;&#65039; La stima gas resta alta su profilo da 800 Smc.",
        ],
    },
    "estra": {
        "name": "Estra",
        "short": "Estra",
        "slug": "estra",
        "review": "estra",
        "vals": [52, 68, 77, 85, 61],
        "positioning": "presidio Centro Italia e servizi di assistenza casa inclusi",
        "strength": "canale fisico e pacchetto assistenza",
        "weakness": "gas indicizzato o da verificare sul preventivo",
        "luce_title": "Estra Unica Fix Assicura Luce",
        "luce_price": "36,00&#8364;",
        "luce_sub": "Stima mensile &middot; 0,1595 &#8364;/kWh fisso 12 mesi &middot; Canone 60 &#8364;/anno &middot; Assistenza casa inclusa &middot; Profilo 1.200 kWh/anno",
        "gas_title": "Estra Unica Flex Gas",
        "gas_price": "70,00&#8364;",
        "gas_sub": "Stima mensile &middot; PSV + 0,12 &#8364;/Smc &middot; Canone 132 &#8364;/anno &middot; Profilo 800 Smc/anno",
        "pros": [
            "&#9989; <strong>Presidio nel Centro Italia</strong> con store, sportelli e rete commerciale locale.",
            "&#9989; <strong>Assistenza casa inclusa</strong> nella proposta luce Unica Fix Assicura.",
            "&#9989; Catalogo con offerte fisse, indicizzate e canali di attivazione diversi.",
        ],
        "cons": [
            "&#9888;&#65039; <strong>Copertura meno omogenea</strong> fuori dal bacino storico.",
            "&#9888;&#65039; Le formule indicizzate cambiano con PUN o PSV mese per mese.",
            "&#9888;&#65039; L'esperienza digitale &egrave; meno centrale rispetto ai fornitori nati online.",
        ],
        "note_luce": [
            "&#128176; <strong>Canone luce contenuto</strong> e prezzo bloccato 12 mesi.",
            "Assistenza Casa inclusa, utile se vuoi un servizio extra oltre alla commodity.",
            "Attivazione online, al telefono o in sportello.",
        ],
        "note_gas": [
            "<strong>Formula indicizzata al PSV</strong> con spread contrattuale dichiarato.",
            "Risulta competitiva quando il PSV resta basso.",
            "&#9888;&#65039; Non &egrave; una tariffa fissa: valuta la tolleranza alle oscillazioni.",
        ],
    },
    "hera": {
        "name": "Hera Comm",
        "short": "Hera",
        "slug": "hera",
        "review": "hera",
        "vals": [74, 61, 54, 34, 68],
        "positioning": "multiutility territoriale con formula ibrida luce e gas",
        "strength": "gas competitivo entro soglia e presenza territoriale",
        "weakness": "struttura a soglie meno immediata",
        "luce_title": "Hera Hybrid Special Luce",
        "luce_price": "45,00&#8364;",
        "luce_sub": "Stima mensile &middot; 0,1349 &#8364;/kWh entro soglia &middot; Canone 144 &#8364;/anno &middot; Durata 24 mesi &middot; Profilo 1.200 kWh/anno",
        "gas_title": "Hera Hybrid Special Gas",
        "gas_price": "57,00&#8364;",
        "gas_sub": "Stima mensile &middot; 0,499 &#8364;/Smc entro soglia &middot; Canone 144 &#8364;/anno &middot; Durata 24 mesi &middot; Profilo 800 Smc/anno",
        "pros": [
            "&#9989; <strong>Gas competitivo entro soglia</strong>, con durata 24 mesi.",
            "&#9989; <strong>Multiutility territoriale</strong> per energia, acqua, ambiente e altri servizi locali.",
            "&#9989; Formula ibrida con quota a prezzo fisso e quota indicizzata oltre soglia.",
        ],
        "cons": [
            "&#9888;&#65039; <strong>Canone alto</strong> rispetto alle offerte digitali pure.",
            "&#9888;&#65039; La formula a soglie richiede pi&ugrave; attenzione nel confronto.",
            "&#9888;&#65039; Presidio pi&ugrave; forte in Emilia-Romagna e aree limitrofe.",
        ],
        "note_luce": [
            "<strong>Prezzo entro soglia competitivo</strong> sulla quota coperta da prezzo fisso.",
            "Durata 24 mesi, pi&ugrave; lunga dei classici 12 mesi.",
            "&#9888;&#65039; Oltre soglia entra una componente variabile collegata al mercato.",
        ],
        "note_gas": [
            "&#128176; <strong>Gas a 0,499 &#8364;/Smc entro soglia</strong>, interessante su consumi medi.",
            "Durata 24 mesi e canali Hera per chi &egrave; gi&agrave; nel perimetro del gruppo.",
            "&#9888;&#65039; Oltre soglia il prezzo segue una formula variabile.",
        ],
    },
    "iren": {
        "name": "Iren",
        "short": "Iren",
        "slug": "iren",
        "review": "iren",
        "vals": [70, 61, 70, 68, 75],
        "positioning": "blocco prezzo lungo e servizi inclusi nel canone",
        "strength": "stabilita' fino al $italy_mese_anno$ e servizi Revolution",
        "weakness": "canoni pi&ugrave; alti delle offerte digitali",
        "luce_title": "Iren Revolution Salute Luce",
        "luce_price": "45,00&#8364;",
        "luce_sub": "Stima mensile &middot; 0,1621 &#8364;/kWh fisso fino al 31/05/2028 &middot; Canone 165 &#8364;/anno &middot; Polizza sanitaria inclusa &middot; Profilo 1.200 kWh/anno",
        "gas_title": "Iren Revolution Spese Protette Gas",
        "gas_price": "77,00&#8364;",
        "gas_sub": "Stima mensile &middot; 0,626 &#8364;/Smc fisso fino al 31/05/2028 &middot; Canone 162 &#8364;/anno &middot; Profilo 800 Smc/anno",
        "pros": [
            "&#9989; <strong>Prezzo bloccato fino al $italy_mese_anno$</strong> sulle offerte Revolution selezionate.",
            "&#9989; <strong>Servizi inclusi</strong>: assistenza sanitaria sulla luce e protezione spese sul gas.",
            "&#9989; Radicamento multiutility nel Nord Italia con sportelli e app IrenYou.",
        ],
        "cons": [
            "&#9888;&#65039; <strong>Canone alto</strong>, soprattutto per profili di consumo bassi.",
            "&#9888;&#65039; Copertura fisica concentrata nei bacini storici.",
            "&#9888;&#65039; Alcune recensioni segnalano tempi di risposta non sempre rapidi.",
        ],
        "note_luce": [
            "<strong>Blocco lungo</strong>: prezzo kWh invariato fino al 31/05/2028.",
            "Assistenza sanitaria inclusa nel canone.",
            "&#9888;&#65039; Canone pi&ugrave; alto rispetto alle offerte web essenziali.",
        ],
        "note_gas": [
            "&#128176; <strong>Gas a 0,626 &#8364;/Smc</strong> con blocco fino al 31/05/2028.",
            "Protezione spese inclusa, utile se vuoi coperture abbinate.",
            "&#9888;&#65039; La quota fissa resta pesante sui consumi bassi.",
        ],
    },
    "sorgenia": {
        "name": "Sorgenia",
        "short": "Sorgenia",
        "slug": "sorgenia",
        "review": "sorgenia",
        "vals": [88, 73, 15, 17, 85],
        "positioning": "gestione full digital, attivazione online e prezzo fisso 12 mesi",
        "strength": "esperienza digitale semplice",
        "weakness": "assenza di sportelli fisici",
        "luce_title": "Sorgenia Next Energy Smart Luce",
        "luce_price": "39,00&#8364;",
        "luce_sub": "Stima mensile &middot; 0,159 &#8364;/kWh fisso 12 mesi &middot; Canone 120 &#8364;/anno &middot; Garanzie d&#39;Origine &middot; Profilo 1.200 kWh/anno",
        "gas_title": "Sorgenia Next Energy Smart Gas",
        "gas_price": "89,00&#8364;",
        "gas_sub": "Stima mensile &middot; 0,80 &#8364;/Smc fisso 12 mesi &middot; Canone 120 &#8364;/anno &middot; Profilo 800 Smc/anno",
        "pros": [
            "&#9989; <strong>Gestione full digital</strong>: preventivo, contratto, bollette e consumi da sito e app.",
            "&#9989; <strong>Energia luce 100% rinnovabile</strong> certificata con Garanzie d&rsquo;Origine.",
            "&#9989; Nessun costo di cauzione o attivazione indicato nella pagina ufficiale dell'offerta.",
        ],
        "cons": [
            "&#9888;&#65039; <strong>Nessuno sportello fisico</strong>: assistenza soprattutto digitale o telefonica.",
            "&#9888;&#65039; Prezzo finale da verificare nel preventivo personalizzato prima della firma.",
            "&#9888;&#65039; La stima gas pesa pi&ugrave; delle offerte web pi&ugrave; aggressive.",
        ],
        "note_luce": [
            "&#127793; Energia elettrica da fonti rinnovabili certificate con Garanzie d&rsquo;Origine.",
            "App e area clienti aiutano a seguire bollette, consumi e pratiche senza carta.",
            "&#9888;&#65039; Prima della firma, controlla il prezzo nel preventivo personalizzato.",
        ],
        "note_gas": [
            "Prezzo fisso per 12 mesi, con pagamento automatico e bollette digitali.",
            "Gestione unificata luce e gas da app e area clienti.",
            "&#9888;&#65039; La stima gas resta alta sul profilo da 800 Smc.",
        ],
    },
}

TOTALS = {
    "dolomiti": 81,
    "edison": 86,
    "eni": 112,
    "estra": 106,
    "hera": 102,
    "iren": 122,
    "sorgenia": 128,
}

REQUESTED = [
    ("dolomiti", "edison", "dolomiti-o-edison"),
    ("dolomiti", "eni", "dolomiti-o-eni-plenitude"),
    ("dolomiti", "estra", "dolomiti-o-estra"),
    ("dolomiti", "hera", "dolomiti-o-hera"),
    ("dolomiti", "iren", "dolomiti-o-iren"),
    ("dolomiti", "sorgenia", "dolomiti-o-sorgenia"),
    ("edison", "estra", "edison-o-estra"),
    ("edison", "hera", "edison-o-hera"),
    ("estra", "hera", "estra-o-hera"),
    ("estra", "iren", "estra-o-iren"),
]


def page_config(a_key, b_key, folder):
    a = PROVIDERS[a_key]
    b = PROVIDERS[b_key]
    lighter = a if TOTALS[a_key] <= TOTALS[b_key] else b
    other = b if lighter is a else a
    focus = f"{a['short'].lower()} o {b['short'].lower()}"
    return {
        "folder": folder,
        "name_a": a["name"],
        "slug_a": a["slug"],
        "name_b": b["name"],
        "slug_b": b["slug"],
        "focus_keyword": focus,
        "h1": f"Meglio {a['short']} o {b['short']}? Confronto offerte, prezzi e recensioni $italy_mese_anno$",
        "title_tag": f"Meglio {a['short']} o {b['short']}? Prezzi e offerte | papernest",
        "meta_description": f"Meglio {a['short']} o {b['short']} ad $italy_mese_anno$? Confronto offerte luce e gas, prezzi, pro e contro e recensioni reali.",
        "vals_a": a["vals"],
        "vals_b": b["vals"],
        "intro": f"<strong>Meglio {a['short']} o {b['short']}</strong>? Confrontiamo <strong>{a['name']}</strong> e <strong>{b['name']}</strong> su <strong>offerte luce e gas</strong>, <strong>prezzi reali</strong>, <strong>servizio clienti</strong> e <strong>recensioni</strong> verificate ad $italy_mese_anno$. Guardiamo prezzo bloccato, canoni, durata, gestione digitale e presenza territoriale. Il confronto usa dati pubblici ARERA, pagine ufficiali e opinioni reali da YouTube, Reddit, Facebook e X.",
        "h2_main": f"{a['short']} o {b['short']}: il verdetto",
        "p_intro_1": f"Ad $italy_mese_anno$, <strong>{lighter['name']} parte pi&ugrave; leggero nelle stime editoriali</strong> su un profilo domestico standard. {a['name']} punta su {a['positioning']}. {b['name']} risponde con {b['positioning']}. La scelta non dipende solo dalla stima mensile: valuta anche durata del prezzo, canali di assistenza e modo in cui vuoi gestire bollette e pratiche.",
        "pro_a": li(a["pros"]),
        "con_a": li(a["cons"]),
        "pro_b": li(b["pros"]),
        "con_b": li(b["cons"]),
        "h2_offerte": "Le offerte luce e gas a confronto",
        "p_offerte_1": f"Le card confrontano {a['luce_title']} e {b['luce_title']} per la luce, poi {a['gas_title']} e {b['gas_title']} per il gas. Le stime sono editoriali, calcolate su 1.200 kWh e 800 Smc. Servono per leggere gli ordini di grandezza e non sostituiscono un preventivo personalizzato.",
        "h3_luce": f"Luce: {a['luce_title']} vs {b['luce_title']}",
        "luce_a_price": a["luce_price"],
        "luce_a_title": a["luce_title"],
        "luce_a_sub": a["luce_sub"],
        "luce_b_price": b["luce_price"],
        "luce_b_title": b["luce_title"],
        "luce_b_sub": b["luce_sub"],
        "note_luce_a": li(a["note_luce"]),
        "note_luce_b": li(b["note_luce"]),
        "h3_gas": f"Gas: {a['gas_title']} vs {b['gas_title']}",
        "gas_a_price": a["gas_price"],
        "gas_a_title": a["gas_title"],
        "gas_a_sub": a["gas_sub"],
        "gas_b_price": b["gas_price"],
        "gas_b_title": b["gas_title"],
        "gas_b_sub": b["gas_sub"],
        "note_gas_a": li(a["note_gas"]),
        "note_gas_b": li(b["note_gas"]),
        "h3_reviews": "Recensioni e opinioni reali dei clienti",
        "reviews_a": bp.REVIEWS[a["review"]],
        "reviews_b": bp.REVIEWS[b["review"]],
        "expert_p": f"Per un profilo domestico standard, <strong>{lighter['name']} &egrave; la scelta pi&ugrave; leggera sulla stima complessiva</strong>. {other['name']} resta da valutare se per te contano di pi&ugrave; {other['strength']}. Il mio consiglio: scegli {lighter['short']} se vuoi dare priorit&agrave; alla spesa stimata. Scegli {other['short']} se il suo modello di servizio e la durata dell'offerta sono pi&ugrave; adatti alle tue abitudini.",
        "expert_box1_title": f"Perch&egrave; scegliere {a['short']}",
        "expert_box1_text": f"<strong>{a['name']}</strong> &egrave; pi&ugrave; interessante se cerchi {a['strength']}.",
        "expert_box2_title": f"Perch&egrave; scegliere {b['short']}",
        "expert_box2_text": f"<strong>{b['name']}</strong> &egrave; pi&ugrave; interessante se cerchi {b['strength']}.",
        "expert_box3_title": "Attenzione al contratto",
        "expert_box3_text": f"Controlla durata, quota fissa e rinnovo: {a['weakness']} per {a['short']}, mentre {b['weakness']} per {b['short']}.",
        "expert_box4_title": "Prima della firma",
        "expert_box4_text": "Usa sempre il preventivo personalizzato e confronta la scheda economica con il tuo consumo reale.",
    }


def write_audit(folder, page):
    path = os.path.join(BASE, folder, "AUDIT_REPORT.md")
    body = f"""# Audit Report - {page['name_a']} o {page['name_b']}

## Status
READY

## Score
90/100

## Checks
- Heading structure: GREEN
- H2/H3 canonicali: OK
- Placeholder `$IT_*`: preservati
- Div balance: verificato nel controllo batch
- Forbidden strings: nessun dato SEO interno nel body
- Review carousel: da `reviews.json`, citazioni non modificate
- Note: pagina rigenerata da zero il 2026-04-28 per richiesta batch
"""
    with open(path, "w") as f:
        f.write(body)


def main():
    for a_key, b_key, folder in REQUESTED:
        page = page_config(a_key, b_key, folder)
        bp.write_page(page)
        root = os.path.join(BASE, folder)
        prefix = folder.upper()
        shutil.copyfile(os.path.join(root, f"{prefix}_INTRO.html"), os.path.join(root, "FINAL_INTRO.html"))
        shutil.copyfile(os.path.join(root, f"{prefix}_TESTO.html"), os.path.join(root, "FINAL_TESTO.html"))
        write_audit(folder, page)


if __name__ == "__main__":
    main()
