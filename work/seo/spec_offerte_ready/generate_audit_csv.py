#!/usr/bin/env python3
"""
Genera il CSV con istruzioni audit SEO in Colonna F per ogni offerta.
Legge il CSV originale e aggiunge le istruzioni per skill_offerta.
"""
import csv
import io

# ══════════════════════════════════════════════════════════════
# DATA: offerte con metadata per audit
# ══════════════════════════════════════════════════════════════

# Pattern H2 già usati nel page_registry
# A: 2x (Fixa Time, ENGIE PuntoFisso)
# B: 1x (Enel Fix)
# C: 1x (Enel Fix Web)
# D: 0x → prioritario
# E: 0x → prioritario

# Content angles già usati
# - Rapporto qualità-prezzo (Fixa Time)
# - Leadership prezzo kWh (ENGIE PuntoFisso)
# - Stabilità leader mercato (Enel Fix)
# - Digital-first (Enel Fix Web)

OFFERS = [
    # (fornitore, offerta, sul_sito, volume, pattern_h2, content_angle, angle_desc,
    #  competitors, kw_classiche, kw_secondarie, faq_paa, faq_niche, note_speciali)

    ("A2A", "A2A Easy", "NO", "100", "D", "Semplicità",
     "Offerta base senza fronzoli, attivazione rapida, gestione semplice. Enfatizzare la facilità d'uso e l'assenza di complicazioni contrattuali.",
     ["Edison World Luce", "Enel Fix", "Pulsee Luce Semplice"],
     ["a2a easy offerta", "a2a easy prezzo", "attivare a2a easy", "a2a easy luce e gas"],
     ["migliore offerta luce semplice 2026", "a2a easy opinioni", "a2a easy vs enel", "a2a offerte luce convenienti", "quanto costa a2a easy al mese", "offerte luce facili da attivare"],
     ["Quanto costa l'offerta A2A Easy al mese?", "A2A Easy conviene rispetto al mercato tutelato?", "Come si attiva l'offerta A2A Easy?", "A2A Easy include sia luce che gas?"],
     ["Cosa succede alla scadenza del contratto A2A Easy?", "Come si calcola la bolletta mensile con A2A Easy?", "A2A Easy prevede costi nascosti o penali di recesso?"],
     "Volume basso (100). Puntare su long-tail e brand awareness. A2A ha coverage limitata nel link_pool — usare link generici guide/comparazione per compensare."
    ),

    ("A2A", "Smart Casa", "NO", "260", "E", "Smart home / domotica",
     "Offerta pensata per la casa connessa e i dispositivi smart. Enfatizzare l'integrazione con la vita domestica moderna e il controllo dei consumi.",
     ["Enel Flex", "Octopus Flex Multioraria", "Sorgenia Next Energy Smart"],
     ["a2a smart casa offerta", "smart casa a2a prezzo", "attivare smart casa a2a", "a2a smart casa luce gas"],
     ["migliore offerta luce casa 2026", "a2a smart casa opinioni", "offerte luce per casa smart", "a2a smart casa vs enel flex", "quanto si risparmia con smart casa a2a", "offerte energia domotica"],
     ["Cos'è l'offerta Smart Casa di A2A?", "Smart Casa A2A conviene per chi ha domotica?", "Come funziona il prezzo dell'offerta Smart Casa?", "Smart Casa include servizi per la casa intelligente?"],
     ["Cosa succede al rinnovo di Smart Casa A2A?", "Come calcolare la bolletta con Smart Casa A2A?", "Smart Casa A2A offre monitoraggio consumi in tempo reale?"],
     "Volume medio (260). Il nome 'Smart Casa' suggerisce positioning tech — verificare se include servizi smart reali o è solo branding."
    ),

    ("A2A", "Smart Casa Plus", "NO", "30", "B", "Premium / servizi aggiuntivi",
     "Versione premium con servizi extra rispetto a Smart Casa base. Enfatizzare il valore aggiunto e i benefit esclusivi per chi vuole di più.",
     ["Enel Fix", "Edison World", "Pulsee Luce RELAX"],
     ["a2a smart casa plus offerta", "smart casa plus a2a prezzo", "attivare smart casa plus", "a2a smart casa plus luce gas"],
     ["differenza smart casa e smart casa plus a2a", "a2a smart casa plus opinioni", "offerte luce premium 2026", "a2a smart casa plus vs smart casa", "a2a offerte luce complete", "migliore offerta luce servizi inclusi"],
     ["Qual è la differenza tra Smart Casa e Smart Casa Plus di A2A?", "Smart Casa Plus A2A vale il costo extra?", "Quali servizi aggiuntivi include Smart Casa Plus?", "Smart Casa Plus A2A conviene per famiglie?"],
     ["Cosa succede alla scadenza di Smart Casa Plus?", "Come si calcola il costo mensile con Smart Casa Plus?", "Smart Casa Plus include assistenza tecnica prioritaria?"],
     "Volume molto basso (30). Differenziare chiaramente da Smart Casa base — il valore della pagina sta nel confronto interno A2A."
    ),

    ("ACEA", "Acea Fix", "NO", "1000", "D", "Prezzo fisso territoriale",
     "Offerta a prezzo fisso dal fornitore storico di Roma e Lazio. Enfatizzare la solidità territoriale, il radicamento locale e la garanzia di prezzo bloccato.",
     ["Enel Fix", "Edison World", "ENGIE Energia PuntoFisso"],
     ["acea fix offerta", "acea fix prezzo kwh", "attivare acea fix", "acea fix luce e gas"],
     ["migliore offerta luce prezzo fisso 2026", "acea fix opinioni", "acea fix vs enel fix", "acea offerte luce convenienti", "quanto costa acea fix al mese", "acea conviene come fornitore"],
     ["Quanto costa l'offerta Acea Fix al mese?", "Acea Fix conviene rispetto alle offerte a prezzo variabile?", "Come si attiva Acea Fix?", "Acea Fix è disponibile in tutta Italia?"],
     ["Cosa succede alla scadenza del prezzo fisso Acea Fix?", "Come si calcola la bolletta con Acea Fix?", "Acea Fix include gas naturale oltre alla luce?"],
     "Volume alto (1000). Keyword principale forte. ACEA ha buona coverage nel link_pool (recensioni, contatti, offerte, fasce orarie). Verificare copertura nazionale vs solo Lazio."
    ),

    ("ACEA", "Acea Trend", "NO", "-", "C", "Prezzo variabile / trend di mercato",
     "Offerta a prezzo indicizzato che segue l'andamento del mercato. Per consumatori consapevoli che vogliono beneficiare dei ribassi del PUN/PSV.",
     ["Enel Flex", "Edison Dynamic", "Octopus Flex Multioraria"],
     ["acea trend offerta", "acea trend prezzo", "attivare acea trend", "acea trend luce gas"],
     ["offerte luce prezzo variabile 2026", "acea trend opinioni", "acea trend vs enel flex", "offerte luce indicizzate convenienti", "come funziona prezzo variabile luce", "acea trend conviene"],
     ["Come funziona il prezzo variabile dell'Acea Trend?", "Acea Trend conviene quando il PUN è basso?", "Qual è la differenza tra Acea Fix e Acea Trend?", "Il prezzo dell'Acea Trend può aumentare senza limiti?"],
     ["Cosa succede se il PUN sale con Acea Trend?", "Come si calcola la bolletta con Acea Trend (prezzo variabile)?", "Acea Trend ha un tetto massimo di prezzo?"],
     "Volume non disponibile (-). Offerta a prezzo variabile — enfatizzare confronto con Acea Fix per cannibalizzazione interna. Spiegare bene PUN/PSV."
    ),

    ("ACEA", "Acea Sprint", "NO", "110", "E", "Velocità attivazione",
     "Attivazione ultra-rapida e processo semplificato. Per chi vuole cambiare fornitore senza attese e burocrazia.",
     ["Iren Quick", "Pulsee Luce Semplice", "A2A Easy"],
     ["acea sprint offerta", "acea sprint prezzo", "attivare acea sprint", "acea sprint luce gas"],
     ["offerte luce attivazione rapida 2026", "acea sprint opinioni", "acea sprint vs acea fix", "acea offerte luce veloci", "come attivare offerta luce velocemente", "acea sprint conviene"],
     ["Quanto è veloce l'attivazione di Acea Sprint?", "Acea Sprint costa più di Acea Fix?", "Come si attiva Acea Sprint online?", "Acea Sprint è adatta a chi trasloca?"],
     ["Cosa succede alla scadenza di Acea Sprint?", "Come si calcola il costo mensile con Acea Sprint?", "Acea Sprint prevede penali di recesso anticipato?"],
     "Volume basso (110). Il nome 'Sprint' suggerisce velocità — verificare se il prezzo è competitivo o se il selling point è solo la rapidità. Differenziare da Acea Fix."
    ),

    ("ALPERIA", "Alperia Home", "NO", "40", "C", "Green energy locale / Alto Adige",
     "Fornitore altoatesino 100% rinnovabile (idroelettrico). Enfatizzare l'origine locale dell'energia, la sostenibilità reale e il legame col territorio.",
     ["Sorgenia Next Energy Sunlight", "Octopus Fissa 12 Mesi", "ENGIE Energia PuntoFisso"],
     ["alperia home offerta", "alperia home prezzo", "attivare alperia home", "alperia offerte luce gas"],
     ["offerte luce green 2026", "alperia home opinioni", "alperia vs sorgenia green", "offerte luce rinnovabile convenienti", "alperia energia idroelettrica", "alperia conviene fuori alto adige"],
     ["Alperia Home è disponibile in tutta Italia?", "L'energia di Alperia è davvero 100% rinnovabile?", "Quanto costa Alperia Home rispetto alle offerte tradizionali?", "Alperia offre tariffe per seconda casa?"],
     ["Cosa succede al rinnovo di Alperia Home?", "Come si calcola la bolletta con Alperia Home?", "Alperia Home include compensazione CO2?"],
     "Volume molto basso (40). Fornitore di nicchia — coverage link_pool limitata (hub, contatti, tariffe). Puntare su keyword green/rinnovabile per intercettare audience eco-consapevole."
    ),

    ("EDISON", "Edison World", "NO", "1000", "D", "Brand heritage / tradizione italiana",
     "Edison è il più antico operatore energetico d'Italia. Enfatizzare l'affidabilità storica, la solidità del brand e la completezza dell'offerta.",
     ["Enel Fix", "ENGIE Energia PuntoFisso", "A2A Easy"],
     ["edison world offerta", "edison world prezzo kwh", "attivare edison world", "edison world luce e gas"],
     ["migliore offerta luce edison 2026", "edison world opinioni", "edison world vs enel fix", "edison offerte convenienti", "quanto costa edison world al mese", "edison conviene come fornitore"],
     ["Quanto costa l'offerta Edison World al mese?", "Edison World conviene rispetto a Enel Fix?", "Come si attiva Edison World?", "Edison World è a prezzo fisso o variabile?"],
     ["Cosa succede alla scadenza di Edison World?", "Come si calcola la bolletta con Edison World?", "Edison World include servizi Spendi & Riprendi?"],
     "Volume alto (1000). Edison ha buona coverage link_pool (recensioni, bolletta, disdetta, voltura, subentro, Spendi&Riprendi). Verificare se 'World' è il nome ufficiale attuale."
    ),

    ("EDISON", "Edison Dynamic", "SI", "1600", "ESISTENTE", "Flessibilità prezzo variabile",
     "PAGINA GIÀ ESISTENTE nel template (edison-dynamic-luce-e-gas). Pattern già assegnato nel registry. Verificare aggiornamento prezzi e dati.",
     ["Enel Flex", "Octopus Flex Multioraria", "Acea Trend"],
     ["edison dynamic offerta", "edison dynamic prezzo", "attivare edison dynamic", "edison dynamic luce e gas"],
     ["offerte luce prezzo variabile 2026", "edison dynamic opinioni", "edison dynamic vs enel flex", "offerte luce indicizzate PUN", "edison dynamic conviene", "edison dynamic quanto costa"],
     ["Come funziona il prezzo variabile di Edison Dynamic?", "Edison Dynamic conviene quando il PUN scende?", "Qual è la differenza tra Edison Dynamic e Edison World?", "Edison Dynamic ha un prezzo minimo garantito?"],
     ["Cosa succede se il PUN aumenta con Edison Dynamic?", "Come si calcola la bolletta con Edison Dynamic?", "Edison Dynamic include lo spread sul PUN?"],
     "PAGINA ESISTENTE — NON RICREARE. Verificare: (1) prezzi aggiornati su ARERA, (2) competitor table attuale, (3) FAQ ancora rilevanti. Se serve aggiornamento, usare skill_offerta in modalità update."
    ),

    ("EDISON", "Edison EasyFix", "NO", "90", "E", "Facilità + prezzo fisso",
     "Semplicità di Edison con prezzo fisso garantito. Per chi vuole la sicurezza del prezzo bloccato senza complicazioni. Mix tra facilità d'uso e stabilità.",
     ["A2A Easy", "Acea Fix", "Pulsee Luce Semplice"],
     ["edison easyfix offerta", "edison easyfix prezzo", "attivare edison easyfix", "edison easyfix luce gas"],
     ["offerte luce prezzo fisso semplici 2026", "edison easyfix opinioni", "edison easyfix vs edison world", "edison easyfix vs enel fix", "quanto costa edison easyfix", "edison offerte facili"],
     ["Qual è la differenza tra Edison EasyFix e Edison World?", "Edison EasyFix conviene per single e coppie?", "Come si attiva Edison EasyFix online?", "Edison EasyFix è a prezzo fisso 12 o 24 mesi?"],
     ["Cosa succede alla scadenza di Edison EasyFix?", "Come si calcola il costo mensile con Edison EasyFix?", "Edison EasyFix prevede sconti per attivazione online?"],
     "Volume basso (90). Differenziare chiaramente da Edison World e Edison Dynamic — il valore sta nel confronto interno Edison."
    ),

    ("ENEL", "Enel Flex", "NO", "7000", "D", "Flessibilità dal leader di mercato",
     "L'offerta a prezzo indicizzato di Enel, il brand più riconosciuto d'Italia. Per consumatori consapevoli che vogliono seguire il mercato con la sicurezza di Enel.",
     ["Edison Dynamic", "Octopus Flex Multioraria", "Acea Trend"],
     ["enel flex offerta", "enel flex prezzo", "attivare enel flex", "enel flex luce e gas"],
     ["enel flex opinioni recensioni", "enel flex vs enel fix", "enel flex prezzo variabile conviene", "offerte enel luce 2026", "enel flex quanto si risparmia", "enel flex vs edison dynamic"],
     ["Come funziona il prezzo variabile di Enel Flex?", "Enel Flex conviene più di Enel Fix?", "Qual è la differenza tra Enel Flex e Enel Fix?", "Il prezzo di Enel Flex segue il PUN?"],
     ["Cosa succede se il mercato sale con Enel Flex?", "Come calcolare la bolletta mensile con Enel Flex?", "Enel Flex ha un tetto massimo di prezzo?"],
     "VOLUME ALTISSIMO (7000) — keyword principale con enorme potenziale. ATTENZIONE cannibalizzazione con Enel Fix (già online) ed Enel Fix Web (template). Differenziare nettamente: Flex = variabile, Fix = fisso. Enel ha coverage link_pool enorme (30+ URL). Questa è la pagina più importante da creare per volume."
    ),

    ("ENEL", "Enel Fix", "SI", "1000", "ESISTENTE", "Stabilità leader mercato",
     "PAGINA GIÀ ESISTENTE nel template (enel-fix). Pattern B. Verificare aggiornamento prezzi e dati.",
     ["Iren 10 X 3", "Sorgenia Next Energy Sunlight", "A2A Smart Casa"],
     ["enel fix offerta", "enel fix prezzo kwh", "attivare enel fix", "enel fix luce e gas"],
     ["enel fix opinioni", "enel fix vs enel flex", "enel fix conviene 2026", "enel offerte prezzo fisso", "quanto costa enel fix al mese", "enel fix 24 mesi"],
     ["Il prezzo di Enel Fix è davvero bloccato 24 mesi?", "Enel Fix conviene rispetto al mercato tutelato?", "Come si attiva Enel Fix online?", "Enel Fix include lo sconto dual fuel?"],
     ["Cosa succede dopo i 24 mesi di Enel Fix?", "Come calcolare la bolletta con Enel Fix?", "Enel Fix prevede penali di recesso?"],
     "PAGINA ESISTENTE — NON RICREARE. Pattern B già assegnato. Verificare: (1) prezzi ARERA aggiornati, (2) competitor table, (3) scadenza offerta. Se serve aggiornamento, usare skill_offerta in modalità update."
    ),

    ("ENGIE", "Energia VedoChiaro", "NO", "150", "B", "Trasparenza totale",
     "Il nome 'VedoChiaro' parla da solo: trasparenza assoluta su prezzi, condizioni e costi. Per chi è stanco di sorprese in bolletta e vuole chiarezza.",
     ["Enel Fix", "A2A Easy", "Pulsee Luce RELAX"],
     ["engie vedochiaro offerta", "energia vedochiaro prezzo", "attivare vedochiaro engie", "engie vedochiaro luce gas"],
     ["offerte luce trasparenti 2026", "engie vedochiaro opinioni", "engie vedochiaro vs puntofisso", "engie offerte luce convenienti", "quanto costa vedochiaro engie", "engie conviene come fornitore"],
     ["Cos'è l'offerta Energia VedoChiaro di ENGIE?", "VedoChiaro ENGIE è a prezzo fisso o variabile?", "Come si attiva Energia VedoChiaro?", "Qual è la differenza tra VedoChiaro e PuntoFisso ENGIE?"],
     ["Cosa succede alla scadenza di Energia VedoChiaro?", "Come si calcola la bolletta con VedoChiaro?", "VedoChiaro ENGIE include costi nascosti?"],
     "Volume medio-basso (150). ATTENZIONE cannibalizzazione con ENGIE PuntoFisso (già nel registry). Differenziare nettamente l'angle: PuntoFisso = prezzo più basso, VedoChiaro = trasparenza. ENGIE ha buona coverage link_pool."
    ),

    ("ILLUMIA", "Energia Lunga Luce Easy Monoraria", "NO", "-", "C", "Durata estesa / sicurezza a lungo termine",
     "Offerta con prezzo fisso a lungo termine (il nome 'Lunga Luce' suggerisce >12 mesi). Per chi vuole protezione prolungata dalle oscillazioni di mercato.",
     ["Enel Fix", "Edison World", "Acea Fix"],
     ["illumia lunga luce easy offerta", "illumia lunga luce prezzo", "attivare illumia luce", "illumia offerte luce monoraria"],
     ["offerte luce prezzo fisso lungo termine 2026", "illumia opinioni", "illumia vs enel luce", "offerte luce monoraria convenienti", "illumia conviene come fornitore", "offerte luce durata 24 mesi"],
     ["Cos'è l'offerta Energia Lunga Luce Easy di Illumia?", "Per quanto tempo il prezzo è fisso con Illumia Lunga Luce?", "Illumia è un fornitore affidabile?", "Illumia Lunga Luce è monoraria: conviene?"],
     ["Cosa succede alla scadenza di Illumia Lunga Luce?", "Come si calcola la bolletta monoraria con Illumia?", "Illumia Lunga Luce prevede penali di uscita anticipata?"],
     "Volume non disponibile. Illumia ha coverage link_pool minima (solo hub e contatti) — compensare con link generici. Nome offerta molto lungo — nelle keyword usare versioni abbreviate. Solo LUCE (no gas) — la pagina sarà comunque unificata se esiste versione gas."
    ),

    ("ILLUMIA", "Gas Flex Prezzo Indicizzato non ARERA", "NO", "-", "D", "Indicizzazione gas alternativa",
     "Offerta gas con indicizzazione NON standard ARERA — probabilmente segue PSV o altro indice. Per utenti esperti che vogliono un'alternativa all'indicizzazione regolamentata.",
     ["Edison Dynamic", "Acea Trend", "Sorgenia Next Energy Sunlight"],
     ["illumia gas flex offerta", "illumia gas flex prezzo", "attivare illumia gas", "illumia gas indicizzato"],
     ["offerte gas prezzo variabile 2026", "illumia gas opinioni", "gas indicizzato non arera significato", "offerte gas PSV convenienti", "illumia gas vs edison gas", "offerte gas mercato libero 2026"],
     ["Cosa significa 'prezzo indicizzato non ARERA' di Illumia?", "Gas Flex Illumia conviene rispetto al gas a prezzo fisso?", "Come funziona l'indicizzazione del gas Illumia?", "Illumia Gas Flex segue il PSV o altro indice?"],
     ["Cosa succede se il prezzo del gas sale con Gas Flex Illumia?", "Come calcolare la bolletta gas con Gas Flex Illumia?", "Gas Flex Illumia ha un tetto massimo di spesa?"],
     "Volume non disponibile. Offerta SOLO GAS — verificare se Illumia ha un equivalente luce per unificare. Il 'non ARERA' è un punto chiave da spiegare: educativo per l'utente. Coverage link_pool Illumia minima."
    ),

    ("IREN", "Iren 10 X 3", "NO", "100", "E", "Risparmio strutturato a scaglioni",
     "Offerta con struttura a 3 scaglioni di prezzo (probabilmente 10% di sconto su 3 fasce). Per chi ha consumi diversificati durante la giornata.",
     ["Octopus Flex Multioraria", "Enel Flex", "Edison Dynamic"],
     ["iren 10x3 offerta", "iren 10x3 prezzo", "attivare iren 10x3", "iren 10x3 luce gas"],
     ["iren offerte luce convenienti 2026", "iren 10x3 opinioni", "iren 10x3 come funziona", "offerte luce a scaglioni 2026", "iren vs enel luce", "iren 10x3 quanto si risparmia"],
     ["Come funziona la struttura a scaglioni di Iren 10 X 3?", "Iren 10 X 3 conviene per chi consuma molto?", "Qual è il prezzo per ogni scaglione di Iren 10 X 3?", "Iren 10 X 3 è a prezzo fisso o variabile?"],
     ["Cosa succede al rinnovo di Iren 10 X 3?", "Come calcolare la bolletta con i 3 scaglioni Iren?", "Iren 10 X 3 prevede sconti cumulativi?"],
     "Volume basso (100). Iren ha coverage link_pool eccellente (30+ URL: bolletta, fasce orarie, autolettura, allaccio, voltura, mercato libero/tutelato). Il nome '10 X 3' va spiegato chiaramente — meccanismo pricing unico."
    ),

    ("IREN", "Iren Quick", "NO", "50", "B", "Attivazione istantanea",
     "Attivazione rapidissima senza burocrazia. Per chi vuole cambiare fornitore subito, magari durante un trasloco o urgenza.",
     ["Acea Sprint", "A2A Easy", "Pulsee Luce Semplice"],
     ["iren quick offerta", "iren quick prezzo", "attivare iren quick", "iren quick luce gas"],
     ["offerte luce attivazione veloce 2026", "iren quick opinioni", "iren quick vs iren revolution", "iren offerte semplici", "quanto costa iren quick", "iren quick conviene"],
     ["Quanto è veloce l'attivazione di Iren Quick?", "Iren Quick costa più delle altre offerte Iren?", "Come si attiva Iren Quick online?", "Iren Quick è adatta per traslochi?"],
     ["Cosa succede alla scadenza di Iren Quick?", "Come si calcola il costo mensile con Iren Quick?", "Iren Quick prevede penali se cambio fornitore?"],
     "Volume molto basso (50). Differenziare da Acea Sprint (stessa angle velocità) con focus su Iren come fornitore territoriale Nord Italia."
    ),

    ("IREN", "Iren Revolution", "NO", "200", "D", "Innovazione energetica",
     "Offerta innovativa di Iren con servizi smart e tecnologici. Per consumatori che vogliono andare oltre la semplice fornitura.",
     ["Sorgenia Next Energy Smart", "Octopus Fissa 12 Mesi", "A2A Smart Casa"],
     ["iren revolution offerta", "iren revolution prezzo", "attivare iren revolution", "iren revolution luce gas"],
     ["iren offerte innovative 2026", "iren revolution opinioni", "iren revolution come funziona", "iren vs sorgenia luce", "offerte luce innovative 2026", "iren revolution quanto costa"],
     ["Cos'è l'offerta Iren Revolution?", "Iren Revolution include servizi smart?", "Iren Revolution conviene rispetto a Iren 10 X 3?", "Come funziona il prezzo di Iren Revolution?"],
     ["Cosa succede al rinnovo di Iren Revolution?", "Come si calcola la bolletta con Iren Revolution?", "Iren Revolution include app o monitoraggio consumi?"],
     "Volume medio (200). Il nome 'Revolution' suggerisce positioning disruptive — verificare se include realmente servizi innovativi. Buona coverage link_pool Iren."
    ),

    ("NEN", "NeN Surf", "NO", "-", "E", "Canone fisso mensile / subscription model",
     "NeN funziona come un abbonamento: canone fisso mensile basato sui consumi stimati, conguaglio a fine anno. Modello Netflix dell'energia.",
     ["Pulsee Luce RELAX", "A2A Easy", "Enel Fix"],
     ["nen surf offerta", "nen surf prezzo", "attivare nen surf", "nen offerte luce gas"],
     ["nen come funziona abbonamento", "nen surf opinioni", "nen vs enel luce", "offerte luce canone fisso mensile", "nen conviene davvero", "nen surf quanto costa al mese"],
     ["Come funziona l'abbonamento NeN Surf?", "NeN Surf conviene rispetto alle offerte tradizionali?", "Cosa succede se consumo più del previsto con NeN?", "NeN è un fornitore affidabile?"],
     ["Come viene calcolato il conguaglio con NeN Surf?", "Quanto costa NeN Surf per una famiglia di 3 persone?", "NeN Surf prevede penali di uscita?"],
     "Volume non disponibile. NeN ha modello unico (subscription) — il contenuto educativo è fondamentale. Coverage link_pool minima (hub, contatti, recensioni). Grande potenziale long-tail su 'come funziona NeN'."
    ),

    ("OCTOPUS", "Octopus Flex Multioraria", "NO", "350", "B", "Ottimizzazione fasce orarie",
     "Offerta a prezzo variabile con tariffazione multioraria che premia chi sposta i consumi nelle fasce più economiche. Per consumatori attenti e flessibili.",
     ["Enel Flex", "Edison Dynamic", "Iren 10 X 3"],
     ["octopus flex multioraria offerta", "octopus flex prezzo", "attivare octopus flex", "octopus energy offerte luce"],
     ["offerte luce multioraria convenienti 2026", "octopus flex opinioni", "octopus vs enel flex", "offerte luce fasce orarie 2026", "octopus energy conviene", "octopus flex quanto si risparmia"],
     ["Come funziona la tariffazione multioraria di Octopus Flex?", "Octopus Flex conviene se lavoro da casa?", "Qual è il prezzo per fascia di Octopus Flex?", "Octopus Energy è un fornitore affidabile in Italia?"],
     ["Cosa succede al rinnovo di Octopus Flex Multioraria?", "Come calcolare il risparmio con le fasce orarie Octopus?", "Octopus Flex Multioraria include app per monitoraggio fasce?"],
     "Volume medio (350). Octopus Energy è nuovo in Italia — alto potenziale brand awareness. Non presente nel link_pool — usare solo link generici. Il multioraria è il selling point chiave."
    ),

    ("OCTOPUS", "Octopus Fissa 12 Mesi", "NO", "1000", "C", "Tech company + prezzo fisso",
     "La stabilità del prezzo fisso 12 mesi dall'azienda tech più customer-centric del mercato energetico. Enfatizzare la customer experience eccezionale e il supporto clienti.",
     ["Enel Fix", "ENGIE Energia PuntoFisso", "Acea Fix"],
     ["octopus fissa 12 mesi offerta", "octopus fissa 12m prezzo", "attivare octopus fissa", "octopus energy offerte prezzo fisso"],
     ["migliore offerta prezzo fisso 12 mesi 2026", "octopus fissa opinioni", "octopus fissa vs enel fix", "octopus energy conviene 2026", "quanto costa octopus fissa 12 mesi", "octopus energy italia recensioni"],
     ["Quanto costa Octopus Fissa 12 Mesi al mese?", "Octopus Fissa 12M conviene rispetto a Enel Fix?", "Come si attiva Octopus Fissa 12 Mesi?", "Octopus Energy è affidabile come fornitore?"],
     ["Cosa succede dopo i 12 mesi con Octopus Fissa?", "Come si calcola la bolletta con Octopus Fissa 12M?", "Octopus Fissa prevede penali di recesso?"],
     "Volume alto (1000). Keyword principale forte. Octopus non è nel link_pool — compensare con link generici comparazione/guide. Alto potenziale per keyword 'octopus energy italia'."
    ),

    ("PLENITUDE", "Trend Casa", "NO", "200", "E", "Prezzo indicizzato protetto per la casa",
     "Offerta a prezzo variabile di Plenitude pensata per la casa. Alternativa alla Fixa Time per chi preferisce seguire il mercato con il brand Plenitude/ENI.",
     ["Edison Dynamic", "Enel Flex", "Acea Trend"],
     ["plenitude trend casa offerta", "trend casa plenitude prezzo", "attivare trend casa plenitude", "plenitude trend casa luce gas"],
     ["plenitude offerte prezzo variabile 2026", "trend casa plenitude opinioni", "trend casa vs fixa time plenitude", "plenitude offerte luce 2026", "quanto costa trend casa plenitude", "plenitude trend casa conviene"],
     ["Cos'è l'offerta Trend Casa di Plenitude?", "Trend Casa conviene più di Fixa Time Plenitude?", "Come funziona il prezzo variabile di Trend Casa?", "Trend Casa Plenitude segue il PUN?"],
     ["Cosa succede se il PUN sale con Trend Casa?", "Come calcolare la bolletta con Trend Casa?", "Trend Casa ha un tetto massimo di prezzo?"],
     "Volume medio (200). ATTENZIONE cannibalizzazione con Fixa Time (già online, stesso fornitore). Differenziare nettamente: Fixa Time = fisso, Trend Casa = variabile. Plenitude ha coverage link_pool eccellente."
    ),

    ("PLENITUDE", "Fixa Time", "SI", "-", "ESISTENTE", "Rapporto qualità-prezzo",
     "PAGINA GIÀ ESISTENTE — è il REFERENCE TEMPLATE dell'intero sistema. Pattern A. Online su papernest.it.",
     ["Edison World", "Octopus Energy", "Enel Fix"],
     ["fixa time plenitude offerta", "fixa time prezzo kwh", "attivare fixa time", "plenitude fixa time luce gas"],
     ["fixa time plenitude opinioni", "fixa time vs enel fix", "plenitude offerte 2026", "fixa time conviene", "quanto costa fixa time al mese", "fixa time prezzo fisso"],
     ["Quanto costa la Fixa Time Plenitude al mese?", "Fixa Time conviene rispetto al mercato tutelato?", "Come si attiva la Fixa Time Plenitude?", "La Fixa Time include sia luce che gas?"],
     ["Cosa succede alla scadenza della Fixa Time?", "Come si calcola la bolletta con Fixa Time?", "La quota fissa di 60€/anno della Fixa Time è la più bassa?"],
     "PAGINA ESISTENTE — REFERENCE TEMPLATE. NON RICREARE NÉ MODIFICARE senza approvazione esplicita. Usare come benchmark per tutte le altre pagine."
    ),

    ("PLENITUDE", "Energia Sempre Più", "NO", "-", "C", "Vantaggi crescenti / loyalty",
     "Offerta con benefici che crescono nel tempo o con la fedeltà. Per clienti che vogliono essere premiati per la loro permanenza.",
     ["Enel Fix", "A2A Smart Casa Plus", "Edison World"],
     ["plenitude energia sempre piu offerta", "energia sempre piu prezzo", "attivare energia sempre piu", "plenitude sempre piu luce gas"],
     ["plenitude offerte luce 2026", "energia sempre piu opinioni", "energia sempre piu vs fixa time", "plenitude programma fedelta energia", "energia sempre piu conviene", "offerte luce con vantaggi crescenti"],
     ["Cos'è l'offerta Energia Sempre Più di Plenitude?", "Quali vantaggi crescenti offre Energia Sempre Più?", "Energia Sempre Più conviene rispetto a Fixa Time?", "Come funziona il programma fedeltà Plenitude?"],
     ["Cosa succede al rinnovo di Energia Sempre Più?", "Come si calcola il risparmio con Energia Sempre Più nel tempo?", "Energia Sempre Più prevede sconti per chi resta?"],
     "Volume non disponibile. ATTENZIONE cannibalizzazione con Fixa Time e Trend Casa (stesso fornitore). Trovare angle unico: loyalty/vantaggi crescenti. Plenitude ha ottima coverage link_pool."
    ),

    ("PULSEE", "Pulsee Luce RELAX", "NO", "500", "D", "Zero pensieri / gestione automatica",
     "Offerta senza pensieri con gestione automatizzata della fornitura. Tutto digitale, tutto semplice. Per chi vuole dimenticarsi della bolletta.",
     ["NeN Surf", "A2A Easy", "Enel Fix"],
     ["pulsee luce relax offerta", "pulsee relax prezzo", "attivare pulsee relax", "pulsee offerte luce gas"],
     ["offerte luce zero pensieri 2026", "pulsee luce relax opinioni", "pulsee vs enel luce", "pulsee conviene come fornitore", "quanto costa pulsee relax al mese", "pulsee relax vs pulsee per te"],
     ["Cos'è l'offerta Pulsee Luce RELAX?", "Pulsee è un fornitore affidabile?", "Come funziona la gestione automatica di Pulsee RELAX?", "Pulsee RELAX conviene per single?"],
     ["Cosa succede alla scadenza di Pulsee Luce RELAX?", "Come si calcola la bolletta con Pulsee RELAX?", "Pulsee RELAX prevede domiciliazione obbligatoria?"],
     "Volume medio (500). Pulsee è brand giovane/digital di Axpo. Coverage link_pool minima (hub, area clienti, recensioni). Differenziare da Pulsee PER TE e Semplice — RELAX = automatizzazione."
    ),

    ("PULSEE", "Pulsee Luce PER TE", "NO", "-", "E", "Personalizzazione / offerta su misura",
     "Offerta personalizzabile in base al profilo di consumo. Per chi vuole una tariffa tagliata sulle proprie esigenze, non una taglia unica.",
     ["Sorgenia Next Energy Smart", "A2A Smart Casa", "NeN Surf"],
     ["pulsee luce per te offerta", "pulsee per te prezzo", "attivare pulsee per te", "pulsee per te luce gas"],
     ["offerte luce personalizzate 2026", "pulsee per te opinioni", "pulsee per te vs pulsee relax", "offerte luce su misura", "pulsee per te conviene", "pulsee per te come funziona"],
     ["Come funziona la personalizzazione di Pulsee Luce PER TE?", "Pulsee PER TE costa più di Pulsee RELAX?", "Quali parametri si possono personalizzare con Pulsee PER TE?", "Pulsee PER TE conviene per famiglie numerose?"],
     ["Cosa succede al rinnovo di Pulsee Luce PER TE?", "Come si calcola il prezzo personalizzato con Pulsee PER TE?", "Pulsee PER TE include opzioni green?"],
     "Volume non disponibile. Differenziare da RELAX (automatizzazione) e Semplice (minimalismo). Il selling point è la personalizzazione."
    ),

    ("PULSEE", "Pulsee Luce Semplice", "NO", "-", "B", "Minimalismo essenziale",
     "L'offerta più basica di Pulsee: niente fronzoli, prezzo chiaro, zero complicazioni. Per chi vuole solo energia a un buon prezzo.",
     ["A2A Easy", "Acea Sprint", "Iren Quick"],
     ["pulsee luce semplice offerta", "pulsee semplice prezzo", "attivare pulsee semplice", "pulsee offerte base luce"],
     ["offerte luce economiche semplici 2026", "pulsee semplice opinioni", "pulsee semplice vs pulsee relax", "offerte luce base senza fronzoli", "pulsee semplice conviene", "pulsee semplice quanto costa"],
     ["Cos'è l'offerta Pulsee Luce Semplice?", "Pulsee Semplice è la più economica di Pulsee?", "Come si attiva Pulsee Luce Semplice?", "Qual è la differenza tra le offerte Pulsee?"],
     ["Cosa succede alla scadenza di Pulsee Semplice?", "Come si calcola la bolletta con Pulsee Semplice?", "Pulsee Semplice include solo luce o anche gas?"],
     "Volume non disponibile. Tre offerte Pulsee nello sheet — il contenuto educativo sul fornitore va distribuito tra le 3 pagine senza ripetizioni. Semplice = la entry-level."
    ),

    ("SORGENIA", "Sorgenia Next Energy Sunlight", "NO", "1370", "D", "100% solare / energia verde premium",
     "Offerta 100% energia da fonti rinnovabili (focus solare). Per consumatori eco-consapevoli che vogliono un impatto ambientale positivo reale, non greenwashing.",
     ["Alperia Home", "Octopus Fissa 12 Mesi", "ENGIE Energia PuntoFisso"],
     ["sorgenia next energy sunlight offerta", "sorgenia sunlight prezzo", "attivare sorgenia sunlight", "sorgenia offerte luce gas green"],
     ["offerte luce 100% rinnovabile 2026", "sorgenia sunlight opinioni", "sorgenia vs octopus energy", "sorgenia next energy sunlight conviene", "migliore offerta luce verde 2026", "sorgenia sunlight quanto costa"],
     ["L'energia di Sorgenia Next Energy Sunlight è davvero 100% solare?", "Sorgenia Sunlight conviene rispetto a offerte tradizionali?", "Come si attiva Sorgenia Next Energy Sunlight?", "Sorgenia è un fornitore affidabile per il green?"],
     ["Cosa succede al rinnovo di Sorgenia Sunlight?", "Come calcolare la bolletta con Sorgenia Sunlight?", "Sorgenia Sunlight include compensazione CO2?"],
     "Volume alto (1370). Keyword green ad alto potenziale. Sorgenia ha buona coverage link_pool (hub, offerte, recensioni, voltura, subentro, area clienti). Differenziare da Alperia (locale/idroelettrico) con focus su solare/nazionale."
    ),

    ("SORGENIA", "Sorgenia Next Energy Smart", "NO", "20", "C", "Digital-native / app-first",
     "Offerta con gestione completamente digitale e app avanzata. Per utenti tech-savvy che vogliono controllare tutto dallo smartphone.",
     ["Pulsee Luce PER TE", "A2A Smart Casa", "NeN Surf"],
     ["sorgenia next energy smart offerta", "sorgenia smart prezzo", "attivare sorgenia smart", "sorgenia offerte luce digitali"],
     ["offerte luce gestione app 2026", "sorgenia smart opinioni", "sorgenia smart vs sorgenia sunlight", "offerte luce digitali convenienti", "sorgenia smart conviene", "sorgenia smart come funziona"],
     ["Cos'è l'offerta Sorgenia Next Energy Smart?", "Sorgenia Smart conviene rispetto a Sunlight?", "Come funziona l'app Sorgenia per Next Energy Smart?", "Sorgenia Smart è a prezzo fisso o variabile?"],
     ["Cosa succede al rinnovo di Sorgenia Smart?", "Come si calcola la bolletta con Sorgenia Smart?", "Sorgenia Smart include monitoraggio consumi real-time?"],
     "Volume molto basso (20). Differenziare da Sunlight (green premium) — Smart = gestione digitale. Rischio cannibalizzazione interna basso (volumi diversi e angle diverso)."
    ),
]

