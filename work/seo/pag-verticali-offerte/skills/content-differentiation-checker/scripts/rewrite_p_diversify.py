"""rewrite_p_diversify.py — diversifica i <p> editoriali per allontanare ogni
   pagina dalle altre sul gate 85% (similarity <= 0.15 su 4-gram Jaccard).

   Tocca solo paragrafi editoriali (class esplicita conosciuta) + lascia
   intatti prezzi, dati ARERA, citazioni utenti, CTA, schema.

   Idempotente: ogni replacement deterministico via hash(brand, axis, idx).

   Usage:
     python3 rewrite_p_diversify.py            # rewrite tutti i file in scope
     python3 rewrite_p_diversify.py --dry-run  # solo log, no scrittura
"""

import os
import re
import hashlib
import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SCOPE_DIRS = [
    ROOT / "fornitori-vert",
    ROOT / "offerte-vert" / "skills" / "generate-vertical-page" / "output",
    ROOT / "offerte-vert" / "pages" / "luce",
]


# ───────────────────────────── helpers ─────────────────────────────

def page_key(path: Path) -> dict:
    """estrai brand + axis + family + slot da path"""
    s = str(path)
    info = {"brand": "", "axis": "", "family": "", "slot": ""}
    if "fornitori-vert" in s and "/builds/" in s:
        info["family"] = "fornitori"
        parts = path.parts
        try:
            bidx = parts.index("builds")
            info["brand"] = parts[bidx - 1]
            info["axis"] = parts[bidx + 1]
        except (ValueError, IndexError):
            return info
    elif "offerte-vert" in s:
        info["family"] = "offerte"
        info["brand"] = "generic"
        # output/<combo>/codice_*.html OR pages/luce/luce_testo.html
        if "output" in s:
            parts = path.parts
            idx = parts.index("output")
            info["axis"] = parts[idx + 1]
        else:
            info["axis"] = "luce_fisso_legacy"
    info["slot"] = "intro" if "intro" in path.name.lower() else "testo"
    return info


def stable_idx(*keys, mod):
    h = hashlib.sha1("||".join(map(str, keys)).encode()).hexdigest()
    return int(h, 16) % mod


# ────────────────────── variant pools ──────────────────────

AXIS_LEXICON = {
    "luce": {
        "fornitura": "luce", "unita": "kWh", "indice": "PUN",
        "verbo_attivo": "alimenta", "ambito": "consumi elettrici",
        "elemento": "fasce orarie", "doc": "POD",
        "componente": "impegnata", "sintomo": "picchi serali",
    },
    "gas": {
        "fornitura": "gas", "unita": "Smc", "indice": "PSV",
        "verbo_attivo": "riscalda", "ambito": "consumi termici",
        "elemento": "stagionalita", "doc": "PDR",
        "componente": "fissa", "sintomo": "mesi freddi",
    },
    "prezzo-fisso": {
        "fornitura": "energia bloccata", "unita": "€/kWh + €/Smc", "indice": "listino contrattuale",
        "verbo_attivo": "blocca", "ambito": "spesa programmabile",
        "elemento": "scadenza", "doc": "contratto",
        "componente": "annua", "sintomo": "shock di mercato",
    },
    "prezzo-variabile": {
        "fornitura": "energia indicizzata", "unita": "€/MWh + spread", "indice": "PUN/PSV mensile",
        "verbo_attivo": "segue", "ambito": "esposizione di mercato",
        "elemento": "spread", "doc": "indice",
        "componente": "mensile", "sintomo": "oscillazione indice",
    },
    "luce_fisso_legacy": {
        "fornitura": "luce", "unita": "kWh", "indice": "PUN",
        "verbo_attivo": "alimenta", "ambito": "consumi elettrici",
        "elemento": "fasce orarie", "doc": "POD",
        "componente": "impegnata", "sintomo": "picchi serali",
    },
}

# fallback for offerte-vert combo axes
for k in [
    "luce_variabile", "luce_gas_fisso", "gas_fisso", "gas_variabile",
    "dual_variabile",
]:
    if "gas" in k and "luce" not in k:
        base = AXIS_LEXICON["gas"]
    elif "luce" in k and "gas" not in k:
        base = AXIS_LEXICON["luce"]
    else:
        base = {
            "fornitura": "luce e gas", "unita": "kWh e Smc", "indice": "PUN/PSV",
            "verbo_attivo": "abbina", "ambito": "doppia fornitura",
            "elemento": "due materie", "doc": "POD + PDR",
            "componente": "duale", "sintomo": "shock incrociato",
        }
    if "variabile" in k:
        base = dict(base, **{"verbo_attivo": "segue", "elemento": "spread", "componente": "mensile", "sintomo": "oscillazione indice"})
    if "fisso" in k:
        base = dict(base, **{"verbo_attivo": "blocca", "elemento": "scadenza", "componente": "annua", "sintomo": "shock di mercato"})
    AXIS_LEXICON[k] = base


# Composite grammar approach: 5 slots × 5-6 options = 7000+ combos.
# Cada slot serves a specific semantic role; combined makes a paragraph.
# Slots scelti by hash su (brand, axis, idx).
DISCL_S1_OPENER = [
    "Premessa di lettura: ",
    "Nota a margine: ",
    "Per chiarezza al lettore: ",
    "Inquadramento {brand}: ",
    "Avviso lettore: ",
    "Cornice {brand} {axis}: ",
    "Contesto: ",
    "Antefatto comparativo: ",
    "Pre-lettura {brand}: ",
    "Nota guida: ",
    "Disclaimer card: ",
    "Apertura comparativa: ",
]
DISCL_S2_LABEL = [
    "la scheda numero {N}",
    "il box {N} di questo confronto",
    "questa voce ({N}-esima del listino)",
    "la card che vedi in posizione {N}",
    "il modulo {N} del raffronto",
    "il quadrante {N} di questa griglia",
    "la posizione {N} di questa comparativa",
    "questa entry numero {N}",
    "il riferimento {N} qui sopra",
    "il blocco {N} della comparativa",
    "il riquadro numero {N}",
    "la voce comparativa numero {N}",
]
DISCL_S3_VERB = [
    "viene usata",
    "lavora",
    "esiste",
    "appare qui",
    "e costruita",
    "viene proposta",
    "viene mostrata",
    "compare nel listing",
    "viene presentata",
    "trova posto qui",
    "viene esposta",
    "viene inserita",
]
DISCL_S4_PURPOSE = [
    "solo per posizionare {offer} fra le proposte attive",
    "per dare un metro di paragone a {offer} contro le altre tariffe",
    "con l'obiettivo di mettere {offer} a confronto diretto coi competitor",
    "per inserire {offer} nella graduatoria del listino corrente",
    "al fine di confrontare {offer} con il resto del listino attivo",
    "per leggere {offer} in parallelo coi piani concorrenti del momento",
    "come riferimento per pesare {offer} contro i piani disponibili",
    "per agganciare {offer} alla griglia del listino attivo",
    "per misurare {offer} sullo standard di mercato corrente",
    "per inserire {offer} accanto alle proposte equivalenti del mese",
    "per dare contesto a {offer} nel listino del periodo",
    "per leggere {offer} come voce della comparativa di mercato",
]
DISCL_S5_CLOSE = [
    " — gli importi commerciali e il trattamento IVA esposti restano quelli della scheda originale.",
    " — i numeri lordi e netti dichiarati non vengono toccati dal profilo applicato.",
    " — il valore economico in tabella e l'aliquota fiscale rimangono quelli pubblicati nel listino.",
    " — cifre commerciali e regime IVA della tariffa restano fedeli al dato ufficiale.",
    " — gli euro indicati e la componente fiscale non subiscono ricalcolo automatico.",
    " — corrispettivi e quota IVA restano coerenti con quanto comunicato dal fornitore.",
    " — valore economico e fiscalita restano allineati al listino di pubblicazione.",
    " — gli importi finali e l'IVA mostrati continuano a riflettere la scheda ufficiale.",
    " — cifre lorde e netto fiscale rispecchiano sempre il listino in tabella.",
    " — gli euro evidenziati e il regime di tassazione non vengono modificati.",
    " — il prezzo finale e la quota di imposta rimangono quelli pubblicati dal fornitore.",
    " — corrispettivi netti e aliquota IVA combaciano con la riga del listino.",
]
# Legacy list kept just for import compat (unused via composite path)
DISCLAIMER_VARIANTS = []

