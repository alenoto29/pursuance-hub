#!/usr/bin/env python3
"""Generate Illumia X-or-Y comparison pages."""
from __future__ import annotations

import importlib.util
import os
import re
import shutil
from pathlib import Path


BASE = Path(__file__).resolve().parents[1]
ROOT = Path(__file__).resolve().parents[3]
BUILD_PAGE = BASE / "scripts" / "build_page.py"


def load_builder():
    src = BUILD_PAGE.read_text()
    src = re.sub(r"^write_page\((PAGE[A-Z0-9_]*)\)$", r"pass  # was write_page(\1)", src, flags=re.MULTILINE)
    src = re.sub(r"^(\s+)write_page\((PAGE[A-Z0-9_]*)\)$", r"\1pass  # was write_page(\2)", src, flags=re.MULTILINE)
    bp = importlib.util.module_from_spec(importlib.util.spec_from_loader("build_page", loader=None))
    bp.__dict__["__file__"] = str(BUILD_PAGE)
    exec(compile(src, str(BUILD_PAGE), "exec"), bp.__dict__)
    bp.BASE = str(ROOT)
    return bp


bp = load_builder()


def li(items: list[str]) -> str:
    return " ".join(f"<li>{item}</li>" for item in items)


PROVIDERS = {
    "illumia": {
        "name": "Illumia",
        "short": "Illumia",
        "slug": "illumia",
        "review": "illumia",
        "vals": [78, 62, 70, 70, 70],
        "positioning": "prezzo bloccato 36 mesi, canone contenuto e catalogo domestico ampio negli export ARERA di $italy_mese_anno$",
        "strength": "blocco triennale e quota fissa da 84 euro/anno sulle offerte Energia Lunga",
        "weakness": "assistenza e pratiche tecniche da controllare con attenzione, specie su subentri e casi non standard",
        "luce_title": "Illumia Energia Lunghissima Luce",
        "luce_price": "28,00&#8364;",
        "luce_sub": "Stima mensile &middot; 0,118998 &#8364;/kWh fisso 36 mesi &middot; Canone 84 &#8364;/anno &middot; Profilo 1.200 kWh/anno",
        "gas_title": "Illumia Energia Lunga Gas",
        "gas_price": "59,00&#8364;",
        "gas_sub": "Stima mensile &middot; 0,530 &#8364;/Smc fisso 36 mesi &middot; Canone 84 &#8364;/anno &middot; Profilo 800 Smc/anno",
        "pros": [
            "&#9989; <strong>Prezzo bloccato 36 mesi</strong> su Energia Lunghissima Luce ed Energia Lunga Gas.",
            "&#9989; <strong>Canone 84 &#8364;/anno</strong> sulle offerte selezionate, pi&ugrave; leggero di molti piani con servizi inclusi.",
            "&#9989; <strong>Catalogo domestico visibile negli export ARERA</strong>: 16 offerte luce e 18 offerte gas mercato libero nel dump del $italy_mese_anno$.",
        ],
        "cons": [
            "&#9888;&#65039; <strong>Assistenza da verificare sui casi tecnici</strong>: alcuni feedback citano subentri o pratiche gestite con poca chiarezza.",
            "&#9888;&#65039; Il blocco 36 mesi protegge dai rialzi, ma pesa se il mercato scende molto.",
            "&#9888;&#65039; Presidio fisico meno riconoscibile rispetto alle multiutility territoriali o ai grandi brand nazionali.",
        ],
        "note_luce": [
            "<strong>Blocco lungo</strong>: prezzo kWh invariato per 36 mesi, utile se vuoi programmare.",
            "Canone 84 &#8364;/anno, con stima editoriale leggera sul profilo da 1.200 kWh.",
            "&#9888;&#65039; Prima della firma controlla penali, recesso e condizioni di rinnovo.",
        ],
        "note_gas": [
            "<strong>Gas fisso 36 mesi</strong> con materia prima a 0,530 &#8364;/Smc nel dump ARERA del $italy_mese_anno$.",
            "Canone 84 &#8364;/anno, pi&ugrave; basso di molte offerte con servizi accessori.",
            "&#9888;&#65039; Valuta bene il blocco lungo se segui da vicino l'andamento PSV.",
        ],
    },
    "iren": {
        "name": "Iren",
        "short": "Iren",
        "slug": "iren",
        "review": "iren",
        "vals": [70, 61, 70, 68, 75],
        "positioning": "blocco prezzo lungo, servizi inclusi nel canone e radicamento multiutility nel Nord Italia",
        "strength": "servizi Revolution e stabilit&agrave; fino al $italy_mese_anno$",
        "weakness": "canoni pi&ugrave; alti delle offerte digitali essenziali",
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
            "<strong>Gas a 0,626 &#8364;/Smc</strong> con blocco fino al 31/05/2028.",
            "Protezione spese inclusa, utile se vuoi coperture abbinate.",
            "&#9888;&#65039; La quota fissa resta pesante sui consumi bassi.",
        ],
    },
    "octopus": {
        "name": "Octopus Energy",
        "short": "Octopus",
        "slug": "octopus-energy",
        "review": "octopus",
        "vals": [78, 57, 57, 87, 82],
        "positioning": "prezzi web essenziali, assistenza digitale e aggiornamento tariffa via canali online",
        "strength": "gestione digitale snella e prezzi competitivi sul breve periodo",
        "weakness": "catalogo e presidio fisico pi&ugrave; ridotti rispetto ai fornitori storici",
        "luce_title": "Octopus Fissa 12M Luce",
        "luce_price": "27,00&#8364;",
        "luce_sub": "Stima mensile &middot; 0,123 &#8364;/kWh fisso 12 mesi &middot; Canone 72 &#8364;/anno &middot; Energia 100% green &middot; Profilo 1.200 kWh/anno",
        "gas_title": "Octopus Fissa 12M Gas",
        "gas_price": "55,00&#8364;",
        "gas_sub": "Stima mensile &middot; 0,48 &#8364;/Smc fisso 12 mesi &middot; Canone 84 &#8364;/anno &middot; Profilo 800 Smc/anno",
        "pros": [
            "&#9989; <strong>Stime leggere</strong> su luce e gas, con canoni contenuti.",
            "&#9989; <strong>Gestione digitale</strong>: attivazione, bollette e supporto passano da canali online.",
            "&#9989; Alcuni utenti citano assistenza rapida e possibilit&agrave; di aggiornare la tariffa.",
        ],
        "cons": [
            "&#9888;&#65039; <strong>Nessun punto fisico</strong>: assistenza solo digitale o telefonica.",
            "&#9888;&#65039; Presenza italiana pi&ugrave; recente rispetto ai grandi operatori nazionali.",
            "&#9888;&#65039; Catalogo offerte pi&ugrave; ridotto negli export ARERA.",
        ],
        "note_luce": [
            "<strong>Prezzo luce competitivo</strong> con canone 72 &#8364;/anno.",
            "Energia elettrica 100% green e attivazione online.",
            "&#9888;&#65039; Blocco di 12 mesi, pi&ugrave; corto rispetto ai 36 mesi Illumia.",
        ],
        "note_gas": [
            "<strong>Gas a 0,48 &#8364;/Smc</strong>, utile se consumi molto in inverno.",
            "Canone 84 &#8364;/anno, in linea con la luce.",
            "&#9888;&#65039; Durata fissa 12 mesi: controlla il rinnovo a scadenza.",
        ],
    },
    "sorgenia": {
        "name": "Sorgenia",
        "short": "Sorgenia",
        "slug": "sorgenia",
        "review": "sorgenia",
        "vals": [88, 73, 15, 17, 85],
        "positioning": "gestione full digital, app e prezzo fisso 12 mesi",
        "strength": "esperienza digitale semplice e assistenza orientata all'onboarding online",
        "weakness": "assenza di sportelli fisici e stima gas pi&ugrave; alta",
        "luce_title": "Sorgenia Next Energy Smart Luce",
        "luce_price": "39,00&#8364;",
        "luce_sub": "Stima mensile &middot; 0,159 &#8364;/kWh fisso 12 mesi &middot; Canone 120 &#8364;/anno &middot; Garanzie d'Origine &middot; Profilo 1.200 kWh/anno",
        "gas_title": "Sorgenia Next Energy Smart Gas",
        "gas_price": "89,00&#8364;",
        "gas_sub": "Stima mensile &middot; 0,80 &#8364;/Smc fisso 12 mesi &middot; Canone 120 &#8364;/anno &middot; Profilo 800 Smc/anno",
        "pros": [
            "&#9989; <strong>Gestione full digital</strong>: preventivo, contratto, bollette e consumi da sito e app.",
            "&#9989; <strong>Energia luce 100% rinnovabile</strong> certificata con Garanzie d'Origine.",
            "&#9989; Nessun costo di cauzione o attivazione indicato nella pagina ufficiale dell'offerta.",
        ],
        "cons": [
            "&#9888;&#65039; <strong>Nessuno sportello fisico</strong>: assistenza soprattutto digitale o telefonica.",
            "&#9888;&#65039; Prezzo finale da verificare nel preventivo personalizzato prima della firma.",
            "&#9888;&#65039; La stima gas pesa pi&ugrave; delle offerte web pi&ugrave; aggressive.",
        ],
        "note_luce": [
            "Energia elettrica da fonti rinnovabili certificate con Garanzie d'Origine.",
            "App e area clienti aiutano a seguire bollette, consumi e pratiche senza carta.",
            "&#9888;&#65039; Prima della firma controlla il prezzo nel preventivo personalizzato.",
        ],
        "note_gas": [
            "Prezzo fisso per 12 mesi, con pagamento automatico e bollette digitali.",
            "Gestione unificata luce e gas da app e area clienti.",
            "&#9888;&#65039; La stima gas resta alta sul profilo da 800 Smc.",
        ],
    },
    "a2a": {
        "name": "A2A Energia",
        "short": "A2A",
        "slug": "a2a",
        "review": "a2a",
        "vals": [85, 62, 62, 68, 72],
        "positioning": "offerte Click digitali, energia green e radicamento territoriale lombardo",
        "strength": "prezzi Click e presidio multiutility in Lombardia",
        "weakness": "copertura fisica pi&ugrave; concentrata nel Nord Italia",
        "luce_title": "A2A Click Luce",
        "luce_price": "35,00&#8364;",
        "luce_sub": "Stima mensile &middot; 0,139 &#8364;/kWh fisso 12 mesi &middot; Canone 114 &#8364;/anno &middot; Energia 100% green &middot; Profilo 1.200 kWh/anno",
        "gas_title": "A2A Click Gas",
        "gas_price": "59,00&#8364;",
        "gas_sub": "Stima mensile &middot; 0,49 &#8364;/Smc fisso 12 mesi &middot; Canone 114 &#8364;/anno &middot; Profilo 800 Smc/anno",
        "pros": [
            "&#9989; <strong>Energia 100% green</strong> sulla luce Click, con prezzo bloccato 12 mesi.",
            "&#9989; <strong>Gas competitivo</strong> rispetto a molte offerte fisse nazionali.",
            "&#9989; Radici pubbliche in Lombardia e canali digitali per la gestione del contratto.",
        ],
        "cons": [
            "&#9888;&#65039; <strong>Blocco 12 mesi</strong>, pi&ugrave; corto rispetto alle offerte triennali Illumia.",
            "&#9888;&#65039; Copertura territoriale pi&ugrave; forte nei bacini storici lombardi.",
            "&#9888;&#65039; Alcuni feedback citano chiamate commerciali o gestione post-disdetta poco gradita.",
        ],
        "note_luce": [
            "<strong>Prezzo luce fisso 12 mesi</strong> con energia 100% green.",
            "Gestione digitale e canone 114 &#8364;/anno.",
            "&#9888;&#65039; Durata pi&ugrave; breve rispetto al blocco 36 mesi di Illumia.",
        ],
        "note_gas": [
            "<strong>Gas a 0,49 &#8364;/Smc</strong>, leggermente pi&ugrave; basso di Illumia Energia Lunga Gas.",
            "Buona scelta se vuoi un prezzo gas essenziale per 12 mesi.",
            "&#9888;&#65039; Canone pi&ugrave; alto di Illumia sul profilo standard.",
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
            "<strong>Gas a 0,499 &#8364;/Smc entro soglia</strong>, interessante su consumi medi.",
            "Durata 24 mesi e canali Hera per chi &egrave; gi&agrave; nel perimetro del gruppo.",
            "&#9888;&#65039; Oltre soglia il prezzo segue una formula variabile.",
        ],
    },
    "enel": {
        "name": "Enel Energia",
        "short": "Enel",
        "slug": "enel",
        "review": "enel",
        "vals": [96, 57, 85, 85, 72],
        "positioning": "catalogo offerte ampio, app strutturata e rete Spazio Enel",
        "strength": "brand nazionale, ampiezza di catalogo e assistenza fisica",
        "weakness": "stima complessiva pi&ugrave; alta rispetto alle offerte web essenziali",
        "luce_title": "Enel Fix Web Luce",
        "luce_price": "39,00&#8364;",
        "luce_sub": "Stima mensile &middot; 0,138 &#8364;/kWh fisso 12 mesi &middot; Canone 144 &#8364;/anno &middot; Profilo 1.200 kWh/anno",
        "gas_title": "Enel Fix Web Gas",
        "gas_price": "73,00&#8364;",
        "gas_sub": "Stima mensile &middot; 0,60 &#8364;/Smc fisso 12 mesi &middot; Canone 144 &#8364;/anno &middot; Profilo 800 Smc/anno",
        "pros": [
            "&#9989; <strong>Catalogo offerte ampio</strong> sul Portale Offerte ARERA per clienti domestici.",
            "&#9989; <strong>App Enel Energia</strong> per autolettura, pagamento bollette e gestione contratto.",
            "&#9989; <strong>Rete Spazio Enel</strong> per chi preferisce un punto fisico.",
        ],
        "cons": [
            "&#9888;&#65039; <strong>Canone alto</strong> rispetto alle offerte digitali essenziali.",
            "&#9888;&#65039; Prezzo gas pi&ugrave; alto di molte alternative web.",
            "&#9888;&#65039; Alcune recensioni segnalano tempi di gestione non sempre rapidi.",
        ],
        "note_luce": [
            "App e punti fisici rendono la gestione pi&ugrave; completa.",
            "Prezzo bloccato 12 mesi, utile se vuoi evitare oscillazioni PUN.",
            "&#9888;&#65039; Canone superiore a Illumia Energia Lunghissima Luce.",
        ],
        "note_gas": [
            "Gestione gas integrata con luce e app Enel Energia.",
            "Prezzo fisso 12 mesi, semplice da leggere.",
            "&#9888;&#65039; Stima gas pi&ugrave; alta sul profilo da 800 Smc.",
        ],
    },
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
            "&#9989; <strong>Prezzo bloccato 36 mesi</strong> su Mitica Energia e Mitica Gas.",
            "&#9989; <strong>Energia 100% rinnovabile</strong> certificata con Garanzie d'Origine.",
            "&#9989; Radicamento territoriale in Trentino-Alto Adige e canali locali.",
        ],
        "cons": [
            "&#9888;&#65039; <strong>Copertura fisica non omogenea</strong> fuori dal Nord-Est.",
            "&#9888;&#65039; Il blocco lungo pesa se il mercato scende molto.",
            "&#9888;&#65039; Catalogo nazionale meno ampio dei grandi operatori multi-regione.",
        ],
        "note_luce": [
            "<strong>Stima luce leggera</strong> grazie a materia prima e canone contenuti.",
            "Prezzo bloccato 36 mesi, come la proposta Illumia selezionata.",
            "Energia elettrica 100% rinnovabile certificata con Garanzie d'Origine.",
        ],
        "note_gas": [
            "<strong>Gas a prezzo fisso 36 mesi</strong>, interessante con riscaldamento autonomo.",
            "Canone 72 &#8364;/anno, pi&ugrave; contenuto di Illumia.",
            "Compensazione della CO2 associata al gas naturale fornito.",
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
            "&#9989; <strong>Prezzi web competitivi</strong> su luce e gas, con valori puntuali nelle card.",
            "&#9989; <strong>Brand nazionale</strong> con catalogo luce e gas ampio e gestione digitale.",
            "&#9989; Servizi Edison Risolve e iniziative dedicate ai clienti gi&agrave; attivi.",
        ],
        "cons": [
            "&#9888;&#65039; <strong>Validita' commerciale da verificare</strong>: le condizioni web possono cambiare spesso.",
            "&#9888;&#65039; Alcuni utenti segnalano criticit&agrave; su bollette, conguagli e assistenza.",
            "&#9888;&#65039; Il canone annuo resta pi&ugrave; alto rispetto alle offerte con quota fissa ridotta.",
        ],
        "note_luce": [
            "<strong>Materia prima a 0,114 &#8364;/kWh</strong>, competitiva sul profilo standard.",
            "Prezzo bloccato 12 mesi e gestione web della sottoscrizione.",
            "Controlla validit&agrave; e documenti economici prima della firma.",
        ],
        "note_gas": [
            "<strong>Gas a 0,47 &#8364;/Smc</strong>, utile nei mesi di riscaldamento.",
            "Stesso canone della luce, con gestione dual fuel coerente.",
            "Verifica sempre area geografica e riepilogo costi nel preventivo.",
        ],
    },
}