# ══════════════════════════════════════════════════════════════
# H2 TEMPLATES per pattern
# ══════════════════════════════════════════════════════════════

H2_TEMPLATES = {
    "D": {
        "S1": 'Quanto costa {offerta}? Prezzi e condizioni 2026',
        "S2": '{offerta}: termini contrattuali e diritti del consumatore',
        "S3": '{offerta}: le recensioni di chi l\'ha attivata',
        "S4": 'Alternative {fornitore}: le altre tariffe 2026',
        "S5": 'Tutto quello che devi sapere sulla {offerta}',
        "S6": 'Migliori offerte luce 2026: dove si posiziona {offerta}',
        "S7": 'Chi dovrebbe scegliere {offerta}?',
        "S8": '{offerta}: come attivarla in 4 step',
        "S9": '{offerta} di {fornitore}: domande e risposte',
    },
    "E": {
        "S1": 'Scheda {offerta}: prezzi aggiornati marzo 2026',
        "S2": 'Come funziona il contratto {offerta} di {fornitore}',
        "S3": 'Cosa pensano i clienti della {offerta}?',
        "S4": 'Offerte {fornitore} 2026: quale scegliere?',
        "S5": '{offerta} spiegata: prezzo, calcolo e vantaggi',
        "S6": '{offerta} a confronto: prezzi e vantaggi vs competitor',
        "S7": '{offerta}: per quali famiglie conviene davvero',
        "S8": 'Guida all\'attivazione della {offerta}',
        "S9": 'Hai dubbi sulla {offerta}? Ecco le risposte',
    },
    "B": {
        "S1": 'Prezzi e condizioni {offerta} 2026: la scheda completa',
        "S2": 'Cosa prevede il contratto {offerta}?',
        "S3": 'Recensioni {offerta}: cosa dicono i clienti',
        "S4": 'Le offerte {fornitore} a confronto 2026',
        "S5": '{offerta}: come funziona e cosa include',
        "S6": 'Confronto {offerta} con le tariffe più convenienti 2026',
        "S7": 'A chi conviene {offerta}?',
        "S8": 'Attivazione {offerta}: la guida passo passo',
        "S9": '{offerta}: le risposte alle domande più comuni',
    },
    "C": {
        "S1": '{offerta} di {fornitore}: costi, durata e dettagli',
        "S2": 'Durata, recesso e garanzie: il contratto {offerta}',
        "S3": 'Esperienza clienti con {offerta} di {fornitore}',
        "S4": '{fornitore}: tutte le offerte luce e gas disponibili',
        "S5": 'Come funziona {offerta} di {fornitore}?',
        "S6": '{offerta} conviene? Il confronto con i competitor',
        "S7": '{offerta}: i profili di consumo ideali',
        "S8": 'Come passare a {offerta} di {fornitore}',
        "S9": 'FAQ {offerta}: tutto quello che devi sapere',
    },
}

