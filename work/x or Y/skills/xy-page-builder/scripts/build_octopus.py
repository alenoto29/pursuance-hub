#!/usr/bin/env python3
"""Generator for Plenitude-o-Octopus and Enel-o-Octopus.
Reuses functions from build_page.py."""
import sys, os, importlib.util

HERE = os.path.dirname(os.path.abspath(__file__))

# Read build_page.py source, strip top-level write_page() calls so importing
# does NOT regenerate PAGE1/PAGE2 etc. (they'd overwrite existing folders).
with open(os.path.join(HERE, "build_page.py")) as _f:
    _src = _f.read()
# Sentinel: replace each top-level "write_page(PAGE..." call site with a no-op.
import re as _re
_src = _re.sub(r'^write_page\((PAGE[A-Z0-9_]*)\)$', r'pass  # was write_page(\1)', _src, flags=_re.MULTILINE)
# Also disable conditional argv-driven calls (lines starting with "    write_page(...)").
_src = _re.sub(r'^(\s+)write_page\((PAGE[A-Z0-9_]*)\)$', r'\1pass  # was write_page(\2)', _src, flags=_re.MULTILINE)
# Also mute the trailing print("DONE")
bp = importlib.util.module_from_spec(importlib.util.spec_from_loader("build_page", loader=None))
bp.__dict__["__file__"] = os.path.join(HERE, "build_page.py")
exec(compile(_src, "build_page.py", "exec"), bp.__dict__)

REVIEWS = bp.REVIEWS