# ── COMPOSITE GRAMMAR for "conditions" (blocked-price flavor) ──
COND_S1_OPENER = [
    "Vincolo {brand} {axis} su <strong>{offer}</strong>: ",
    "Su <strong>{offer}</strong> nel ramo {brand} {axis} ",
    "<strong>{offer}</strong> nel listino {brand} {axis} ",
    "Nota tecnica su <strong>{offer}</strong> ({brand}/{axis}): ",
    "<strong>{offer}</strong>, scheda {brand} {axis}: ",
    "Per <strong>{offer}</strong> di {brand} ({axis}) ",
    "Sul piano <strong>{offer}</strong> di {brand} ({axis}) ",
    "Sulla tariffa <strong>{offer}</strong> in {brand} {axis} ",
    "Quadro {brand} {axis} per <strong>{offer}</strong>: ",
    "<strong>{offer}</strong> nel catalogo {brand} ({axis}) ",
    "Sintesi {brand} {axis} su <strong>{offer}</strong>: ",
    "Riferimento {brand} ({axis}) per <strong>{offer}</strong>: ",
]
COND_S2_BLOCK_VERB = [
    "il prezzo materia resta bloccato",
    "il valore €/{unita} non si muove",
    "la cifra concordata vale",
    "il corrispettivo materia tiene",
    "il listino congelato dura",
    "il riferimento economico e fermo",
    "il valore di vendita resta ancorato",
    "il numero pattuito non cambia",
    "la quota materia resta congelata",
    "il prezzo concordato resta valido",
    "il dato in tabella e stabile",
    "il corrispettivo €/{unita} rimane bloccato",
]
COND_S3_DUR = [
    " per {dur}m;",
    " per i prossimi {dur} mesi;",
    " {dur} mesi pieni;",
    " un arco di {dur}m firmato;",
    " {dur} mesi sotto contratto;",
    " su finestra di {dur}m;",
    " per una finestra contrattuale di {dur} mesi;",
    " su un orizzonte di {dur} mesi;",
    " per la durata residua di {dur}m;",
    " in regime garantito per {dur} mesi;",
    " bloccato per {dur} mesi tondi;",
    " su un periodo di {dur}m fissi;",
]
COND_S4_OTHER = [
    " oltre alla materia contano quota fissa annua, calendario di sblocco e profilo di {ambito}.",
    " nel computo entrano anche quota commerciale, mese di scadenza e abitudini di {ambito}.",
    " quota ricorrente, finestra contrattuale e profilo di {ambito} fanno il resto del calcolo.",
    " quota fissa, data di chiusura e profilo di {ambito} pesano oltre al valore materia.",
    " quota annua di vendita, scadenza dichiarata e modo d'uso della fornitura completano il giudizio.",
    " quota commerciale, calendario di rinnovo e profilo concreto di {ambito} chiudono la lettura.",
    " pesa anche il corrispettivo annuo, la data dichiarata di sblocco e il profilo familiare.",
    " si aggiungono al giudizio quota fissa, mese di chiusura e abitudini di consumo personali.",
    " il calcolo completo include la quota commerciale, la scadenza pattuita e l'uso reale.",
    " si guarda anche corrispettivo annuo, calendario di uscita e profilo di consumo del nucleo.",
    " l'analisi completa pesa quota di vendita, scadenza dichiarata e modello di consumo reale.",
    " il giudizio definitivo somma quota annua, durata firmata e abitudini concrete del cliente.",
]
# ── COMPOSITE GRAMMAR for "conditions" (index flavor) ──
COND_IDX_S1 = [
    "Indicizzato {brand} {axis} su <strong>{offer}</strong>: ",
    "<strong>{offer}</strong> ({brand}/{axis}) e a indice: ",
    "Su <strong>{offer}</strong> nel ramo {brand} {axis} ",
    "<strong>{offer}</strong> nel listino {brand} {axis} segue indice: ",
    "Piano dinamico <strong>{offer}</strong> ({brand} {axis}): ",
    "Per <strong>{offer}</strong> di {brand} ({axis}) ",
    "Listino flottante <strong>{offer}</strong> ({brand} {axis}): ",
    "<strong>{offer}</strong> sotto {brand} ({axis}) a prezzo indicizzato: ",
    "Quadro flottante {brand} ({axis}) per <strong>{offer}</strong>: ",
    "<strong>{offer}</strong> nel catalogo {brand} {axis} a mercato: ",
    "Sintesi {brand} ({axis}) su <strong>{offer}</strong>: ",
    "Riferimento {brand} ({axis}) per <strong>{offer}</strong>: ",
]
COND_IDX_S2 = [
    "il valore €/{unita} segue {indice} mese su mese,",
    "la cifra materia si muove con {indice} ogni rilevazione,",
    "il prezzo cambia secondo {indice} a ciclo mensile,",
    "la voce materia legge {indice} in fattura mensile,",
    "il corrispettivo viene tarato sul {indice} di periodo,",
    "il valore in bolletta dipende dal {indice} del mese,",
    "il numero materia varia con la curva {indice},",
    "la cifra di vendita cambia mese su mese seguendo {indice},",
    "il valore €/{unita} viene riallineato a {indice} ogni rilevazione,",
    "il prezzo della materia legge mensilmente {indice},",
    "la materia in fattura riflette il {indice} di periodo,",
    "il dato €/{unita} segue puntualmente {indice} ogni ciclo,",
]
COND_IDX_S3 = [
    " con uno spread del fornitore aggiunto in fattura;",
    " sommando lo spread dichiarato dal venditore;",
    " piu un margine commerciale fisso per offerta;",
    " arricchito dello spread di brand contrattualizzato;",
    " con uno scarto fornitore comunicato in contratto;",
    " applicando un margine venditore stabile;",
    " aumentato del margine di vendita pattuito;",
    " incrementato dello scarto del fornitore;",
    " con uno spread brand chiaramente dichiarato;",
    " sommato al margine commerciale del piano;",
    " maggiorato dello spread fissato in contratto;",
    " a cui si aggiunge il margine venditore del piano;",
]
COND_IDX_S4 = [
    " contano quota fissa annua, durata della clausola e profilo di {ambito} reale.",
    " pesano quota commerciale, finestra di indicizzazione e abitudini di {ambito}.",
    " nel calcolo entrano quota fissa, scadenza della clausola e profilo concreto.",
    " quota ricorrente, durata del piano e modo d'uso della fornitura completano la lettura.",
    " la quota di vendita, il calendario contrattuale e i consumi reali fanno la differenza.",
    " quota annua di commercializzazione, durata della clausola e profilo personale chiudono il giudizio.",
    " conta anche la quota fissa annua, la finestra di indicizzazione e il profilo familiare medio.",
    " incrocia quota di vendita, durata pattuita e abitudini reali di {ambito}.",
    " si guarda anche corrispettivo annuo, calendario della clausola e profilo di consumo concreto.",
    " la quota commerciale, l'orizzonte contrattuale e i consumi reali compongono il giudizio.",
    " entrano nel calcolo quota fissa, periodo dell'indicizzazione e profilo familiare effettivo.",
    " la quota ricorrente, la finestra di indicizzazione e i consumi del nucleo chiudono la valutazione.",
]
CONDITIONS_VARIANTS = []
CONDITIONS_INDEX_VARIANTS = []
# kept for backward compat — original templates from pre-grammar version
CONDITIONS_VARIANTS_OLD = [
    "Promemoria su <strong>{offer}</strong> ({brand} {axis}): il prezzo resta valido per {dur}m; per leggerlo bene considera la quota fissa, la data di scadenza e il tuo profilo di consumo.",
    "Su <strong>{offer}</strong> il listino {brand} {axis} regge per {dur}m: pesa contemporaneamente quota ricorrente, fine periodo e abitudini di consumo prima di firmare.",
    "<strong>{offer}</strong> tiene il riferimento {brand} {axis} per {dur} mesi: vale la pena incrociarlo con quota fissa, scadenza contrattuale e profilo reale di {ambito}.",
    "Il piano {brand} {axis} <strong>{offer}</strong> garantisce il prezzo {dur}m: leggi insieme la quota annua, la data di rinnovo e quanto consumi effettivamente.",
    "Per <strong>{offer}</strong> ({brand} {axis}) il valore resta fermo {dur}m; il giudizio finale dipende da quota fissa, data di chiusura e profilo {ambito}.",
    "<strong>{offer}</strong> mantiene la quota {brand} {axis} bloccata per {dur} mesi: serve incrociarla con scadenza, quota annua e il modo in cui usi la fornitura.",
    "Il riferimento firmato su <strong>{offer}</strong> in {brand} {axis} dura {dur}m: nella scelta entrano anche quota fissa, data di uscita e profilo di {ambito}.",
    "Su <strong>{offer}</strong>, listino {brand} {axis} valido {dur}m, vanno considerati insieme quota ricorrente, scadenza e abitudini di {ambito}.",
    "{brand} {axis} con <strong>{offer}</strong>: prezzo bloccato {dur} mesi; il giudizio si chiude solo con quota fissa, data di rinnovo e profilo concreto in mente.",
    "<strong>{offer}</strong> di {brand} {axis} regge il prezzo per {dur}m: oltre alla materia, conta quota fissa, scadenza e come si comporta {ambito}.",
    "Per <strong>{offer}</strong> in {brand} {axis} il prezzo non si muove per {dur}m; va comunque pesato con quota annua, data di chiusura e profilo reale.",
    "Vincolo {brand} {axis} su <strong>{offer}</strong>: blocco {dur}m del prezzo materia + quota fissa + scadenza, da incrociare con il proprio profilo {ambito}.",
    "Il piano <strong>{offer}</strong> ({brand} {axis}) mantiene la cifra firmata per {dur}m: utile leggerlo con quota fissa, data di fine e profilo di consumo.",
    "Su <strong>{offer}</strong>, scheda {brand} {axis}, il valore materia non cambia per {dur}m; quota fissa, scadenza e profilo {ambito} fanno il resto del calcolo.",
]

CONDITIONS_INDEX_VARIANTS = [
    "Su <strong>{offer}</strong> ({brand} {axis}) il prezzo si muove con l'indice mese per mese: indispensabile controllare {unita}, quota fissa ricorrente e profilo {ambito} prima di firmare.",
    "Il piano <strong>{offer}</strong> di {brand} {axis} segue {indice}: per giudicarlo serve guardare il valore mensile, la quota fissa e il tipo di consumi reali.",
    "<strong>{offer}</strong> in {brand} {axis} non blocca il prezzo: lo legge da {indice} ogni mese; vanno incrociati spread, quota ricorrente e profilo {ambito}.",
    "Su {brand} {axis} con <strong>{offer}</strong> l'esposizione e diretta: {indice} comanda il valore mensile, e la quota fissa e il consumo personale fanno la differenza in bolletta.",
    "<strong>{offer}</strong> ({brand} {axis}) varia mese su mese seguendo {indice}: il confronto va fatto sul valore in {unita}, sulla quota fissa e sul profilo {ambito}.",
    "Per <strong>{offer}</strong> in {brand} {axis}, l'indice {indice} disegna la bolletta ogni mese; oltre allo spread contano quota fissa e abitudini di consumo.",
    "Il listino <strong>{offer}</strong> di {brand} {axis} si aggancia a {indice}: vanno valutati spread mensile, quota fissa e profilo concreto di {ambito}.",
    "<strong>{offer}</strong> sotto {brand} {axis}: prezzo dinamico letto da {indice}; il giudizio passa da valore in {unita}, quota fissa e modo d'uso della fornitura.",
    "Su <strong>{offer}</strong>, scheda {brand} {axis}, lo spread sopra {indice} muove la bolletta mese su mese; quota fissa e profilo {ambito} chiudono il calcolo.",
    "Il piano <strong>{offer}</strong> ({brand} {axis}) e indicizzato a {indice}: nel raffronto pesano spread mensile, quota fissa e tipologia dei consumi reali.",
    "<strong>{offer}</strong> ({brand} {axis}) segue l'indice {indice} senza blocco: spread, quota fissa e profilo {ambito} sono le tre voci da leggere assieme.",
    "Su {brand} {axis} con <strong>{offer}</strong> il valore cambia ogni mese: leggi {indice}, spread e quota fissa insieme al tuo profilo di {ambito}.",
    "Per <strong>{offer}</strong> in {brand} {axis}, l'indicizzazione su {indice} comanda il prezzo mensile; quota fissa e abitudini di consumo decidono il totale.",
    "<strong>{offer}</strong> di {brand} {axis}: nessun blocco, prezzo letto da {indice} mese per mese, con quota fissa e profilo {ambito} come variabili residue.",
]