# Link interni per fornitore (dal link_pool)
SUPPLIER_LINKS = {
    "A2A": [
        ("/luce-gas/fornitori-energia-elettrica/a2a/", "A2A Energia"),
        ("/luce-gas/fornitori-energia-elettrica/a2a/offerte/", "offerte A2A"),
        ("/luce-gas/fornitori-energia-elettrica/a2a/numero-verde-contatti-assistenza/", "contatti A2A"),
        ("/luce-gas/fornitori-energia-elettrica/a2a/area-clienti/", "area clienti A2A"),
        ("/luce-gas/fornitori-energia-elettrica/a2a/bolletta/", "bolletta A2A"),
    ],
    "ACEA": [
        ("/luce-gas/fornitori-energia-elettrica/acea/", "Acea Energia"),
        ("/luce-gas/fornitori-energia-elettrica/acea/offerte/", "offerte Acea"),
        ("/luce-gas/fornitori-energia-elettrica/acea/contatti-numero-verde-assistenza/", "contatti Acea"),
        ("/luce-gas/fornitori-energia-elettrica/acea/recensioni/", "recensioni Acea"),
        ("/luce-gas/fornitori-energia-elettrica/acea/fasce-orarie/", "fasce orarie Acea"),
    ],
    "ALPERIA": [
        ("/luce-gas/fornitori-energia-elettrica/alperia/", "Alperia"),
        ("/luce-gas/fornitori-energia-elettrica/alperia/numero-verde-contatti-assistenza/", "contatti Alperia"),
        ("/luce-gas/fornitori-energia-elettrica/alperia/tariffe/", "tariffe Alperia"),
    ],
    "EDISON": [
        ("/luce-gas/fornitori-energia-elettrica/edison/", "Edison Energia"),
        ("/luce-gas/fornitori-energia-elettrica/edison/offerte/", "offerte Edison"),
        ("/luce-gas/fornitori-energia-elettrica/edison/recensioni/", "recensioni Edison"),
        ("/luce-gas/fornitori-energia-elettrica/edison/numero-verde-contatti-assistenza/", "contatti Edison"),
        ("/luce-gas/fornitori-energia-elettrica/edison/bolletta/", "bolletta Edison"),
    ],
    "ENEL": [
        ("/luce-gas/fornitori-energia-elettrica/enel/", "Enel Energia"),
        ("/luce-gas/fornitori-energia-elettrica/enel/offerte/", "offerte Enel"),
        ("/luce-gas/fornitori-energia-elettrica/enel/conviene/", "Enel conviene"),
        ("/luce-gas/fornitori-energia-elettrica/enel/numero-verde-contatti-assistenza/", "contatti Enel"),
        ("/luce-gas/fornitori-energia-elettrica/enel/fasce-orarie/", "fasce orarie Enel"),
    ],
    "ENGIE": [
        ("/luce-gas/fornitori-energia-elettrica/engie/", "ENGIE Italia"),
        ("/luce-gas/fornitori-energia-elettrica/engie/offerte/", "offerte ENGIE"),
        ("/luce-gas/fornitori-energia-elettrica/engie/recensioni/", "recensioni ENGIE"),
        ("/luce-gas/fornitori-energia-elettrica/engie/numero-verde-contatti-assistenza/", "contatti ENGIE"),
        ("/luce-gas/fornitori-energia-elettrica/engie/app/", "app ENGIE"),
    ],
    "ILLUMIA": [
        ("/luce-gas/fornitori-energia-elettrica/illumia/", "Illumia"),
        ("/luce-gas/fornitori-energia-elettrica/illumia/numero-verde-contatti-assistenza/", "contatti Illumia"),
        ("/luce-gas/fornitori-energia-elettrica/illumia/area-clienti/", "area clienti Illumia"),
    ],
    "IREN": [
        ("/luce-gas/fornitori-energia-elettrica/iren/", "Iren Luce Gas"),
        ("/luce-gas/fornitori-energia-elettrica/iren/offerte/", "offerte Iren"),
        ("/luce-gas/fornitori-energia-elettrica/iren/recensioni/", "recensioni Iren"),
        ("/luce-gas/fornitori-energia-elettrica/iren/contatti/numero-verde/", "contatti Iren"),
        ("/luce-gas/fornitori-energia-elettrica/iren/bolletta/", "bolletta Iren"),
    ],
    "NEN": [
        ("/luce-gas/fornitori-energia-elettrica/nen/", "NeN Energia"),
        ("/luce-gas/fornitori-energia-elettrica/nen/numero-verde-contatti-assistenza/", "contatti NeN"),
        ("/luce-gas/fornitori-energia-elettrica/nen/recensioni/", "recensioni NeN"),
    ],
    "OCTOPUS": [
        # Octopus non è nel link_pool — link generici
    ],
    "PLENITUDE": [
        ("/luce-gas/fornitori-energia-elettrica/eni-plenitude/", "Plenitude (ENI)"),
        ("/luce-gas/fornitori-energia-elettrica/eni-plenitude/offerte/", "offerte Plenitude"),
        ("/luce-gas/fornitori-energia-elettrica/eni-plenitude/recensioni/", "recensioni Plenitude"),
        ("/luce-gas/fornitori-energia-elettrica/eni-plenitude/numero-verde-contatti-assistenza/", "contatti Plenitude"),
        ("/luce-gas/fornitori-energia-elettrica/eni-plenitude/bolletta/", "bolletta Plenitude"),
    ],
    "PULSEE": [
        ("/luce-gas/fornitori-energia-elettrica/pulsee/", "Pulsee Energia"),
        ("/luce-gas/fornitori-energia-elettrica/pulsee/area-clienti/", "area clienti Pulsee"),
        ("/luce-gas/fornitori-energia-elettrica/pulsee/recensioni/", "recensioni Pulsee"),
    ],
    "SORGENIA": [
        ("/luce-gas/fornitori-energia-elettrica/sorgenia/", "Sorgenia"),
        ("/luce-gas/fornitori-energia-elettrica/sorgenia/offerte/", "offerte Sorgenia"),
        ("/luce-gas/fornitori-energia-elettrica/sorgenia/recensioni/", "recensioni Sorgenia"),
        ("/luce-gas/fornitori-energia-elettrica/sorgenia/numero-verde-contatti-assistenza/", "contatti Sorgenia"),
        ("/luce-gas/fornitori-energia-elettrica/sorgenia/voltura/", "voltura Sorgenia"),
    ],
}