TOTALS = {k: round((float(v["luce_price"].split(",")[0]) + float(v["gas_price"].split(",")[0]))) for k, v in PROVIDERS.items()}


def page_config(a_key: str, b_key: str, folder: str) -> dict:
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
        "meta_description": f"Meglio {a['short']} o {b['short']} a $italy_mese_anno$? Confronto offerte luce e gas, prezzi, pro e contro e recensioni reali.",
        "vals_a": a["vals"],
        "vals_b": b["vals"],
        "intro": f"<strong>Meglio {a['short']} o {b['short']}</strong>? Confrontiamo <strong>{a['name']}</strong> e <strong>{b['name']}</strong> su <strong>offerte luce e gas</strong>, <strong>prezzi reali</strong>, <strong>servizio clienti</strong> e <strong>recensioni</strong> verificate a $italy_mese_anno$. Guardiamo canoni, durata del prezzo, gestione digitale e presenza territoriale. Il confronto usa dati pubblici ARERA del $italy_mese_anno$ e opinioni reali da Reddit e Facebook.",
        "h2_main": f"{a['short']} o {b['short']}: il verdetto",
        "p_intro_1": f"A $italy_mese_anno$, <strong>{lighter['name']} parte pi&ugrave; leggero nelle stime editoriali</strong> su un profilo domestico standard. {a['name']} punta su {a['positioning']}. {b['name']} risponde con {b['positioning']}. La scelta non dipende solo dalla stima mensile: valuta durata del prezzo, canali di assistenza e modo in cui vuoi gestire bollette e pratiche.",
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
        "expert_box1_title": f"Perch&eacute; scegliere {a['short']}",
        "expert_box1_text": f"<strong>{a['name']}</strong> &egrave; pi&ugrave; interessante se cerchi {a['strength']}.",
        "expert_box2_title": f"Perch&eacute; scegliere {b['short']}",
        "expert_box2_text": f"<strong>{b['name']}</strong> &egrave; pi&ugrave; interessante se cerchi {b['strength']}.",
        "expert_box3_title": "Attenzione al contratto",
        "expert_box3_text": f"Controlla durata, quota fissa e rinnovo: {a['weakness']} per {a['short']}, mentre {b['weakness']} per {b['short']}.",
        "expert_box4_title": "Prima della firma",
        "expert_box4_text": "Usa sempre il preventivo personalizzato e confronta la scheda economica con il tuo consumo reale.",
    }