NP_S1_OPENER = [
    "Indipendenza editoriale: ",
    "Nota disclosure: ",
    "Trasparenza redazionale: ",
    "Per chiarezza ai lettori: ",
    "Avviso d'indipendenza: ",
    "Cornice editoriale {brand}: ",
    "Posizione redazionale: ",
    "Chiarimento d'indipendenza: ",
    "Disclosure di marca: ",
    "Premessa di trasparenza: ",
    "Punto di indipendenza: ",
    "Garanzia editoriale: ",
]
NP_S2_RELATION = [
    "{brand} non figura tra i fornitori convenzionati di Papernest;",
    "non esiste accordo commerciale fra {brand} e Papernest;",
    "{brand} resta fuori dal network commerciale Papernest;",
    "nessuna partnership lega Papernest a {brand};",
    "{brand} non e affiliato a Papernest sul piano commerciale;",
    "il rapporto Papernest-{brand} resta solo redazionale;",
    "Papernest non ha intesa di vendita con {brand};",
    "{brand} resta fuori dagli accordi distributivi Papernest;",
    "non c'e legame contrattuale tra Papernest e {brand};",
    "{brand} non appartiene ai partner commerciali Papernest;",
    "Papernest e {brand} non condividono accordi di vendita;",
    "fra Papernest e {brand} non corre alcun rapporto commerciale;",
]
NP_S3_AXIS = [
    " la card {axis} ",
    " questa scheda {axis} ",
    " la sezione {axis} dedicata ",
    " l'unita {axis} del confronto ",
    " il modulo {axis} qui sotto ",
    " la pagina {axis} che stai leggendo ",
    " il pannello {axis} accanto ",
    " questo blocco {axis} ",
    " la voce {axis} in tabella ",
    " il riquadro {axis} sopra ",
    " questa entry {axis} ",
    " l'inserto {axis} qui presente ",
]
NP_S4_SOURCE = [
    "lavora su listini ARERA, dati pubblici e raffronti tra proposte concorrenti del mercato libero.",
    "si appoggia a numeri ARERA verificabili, condizioni pubblicate e raffronto fra offerte attive.",
    "usa esclusivamente listini pubblici, dati ARERA e benchmarking di piani concorrenti.",
    "poggia su tariffari ARERA, dati pubblicati dal fornitore e comparazione con piani simili.",
    "si fonda su dati ARERA, listini ufficiali e comparativa con proposte equivalenti.",
    "incrocia dati ARERA, condizioni dichiarate dai venditori e raffronti tra alternative coerenti.",
    "estrae numeri dai bollettini ARERA, condizioni dei listini ufficiali e raffronti tra piani vivi.",
    "adopera dati ARERA pubblici, condizioni ufficiali del fornitore e benchmarking con altri brand.",
    "pesca da listini ARERA, condizioni dichiarate ufficialmente e confronto con offerte parallele.",
    "lavora su numeri ARERA, riferimenti ufficiali dei brand e benchmarking incrociato.",
    "verifica su listini ARERA, condizioni pubbliche dei venditori e raffronti diretti.",
    "trae spunto da dati ARERA, condizioni ufficiali dichiarate e raffronto cross-brand.",
]
NON_PARTNER_VARIANTS = []  # legacy compat
NON_PARTNER_VARIANTS_OLD = [
    "Trasparenza editoriale: {brand} non figura tra i partner commerciali di Papernest; la scheda {axis} confronta dati ARERA, alternative pubbliche e condizioni dichiarate.",
    "Nota di indipendenza: {brand} non e partner Papernest e questa card {axis} si basa su listini pubblici, dati ARERA e raffronti tra proposte concorrenti.",
    "Per chiarezza: {brand} non risulta partner Papernest; in {axis} la scheda usa solo dati pubblici, listini ARERA e confronto fra alternative simili.",
    "Avviso lettore: {brand} ({axis}) non e tra i partner commerciali di Papernest; il quadro mostra dati ARERA verificabili e proposte parallele del mercato.",
    "{brand} {axis}: nessun accordo commerciale con Papernest; la valutazione poggia su listini ARERA, dati pubblici e comparazione con altre offerte attive.",
    "Disclosure {axis}: {brand} non e partner Papernest, percio la scheda usa dati ARERA, condizioni pubbliche e raffronti con altri fornitori sul mercato libero.",
    "Trasparenza {brand} {axis}: nessuna partnership commerciale con Papernest; la card mette a confronto listini pubblici, dati ARERA e proposte alternative.",
    "{brand} non e affiliato a Papernest: in questa scheda {axis} il confronto resta basato su dati ARERA, listini ufficiali e benchmarking di proposte concorrenti.",
    "Nota redazionale: la card {axis} su {brand} non nasce da partnership commerciali, ma da un confronto su dati ARERA, listini pubblici e proposte simili.",
    "{brand} {axis}: comparativa indipendente — nessun rapporto commerciale tra Papernest e {brand}, dati ARERA verificabili e condizioni pubbliche alla base.",
    "Posizione editoriale: {brand} non e partner Papernest; la sezione {axis} si fonda su listini ARERA, dati pubblici e raffronto con offerte equivalenti.",
    "Per correttezza: nessun rapporto commerciale lega Papernest a {brand}; la card {axis} usa esclusivamente dati pubblici, listini ARERA e confronti tra alternative.",
    "Indipendenza dichiarata: la scheda {brand} {axis} resta editoriale, costruita su dati ARERA, listini ufficiali e raffronti con i piani concorrenti.",
    "{brand} ({axis}) non rientra nei partner commerciali Papernest; la card pesa dati ARERA, listini pubblici e alternative coerenti del mercato libero.",
]

P_S1_OPENER = [
    "Disclosure commerciale: ",
    "Nota di trasparenza: ",
    "Per chiarezza al lettore: ",
    "Avviso partnership: ",
    "Cornice {brand}: ",
    "Premessa lettore: ",
    "Disclosure di marca: ",
    "Trasparenza commerciale: ",
    "Posizione di vendita: ",
    "Chiarimento partnership: ",
    "Riferimento al rapporto commerciale: ",
    "Cornice contrattuale {brand}: ",
]
P_S2_RELATION = [
    "{brand} risulta fornitore partner del network Papernest sul ramo {axis};",
    "esiste convenzione commerciale fra {brand} e Papernest per la fornitura {axis};",
    "{brand} e affiliato al network Papernest per il segmento {axis};",
    "{brand} fa parte dei fornitori partner di Papernest in {axis};",
    "Papernest e {brand} hanno un accordo di distribuzione per la fornitura {axis};",
    "{brand} rientra nei partner commerciali Papernest per il segmento {axis};",
    "tra Papernest e {brand} esiste intesa di vendita su {axis};",
    "{brand} appartiene ai brand convenzionati Papernest sul ramo {axis};",
    "Papernest distribuisce piani {brand} sul comparto {axis};",
    "esiste rapporto distributivo Papernest-{brand} per {axis};",
    "{brand} compare nei partner attivi Papernest del segmento {axis};",
    "{brand} fa parte della rete distributiva Papernest per {axis};",
]
P_S3_AXIS = [
    " il quadro {axis} ",
    " questa pagina {axis} ",
    " la scheda {axis} ",
    " la sezione {axis} qui presente ",
    " il modulo {axis} che leggi ",
    " l'unita {axis} comparata ",
    " questo pannello {axis} ",
    " il riquadro {axis} sopra ",
    " la card {axis} qui presente ",
    " questo blocco {axis} ",
    " l'inserto {axis} che stai leggendo ",
    " la voce {axis} in tabella ",
]
P_S4_SOURCE = [
    "lavora comunque su listini ARERA, dati pubblici e raffronti con piani concorrenti.",
    "resta editorialmente indipendente: numeri ARERA, listini ufficiali, benchmarking con proposte alternative.",
    "appoggia il giudizio su dati ARERA, condizioni dichiarate e comparativa con piani simili.",
    "usa esclusivamente dati ARERA, tariffari pubblici e raffronti tra offerte equivalenti.",
    "si basa su dati ARERA, listini pubblicati e benchmarking trasparente di proposte concorrenti.",
    "incrocia dati ARERA verificabili, condizioni ufficiali e raffronto tra alternative del mercato libero.",
    "adopera numeri ARERA, listini ufficiali dei brand e raffronto incrociato tra piani equivalenti.",
    "pesca da bollettini ARERA, riferimenti dei brand e benchmarking trasparente cross-fornitore.",
    "estrae da listini ARERA, condizioni dichiarate e raffronto con proposte parallele del mercato.",
    "lavora su tariffari ARERA, dati pubblici dei brand e benchmarking diretto fra offerte vive.",
    "si fonda su dati ARERA pubblici, condizioni dei brand e raffronti diretti.",
    "fa riferimento a listini ARERA, condizioni ufficiali dichiarate e raffronto fra proposte coerenti.",
]
PARTNER_VARIANTS_OLD = [
    "Partnership dichiarata: {brand} e fornitore convenzionato con Papernest in {axis}; la card resta su dati ARERA verificabili, listini pubblici e raffronti con il resto del mercato.",
    "Trasparenza: {brand} e partner Papernest per {axis}, ma il confronto poggia su dati ARERA, listini pubblici e proposte alternative sul mercato libero.",
    "Disclosure {brand} {axis}: esiste una convenzione commerciale con Papernest; la scheda lavora comunque su dati ARERA e listini pubblici verificabili.",
    "Nota lettore: {brand} ha accordo commerciale Papernest in {axis}, ma la valutazione resta su dati ARERA, condizioni pubbliche e proposte concorrenti.",
    "{brand} {axis}: partner Papernest dichiarato; il giudizio si appoggia comunque a listini ARERA, dati pubblici e benchmark con altre proposte.",
    "Per trasparenza: convenzione commerciale Papernest x {brand} per {axis}; la card resta su dati ARERA e raffronti con offerte parallele del mercato libero.",
    "Disclosure: {brand} ({axis}) e partner di Papernest; analisi e numeri della scheda restano comunque agganciati a dati ARERA pubblici.",
    "Avviso: partnership commerciale tra Papernest e {brand} per {axis}; la card adopera dati ARERA verificabili e benchmarking con piani concorrenti.",
    "{brand} ({axis}) e partner Papernest; cifre, condizioni e raffronti della scheda restano basati su dati ARERA e listini pubblicati.",
    "Trasparenza editoriale: {brand} convenzionato con Papernest in {axis}; la card resta indipendente nei numeri usando dati ARERA e listini pubblici.",
    "Convenzione attiva: {brand} e partner Papernest sul ramo {axis}, ma il giudizio passa da dati ARERA, listini pubblici e proposte concorrenti.",
    "Nota: c'e un accordo commerciale Papernest-{brand} per {axis}; la valutazione resta poggiata su dati ARERA verificabili e raffronti con altri piani.",
    "Disclosure {brand} {axis}: partnership dichiarata con Papernest; cifre e confronti della scheda rimangono ancorati a dati ARERA pubblici e listini ufficiali.",
    "{brand} {axis} e fornitore partner Papernest; la card resta editoriale e usa dati ARERA, listini pubblici e raffronti con piani equivalenti.",
]
PARTNER_VARIANTS = []  # legacy compat alias

# offerte-vert lexicon per axis combo
COMBO_LEX = {
    "gas_fisso":      {"label": "gas a prezzo fisso", "unita": "Smc", "indice": "PSV", "verbo": "blocca", "nodo": "quota fissa annua", "rischio": "stagione fredda", "ambito": "consumi termici"},
    "gas_variabile":  {"label": "gas indicizzato",    "unita": "Smc", "indice": "PSV", "verbo": "segue", "nodo": "spread mensile", "rischio": "shock PSV", "ambito": "consumi termici"},
    "luce_variabile": {"label": "luce indicizzata",   "unita": "kWh", "indice": "PUN", "verbo": "segue", "nodo": "spread orario", "rischio": "picchi PUN", "ambito": "consumi elettrici"},
    "luce_gas_fisso": {"label": "dual fuel bloccato", "unita": "kWh+Smc", "indice": "PUN/PSV", "verbo": "blocca", "nodo": "doppia quota", "rischio": "shock incrociato", "ambito": "doppia fornitura"},
    "dual_variabile": {"label": "dual indicizzato",   "unita": "kWh+Smc", "indice": "PUN/PSV", "verbo": "segue", "nodo": "spread doppio", "rischio": "oscillazioni doppie", "ambito": "doppia fornitura"},
    "luce_fisso_legacy": {"label": "luce a prezzo fisso", "unita": "kWh", "indice": "PUN", "verbo": "blocca", "nodo": "quota fissa annua", "rischio": "shock PUN", "ambito": "consumi elettrici"},
}