# ============== PAGE: PLENITUDE-O-OCTOPUS ==============
# Plenitude radar canonico: [93, 62, 70, 51, 77]
# Octopus radar (concordato con Alessandro): [78, 57, 57, 87, 82]
# Offerte: Plenitude Fixa Time Smart vs Octopus Fissa 12M
PAGE_PLENITUDE_OCTOPUS = {
    "folder": "plenitude-o-octopus",
    "name_a": "Eni Plenitude", "slug_a": "eni-plenitude",
    "name_b": "Octopus Energy", "slug_b": "octopus-energy",
    "vals_a": [93, 62, 70, 51, 77],
    "vals_b": [78, 57, 57, 87, 82],
    "intro": "<strong>Meglio Eni Plenitude o Octopus Energy</strong>? In questa guida confrontiamo <strong>Eni Plenitude</strong> e <strong>Octopus Energy</strong> su <strong>offerte luce e gas</strong>, <strong>prezzi reali</strong>, <strong>servizio clienti</strong> e <strong>recensioni</strong> verificate ad $italy_mese_anno$. Analizziamo cosa conviene davvero nel <strong>mercato libero</strong> guardando <strong>PUN</strong>, <strong>PSV</strong>, <strong>spread</strong>, <strong>costi fissi</strong> e gestione contrattuale &mdash; con dati ARERA e opinioni reali da Reddit.",
    "h2_main": "Meglio Eni Plenitude o Octopus Energy? Confronto offerte luce e gas, recensioni e convenienza",
    "p_intro_1": "Ad $italy_mese_anno$, sulla base delle stime mensili editoriali, <strong>Octopus Fissa 12M risulta sensibilmente pi&ugrave; conveniente di Eni Plenitude Fixa Time Smart su entrambe le componenti</strong> per un profilo domestico standard. Octopus ha materia prima luce e gas pi&ugrave; basse e canone leggermente pi&ugrave; contenuto, fattori che si traducono in una stima mensile complessiva pi&ugrave; leggera. Detto questo, il confronto tra i due fornitori non si gioca solo sul prezzo: Eni Plenitude ha brand riconoscibile a livello nazionale, ecosistema digitale maturo e un&#39;offerta certificata 100% green. Octopus Energy &egrave; un operatore digital-first nato nel Regno Unito, presente in Italia da pochi anni, con assistenza clienti su WhatsApp segnalata positivamente nelle recensioni Reddit e tariffe aggiornabili in itinere su richiesta dell&#39;utente.",
    "pro_a": '<li>&#9989; <strong>Energia 100% green certificata</strong>: Fixa Time Smart eroga energia da fonti rinnovabili con garanzie d&#39;origine sia su luce che su gas, prezzo bloccato 12 mesi.</li> <li>&#9989; <strong>Sconto canone primo anno</strong>: 84 &#8364; di sconto sulla quota fissa di commercializzazione su Fixa Time Smart, con ulteriore 5% sui corrispettivi a consumo in caso di addebito diretto.</li> <li>&#9989; <strong>Ecosistema app Plenitude</strong>: autolettura, gestione contratto, pagamento bollette e monitoraggio consumi disponibili senza chiamare il call center, con copertura nazionale omogenea.</li>',
    "con_a": '<li>&#9888;&#65039; <strong>Bolletta totale stimata pi&ugrave; alta</strong> di Octopus Fissa 12M su profilo domestico standard, con gap sensibile sia su luce che su gas.</li> <li>&#9888;&#65039; <strong>Prezzo materia prima gas elevato</strong>: 0,7050 &#8364;/Smc contro 0,48 &#8364;/Smc di Octopus, gap strutturale che pesa di pi&ugrave; per chi ha consumi gas elevati.</li> <li>&#9888;&#65039; <strong>Letture presunte in apertura contratto</strong>: alcuni utenti segnalano addebiti elevati nei primi mesi non corrispondenti al consumo reale, verifica sempre il primo consuntivo.</li>',
    "pro_b": '<li>&#9989; <strong>Bolletta totale pi&ugrave; leggera</strong> di Eni Plenitude Fixa Time Smart sulle stime editoriali per un profilo domestico standard, con vantaggio distribuito su luce e gas.</li> <li>&#9989; <strong>Energia 100% green</strong>: Octopus Fissa 12M Luce eroga energia da fonti rinnovabili con prezzo bloccato 12 mesi, attivazione completamente online.</li> <li>&#9989; <strong>Assistenza WhatsApp</strong>: alcuni utenti segnalano risposte rapide via messaggio per cambi tariffa e gestione contratto, senza passaggi telefonici prolungati.</li>',
    "con_b": '<li>&#9888;&#65039; <strong>Brand meno riconoscibile</strong>: Octopus Energy &egrave; presente in Italia da pochi anni, notoriet&agrave; sul mercato di massa inferiore a Eni Plenitude.</li> <li>&#9888;&#65039; <strong>Nessun punto fisico</strong>: assistenza esclusivamente online o via WhatsApp, chi vuole parlare con un operatore di persona non trova sportelli sul territorio.</li> <li>&#9888;&#65039; <strong>Catalogo offerte ridotto</strong>: poche formule attive sul Portale Offerte ARERA rispetto al ventaglio Eni Plenitude.</li>',
    "h2_offerte": "Conviene di pi&ugrave; Plenitude o Octopus? Offerte luce e gas a confronto",
    "p_offerte_1": "Sotto trovi le offerte flagship di Eni Plenitude e Octopus Energy ad $italy_mese_anno$ con le stime mensili editoriali su profilo domestico standard. Octopus Fissa 12M batte Plenitude Fixa Time Smart sia sulla luce che sul gas: il gap pi&ugrave; ampio si registra sul gas, dove la materia prima Octopus &egrave; significativamente pi&ugrave; bassa. Le stime sono editoriali e non sostituiscono un preventivo personalizzato &mdash; usa i link di scoperta per verificare le condizioni aggiornate sul sito di ciascun fornitore.",
    "h3_luce": "Offerte luce: Eni Plenitude Fixa Time Smart Luce vs Octopus Fissa 12M Luce",
    "luce_a_price": "46,00&#8364;",
    "luce_a_title": "Eni Plenitude Fixa Time Smart Luce",
    "luce_a_sub": "Stima mensile &middot; 0,1881 &#8364;/kWh fisso 12 mesi &middot; Canone 144 &#8364;/anno &middot; Energia 100% green &middot; Profilo 1.200 kWh/anno",
    "luce_b_price": "27,00&#8364;",
    "luce_b_title": "Octopus Fissa 12M Luce",
    "luce_b_sub": "Stima mensile &middot; 0,123 &#8364;/kWh monoraria fisso 12 mesi &middot; Canone 72 &#8364;/anno &middot; Energia 100% green &middot; Profilo 1.200 kWh/anno",
    "note_luce_a": '<li> <strong>Energia 100% green certificata</strong>: garanzie d&#39;origine europee, prezzo bloccato 12 mesi sulla componente luce.</li> <li> <strong>Sconto canone primo anno</strong>: quota fissa di commercializzazione ridotta di 84 &#8364; sui primi 12 mesi, con ulteriore 5% sui corrispettivi a consumo per chi sceglie l&#39;addebito diretto.</li> <li>&#9888;&#65039; Alcuni utenti segnalano letture presunte elevate in apertura contratto &mdash; verifica il primo consuntivo prima di pagare a fiducia.</li>',
    "note_luce_b": '<li>&#128176; <strong>Materia prima luce competitiva</strong>: 0,123 &#8364;/kWh fisso 12 mesi, sensibilmente pi&ugrave; bassa di Plenitude Fixa Time Smart Luce.</li> <li>&#127793; <strong>Energia 100% green</strong> da fonti rinnovabili a prezzo bloccato 12 mesi, attivazione esclusivamente online senza costi aggiuntivi.</li> <li> <strong>Tariffe aggiornabili in itinere</strong>: alcuni utenti segnalano la possibilit&agrave; di richiedere via WhatsApp il passaggio a una nuova offerta promozionale Octopus pi&ugrave; conveniente sul contratto in essere.</li>',
    "h3_gas": "Offerte gas: Eni Plenitude o Octopus per il gas",
    "gas_a_price": "83,00&#8364;",
    "gas_a_title": "Eni Plenitude Fixa Time Smart Gas",
    "gas_a_sub": "Stima mensile &middot; 0,7050 &#8364;/Smc fisso 12 mesi &middot; Canone 144 &#8364;/anno &middot; Profilo 800 Smc/anno",
    "gas_b_price": "55,00&#8364;",
    "gas_b_title": "Octopus Fissa 12M Gas",
    "gas_b_sub": "Stima mensile &middot; 0,48 &#8364;/Smc fisso 12 mesi &middot; Canone 84 &#8364;/anno &middot; Profilo 800 Smc/anno",
    "note_gas_a": '<li> <strong>Gestione centralizzata</strong>: per chi ha gi&agrave; la luce con Eni Plenitude, aggiungere il gas semplifica il monitoraggio da un&#39;unica area clienti.</li> <li>&#9888;&#65039; <strong>Prezzo materia prima sensibilmente sopra Octopus Fissa 12M Gas</strong>: gap strutturale che pesa di pi&ugrave; per chi accende i termosifoni nei mesi invernali.</li>',
    "note_gas_b": '<li>&#128176; <strong>Materia prima gas competitiva</strong>: 0,48 &#8364;/Smc fisso 12 mesi, tra i prezzi pi&ugrave; bassi del mercato libero ad $italy_mese_anno$.</li> <li> <strong>Stesso canone di Octopus Fissa 12M Luce</strong>: gestione contratto unificata se si attivano entrambe le forniture dual fuel.</li> <li> <strong>Prezzo bloccato 12 mesi</strong>: protezione contro oscillazioni del PSV per tutta la durata promozionale.</li>',
    "h3_reviews": "Eni Plenitude e Octopus Energy: recensioni e opinioni reali dei clienti",
    "reviews_a": REVIEWS["eni"],
    "reviews_b": REVIEWS["octopus"],
    "expert_p": "Per un profilo domestico standard, ad $italy_mese_anno$ <strong>Octopus Fissa 12M risulta pi&ugrave; conveniente di Eni Plenitude Fixa Time Smart su entrambe le componenti</strong> secondo le stime mensili editoriali, con il gap pi&ugrave; ampio concentrato sul gas dove la materia prima Octopus &egrave; significativamente pi&ugrave; bassa. Entrambe le offerte erogano energia certificata 100% green sulla luce e bloccano il prezzo per 12 mesi, quindi sul fattore sostenibilit&agrave; non c&#39;&egrave; vincitore. Il mio consiglio: se cerchi la bolletta pi&ugrave; leggera e gestione digitale agile via WhatsApp scegli Octopus Energy; se valorizzi un brand nazionale consolidato, lo sconto canone del primo anno e l&#39;ecosistema app pi&ugrave; maturo scegli Eni Plenitude Fixa Time Smart.",
    "expert_box1_title": "Se vuoi la bolletta pi&ugrave; leggera",
    "expert_box1_text": "<strong>Octopus Fissa 12M</strong> ha bolletta totale stimata pi&ugrave; leggera di Plenitude Fixa Time Smart su entrambe le componenti, con il gap pi&ugrave; ampio concentrato sul gas.",
    "expert_box2_title": "Se vuoi un brand nazionale",
    "expert_box2_text": "<strong>Eni Plenitude</strong> ha copertura nazionale omogenea su tutte le regioni italiane e un ecosistema digitale con app matura per la gestione contratto.",
    "expert_box3_title": "Se vuoi assistenza WhatsApp",
    "expert_box3_text": "<strong>Octopus Energy</strong> &egrave; segnalata positivamente per la gestione su WhatsApp: cambi tariffa e supporto clienti via messaggio senza passaggi telefonici prolungati.",
    "expert_box4_title": "Se consumi molto gas in inverno",
    "expert_box4_text": "<strong>Octopus Fissa 12M Gas</strong> a 0,48 &#8364;/Smc fisso 12 mesi: materia prima tra le pi&ugrave; basse del mercato libero, abbattimento diretto della componente energia in bolletta.",
}