# Link generici (guide, comparazione, operative) — da distribuire
GENERIC_LINKS = [
    ("/luce-gas/guida/meglio-prezzo-fisso-indicizzato/", "prezzo fisso vs indicizzato"),
    ("/luce-gas/mercato-energetico/mercato-libero/", "mercato libero"),
    ("/luce-gas/mercato-energetico/arera/", "ARERA"),
    ("/luce-gas/mercato-energetico/pun/", "PUN"),
    ("/luce-gas/bolletta/luce/", "bolletta luce"),
    ("/luce-gas/bolletta/gas/", "bolletta gas"),
    ("/luce-gas/bolletta/costo-medio-bolletta-luce/", "costo medio bolletta"),
    ("/luce-gas/compara/offerte-luce/", "confronto offerte luce"),
    ("/luce-gas/compara/offerte-gas/", "confronto offerte gas"),
    ("/luce-gas/compara/offerte-luce/monorarie/", "offerte monorarie"),
    ("/luce-gas/compara/offerte-luce/biorarie/", "offerte biorarie"),
    ("/luce-gas/compara/offerte-dual-convenienti/", "offerte dual fuel"),
    ("/luce-gas/compara/offerte-green/", "offerte green"),
    ("/luce-gas/cambio-fornitore-luce-gas/", "cambio fornitore"),
    ("/luce-gas/guida/calcolo-costo-luce/", "calcolatore costo luce"),
    ("/luce-gas/costo-luce-kwh/", "costo luce kWh"),
    ("/luce-gas/offerte-luce-piu-convenienti-mercato-libero/", "offerte più convenienti"),
    ("/luce-gas/compara/migliori-offerte-luce/", "migliori offerte luce"),
    ("/luce-gas/compara/migliori-offerte-gas/", "migliori offerte gas"),
    ("/luce-gas/guida/differenza-fornitori-distributori/", "fornitori vs distributori"),
]