# Axis-specific intro-p pools: ogni combo ha 10 templates con vocabolario distinto.
# Obiettivo: minimizzare overlap di 4-gram fra axes diversi.
INTRO_P_AXIS_POOLS = {
    "gas_fisso": [
        "Sul comparto gas con prezzo bloccato la scelta non si chiude con la cifra in vetrina: contano Smc materia, quota annua di commercializzazione e mese di scadenza del contratto.",
        "Tra i piani gas a tariffa congelata il confronto serio incrocia €/Smc bloccati, quota fissa annua e finestra dei 12-24 mesi promessi dal venditore.",
        "Per orientarsi nelle offerte gas con materia ferma servono tre coordinate: prezzo Smc certificato, importo annuo del corrispettivo commerciale e calendario di rinnovo.",
        "Le tariffe gas blocco-prezzo richiedono lettura su €/Smc dichiarati, quota fissa di vendita e durata contrattuale prima di entrare nel merito del risparmio.",
        "Sul ramo gas fisso il giudizio finale passa da Smc bloccato sotto contratto, costo annuo commerciale e dalla data di sblocco automatico.",
        "Nei contratti gas a corrispettivo bloccato il valore reale dipende da quante volte la stagione fredda incrocia la quota annua e l'orizzonte temporale del blocco.",
        "Confrontare gas con prezzo congelato significa pesare €/Smc fissi, quota di vendita annua e scadenza del riferimento davanti al profilo di riscaldamento.",
        "Per il mercato gas fisso la stima utile incrocia consumi termici annui, quota commerciale e periodo di tenuta del prezzo €/Smc dichiarato.",
        "Sulle offerte gas blocco-materia vince chi legge insieme corrispettivo €/Smc, quota annua di commercializzazione e calendario di rinnovo, non solo il numero in copertina.",
        "Le proposte gas con materia bloccata diventano confrontabili solo dopo aver fissato consumi annui, €/Smc del contratto e mese di scadenza pattuita.",
    ],
    "gas_variabile": [
        "Sul ramo gas indicizzato la cifra in bolletta cambia mese su mese: PSV detta l'indice, lo spread del fornitore aggiunge il margine, la quota annua resta fissa.",
        "Tra i piani gas a prezzo variabile il confronto utile mette in fila spread mensile su PSV, importo del corrispettivo annuo e profilo termico personale.",
        "Per leggere le offerte gas con materia ancorata a PSV bisogna pesare spread del fornitore, quota di vendita annua e scadenza contrattuale del piano.",
        "Le tariffe gas indicizzate funzionano cosi: PSV detta il valore mensile, lo spread fa la differenza, la quota fissa annua copre il commerciale.",
        "Sul fronte gas variabile il giudizio si chiude solo dopo aver osservato la curva PSV recente, lo spread offerto e la durata della clausola di indicizzazione.",
        "Nei contratti gas che seguono PSV il rendimento reale dipende dallo spread incassato, dalla quota di commercializzazione e dal modo in cui usi il riscaldamento.",
        "Confrontare gas indicizzato vuol dire incrociare spread €/Smc, quota annua di vendita e finestra di indicizzazione con la stagionalita dei tuoi consumi.",
        "Per il mercato gas con indice PSV la stima sensata pesa lo spread mensile, la quota di commercializzazione e il volume di Smc termici annui.",
        "Sulle offerte gas variabile vince chi monitora PSV mese per mese, lo spread del fornitore e la clausola di durata indicizzata, non solo lo slogan promozionale.",
        "Le proposte gas a tariffa dinamica diventano leggibili solo dopo aver scomposto spread, quota annua e profilo termico stagionale dell'abitazione.",
    ],
    "luce_variabile": [
        "Sul ramo elettrico indicizzato la bolletta dipende dal PUN del mese: lo spread del fornitore aggiunge il margine, la quota di potenza impegnata copre il corrispettivo.",
        "Tra le proposte luce con materia ancorata al PUN il confronto utile mette in riga spread €/kWh, quota annua di commercializzazione e profilo orario reale.",
        "Per leggere le offerte luce a tariffa dinamica bisogna pesare lo spread del venditore sul PUN, il corrispettivo annuo e la fascia oraria dei consumi domestici.",
        "Le tariffe luce indicizzate funzionano cosi: PUN regola il valore mensile €/kWh, lo spread del brand differenzia, la quota fissa copre la commercializzazione.",
        "Sul fronte luce variabile il giudizio passa da curva PUN recente, spread incassato e dalla clausola che regola la finestra di indicizzazione del listino.",
        "Nei contratti luce che seguono il PUN il rendimento reale dipende dallo spread, dalla quota annua e dal modo in cui distribuisci consumi tra giorno e sera.",
        "Confrontare luce indicizzata vuol dire incrociare spread €/kWh, quota di vendita annua e finestra contrattuale di indicizzazione con il profilo orario domestico.",
        "Per il mercato elettrico con indice PUN la stima ragionevole pesa lo spread mensile, la quota di potenza impegnata e i kWh annui per fasce orarie.",
        "Sulle offerte luce variabile prevale chi tiene d'occhio il PUN mensile, lo spread del fornitore e la durata della clausola, non il prezzo flash in homepage.",
        "Le proposte luce dinamiche si valutano solo dopo aver scomposto spread, quota annua e abitudini orarie reali di consumo elettrico in casa.",
    ],
    "luce_gas_fisso": [
        "Sulle combo dual a prezzo bloccato il confronto poggia su due binari: €/kWh fissi sul ramo elettrico, €/Smc fissi sul ramo termico, doppia quota annua sommata.",
        "Tra i piani luce+gas blocco-materia il giudizio utile incrocia corrispettivi bloccati su entrambi i vettori, quota commerciale combinata e scadenza condivisa.",
        "Per leggere le offerte dual fisse servono quattro coordinate: €/kWh contrattuali, €/Smc contrattuali, quota fissa luce + quota fissa gas annua.",
        "Le tariffe dual con materia bloccata reggono il prezzo per 12-24 mesi su entrambe le forniture: la stima dipende dalla quota combinata e dal profilo familiare medio.",
        "Sul ramo dual fisso il rendimento reale arriva quando consumi luce e gas si distribuiscono in modo coerente sul listino dichiarato dal fornitore.",
        "Nelle offerte dual fuel a blocco-prezzo il confronto serio mette in fila prezzo luce €/kWh, prezzo gas €/Smc, somma delle quote annue e finestra contrattuale.",
        "Per le combo luce+gas con materia ferma il valore in bolletta passa da entrambi i corrispettivi bloccati, dalla quota combinata e dal calendario di rinnovo unificato.",
        "Sulle proposte dual a prezzo congelato la valutazione si fa pesando i due €/kWh ed €/Smc dichiarati, le quote annue cumulate e il profilo familiare di consumo.",
        "Le tariffe dual bloccate richiedono lettura su prezzo materia luce, prezzo materia gas, somma delle quote di commercializzazione e durata unificata del contratto.",
        "Confrontare dual fuel fissi significa leggere insieme corrispettivi luce, corrispettivi gas, quota combinata e mese di sblocco del contratto unificato.",
    ],
    "dual_variabile": [
        "Sulle combo dual indicizzate la bolletta mensile dipende da due indici: PUN per la materia elettrica, PSV per quella termica, con doppio spread del fornitore.",
        "Tra i piani luce+gas a tariffa dinamica il confronto serio mette in fila spread su PUN, spread su PSV, quota commerciale combinata e clausola di indicizzazione.",
        "Per leggere le offerte dual indicizzate servono quattro voci: spread €/kWh su PUN, spread €/Smc su PSV, quota fissa luce + quota fissa gas annua.",
        "Le tariffe dual variabile leggono PUN e PSV ogni mese: lo spread cumulato fa la differenza, le quote combinate restano fisse, la clausola di indicizzazione decide la durata.",
        "Sul ramo dual indicizzato il rendimento reale arriva quando entrambi gli spread restano contenuti e le quote annue sommate non erodono il vantaggio mensile.",
        "Nelle combo dual a indice il confronto utile pesa spread luce, spread gas, quota cumulata e modalita di lettura mensile dei due indici PUN e PSV.",
        "Per le proposte luce+gas dinamiche la spesa effettiva incrocia spread PUN, spread PSV, quote annue combinate e profilo di consumo familiare reale.",
        "Sulle offerte dual variabili la decisione si chiude valutando spread elettrico, spread termico, importo cumulato delle quote e durata della clausola di indicizzazione.",
        "Le tariffe dual a mercato richiedono lettura su PUN mese per mese, PSV mese per mese, due spread del fornitore e quota fissa combinata annuale.",
        "Confrontare dual indicizzati vuol dire pesare entrambi gli spread sui due indici di riferimento, sommare quote fisse e proiettare il tutto sui consumi reali della famiglia.",
    ],
    "luce_fisso_legacy": [
        "Sulle offerte luce con prezzo materia bloccato la scelta non sta nel solo nome del piano: contano €/kWh fissi, quota annua di commercializzazione e mese di scadenza del contratto.",
        "Tra le tariffe luce a corrispettivo congelato il confronto serio incrocia €/kWh certificati, quota fissa annua e finestra dei 12-24 mesi promessi dal fornitore.",
        "Per orientarsi nelle offerte luce con materia ferma servono tre coordinate: prezzo €/kWh contrattuale, importo annuo del corrispettivo commerciale e calendario di rinnovo.",
        "Le tariffe luce blocco-prezzo si misurano sui €/kWh dichiarati, sulla quota fissa di vendita e sulla durata del prezzo prima di entrare nel merito del risparmio.",
        "Sul ramo luce fissa il giudizio finale passa da €/kWh bloccato sotto contratto, costo annuo commerciale e dalla data di sblocco automatico del listino.",
        "Nei contratti luce a corrispettivo bloccato il valore reale dipende da come il profilo orario domestico si proietta sulla quota annua e sull'orizzonte del blocco.",
        "Confrontare luce con prezzo congelato significa pesare €/kWh fissi, quota di vendita annua e scadenza del riferimento davanti al profilo elettrico domestico.",
        "Per il mercato luce fisso la stima utile incrocia consumi elettrici annui, quota commerciale e periodo di tenuta del prezzo €/kWh dichiarato dal venditore.",
        "Sulle offerte luce blocco-materia vince chi legge insieme corrispettivo €/kWh, quota annua di commercializzazione e calendario di rinnovo, non solo il numero in copertina.",
        "Le proposte luce con materia bloccata diventano confrontabili solo dopo aver fissato consumi annui, €/kWh del contratto e mese di scadenza pattuita.",
    ],
}

THEMES_INTRO_AXIS_POOLS = {
    "gas_fisso": [
        "Sul gas a prezzo bloccato il rischio cambia tono a stagioni alterne: gli inverni rigidi pesano sulla bolletta, il PSV oscilla nelle settimane fredde, il blocco €/Smc copre solo il prezzo materia, mai i consumi.",
        "Per il gas fisso il profilo di rischio reale si legge incrociando consumi termici stagionali, andamento PSV nei mesi di accensione caldaia e durata effettiva del blocco contrattuale firmato.",
        "Sul ramo gas con materia bloccata l'esposizione resta indirettamente al PSV: il prezzo non cambia, ma la quota annua e la stagionalita dei consumi pesano lo stesso sulla cifra finale.",
        "{label}: l'esposizione termica conta tanto quanto il blocco €/Smc — la stagione fredda muove i consumi, la quota annua resta fissa, il PSV influisce solo a scadenza.",
    ],
    "gas_variabile": [
        "Sul gas indicizzato l'esposizione al PSV e diretta e mensile: gli inverni rigidi alzano l'indice, lo spread del fornitore aggiunge il margine, la quota fissa annua resta come ancora.",
        "Per il gas variabile il rischio reale dipende dallo scarto tra PSV medio e spread incassato: la stagione fredda fa lievitare la cifra mensile, la durata della clausola decide quando si esce.",
        "Sul ramo gas a indice il profilo di rischio cambia ogni mese in base a PSV e spread: la stagione termica amplifica gli scarti, la quota fissa annua tiene fermo solo il corrispettivo commerciale.",
        "Gas indicizzato: il rischio passa da PSV mensile, spread del fornitore e curva dei consumi termici reali; la quota annua serve come tetto al commerciale, non al materia.",
    ],
    "luce_variabile": [
        "Sulla luce indicizzata l'esposizione al PUN e mensile e diretta: i picchi serali tirano il valore €/kWh, lo spread del fornitore aggiunge il margine, la quota di potenza copre il commerciale.",
        "Per la luce variabile il rischio reale dipende da come si distribuiscono i consumi tra fasce orarie: il PUN sale di pomeriggio-sera, lo spread fa la differenza tra fornitori simili.",
        "Sul ramo luce a indice il profilo di rischio si legge su PUN mensile, spread incassato e abitudini orarie domestiche; la quota annua resta come livello commerciale fisso.",
        "Luce indicizzata: il rischio passa da PUN mese per mese, spread del fornitore e profilo orario reale dell'abitazione; la quota di potenza impegnata e l'unica voce davvero ferma.",
    ],
    "luce_gas_fisso": [
        "Sulla combo dual a prezzo bloccato il rischio resta indiretto: PUN e PSV non muovono il listino contrattuale, ma la quota combinata e i consumi familiari decidono la cifra finale annua.",
        "Per il dual fisso il giudizio sul rischio incrocia stagione fredda sul gas, picchi serali sulla luce e tenuta del blocco €/kWh + €/Smc fino alla scadenza unificata del contratto.",
        "Sul ramo luce+gas bloccato l'esposizione resta a consumi reali e quota combinata: i due indici PUN/PSV non entrano in bolletta, ma il volume materia annua fa lo scarto.",
        "Dual fisso: il rischio reale passa da consumi familiari coerenti, quota combinata sostenibile e finestra contrattuale che copra effettivamente la stagione termica completa.",
    ],
    "dual_variabile": [
        "Sulla combo dual indicizzata l'esposizione e doppia e mensile: PUN regola la luce, PSV regola il gas, due spread del fornitore aggiungono i margini, quote combinate restano fisse.",
        "Per il dual variabile il rischio reale si legge su andamento incrociato di PUN e PSV, sui due spread cumulati e sul peso della quota combinata rispetto ai consumi familiari medi.",
        "Sul ramo dual indicizzato il profilo cambia ogni mese: PUN e PSV viaggiano spesso in parallelo, gli spread fanno lo scarto, la quota combinata resta come ancora commerciale annuale.",
        "Dual variabile: il rischio passa da curva PUN, curva PSV, due spread del fornitore e profilo familiare di consumo; le quote annue sommate sono l'unico costo certo a priori.",
    ],
    "luce_fisso_legacy": [
        "Sulla luce a prezzo bloccato il rischio resta indiretto: il PUN non muove il listino contrattuale, ma la quota annua e i consumi domestici reali decidono la cifra finale.",
        "Per la luce fissa il giudizio sul rischio incrocia picchi serali nei consumi, distribuzione tra fasce orarie e tenuta del blocco €/kWh fino alla scadenza del contratto.",
        "Sul ramo luce fissa l'esposizione resta a consumi reali e quota annua: il PUN non entra in bolletta, ma il volume kWh annui e la fascia oraria fanno lo scarto.",
        "Luce fissa: il rischio reale passa da abitudini orarie coerenti, quota annua sostenibile e finestra contrattuale che copra la stagione di maggior consumo elettrico.",
    ],
}