# ============== PAGE: EDISON-O-OCTOPUS ==============
# Edison radar canonico: [82, 64, 77, 85, 81]
# Octopus radar concordato: [78, 57, 57, 87, 82]
PAGE_EDISON_OCTOPUS = {
    "folder": "edison-o-octopus",
    "name_a": "Edison Energia", "slug_a": "edison",
    "name_b": "Octopus Energy", "slug_b": "octopus-energy",
    "vals_a": [82, 64, 77, 85, 81],
    "vals_b": [78, 57, 57, 87, 82],
    "focus_keyword": "edison o octopus",
    "h1": "Meglio Edison o Octopus? Confronto offerte, prezzi e recensioni $italy_mese_anno$",
    "title_tag": "Meglio Edison o Octopus? Prezzi e offerte | papernest",
    "meta_description": "Meglio Edison o Octopus ad $italy_mese_anno$? Confronto offerte luce e gas, prezzi, pro e contro e recensioni reali.",
    "intro": "<strong>Meglio Edison o Octopus</strong>? Confrontiamo <strong>Edison Energia</strong> e <strong>Octopus Energy</strong> su <strong>offerte luce e gas</strong>, <strong>prezzi reali</strong>, <strong>servizio clienti</strong> e <strong>recensioni</strong> verificate ad $italy_mese_anno$. Guardiamo prezzi fissi, canoni, gestione digitale e canali di assistenza. Il confronto usa dati pubblici ARERA, pagine ufficiali e opinioni reali da Reddit, YouTube e X.",
    "h2_main": "Edison o Octopus: il verdetto",
    "p_intro_1": "Ad $italy_mese_anno$, <strong>Octopus Fissa 12M parte pi&ugrave; leggera sulla stima complessiva</strong>, soprattutto per il canone contenuto e per una materia prima gas competitiva. Edison Web resta molto forte se vuoi un fornitore nazionale con prezzi pubblicati in modo chiaro, brand storico e servizi aggiuntivi legati alla casa. La scelta dipende dal criterio principale: Octopus se vuoi spesa stimata pi&ugrave; bassa e assistenza digitale, Edison se preferisci un operatore pi&ugrave; riconoscibile e un percorso web con condizioni leggibili.",
    "pro_a": '<li>&#9989; <strong>Prezzi web pubblicati in modo chiaro</strong> su Edison Web Luce e Edison Web Gas.</li> <li>&#9989; <strong>Brand nazionale storico</strong>, con catalogo luce e gas ampio e servizi Edison Risolve collegati alla casa.</li> <li>&#9989; <strong>Attivazione online</strong> e gestione dual fuel coerente per luce e gas.</li>',
    "con_a": '<li>&#9888;&#65039; <strong>Canone più alto</strong> rispetto a Octopus Fissa 12M sul profilo standard.</li> <li>&#9888;&#65039; Alcuni utenti segnalano criticità su conguagli e assistenza post-attivazione.</li> <li>&#9888;&#65039; Le condizioni web possono cambiare spesso: controlla sempre validità e scheda economica.</li>',
    "pro_b": '<li>&#9989; <strong>Canone contenuto</strong> su luce e gas, utile per tenere bassa la stima su profilo domestico standard.</li> <li>&#9989; <strong>Energia luce 100% green</strong>, prezzo bloccato 12 mesi e attivazione completamente online.</li> <li>&#9989; <strong>Assistenza WhatsApp</strong>: alcuni utenti segnalano risposte rapide via messaggio.</li>',
    "con_b": '<li>&#9888;&#65039; <strong>Nessun punto fisico</strong>: assistenza soprattutto digitale o via messaggio.</li> <li>&#9888;&#65039; <strong>Brand più recente in Italia</strong>, con notorietà inferiore a Edison sul mercato di massa.</li> <li>&#9888;&#65039; Catalogo offerte più ridotto rispetto ai fornitori storici nazionali.</li>',
    "h2_offerte": "Le offerte luce e gas a confronto",
    "p_offerte_1": "Le card confrontano Edison Web e Octopus Fissa 12M su un profilo editoriale da 1.200 kWh e 800 Smc. Le stime servono per leggere gli ordini di grandezza e non sostituiscono un preventivo personalizzato. Prima della firma verifica sempre prezzo, durata, canone e riepilogo costi sul sito del fornitore.",
    "h3_luce": "Luce: Edison Web vs Octopus Fissa 12M",
    "luce_a_price": "30,00&#8364;",
    "luce_a_title": "Edison Web Luce",
    "luce_a_sub": "Stima mensile &middot; 0,114 &#8364;/kWh fisso 12 mesi &middot; Canone 100 &#8364;/anno &middot; Profilo 1.200 kWh/anno",
    "luce_b_price": "27,00&#8364;",
    "luce_b_title": "Octopus Fissa 12M Luce",
    "luce_b_sub": "Stima mensile &middot; 0,123 &#8364;/kWh fisso 12 mesi &middot; Canone 72 &#8364;/anno &middot; Energia 100% green &middot; Profilo 1.200 kWh/anno",
    "note_luce_a": '<li>&#128176; <strong>Materia prima luce competitiva</strong>, con prezzo fisso per 12 mesi.</li> <li>Condizioni web leggibili e percorso di attivazione online.</li> <li>&#9888;&#65039; Il canone annuo pesa più di Octopus sul profilo standard.</li>',
    "note_luce_b": '<li>&#127793; Energia elettrica da fonti rinnovabili e attivazione digitale.</li> <li>Canone più leggero di Edison, utile sui consumi luce medi.</li> <li>&#9888;&#65039; Se vuoi un punto fisico, Octopus non offre sportelli sul territorio.</li>',
    "h3_gas": "Gas: Edison Web vs Octopus Fissa 12M",
    "gas_a_price": "56,00&#8364;",
    "gas_a_title": "Edison Web Gas",
    "gas_a_sub": "Stima mensile &middot; 0,47 &#8364;/Smc fisso 12 mesi &middot; Canone 100 &#8364;/anno &middot; Profilo 800 Smc/anno",
    "gas_b_price": "55,00&#8364;",
    "gas_b_title": "Octopus Fissa 12M Gas",
    "gas_b_sub": "Stima mensile &middot; 0,48 &#8364;/Smc fisso 12 mesi &middot; Canone 84 &#8364;/anno &middot; Profilo 800 Smc/anno",
    "note_gas_a": '<li><strong>Materia prima gas vicina a Octopus</strong>, con prezzo fisso per 12 mesi.</li> <li>Gestione luce e gas nello stesso ecosistema Edison.</li> <li>&#9888;&#65039; Verifica area geografica e documenti economici prima della firma.</li>',
    "note_gas_b": '<li>&#128176; Stima gas leggermente più bassa grazie al canone annuo inferiore.</li> <li>Prezzo bloccato 12 mesi e gestione digitale del contratto.</li> <li>&#9888;&#65039; Assistenza senza sportelli: valuta se ti basta il canale online.</li>',
    "h3_reviews": "Recensioni e opinioni reali dei clienti",
    "reviews_a": REVIEWS["edison"],
    "reviews_b": REVIEWS["octopus"],
    "expert_p": "Per un profilo domestico standard, <strong>Octopus Fissa 12M e Edison Web sono vicine sul gas</strong>, mentre Octopus resta pi&ugrave; leggera sulla stima complessiva grazie al canone pi&ugrave; basso. Edison ha per&ograve; un vantaggio di riconoscibilit&agrave; e una proposta web facile da leggere. Il mio consiglio: scegli Octopus se vuoi ridurre la spesa stimata e gestire tutto online. Scegli Edison se preferisci un fornitore storico con offerta web chiara e servizi casa collegati.",
    "expert_box1_title": "Se guardi la stima totale",
    "expert_box1_text": "<strong>Octopus Fissa 12M</strong> parte leggermente avanti grazie al canone pi&ugrave; contenuto su luce e gas.",
    "expert_box2_title": "Se vuoi un brand storico",
    "expert_box2_text": "<strong>Edison Energia</strong> &egrave; pi&ugrave; riconoscibile sul mercato nazionale e propone un percorso web diretto.",
    "expert_box3_title": "Se vuoi assistenza digitale",
    "expert_box3_text": "<strong>Octopus Energy</strong> viene segnalata per supporto via WhatsApp e gestione online agile.",
    "expert_box4_title": "Prima della firma",
    "expert_box4_text": "Controlla sempre scheda economica, durata del prezzo fisso, canone e condizioni di rinnovo.",
}