def build_instructions(offer):
    """Genera le istruzioni audit per una singola offerta."""
    (fornitore, offerta, sul_sito, volume, pattern, angle_name, angle_desc,
     competitors, kw_class, kw_sec, faq_paa, faq_niche, note) = offer

    # Per offerte già esistenti, istruzioni diverse
    if pattern == "ESISTENTE":
        return (
            f"══ PAGINA ESISTENTE — {offerta} di {fornitore} ══\n"
            f"STATUS: già generata e/o online. NON ricreare.\n"
            f"AZIONE: verificare aggiornamento dati (prezzi ARERA, competitor, scadenze).\n"
            f"Se serve update → usare skill_offerta.md in modalità aggiornamento.\n"
            f"Content angle attuale: {angle_name} — {angle_desc}\n"
            f"Competitor table: {', '.join(competitors)}\n"
            f"NOTE: {note}"
        )

    # H2 directives
    h2_lines = []
    if pattern in H2_TEMPLATES:
        for sez in ["S1","S2","S3","S4","S5","S6","S7","S8","S9"]:
            h2 = H2_TEMPLATES[pattern][sez].format(offerta=offerta.strip(), fornitore=fornitore)
            h2_lines.append(f"  {sez}: \"{h2}\"")

    # Link interni
    supplier_links = SUPPLIER_LINKS.get(fornitore, [])
    # Selezionare 4-5 link generici diversificati per ogni offerta (usando hash per variare)
    import hashlib
    h = int(hashlib.md5(offerta.encode()).hexdigest(), 16)
    generic_subset = []
    indices = list(range(len(GENERIC_LINKS)))
    # Shuffle deterministico basato sull'offerta
    for i in range(len(indices)):
        j = (h + i * 7) % len(indices)
        indices[i], indices[j] = indices[j], indices[i]
    generic_subset = [GENERIC_LINKS[indices[i]] for i in range(min(7, len(GENERIC_LINKS)))]

    link_lines = []
    for url, anchor in supplier_links[:5]:
        link_lines.append(f"  FORNITORE: {url} → \"{anchor}\"")
    for url, anchor in generic_subset[:7]:
        link_lines.append(f"  GENERICO: {url} → \"{anchor}\"")

    instructions = f"""══ AUDIT SEO — {offerta.strip()} di {fornitore} ══
TIPO: dual_fuel (luce+gas in pagina unica)
STATUS: {'aggiornamento' if sul_sito == 'SI' else 'nuova creazione'}
VOLUME MAIN KW: {volume}
PATTERN H2: {pattern}
CONTENT ANGLE: {angle_name} — {angle_desc}

▸ KEYWORD STRATEGY (40% classiche / 60% secondarie)
CLASSICHE (branded+transazionali) [{len(kw_class)} kw]:
{chr(10).join(f'  • {kw}' for kw in kw_class)}
SECONDARIE (info+long-tail+comparison) [{len(kw_sec)} kw]:
{chr(10).join(f'  • {kw}' for kw in kw_sec)}

▸ H2 DIRECTIVES (Pattern {pattern})
{chr(10).join(h2_lines)}

▸ COMPETITOR TABLE (SEZ.6)
{chr(10).join(f'  {i+1}. {c}' for i, c in enumerate(competitors))}

▸ LINK INTERNI (12-15 totali, ≥70% freschi vs altre pagine)
{chr(10).join(link_lines)}

▸ FAQ SEEDS (7 totali)
PAA (4 — da verificare con WebSearch reale):
{chr(10).join(f'  {i+1}. {q}' for i, q in enumerate(faq_paa))}
NICHE (3):
{chr(10).join(f'  {i+5}. {q}' for i, q in enumerate(faq_niche))}

▸ ISTRUZIONI MERGE LUCE+GAS
La pagina papernest è UNICA per luce e gas. Segugio ha pagine separate.
L'agente DEVE:
1. Cercare la pagina Segugio LUCE e GAS per questa offerta
2. Estrarre keyword da entrambe e unificarle nel cluster
3. Nel codice_intro: toggle fuel type (luce/gas) con prezzi separati
4. Nel codice_testo: tabella info con ENTRAMBI i prezzi, FAQ che coprono sia luce che gas
5. Se l'offerta esiste solo per luce O solo per gas su Segugio, documentarlo

▸ PRE-ANALISI (skill_pre_analisi.md)
Prima di generare HTML, eseguire skill_pre_analisi con:
- Nome offerta: {offerta.strip()}
- 5 keyword target: le prime 3 classiche + le prime 2 secondarie
- Verificare cannibalizzazione con GSC
- Verificare H2 uniqueness vs page_registry.md
- Produrre Differentiation Report → approvazione → poi skill_offerta.md

▸ NOTE SPECIALI
{note}"""

    return instructions