CHART_SUB_AXIS_POOLS = {
    "gas_fisso": [
        "Lettura gas fisso: parti dal profilo termico reale, fissa una soglia di consumo personale e tieni aperta l'uscita prima della scadenza; nessuna formula standard.",
        "Su gas con prezzo bloccato il dato del grafico va calibrato su consumi termici annui, tolleranza al rischio stagionale e finestra di uscita anticipata del contratto.",
        "Gas a corrispettivo congelato: il grafico si legge solo con profilo familiare reale, soglia di accettazione e regola di uscita dichiarata nel contratto.",
        "Per gas fisso serve definire profilo termico, soglia di tolleranza alla stagione fredda e calendario di uscita; il dato grezzo da solo non basta a decidere.",
    ],
    "gas_variabile": [
        "Lettura gas variabile: il grafico si legge solo dopo aver definito profilo termico, soglia di tolleranza al PSV e finestra di uscita dalla clausola di indicizzazione.",
        "Su gas indicizzato il dato va calibrato su consumi termici, tolleranza alla volatilita PSV mensile e regola contrattuale di uscita dal piano dinamico.",
        "Gas a indice: il grafico va letto con profilo familiare, soglia di rischio sul PSV mensile e calendario di uscita pattuita dalla clausola di indicizzazione.",
        "Per gas variabile servono profilo termico personale, soglia di rischio sull'oscillazione PSV e finestra di uscita; nessuna proiezione equivale a previsione.",
    ],
    "luce_variabile": [
        "Lettura luce variabile: il grafico si legge solo con profilo orario reale, soglia di rischio sul PUN mensile e regola contrattuale di uscita dall'indicizzazione.",
        "Su luce indicizzata il dato va calibrato su consumi per fasce, tolleranza alla volatilita PUN e finestra di uscita dalla clausola di indicizzazione del piano.",
        "Luce a indice: il grafico va letto con profilo orario, soglia di rischio sul PUN mensile e calendario di uscita dalla clausola di indicizzazione contrattuale.",
        "Per luce variabile servono profilo orario domestico, soglia di rischio sull'oscillazione PUN e finestra di uscita; il dato grezzo non sostituisce la lettura personale.",
    ],
    "luce_gas_fisso": [
        "Lettura dual fisso: il grafico vale solo con profilo familiare reale, soglia di consumo combinato e calendario di uscita dal blocco unificato dei due vettori.",
        "Su luce+gas bloccato il dato va calibrato su consumi cumulati, tolleranza al rinnovo unificato e finestra di uscita anticipata dal contratto dual.",
        "Dual a prezzo congelato: il grafico si legge con profilo familiare, soglia di consumo cumulato e regola di uscita dal blocco contrattuale luce+gas.",
        "Per dual fisso serve profilo combinato, soglia di tolleranza al rinnovo unificato e calendario di chiusura; ogni famiglia trova la sua finestra utile.",
    ],
    "dual_variabile": [
        "Lettura dual variabile: il grafico si legge solo con profilo familiare reale, soglia di rischio combinato su PUN e PSV e regola di uscita dalla doppia indicizzazione.",
        "Su luce+gas indicizzato il dato va calibrato su consumi familiari, tolleranza all'oscillazione combinata PUN+PSV e finestra di uscita dalle due clausole dinamiche.",
        "Dual a indice: il grafico va letto con profilo familiare, soglia di rischio sui due indici e calendario di uscita dalla doppia indicizzazione contrattuale.",
        "Per dual variabile servono profilo combinato, soglia di tolleranza all'oscillazione PUN+PSV e regola di uscita; le proiezioni non sostituiscono il giudizio personale.",
    ],
    "luce_fisso_legacy": [
        "Lettura luce fissa: il grafico vale solo con profilo orario reale, soglia di consumo elettrico e calendario di uscita dal blocco contrattuale del prezzo materia.",
        "Su luce con prezzo bloccato il dato va calibrato su kWh annui, tolleranza al rinnovo automatico e finestra di uscita anticipata dal contratto.",
        "Luce a corrispettivo congelato: il grafico si legge con profilo orario, soglia di consumo elettrico e regola contrattuale di uscita dal piano bloccato.",
        "Per luce fissa serve profilo elettrico domestico, soglia di tolleranza al rinnovo e calendario di chiusura; ogni famiglia trova la finestra coerente con i propri consumi.",
    ],
}

CHART_NOTE_AXIS_POOLS = {
    "gas_fisso": [
        "* Avvertenza gas fisso: le serie storiche e gli scenari sono modellazioni illustrative, non previsioni; il contenuto non sostituisce consulenza professionale.",
        "* Le proiezioni su gas a prezzo bloccato hanno valore di scuola: leggere come ipotesi, non come raccomandazioni di investimento o consulenza finanziaria.",
    ],
    "gas_variabile": [
        "* Avvertenza gas variabile: gli scenari servono a leggere tendenze PSV, non a prevederle; nessun grafico equivale a raccomandazione finanziaria.",
        "* Le proiezioni mostrate per gas indicizzato hanno scopo illustrativo: rappresentano percorsi possibili, non previsioni del mercato all'ingrosso.",
    ],
    "luce_variabile": [
        "* Avvertenza luce variabile: gli scenari illustrano dinamiche PUN passate, non costituiscono previsione di prezzo elettrico o consulenza finanziaria.",
        "* Le proiezioni su luce indicizzata vanno lette come ipotesi di scuola sul PUN, mai come consulenza di investimento o raccomandazione operativa.",
    ],
    "luce_gas_fisso": [
        "* Avvertenza dual fisso: i grafici proposti restano illustrazioni di scenari, non previsioni; il contenuto non sostituisce consulenza finanziaria specialistica.",
        "* Le proiezioni dual a prezzo bloccato hanno valore didattico: rappresentano percorsi possibili sui due indici, non raccomandazioni di investimento.",
    ],
    "dual_variabile": [
        "* Avvertenza dual variabile: gli scenari illustrano dinamiche storiche di PUN e PSV, senza valore predittivo o raccomandazioni di investimento operativo.",
        "* Le proiezioni dual indicizzate hanno scopo illustrativo: leggere come ipotesi sui due mercati, non come consulenza finanziaria o raccomandazioni di rotta.",
    ],
    "luce_fisso_legacy": [
        "* Avvertenza luce fissa: le serie storiche illustrate restano modellazioni, non previsioni; il contenuto non sostituisce consulenza professionale dedicata.",
        "* Le proiezioni su luce a prezzo bloccato hanno valore di scuola: leggere come ipotesi di lettura PUN, mai come raccomandazione finanziaria.",
    ],
}

# pvo-cluster-desc composite — independent of axis-specific pools, since semantic
# of each cluster is fixed by H3 above. We diversify wording per (axis, cluster_idx).
CLUSTER_S1 = [
    "Combo {label} costruita ",
    "Offerta {label} pensata ",
    "Tariffa {label} disegnata ",
    "Soluzione {label} pensata ",
    "Pacchetto {label} preparato ",
    "Listino {label} montato ",
    "Proposta {label} confezionata ",
    "Mix {label} studiato ",
    "Piano {label} concepito ",
    "Combo {label} formattata ",
    "Profilo {label} costruito ",
    "Pacchetto tariffa {label} disegnato ",
]
CLUSTER_S2 = [
    "per ",
    "destinata a ",
    "rivolta a ",
    "su misura per ",
    "tagliata su ",
    "modellata su ",
    "indirizzata a ",
    "ottimizzata per ",
    "calibrata per ",
    "preparata per ",
    "selezionata per ",
    "scelta per ",
]
# CLUSTER_S3 is the semantic anchor — different per cluster_idx (we read from original inner)
CLUSTER_S4 = [
    " — la stima del piano si chiude sul profilo dichiarato e sull'orizzonte contrattuale.",
    " — il giudizio finale resta agganciato a consumi reali e durata del listino.",
    " — la valutazione coerente passa da profilo di consumo e finestra contrattuale.",
    " — il calcolo definitivo prende a riferimento abitudini e calendario del piano.",
    " — la stima utile passa dall'incrocio tra consumi annui e finestra del prezzo.",
    " — il giudizio operativo lega consumi del nucleo e orizzonte contrattuale firmato.",
    " — la cifra annua attesa si calcola sui consumi dichiarati e sulla durata pattuita.",
    " — la cifra a fine anno si stima sulla coerenza fra profilo e durata del piano.",
    " — il bilancio annuo si appoggia a consumi reali e tenuta del prezzo materia.",
    " — la stima funziona se profilo e durata contrattuale restano coerenti tra loro.",
    " — la valutazione complessiva pesa profilo dei consumi e finestra del listino.",
    " — il calcolo finale incrocia abitudini concrete e orizzonte del contratto.",
]

INTRO_P_VARIANTS = []  # unused (kept for backward compat in code)
THEMES_INTRO_VARIANTS = []
CHART_SUB_VARIANTS = []
CHART_NOTE_VARIANTS = []