# ============== PAGE: ENEL-O-OCTOPUS ==============
# Enel radar canonico: [96, 57, 85, 85, 72]
# Octopus radar concordato: [78, 57, 57, 87, 82]
PAGE_ENEL_OCTOPUS = {
    "folder": "enel-o-octopus",
    "name_a": "Enel Energia", "slug_a": "enel",
    "name_b": "Octopus Energy", "slug_b": "octopus-energy",
    "vals_a": [96, 57, 85, 85, 72],
    "vals_b": [78, 57, 57, 87, 82],
    "intro": "<strong>Meglio Enel Energia o Octopus Energy</strong>? In questa guida confrontiamo <strong>Enel Energia</strong> e <strong>Octopus Energy</strong> su <strong>offerte luce e gas</strong>, <strong>prezzi reali</strong>, <strong>servizio clienti</strong> e <strong>recensioni</strong> verificate ad $italy_mese_anno$. Analizziamo cosa conviene davvero nel <strong>mercato libero</strong> guardando <strong>PUN</strong>, <strong>PSV</strong>, <strong>spread</strong>, <strong>costi fissi</strong> e gestione contrattuale &mdash; con dati ARERA e opinioni reali da Reddit.",
    "h2_main": "Meglio Enel Energia o Octopus Energy? Confronto offerte luce e gas, recensioni e convenienza",
    "p_intro_1": "Ad $italy_mese_anno$, sulla base delle stime mensili editoriali, <strong>Octopus Fissa 12M risulta sensibilmente pi&ugrave; conveniente di Enel Fix Web su entrambe le componenti</strong> per un profilo domestico standard, con vantaggio distribuito su luce e gas. Il punto &egrave; che il prezzo non racconta tutta la storia: Enel Energia ha un catalogo offerte ampio sul mercato libero, un&#39;app strutturata e la rete capillare di Spazio Enel per chi vuole un punto fisico. Octopus Energy &egrave; un operatore digital-first di derivazione UK, presente in Italia da pochi anni, con assistenza WhatsApp segnalata positivamente nelle recensioni Reddit e tariffe aggiornabili in itinere su richiesta del cliente. La scelta dipende dal tuo criterio prevalente: se la priorit&agrave; &egrave; la bolletta pi&ugrave; leggera e una gestione full digital scegli Octopus; se cerchi brand nazionale, ampiezza di catalogo e assistenza fisica resta Enel Energia.",
    "pro_a": '<li>&#9989; <strong>Catalogo offerte ampio</strong> sul Portale Offerte ARERA per clienti domestici, tra i pi&ugrave; estesi del mercato libero italiano sia su luce che su gas.</li> <li>&#9989; <strong>App Enel Energia</strong>: autolettura, gestione contratto, pagamento bolletta e monitoraggio consumi disponibili da smartphone senza chiamare il call center.</li> <li>&#9989; <strong>Rete Spazio Enel</strong> con presenza fisica sul territorio italiano per chi preferisce parlare con un operatore di persona &mdash; Octopus Energy non offre la stessa copertura nazionale.</li>',
    "con_a": '<li>&#9888;&#65039; <strong>Bolletta totale stimata pi&ugrave; alta</strong> di Octopus Fissa 12M su un profilo domestico standard, con gap distribuito su luce e gas.</li> <li>&#9888;&#65039; <strong>Prezzo materia prima gas pi&ugrave; alto</strong>: 0,60 &#8364;/Smc su Enel Fix Web Gas contro 0,48 &#8364;/Smc di Octopus, gap che pesa di pi&ugrave; per consumi gas elevati.</li> <li>&#9888;&#65039; <strong>Servizio clienti</strong>: diverse recensioni online segnalano tempi di risoluzione lenti e difficolt&agrave; nel contatto con il call center.</li>',
    "pro_b": '<li>&#9989; <strong>Bolletta totale pi&ugrave; leggera</strong> di Enel Fix Web sulle stime editoriali per un profilo domestico standard, con vantaggio distribuito su entrambe le componenti.</li> <li>&#9989; <strong>Energia 100% green</strong>: Octopus Fissa 12M Luce eroga energia da fonti rinnovabili con prezzo bloccato 12 mesi, attivazione completamente online.</li> <li>&#9989; <strong>Assistenza WhatsApp</strong>: utenti segnalano cambi tariffa e supporto clienti gestiti via messaggio in pochi minuti, senza passaggi telefonici prolungati.</li>',
    "con_b": '<li>&#9888;&#65039; <strong>Nessun punto fisico</strong>: assistenza esclusivamente online o via WhatsApp, chi vuole parlare di persona con un operatore non trova sportelli Octopus sul territorio.</li> <li>&#9888;&#65039; <strong>Brand meno riconoscibile</strong>: Octopus Energy &egrave; presente in Italia da pochi anni, notoriet&agrave; sul mercato di massa inferiore al brand Enel.</li> <li>&#9888;&#65039; <strong>Catalogo offerte ridotto</strong>: poche formule attive sul Portale Offerte ARERA rispetto al ventaglio Enel.</li>',
    "h2_offerte": "Conviene di pi&ugrave; Enel o Octopus? Offerte luce e gas a confronto",
    "p_offerte_1": "Sotto trovi le offerte flagship di Enel Energia e Octopus Energy ad $italy_mese_anno$ con le stime mensili editoriali su profilo domestico standard. Octopus Fissa 12M batte Enel Fix Web sia sulla luce che sul gas: il gap si distribuisce su entrambe le componenti grazie a materia prima e canone pi&ugrave; bassi su Octopus. Le stime sono editoriali e non sostituiscono un preventivo personalizzato &mdash; usa i link di scoperta per verificare le condizioni aggiornate sul sito di ciascun fornitore.",
    "h3_luce": "Offerte luce: Enel Fix Web Luce vs Octopus Fissa 12M Luce",
    "luce_a_price": "39,00&#8364;",
    "luce_a_title": "Enel Fix Web Luce",
    "luce_a_sub": "Stima mensile &middot; 0,138 &#8364;/kWh monoraria fisso 12 mesi &middot; Canone 144 &#8364;/anno &middot; Profilo 1.200 kWh/anno",
    "luce_b_price": "27,00&#8364;",
    "luce_b_title": "Octopus Fissa 12M Luce",
    "luce_b_sub": "Stima mensile &middot; 0,123 &#8364;/kWh monoraria fisso 12 mesi &middot; Canone 72 &#8364;/anno &middot; Energia 100% green &middot; Profilo 1.200 kWh/anno",
    "note_luce_a": '<li> <strong>Ecosistema digitale completo</strong>: l&#39;app Enel Energia permette autolettura, pagamento bollette, gestione contratto e monitoraggio consumi senza chiamare il call center.</li> <li> <strong>Rete Spazio Enel</strong>: punti fisici sul territorio dove parlare con un operatore di persona, fattore distintivo per utenti che non si affidano solo al digitale.</li> <li> <strong>Prezzo bloccato 12 mesi</strong>: protezione contro oscillazioni del PUN per tutto il periodo promozionale.</li>',
    "note_luce_b": '<li>&#128176; <strong>Materia prima luce competitiva</strong>: 0,123 &#8364;/kWh fisso 12 mesi, sensibilmente pi&ugrave; bassa di Enel Fix Web Luce.</li> <li>&#127793; <strong>Energia 100% green</strong> da fonti rinnovabili a prezzo bloccato 12 mesi, attivazione esclusivamente online senza costi aggiuntivi.</li> <li> <strong>Tariffe aggiornabili in itinere</strong>: alcuni utenti segnalano la possibilit&agrave; di richiedere via WhatsApp il passaggio a una nuova offerta Octopus pi&ugrave; conveniente sul contratto in essere.</li>',
    "h3_gas": "Offerte gas: Enel o Octopus per il gas",
    "gas_a_price": "73,00&#8364;",
    "gas_a_title": "Enel Fix Web Gas",
    "gas_a_sub": "Stima mensile &middot; 0,60 &#8364;/Smc fisso 12 mesi &middot; Canone 144 &#8364;/anno &middot; Profilo 800 Smc/anno",
    "gas_b_price": "55,00&#8364;",
    "gas_b_title": "Octopus Fissa 12M Gas",
    "gas_b_sub": "Stima mensile &middot; 0,48 &#8364;/Smc fisso 12 mesi &middot; Canone 84 &#8364;/anno &middot; Profilo 800 Smc/anno",
    "note_gas_a": '<li> <strong>Gestione centralizzata</strong>: per chi ha gi&agrave; la luce con Enel, aggiungere il gas semplifica il monitoraggio da un&#39;unica area clienti.</li> <li>&#9888;&#65039; <strong>Prezzo materia prima sopra Octopus Fissa 12M Gas</strong>: gap che pesa di pi&ugrave; per chi accende i termosifoni nei mesi invernali su un profilo annuo standard.</li>',
    "note_gas_b": '<li>&#128176; <strong>Materia prima gas competitiva</strong>: 0,48 &#8364;/Smc fisso 12 mesi, tra i prezzi pi&ugrave; bassi del mercato libero ad $italy_mese_anno$.</li> <li> <strong>Stesso canone di Octopus Fissa 12M Luce</strong>: gestione contratto unificata se si attivano entrambe le forniture dual fuel.</li> <li> <strong>Prezzo bloccato 12 mesi</strong>: protezione contro oscillazioni del PSV per tutta la durata promozionale.</li>',
    "h3_reviews": "Enel Energia e Octopus Energy: recensioni e opinioni reali dei clienti",
    "reviews_a": REVIEWS["enel"],
    "reviews_b": REVIEWS["octopus"],
    "expert_p": "Per un profilo domestico standard, ad $italy_mese_anno$ <strong>Octopus Fissa 12M risulta pi&ugrave; conveniente di Enel Fix Web sia sulla luce che sul gas</strong> secondo le stime mensili editoriali. Il gap si distribuisce su entrambe le componenti grazie a materia prima e canone pi&ugrave; bassi su Octopus. Ma se per te contano gestione digitale matura, ampiezza del catalogo, capillarit&agrave; dei punti fisici e un ecosistema completo, <strong>Enel Energia ha un vantaggio strutturale</strong> che va oltre il prezzo &mdash; soprattutto per chi vuole un brand nazionale con reputazione consolidata e la rete Spazio Enel per il contatto umano. Il mio consiglio: se cerchi la bolletta pi&ugrave; leggera e una gestione digitale agile via WhatsApp scegli Octopus Energy; se valorizzi brand nazionale, ampiezza di catalogo e assistenza fisica scegli Enel Energia.",
    "expert_box1_title": "Se vuoi la bolletta pi&ugrave; leggera",
    "expert_box1_text": "<strong>Octopus Fissa 12M</strong> ha bolletta totale stimata pi&ugrave; leggera di Enel Fix Web su entrambe le componenti, con materia prima e canone pi&ugrave; bassi.",
    "expert_box2_title": "Se vuoi un brand nazionale",
    "expert_box2_text": "<strong>Enel Energia</strong> ha copertura nazionale omogenea, catalogo offerte ampio sul Portale Offerte ARERA e un ecosistema digitale con app matura.",
    "expert_box3_title": "Se vuoi assistenza WhatsApp",
    "expert_box3_text": "<strong>Octopus Energy</strong> gestisce cambi tariffa e supporto clienti via WhatsApp: utenti segnalano risposte rapide senza passaggi telefonici prolungati.",
    "expert_box4_title": "Se preferisci un punto fisico",
    "expert_box4_text": "La rete <strong>Spazio Enel</strong> ti permette di parlare con un operatore di persona &mdash; Octopus Energy non offre assistenza fisica sul territorio italiano.",
}


if __name__ == "__main__":
    arg = sys.argv[1] if len(sys.argv) > 1 else "all"
    if arg in ("plenitude-octopus", "all"):
        bp.write_page(PAGE_PLENITUDE_OCTOPUS)
    if arg in ("edison-octopus", "all"):
        bp.write_page(PAGE_EDISON_OCTOPUS)
    if arg in ("enel-octopus", "all"):
        bp.write_page(PAGE_ENEL_OCTOPUS)
    print("DONE")