# ══════════════════════════════════════════════════════════════
# Genera il CSV
# ══════════════════════════════════════════════════════════════

# Mappatura offerta → istruzioni
offer_map = {}
for o in OFFERS:
    key = o[1].strip()  # nome offerta
    offer_map[key] = build_instructions(o)

# Leggi il CSV originale e aggiungi colonna F
input_path = "/Users/alessandro.noto/Desktop/pursuance-hub/work/seo/spec_offerte_ready/PAGINE SCHEDA OFFERTA - PAGINE OFFERTA SEGUGIO.csv"
output_path = input_path  # sovrascriviamo

with open(input_path, 'r', encoding='utf-8') as f:
    reader = csv.reader(f)
    rows = list(reader)

# Aggiungi header colonna F
if rows:
    if len(rows[0]) < 6:
        rows[0].extend([''] * (6 - len(rows[0])))
    rows[0][5] = 'ISTRUZIONI AGENTE'

# Per ogni riga, se ha un'offerta in colonna B, aggiungi istruzioni
for i, row in enumerate(rows[1:], 1):
    # Assicurati che la riga abbia almeno 6 colonne
    while len(row) < 6:
        row.append('')

    offerta = row[1].strip() if len(row) > 1 else ''
    if offerta and offerta in offer_map:
        row[5] = offer_map[offerta]

# Scrivi il CSV output
with open(output_path, 'w', encoding='utf-8', newline='') as f:
    writer = csv.writer(f)
    writer.writerows(rows)

print(f"CSV generato con {sum(1 for r in rows if len(r) > 5 and r[5] and '══ AUDIT' in r[5])} audit instructions")
print(f"Output: {output_path}")