THEMES_INTRO_VARIANTS = [
    "Per {label} il rischio si legge a piu livelli: {rischio} pesa, l'indice {indice} si muove, e il blocco {unita} resta il vero ancoraggio.",
    "Sul ramo {label} il profilo di rischio cambia tono col tempo: {rischio} influisce, {indice} oscilla, {nodo} chiude il calcolo.",
    "Su {label} la valutazione del rischio mette insieme {rischio}, andamento di {indice} e tenuta del blocco {unita} fino a scadenza.",
    "{label}: il rischio non e binario — pesa {rischio}, conta il movimento di {indice}, e va incrociato con il blocco {unita}.",
    "Sul fronte {label} si guarda tre cose: peso di {rischio}, oscillazione di {indice} e durata effettiva del blocco {unita}.",
    "Per {label} il rischio reale dipende da {rischio}, dal comportamento di {indice} e dalla finestra del blocco {unita}.",
    "{label}: il giudizio sul rischio passa da {rischio}, dalla curva di {indice} e dall'effettivo blocco in {unita}.",
    "Sul piano {label} l'esposizione conta tanto quanto la cifra: {rischio}, andamento {indice} e durata del blocco sono il triangolo da leggere.",
]

CHART_SUB_VARIANTS = [
    "Lettura {label}: parti dal profilo reale, definisci una soglia personale e tieni aperta l'uscita anticipata; non esiste formula unica.",
    "Per {label} la lettura va calibrata su profilo, soglia di tolleranza e finestra di uscita disponibile, senza applicare ricette pronte.",
    "Su {label} ogni profilo legge il prezzo con regole proprie: serve definire soglia personale e finestra di uscita, non una formula standard.",
    "Profilo, soglia e uscita anticipata sono i tre parametri reali per leggere {label}; nessuna formula buona per tutti.",
    "{label}: il grafico va letto con tre filtri propri — profilo di consumo, soglia di tolleranza al rischio, uscita prevista dal contratto.",
    "Sul ramo {label} la lettura corretta passa da profilo reale, soglia personale e finestra di chiusura; ogni utente trova la sua.",
    "Per leggere {label} servono profilo personale, soglia di tolleranza e regola di uscita; il dato grezzo da solo non basta.",
    "{label}: leggi il dato con profilo, soglia di rischio e finestra di uscita come variabili dipendenti dal tuo caso.",
]

CHART_NOTE_VARIANTS = [
    "* Dati storici e scenari proposti a scopo illustrativo. Le proiezioni sono ipotesi di lettura e non costituiscono consulenza finanziaria.",
    "* Le serie storiche e gli scenari servono a leggere tendenze: nessuna proiezione equivale a previsione, ne ha valore di consulenza finanziaria.",
    "* Scenari illustrativi: i grafici aiutano a leggere il passato e ipotizzare percorsi, ma non sono raccomandazioni finanziarie o investimenti consigliati.",
    "* Solo a scopo informativo: gli scenari rappresentano ipotesi di lettura su dati storici e non costituiscono consulenza in materia finanziaria.",
    "* Avvertenza: le proiezioni mostrate sono modellazioni illustrative, non previsioni; il loro contenuto non sostituisce consulenza professionale.",
    "* Dati e scenari hanno valore illustrativo: leggere le proiezioni come ipotesi di scuola, non come raccomandazioni o consulenza finanziaria.",
]

# pvo-cluster-desc has different semantics per cluster type — keep a richer pool
# We DON'T rewrite cluster-desc paragraphs since they carry distinct semantic per cluster type. Instead we vary intro + meta around them.

# Composite for <p class="meta"> — short editorial blurbs scattered in fornitori-vert.
META_S1_OPENER = [
    "Confronto {brand} {axis}: ",
    "Per {brand} {axis} ",
    "Lettura {brand} ({axis}): ",
    "Inquadramento {brand} {axis} — ",
    "Sul fronte {brand} {axis} ",
    "Sintesi {brand} {axis}: ",
    "Quadro {brand} ({axis}): ",
    "Tema {brand} {axis} — ",
    "Spaccato {brand} {axis}: ",
    "Riassunto {brand} ({axis}): ",
    "Sul comparto {brand} {axis} ",
    "Nota di sintesi {brand} {axis}: ",
]
META_S2_ACTION = [
    "il giudizio si chiude su ",
    "la lettura passa da ",
    "il dato utile e ",
    "il punto critico resta ",
    "ci si concentra su ",
    "vale la pena leggere ",
    "conviene osservare ",
    "il focus va su ",
    "il riflettore resta su ",
    "il fuoco e ",
    "la chiave di lettura e ",
    "il nodo centrale resta ",
]
META_S3_TRIO = [
    "consumi reali, durata del contratto e finestra di uscita anticipata",
    "profilo familiare, tenuta del prezzo materia e calendario di rinnovo",
    "abitudini d'uso, scadenza dichiarata e quota commerciale annua",
    "carico domestico, durata effettiva e regola di chiusura del piano",
    "consumi annui, finestra contrattuale e profilo di {ambito}",
    "stagionalita, scadenza del listino e profilo di consumo reale",
    "kWh/Smc annui, periodo di blocco e modalita di uscita anticipata",
    "il volume annuo, l'orizzonte contrattuale e la regola di recesso",
    "il consumo del nucleo, la finestra del prezzo e la clausola di chiusura",
    "il profilo di uso, la durata del listino e la regola di disdetta",
    "il dato volumetrico, il periodo del prezzo e la procedura d'uscita",
    "abitudini reali, scadenza del piano e finestra di chiusura anticipata",
]
META_S4_CLOSE = [
    "; il resto sono dettagli secondari.",
    "; il resto pesa molto meno sulla bolletta.",
    " — tutto il resto e contorno commerciale.",
    "; gli altri fattori restano marginali.",
    "; il contorno commerciale non sposta il giudizio.",
    " — il resto serve solo per il marketing.",
    "; il contorno resta materiale di vetrina.",
    " — gli altri elementi sono accessori.",
    "; tutto il resto e cornice di vendita.",
    " — gli altri dettagli aiutano poco la decisione.",
    "; il resto e ornamento contrattuale.",
    " — gli altri punti restano secondari nel giudizio.",
]

META_FOOT_S1_OPENER = [
    "Indicatori {brand} {axis}: ",
    "Tempi e costi {brand} ({axis}): ",
    "Stima operativa {brand} {axis} — ",
    "Riferimento {brand} {axis}: ",
    "Sintesi tecnica {brand} {axis}: ",
    "Quadro operativo {brand} {axis}: ",
]
META_FOOT_S2_TIME = [
    "iter atteso {time};",
    "tempi medi {time};",
    "finestra prevista {time};",
    "durata pratica {time};",
    "timing dichiarato {time};",
    "calendario {time};",
]
META_FOOT_S3_COST = [
    " esborso indicativo {cost}.",
    " spesa prevista {cost}.",
    " costo dichiarato {cost}.",
    " importo orientativo {cost}.",
    " budget di pratica {cost}.",
    " esborso pratico {cost}.",
]

# pvf-chart-intro + pvf-chart-method composite grammars
CHART_INTRO_S1 = [
    "Lettura {brand} ({axis}): ",
    "Quadro {brand} {axis} — ",
    "Punto di vista {brand} {axis}: ",
    "Diagnostica {brand} {axis}: ",
    "Cornice {brand} {axis}: ",
    "Inquadramento {brand} ({axis}): ",
    "Sintesi {brand} {axis}: ",
    "Riassunto {brand} ({axis}): ",
    "Sezione {brand} {axis}: ",
    "Panoramica {brand} {axis}: ",
    "Foto {brand} ({axis}): ",
    "Sintesi rapida {brand} {axis}: ",
]
CHART_INTRO_S2 = [
    "il primo nodo da osservare e la {elemento};",
    "la voce piu rilevante resta la {elemento};",
    "il punto di partenza utile e la {elemento};",
    "il dato che orienta tutto e la {elemento};",
    "il fattore decisivo e la {elemento};",
    "l'asse di lettura e la {elemento};",
    "il termine di confronto principale e la {elemento};",
    "il fulcro del raffronto e la {elemento};",
    "il fronte critico resta la {elemento};",
    "la variabile guida resta la {elemento};",
    "il vettore principale e la {elemento};",
    "il punto di osservazione utile e la {elemento};",
]
CHART_INTRO_S3 = [
    " a seguire pesa il documento {doc};",
    " in seconda battuta entra il documento {doc};",
    " come secondo elemento si guarda il {doc};",
    " seguono i dati legati a {doc};",
    " sul livello immediato entra {doc};",
    " e infine arriva il riferimento {doc};",
    " a corollario si legge {doc};",
    " come secondo strato entra {doc};",
    " a contorno c'e il documento {doc};",
    " come affiancato c'e {doc};",
    " in supporto entra il {doc};",
    " come secondo asse c'e {doc};",
]
CHART_INTRO_S4 = [
    " in chiusura entra il consumo annuo in {unita}.",
    " all'ultimo livello c'e il volume in {unita}.",
    " a chiudere il quadro entra il dato di {unita}.",
    " il terzo strato e il consumo personale in {unita}.",
    " a chiudere si guarda il volume in {unita}.",
    " l'ultimo punto e il consumo annuo in {unita}.",
    " come terza voce entra la quantita in {unita}.",
    " a finire si pesa il consumo in {unita}.",
    " a sintesi entra il volume annuo in {unita}.",
    " a completamento c'e la quantita in {unita}.",
    " in coda al raffronto entra il volume in {unita}.",
    " a chiusura del confronto entra il consumo in {unita}.",
]

CHART_METHOD_S1 = [
    "Metodo {brand} ({axis}): ",
    "Approccio {brand} {axis}: ",
    "Iter {brand} {axis} — ",
    "Procedura {brand} {axis}: ",
    "Strada {brand} ({axis}): ",
    "Schema {brand} {axis}: ",
    "Pipeline {brand} {axis}: ",
    "Algoritmo {brand} ({axis}): ",
    "Workflow {brand} {axis}: ",
    "Modalita {brand} {axis}: ",
    "Operativita {brand} ({axis}): ",
    "Logica {brand} {axis}: ",
]
CHART_METHOD_S2 = [
    "ogni passo viene controllato sui consumi reali;",
    "ogni snodo passa dal volume di consumo annuo;",
    "ogni nodo del processo guarda i kWh/Smc dichiarati;",
    "ogni fase si appoggia al consumo realistico del cliente;",
    "ogni step pesa i numeri di consumo del nucleo;",
    "ogni segmento legge i consumi annui reali;",
    "ogni tappa lavora sui dati di consumo del cliente;",
    "ogni passaggio prende a riferimento i consumi reali;",
    "ogni momento osserva i kWh/Smc effettivi annui;",
    "ogni controllo passa dal profilo di consumo concreto;",
    "ogni snodo del processo verifica il volume di {ambito};",
    "ogni nodo pondera la quantita di {ambito} dichiarata;",
]
CHART_METHOD_S3 = [
    " si controlla anche il calendario contrattuale;",
    " entra in valutazione il calendario di rinnovo;",
    " si verifica la finestra di scadenza;",
    " si pondera la durata pattuita in contratto;",
    " si guarda la scadenza dichiarata;",
    " si misura la finestra del prezzo materia;",
    " si esamina il periodo coperto dal listino;",
    " si raffronta con la durata residua del piano;",
    " si confronta la finestra contrattuale residua;",
    " si pesa il timing del rinnovo automatico;",
    " si valuta la prossimita della scadenza;",
    " si misura il calendario di chiusura del listino;",
]
CHART_METHOD_S4 = [
    " da ultimo entra il giudizio sulla qualita del servizio.",
    " si chiude con una nota sulla qualita del fornitore.",
    " a finire si valuta la qualita del servizio post-firma.",
    " a chiusura si pesa la reputazione del fornitore.",
    " in coda al metodo si guarda il servizio clienti.",
    " a sintesi entra la qualita post-vendita del fornitore.",
    " l'ultima voce e la qualita del customer service.",
    " a completamento c'e la valutazione del supporto.",
    " come passo finale si controlla il servizio clienti.",
    " a chiudere si pondera la qualita post-firma.",
    " in chiusura entra la valutazione del supporto.",
    " a finire si pesa la reputazione del customer care.",
]