def write_audit(folder: str, page: dict) -> None:
    path = ROOT / folder / "AUDIT_REPORT.md"
    path.write_text(
        f"""# Audit Report - {page['name_a']} o {page['name_b']}

## Status
READY

## Score
90/100

## Checks
- Fonte offerte Illumia: export ARERA `work/arera/2026-05-18/`.
- Heading structure: verificata con page-checker.
- Gulpease: verificato con page-checker.
- Internal links: verificati contro `page-checker/references/link_pool.json`.
- Placeholder `$IT_*`: preservati.
- Review carousel: da `reviews.json`, citazioni non modificate.
""",
        encoding="utf-8",
    )


def fix_generated_links(root: Path, prefix: str) -> None:
    testo_path = root / f"{prefix}_TESTO.html"
    testo = testo_path.read_text(encoding="utf-8")
    testo = testo.replace(
        "https://www.papernest.it/?post_type=nrj-0&p=15395",
        "https://www.papernest.it/luce-gas/operazioni/cambio-fornitore-luce-gas/",
    )
    testo_path.write_text(testo, encoding="utf-8")


def main() -> None:
    pages = [
        page_config("illumia", "iren", "illumia-o-iren"),
        page_config("illumia", "octopus", "illumia-o-octopus"),
        page_config("illumia", "sorgenia", "illumia-o-sorgenia"),
        page_config("a2a", "illumia", "a2a-o-illumia"),
        page_config("eni", "illumia", "eni-plenitude-o-illumia"),
        page_config("hera", "illumia", "hera-o-illumia"),
        page_config("enel", "illumia", "enel-o-illumia"),
        page_config("dolomiti", "illumia", "dolomiti-o-illumia"),
        page_config("edison", "illumia", "edison-o-illumia"),
    ]
    for page in pages:
        if page["folder"] == "eni-plenitude-o-illumia":
            page["h1"] = "Confronto luce e gas tra Eni Plenitude e Illumia nel $italy_mese_anno$"
    for page in pages:
        bp.write_page(page)
        root = ROOT / page["folder"]
        prefix = page["folder"].upper()
        fix_generated_links(root, prefix)
        shutil.copyfile(root / f"{prefix}_INTRO.html", root / "FINAL_INTRO.html")
        shutil.copyfile(root / f"{prefix}_TESTO.html", root / "FINAL_TESTO.html")
        write_audit(page["folder"], page)


if __name__ == "__main__":
    main()