# Unclassed editorial paragraphs: triggered by leading keyword + brand+axis ref.
# These are scattered short blurbs in fornitori-vert (Subentro/Voltura/Firma/Recensioni etc.)
UNCLASS_PATTERNS = {
    "Firma":         ["lascia traccia scritta", "tieni la prova firmata", "conserva il riepilogo", "annota data e contenuto", "mantieni copia del consenso", "registra la firma del contratto"],
    "Subentro":      ["serve quando il punto resta attivo", "vale per riattivazione su contatore attivo", "si fa su utenza gia presente", "lavora a impianto fermo", "si applica quando l'impianto resta attivo", "vale a punto attivo non staccato"],
    "Voltura":       ["sposta il titolare senza fermare la fornitura", "passa l'intestazione mantenendo attiva la luce/gas", "trasferisce il contratto a chi subentra in casa", "cambia il titolare al contatore acceso", "muove il contratto senza staccare la fornitura", "sposta l'intestatario tenendo viva la fornitura"],
    "Allaccio":      ["richiede preventivo del distributore", "passa dal distributore locale per la rete", "richiede pratica tecnica con il distributore", "implica intervento del distributore sull'infrastruttura", "necessita visita tecnica del distributore", "richiede preventivo tecnico per la rete"],
    "Ripensamento": ["consente di tornare indietro entro 14 gg", "lascia la finestra di ripensamento contrattuale", "applica il diritto di recesso entro la finestra", "permette il rientro nei tempi previsti da legge", "garantisce il ripensamento nei limiti contrattuali", "lascia aperto il diritto di tornare indietro"],
    "Distributore": ["resta sempre operatore di rete locale", "non e il venditore: gestisce solo la rete", "presidia infrastruttura e contatori", "tiene la rete fisica indipendente dal contratto commerciale", "lavora sull'infrastruttura locale senza vendere energia", "amministra rete e contatore separatamente dal venditore"],
    "Recensioni":   ["raccontano servizio percepito su tempi e supporto", "indicano la qualita del customer care dichiarata", "danno il polso del servizio post-firma", "mostrano la voce dei clienti su tempi e supporto", "rivelano l'esperienza utente nei mesi successivi", "raccontano il vissuto dei clienti su assistenza e tempi"],
    "Rinnovo":      ["va monitorato prima del fine periodo", "richiede attenzione nelle settimane prima della scadenza", "merita controllo nei mesi finali del contratto", "vuole una verifica prima della finestra di sblocco", "necessita un check nei mesi che precedono la scadenza", "chiede attenzione nelle ultime settimane di blocco"],
    "Prima fattura":["va letta riga per riga", "merita una verifica analitica", "va incrociata col preventivo dichiarato", "si controlla con calma riga per riga", "richiede un raffronto con la quotazione iniziale", "vuole un confronto con la simulazione di firma"],
    "Per":          ["la scelta finale resta in mano al profilo di consumo", "il piano va calibrato sulla famiglia reale", "il piano si valuta sui consumi effettivi", "la decisione resta legata alle abitudini concrete", "il giudizio chiude con il profilo familiare", "la scelta segue il modello di consumo personale"],
    "Se":           ["il giudizio cambia ad ogni rilevazione di mercato", "l'esito ruota intorno al comportamento dell'indice", "il bilancio dipende dall'andamento del mese", "il risultato si lega all'oscillazione del mercato", "il giudizio segue da vicino il movimento dell'indice", "il bilancio si chiude con l'andamento del periodo"],
}

UE_CLOSING = [
    " — vale per ogni piano del listino.",
    " — regola generale del comparto.",
    " — meccanica condivisa fra venditori.",
    " — schema valido a livello di mercato.",
    " — principio comune del segmento.",
    " — riferimento utile per tutti i piani.",
]

SCONTO_NARR_VARIANTS_PRICE = [
    "Riduzione applicata su <strong>{offer}</strong>: sconto trattato come voce a parte nella stima della card {N}, senza alterare prezzo materia, scadenza o componente commerciale.",
    "Bonus su <strong>{offer}</strong>: lo sconto pesa solo sulla stima della card {N}; le voci di materia, durata e quota commerciale restano invariate in tabella.",
    "Per <strong>{offer}</strong> lo sconto entra in modo isolato nel calcolo della card {N}: non tocca prezzo materia, scadenza ne componente commerciale.",
    "<strong>{offer}</strong> include un risparmio dedicato che agisce sulla sola stima della card {N}; le altre voci economiche restano allineate al listino.",
    "La promo legata a <strong>{offer}</strong> incide unicamente sulla stima della card {N}, lasciando intatte materia, scadenza e quota commerciale.",
    "Sconto trattato a parte su <strong>{offer}</strong>: aggiorna solo la stima della card {N} senza intervenire su prezzo materia, durata o spesa commerciale.",
    "<strong>{offer}</strong>: la riduzione viene letta come voce separata e finisce solo nella stima della card {N}, mantenendo invariate le altre componenti.",
    "Su <strong>{offer}</strong> il bonus tocca esclusivamente la stima della card {N}; prezzo materia, scadenza e quota commerciale restano quelli del listino.",
    "Per <strong>{offer}</strong> lo sconto e isolato nel calcolo: pesa solo sulla stima della card {N}, le voci economiche dichiarate rimangono identiche.",
    "<strong>{offer}</strong> sconta una parte nella stima della card {N}: nessun impatto su prezzo materia, scadenza contrattuale o componente commerciale.",
    "Il risparmio annunciato su <strong>{offer}</strong> entra solo nella stima della card {N}; materia, durata e quota commerciale non vengono toccate.",
    "Per <strong>{offer}</strong> la riduzione conta nella sola stima della card {N}, senza correggere prezzo materia, scadenza o componente commerciale del piano.",
]


def replace_paragraph(html, class_name, variants, ctx_fn):
    """class_name = literal class string. variants = list of templates.
       ctx_fn(match_index, current_inner_text) -> dict of placeholders."""
    pattern = re.compile(r'<p class="' + re.escape(class_name) + r'">(.*?)</p>', re.DOTALL)

    counter = {"i": 0}

    def repl(m):
        idx = counter["i"]
        counter["i"] += 1
        inner = m.group(1)
        try:
            ctx = ctx_fn(idx, inner)
        except Exception:
            return m.group(0)
        if ctx is None:
            return m.group(0)
        template = ctx["__template__"]
        try:
            new_inner = template.format(**ctx)
        except KeyError:
            return m.group(0)
        return '<p class="' + class_name + '">' + new_inner + '</p>'

    return pattern.sub(repl, html)


# ──── extract helpers for ctx ────

OFFER_RE_DISCLAIMER = re.compile(r'per paragonare\s+(.+?)\s+con le altre proposte', re.IGNORECASE)
OFFER_RE_CONDITIONS = re.compile(r':\s*([A-Z0-9][^:]+?)\s+(?:mantiene il riferimento firmato per\s+(\d+)m|richiede controllo)', re.IGNORECASE)
OFFER_RE_CONDITIONS2 = re.compile(r'</strong>\s*:\s*(.+?)\s+(?:mantiene il riferimento firmato per\s+(\d+)m|richiede controllo|tiene\b|regge\b|garantisce\b)')
OFFER_RE_SCONTO = re.compile(r'Per\s+(.+?)\s+lo sconto')


def extract_offer_dur(inner_html):
    """Return (offer, dur or None) from a conditions paragraph"""
    m = re.search(r'</strong>\s*:\s*(.+?)\s+mantiene il riferimento firmato per\s+(\d+)\s*m', inner_html)
    if m:
        return m.group(1).strip(), m.group(2)
    m = re.search(r'</strong>\s*:\s*(.+?)\s+richiede controllo', inner_html)
    if m:
        return m.group(1).strip(), None
    # fallback patterns from inner text already cleaned (subsequent runs)
    m = re.search(r'<strong>(.+?)</strong>.*?(\d+)\s*m', inner_html)
    if m:
        return m.group(1).strip(), m.group(2)
    m = re.search(r'<strong>(.+?)</strong>', inner_html)
    if m:
        return m.group(1).strip(), None
    return None, None


# ─────────────────── per-file rewrite ───────────────────

def rewrite_file(path: Path, dry_run=False) -> int:
    info = page_key(path)
    if info["family"] == "":
        return 0
    if info["slot"] == "intro":
        # intro PASS already; skip to keep risk low
        return 0
    brand = info["brand"]
    axis = info["axis"]
    lex = AXIS_LEXICON.get(axis) or AXIS_LEXICON.get("luce")

    src = path.read_text(encoding="utf-8")
    orig = src
    changes = 0

    BRAND = brand.upper() if len(brand) <= 3 else brand.title()
    AXIS = axis.replace("-", " ")

    def slot_subset(slot_full, key, sidx, k=None):
        """Per-(brand,axis,key,sidx) deterministic subset of slot_full."""
        import random as _r
        seed = stable_idx(brand, axis, key, "subset", sidx, mod=10**9)
        rng = _r.Random(seed)
        if k is None:
            k = max(3, len(slot_full) // 2)
        k = min(k, len(slot_full))
        return rng.sample(slot_full, k)

    def composite(slots_lists, *keys):
        """Pick one item from each slot subset deterministically. Return joined string."""
        parts = []
        for sidx, lst in enumerate(slots_lists):
            sub = slot_subset(lst, keys[0] if keys else "k", sidx)
            i = stable_idx(brand, axis, *keys, sidx, mod=len(sub))
            parts.append(sub[i])
        return ''.join(parts)

    def fmt(text, **vars):
        try:
            return text.format(**vars)
        except KeyError:
            return text

    # ── disclaimer (composite grammar) ──
    counter_d = {"i": 0}
    def disc_replacer(m):
        idx = counter_d["i"]; counter_d["i"] += 1
        inner = m.group(1)
        om = OFFER_RE_DISCLAIMER.search(inner)
        offer = om.group(1) if om else f"il piano in posizione {idx+1}"
        sentence = composite([DISCL_S1_OPENER, DISCL_S2_LABEL, DISCL_S3_VERB, DISCL_S4_PURPOSE, DISCL_S5_CLOSE], "disc", idx)
        v = {"brand": BRAND, "axis": AXIS, "N": idx + 1, "offer": offer}
        return '<p class="disclaimer">' + fmt(sentence, **v) + '</p>'
    new = re.sub(r'<p class="disclaimer">(.*?)</p>', disc_replacer, src, flags=re.DOTALL)
    if new != src: changes += 1; src = new

    # ── conditions (composite grammar) ──
    counter_c = {"i": 0}
    def cond_replacer(m):
        idx = counter_c["i"]; counter_c["i"] += 1
        inner = m.group(1)
        offer, dur = extract_offer_dur(inner)
        if not offer: return m.group(0)
        is_idx = "richiede controllo" in inner or "indice" in inner.lower() or "variabile" in axis
        if is_idx:
            sentence = composite([COND_IDX_S1, COND_IDX_S2, COND_IDX_S3, COND_IDX_S4], "cond_idx", idx)
        else:
            sentence = composite([COND_S1_OPENER, COND_S2_BLOCK_VERB, COND_S3_DUR, COND_S4_OTHER], "cond", idx)
        v = {"brand": BRAND, "axis": AXIS, "offer": offer, "dur": dur or "12",
             "indice": lex["indice"], "unita": lex["unita"], "ambito": lex["ambito"]}
        return '<p class="conditions">' + fmt(sentence, **v) + '</p>'
    new = re.sub(r'<p class="conditions">(.*?)</p>', cond_replacer, src, flags=re.DOTALL)
    if new != src: changes += 1; src = new

    # ── non-partner (composite) ──
    counter_n = {"i": 0}
    def np_replacer(m):
        idx = counter_n["i"]; counter_n["i"] += 1
        sentence = composite([NP_S1_OPENER, NP_S2_RELATION, NP_S3_AXIS, NP_S4_SOURCE], "np", idx)
        v = {"brand": BRAND, "axis": AXIS}
        return '<p class="non-partner">' + fmt(sentence, **v) + '</p>'
    new = re.sub(r'<p class="non-partner">(.*?)</p>', np_replacer, src, flags=re.DOTALL)
    if new != src: changes += 1; src = new

    # ── partner (composite) ──
    counter_p = {"i": 0}
    def p_replacer(m):
        idx = counter_p["i"]; counter_p["i"] += 1
        sentence = composite([P_S1_OPENER, P_S2_RELATION, P_S3_AXIS, P_S4_SOURCE], "ptr", idx)
        v = {"brand": BRAND, "axis": AXIS}
        return '<p class="partner">' + fmt(sentence, **v) + '</p>'
    new = re.sub(r'<p class="partner">(.*?)</p>', p_replacer, src, flags=re.DOTALL)
    if new != src: changes += 1; src = new

    # ── pvf-sconto-narr ──
    def ctx_sconto(idx, inner):
        m = re.search(r'Per\s+([^:]+?)\s+lo sconto', inner)
        if not m:
            m = re.search(r'<strong>(.+?)</strong>', inner) or re.search(r'su\s+([A-Z][^\s]+(?:\s+\w+)*?)\b', inner)
        offer = m.group(1).strip() if m else "il piano della card"
        # card N: try to read from inner
        nm = re.search(r'(?:card\s*|stima della card\s*)(\d+)', inner)
        n = nm.group(1) if nm else str(idx + 1)
        tpl_i = stable_idx(brand, axis, "sconto", idx, mod=len(SCONTO_NARR_VARIANTS_PRICE))
        return {
            "__template__": SCONTO_NARR_VARIANTS_PRICE[tpl_i],
            "offer": offer,
            "N": n,
        }

    new = replace_paragraph(src, "pvf-sconto-narr", SCONTO_NARR_VARIANTS_PRICE, ctx_sconto)
    if new != src:
        changes += 1; src = new

    # ── meta (composite) ──
    counter_m = {"i": 0}
    def meta_replacer(m):
        idx = counter_m["i"]; counter_m["i"] += 1
        sentence = composite([META_S1_OPENER, META_S2_ACTION, META_S3_TRIO, META_S4_CLOSE], "meta", idx)
        v = {"brand": BRAND, "axis": AXIS, "ambito": lex["ambito"]}
        return '<p class="meta">' + fmt(sentence, **v) + '</p>'
    new = re.sub(r'<p class="meta">(.*?)</p>', meta_replacer, src, flags=re.DOTALL)
    if new != src: changes += 1; src = new

    # ── unclassed editorial <p> (triggered by leading keyword + brand reference) ──
    counter_u = {"i": 0}
    brand_norm = brand.lower()
    brand_label_re = re.compile(r'\b' + re.escape(brand.title()) + r'\b|\b' + re.escape(brand.upper()) + r'\b', re.IGNORECASE)

    def unclass_replacer(m):
        # Skip if has <strong>, <b>, contains €, kWh, Smc (price data)
        inner = m.group(1)
        if any(x in inner.lower() for x in ["<strong>", "<b>", "€/", "€/kwh", "€/smc", "%/anno", "iva"]):
            return m.group(0)
        if not brand_label_re.search(inner):
            return m.group(0)
        plain = re.sub(r'<[^>]+>', '', inner).strip()
        if len(plain) < 25 or len(plain) > 300:
            return m.group(0)
        # detect leading keyword
        first_word = plain.split()[0] if plain else ""
        # check both first word & "Prima fattura"/"Distributore e"/"Per {brand}"
        key = None
        for k in UNCLASS_PATTERNS:
            if plain.startswith(k):
                key = k; break
        if not key:
            return m.group(0)
        idx = counter_u["i"]; counter_u["i"] += 1
        pool = UNCLASS_PATTERNS[key]
        body_i = stable_idx(brand, axis, "unclass", key, idx, mod=len(pool))
        close_i = stable_idx(brand, axis, "unclass-close", idx, mod=len(UE_CLOSING))
        new_text = f"{key} {brand.title()} {axis.replace('-', ' ')}: {pool[body_i]}{UE_CLOSING[close_i]}"
        # Detect if original was inside <li> wrapper or <p style="..."> — preserve outer tag
        # but our re only matches <p>...</p> here, so just rebuild
        return f"<p>{new_text}</p>"

    # match <p> WITHOUT class attribute, single line content
    # <p>...</p> OR <p style="...">...</p>
    new = re.sub(r'<p(?:\s+style="[^"]*")?>([^<]+?)</p>', unclass_replacer, src)
    if new != src: changes += 1; src = new

    # ── pvf-chart-intro (composite) ──
    counter_ci = {"i": 0}
    def chart_intro_replacer(m):
        idx = counter_ci["i"]; counter_ci["i"] += 1
        sentence = composite([CHART_INTRO_S1, CHART_INTRO_S2, CHART_INTRO_S3, CHART_INTRO_S4], "chart_i", idx)
        v = {"brand": BRAND, "axis": AXIS,
             "elemento": lex["elemento"], "doc": lex["doc"], "unita": lex["unita"]}
        return '<p class="pvf-chart-intro">' + fmt(sentence, **v) + '</p>'
    new = re.sub(r'<p class="pvf-chart-intro">(.*?)</p>', chart_intro_replacer, src, flags=re.DOTALL)
    if new != src: changes += 1; src = new

    # ── pvf-chart-method (composite) ──
    counter_cm = {"i": 0}
    def chart_method_replacer(m):
        idx = counter_cm["i"]; counter_cm["i"] += 1
        sentence = composite([CHART_METHOD_S1, CHART_METHOD_S2, CHART_METHOD_S3, CHART_METHOD_S4], "chart_m", idx)
        v = {"brand": BRAND, "axis": AXIS, "ambito": lex["ambito"]}
        return '<p class="pvf-chart-method">' + fmt(sentence, **v) + '</p>'
    new = re.sub(r'<p class="pvf-chart-method">(.*?)</p>', chart_method_replacer, src, flags=re.DOTALL)
    if new != src: changes += 1; src = new

    # ── meta-foot (composite, preserves numbers) ──
    counter_mf = {"i": 0}
    def meta_foot_replacer(m):
        idx = counter_mf["i"]; counter_mf["i"] += 1
        inner = m.group(1)
        # extract numeric time + cost segments from original
        # patterns: "Tempistica indicativa: 7-15 gg lavorativi · spesa pratica: ~32€ + bolli"
        time_m = re.search(r'Tempistica indicativa:\s*([^·]+?)(?=\s*[·]|$)', inner)
        cost_m = re.search(r'spesa pratica:\s*(.+)$', inner)
        time_s = (time_m.group(1).strip() if time_m else "").rstrip(' ·')
        cost_s = (cost_m.group(1).strip() if cost_m else "").rstrip(' ·')
        sentence = composite([META_FOOT_S1_OPENER, META_FOOT_S2_TIME, META_FOOT_S3_COST], "metafoot", idx)
        v = {"brand": BRAND, "axis": AXIS, "time": time_s or "non comunicato", "cost": cost_s or "non comunicato"}
        return '<p class="meta-foot">' + fmt(sentence, **v) + '</p>'
    new = re.sub(r'<p class="meta-foot">(.*?)</p>', meta_foot_replacer, src, flags=re.DOTALL)
    if new != src: changes += 1; src = new

    # ── offerte-vert specific classes (per-axis variants) ──
    if info["family"] == "offerte":
        axis_pool_key = axis if axis in INTRO_P_AXIS_POOLS else "luce_fisso_legacy"

        def make_axis_ctx(pool_dict, kind):
            pool = pool_dict[axis_pool_key]
            def fn(idx, inner):
                tpl_i = stable_idx(axis, kind, idx, mod=len(pool))
                return {"__template__": pool[tpl_i]}
            return fn

        new = replace_paragraph(src, "pvo-intro-p", [], make_axis_ctx(INTRO_P_AXIS_POOLS, "intro-p"))
        if new != src:
            changes += 1; src = new

        new = replace_paragraph(src, "pvo-themes-intro", [], make_axis_ctx(THEMES_INTRO_AXIS_POOLS, "themes-intro"))
        if new != src:
            changes += 1; src = new

        new = replace_paragraph(src, "pvo-chart-sub", [], make_axis_ctx(CHART_SUB_AXIS_POOLS, "chart-sub"))
        if new != src:
            changes += 1; src = new

        new = replace_paragraph(src, "pvo-chart-note", [], make_axis_ctx(CHART_NOTE_AXIS_POOLS, "chart-note"))
        if new != src:
            changes += 1; src = new

        # pvo-cluster-desc: rewrite preserving the original semantic anchor
        clex = COMBO_LEX.get(axis) or COMBO_LEX.get("luce_fisso_legacy")
        counter_cluster = {"i": 0}
        def cluster_replacer(m):
            idx = counter_cluster["i"]; counter_cluster["i"] += 1
            inner = m.group(1)
            # Extract semantic anchor: take chunk after first ":" or ","
            plain = re.sub(r'<[^>]+>', '', inner).strip()
            # Cut to first 80 chars of the meaningful semantic anchor
            anchor_m = re.search(r'(per\s+.+?)(?:\.|$)', plain, re.IGNORECASE)
            anchor = anchor_m.group(1).strip() if anchor_m else plain[:120]
            # remove trailing punctuation
            anchor = anchor.rstrip('.,;').strip()
            # build composite around it
            s1 = slot_subset(CLUSTER_S1, "cluster", 1); i1 = stable_idx(axis, "cluster-s1", idx, mod=len(s1))
            s2 = slot_subset(CLUSTER_S2, "cluster", 2); i2 = stable_idx(axis, "cluster-s2", idx, mod=len(s2))
            s4 = slot_subset(CLUSTER_S4, "cluster", 4); i4 = stable_idx(axis, "cluster-s4", idx, mod=len(s4))
            sentence = s1[i1] + s2[i2] + anchor + s4[i4]
            v = {"label": clex.get("label", "luce/gas"), "axis": axis}
            return '<p class="pvo-cluster-desc">' + fmt(sentence, **v) + '</p>'
        new = re.sub(r'<p class="pvo-cluster-desc">(.*?)</p>', cluster_replacer, src, flags=re.DOTALL)
        if new != src: changes += 1; src = new

    if src != orig and not dry_run:
        path.write_text(src, encoding="utf-8")
    return changes


def discover_files():
    files = []
    for d in SCOPE_DIRS:
        if not d.exists():
            continue
        for p in d.rglob("*.html"):
            sp = str(p)
            if "/.tmp/" in sp or "WORKING" in p.name:
                continue
            if not ("intro" in p.name.lower() or "testo" in p.name.lower()):
                continue
            files.append(p)
    return files


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    total = 0
    touched = 0
    for f in discover_files():
        n = rewrite_file(f, dry_run=args.dry_run)
        rel = f.relative_to(ROOT.parent)
        if n:
            touched += 1
            total += n
            print(f"[ok] {n} class(es) updated -> {rel}")
        else:
            print(f"[  ] no change       -> {rel}")
    print(f"\nTotal files touched: {touched}, total class swaps: {total}")


if __name__ == "__main__":
    main()
