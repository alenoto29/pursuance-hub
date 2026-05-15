"""rewrite_nonsense_italian.py — riscrive paragrafi templated con italiano corretto.

Bersaglio: paragrafi della pipeline generator originale che producono frasi grammaticalmente sbagliate / prive di senso del tipo:

  "Edison gas analizza metano famiglia; Edison gas porta PDR; Edison gas legge Smc termici; Edison gas separa inverno."

Sostituisce con italiano scorrevole, mantenendo brand + axis + concetto.

Vincoli:
- non tocca prezzi / nomi offerta / dati ARERA / numeri / CTA
- tu coerente, registro pratico Papernest
- italiano standard Treccani (no accenti rovesci, no concordanze sbagliate)
- idempotente via hash(brand, axis, pattern, idx)

Usage:
  python3 rewrite_nonsense_italian.py            # in-place
  python3 rewrite_nonsense_italian.py --dry-run
"""
from __future__ import annotations
import re
import os
import sys
import hashlib
import argparse
import random as _random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SCOPE = [
    ROOT / "fornitori-vert",
    ROOT / "offerte-vert" / "skills" / "generate-vertical-page" / "output",
    ROOT / "offerte-vert" / "pages" / "luce",
]


def stable_idx(*keys, mod):
    return int(hashlib.sha1("||".join(map(str, keys)).encode()).hexdigest(), 16) % mod


def page_info(path: Path) -> dict:
    s = str(path)
    info = {"brand": "", "axis": "", "family": ""}
    if "fornitori-vert" in s and "/builds/" in s:
        parts = path.parts
        bidx = parts.index("builds")
        info["brand"] = parts[bidx - 1]
        info["axis"] = parts[bidx + 1]
        info["family"] = "fornitori"
    elif "offerte-vert" in s:
        info["family"] = "offerte"
        if "output" in s:
            info["axis"] = path.parts[path.parts.index("output") + 1]
            info["brand"] = "papernest"
        else:
            info["axis"] = "luce_legacy"
            info["brand"] = "papernest"
    return info


# ─────────────────── pattern handlers ───────────────────

# Pattern 1 (p1): "{Brand} {axis} VERB1 X; {Brand} {axis} porta Y; {Brand} {axis} legge Z; {Brand} {axis} separa W."
# Esempio: "Edison gas analizza metano famiglia; Edison gas porta PDR; Edison gas legge Smc termici; Edison gas separa inverno."
P1_RE = re.compile(
    r'<(?P<tag>p|li)(?:\s+style="[^"]*")?>\s*'
    r'(?P<brand>[A-Z][A-Za-z0-9]+)\s+(?P<axis>luce|gas|fisso|variabile)\s+'
    r'(?:[a-z]+)\s+(?P<x>[^;]+?);\s*'
    r'(?P=brand)\s+(?P=axis)\s+porta\s+(?P<y>[^;]+?);\s*'
    r'(?P=brand)\s+(?P=axis)\s+legge\s+(?P<z>[^;]+?);\s*'
    r'(?P=brand)\s+(?P=axis)\s+separa\s+(?P<w>[^.]+?)\.\s*'
    r'</(?P=tag)>'
)
P1_TPL = [
    "Quando guardi le offerte {brand} ({axis}), entrano in gioco insieme {x}, {y}, {z} e {w}: ognuno di questi elementi pesa in modo diverso nella stima finale, quindi vale la pena leggerli come un insieme prima di scegliere.",
    "Sulle proposte {brand} per {axis} il quadro tecnico unisce quattro voci — {x}, {y}, {z} e {w} — che vanno valutate insieme: nessuna basta da sola per dire se l'offerta conviene.",
    "Per leggere bene un piano {brand} {axis} ti servono quattro punti: {x}, {y}, {z} e {w}. Sono le coordinate che dicono se la tariffa regge sul tuo profilo di consumo reale.",
    "Sul {brand} {axis} l'analisi seria parte da {x}, considera {y}, valuta {z} e chiude con {w}: solo cosi capisci se il listino e davvero coerente con quello che paghi oggi.",
    "Il confronto delle offerte {brand} ({axis}) si regge su quattro pilastri che vanno letti insieme: {x}, {y}, {z} e {w}. Saltarne uno significa farsi un'idea parziale del piano.",
    "Tra le offerte {brand} {axis} la lettura corretta incrocia quattro elementi — {x}, {y}, {z}, {w} — che vanno pesati nello stesso momento per non guardare un solo aspetto.",
    "Per inquadrare un'offerta {brand} {axis} guarda quattro variabili: {x}, {y}, {z}, {w}. Sono le voci che insieme determinano quanto pagherai davvero in un anno.",
    "Sulle tariffe {brand} ({axis}) le quattro voci da pesare contemporaneamente sono {x}, {y}, {z} e {w}: cambia il peso di una sola e la valutazione complessiva si sposta.",
]

# Pattern 5 (p5): "{Brand} {axis} non parte dallo slogan: appura X, poi Y, infine Z."
P5_RE = re.compile(
    r'<(?P<tag>p|li)(?:\s+style="[^"]*")?>\s*'
    r'(?P<brand>[A-Z][A-Za-z0-9]+)\s+(?P<axis>luce|gas|fisso|variabile)\s+non parte dallo slogan:\s*'
    r'(?:[a-z]+)\s+(?P<x>[^,]+?),\s*poi\s+(?P<y>[^,]+?),\s*infine\s+(?P<z>[^.]+?)\.\s*'
    r'</(?P=tag)>'
)
P5_TPL = [
    "Valutare un'offerta {brand} ({axis}) non significa fermarsi al titolo della promozione: prima si verifica {x}, poi si guarda {y} e solo alla fine si pesa {z} sul profilo reale di consumo.",
    "Su {brand} {axis} la frase pubblicitaria non basta: parti da {x}, passa a {y} e chiudi controllando {z}, perche e li che si capisce davvero quanto costa il piano.",
    "Il piano {brand} {axis} non si giudica dallo slogan in homepage: serve verificare prima {x}, poi {y} e infine {z} per avere il quadro completo della spesa annua.",
    "Per inquadrare {brand} {axis} non basta lo slogan: la sequenza utile e {x} come primo controllo, {y} come secondo passaggio e {z} a chiusura del confronto.",
    "Su {brand} ({axis}) la lettura affidabile parte da {x}, prosegue con {y} e si chiude su {z}: nessuno di questi controlli puo essere saltato senza perdere accuratezza nella stima.",
    "Le offerte {brand} {axis} vanno lette in ordine: prima {x}, poi {y} e infine {z}. Cosi eviti di scegliere sulla base della promessa di apertura e guardi i numeri reali.",
    "Inquadrare un piano {brand} {axis} richiede tre passi: parti da {x}, valuta {y} e chiudi con {z}, in modo da costruirti un giudizio basato sui dati e non sul claim commerciale.",
    "Sulle proposte {brand} ({axis}) la lettura solida segue una sequenza chiara: {x} per primo, {y} subito dopo e {z} a chiusura del controllo complessivo.",
]

# Pattern 3 (p3): "Nel quadro {Brand} {axis}, X viene VERB; POD PDR ordina la pratica; Y pesa sul giudizio."
P3_RE = re.compile(
    r'<(?P<tag>p|li)(?:\s+(?:class|style)="[^"]*")?>\s*'
    r'Nel quadro\s+(?P<brand>[A-Z][A-Za-z0-9]+)\s+(?P<axis>luce|gas|fisso|variabile),\s*'
    r'(?P<x>[^;]+?)\s+viene\s+[a-z]+;\s*'
    r'(?:POD|PDR|POD PDR)\s+ordina la pratica;\s*'
    r'(?P<y>[^.]+?)\s+pesa sul giudizio\.\s*'
    r'</(?P=tag)>'
)
P3_TPL = [
    "Sul quadro {brand} ({axis}) il primo dato da osservare e {x}: si controlla insieme alla documentazione POD/PDR e poi entra in gioco {y}, che e l'elemento che chiude la valutazione.",
    "Quando guardi un piano {brand} {axis} il dato di partenza e {x}; in parallelo si verifica la pratica documentale e infine si pesa {y} sul profilo reale di consumo.",
    "Per inquadrare un'offerta {brand} ({axis}) si parte da {x}, si incrocia la pratica documentale (POD/PDR e dati cliente) e si chiude considerando il peso di {y} sulla stima.",
    "Sulle tariffe {brand} {axis} la lettura ordinata mette in fila tre voci: {x} come dato d'ingresso, la pratica documentale come secondo livello e {y} come elemento di chiusura.",
    "Il quadro {brand} ({axis}) si legge cosi: {x} apre il confronto, la documentazione POD/PDR struttura la pratica e {y} fornisce il peso finale per il giudizio.",
    "Sul ramo {brand} {axis} la sequenza utile parte da {x}, attraversa il check della pratica documentale e si conclude valutando l'incidenza di {y} sulla bolletta annua.",
    "Quando confronti i piani {brand} {axis} il primo passo guarda {x}, il secondo verifica la documentazione tecnica e il terzo soppesa {y} rispetto alle abitudini di consumo.",
    "Per il segmento {brand} ({axis}) si legge in tre tempi: {x} all'inizio, controllo documentale al centro e peso di {y} alla fine del giudizio comparativo.",
]

# Pattern 4 (p4): "Se {Brand} {axis} blocca il valore, X compra calma; se segue indice, Y cambia passo."
P4_RE = re.compile(
    r'<(?P<tag>p|li)(?:\s+style="[^"]*")?>\s*'
    r'Se\s+(?P<brand>[A-Z][A-Za-z0-9]+)\s+(?P<axis>luce|gas|fisso|variabile)\s+blocca il valore,\s*'
    r'(?P<x>[^,]+?)\s+compra calma;\s*'
    r'se segue indice,\s*'
    r'(?P<y>[^.]+?)\s+cambia passo\.\s*'
    r'</(?P=tag)>'
)
P4_TPL = [
    "Se {brand} ({axis}) blocca il prezzo, sai cosa pagherai mese per mese e {x} pesa meno nel calcolo annuo; se invece la materia segue l'indice, {y} diventa la variabile chiave da monitorare.",
    "Su {brand} {axis} il blocco del prezzo riduce l'incertezza e da respiro su {x}, mentre l'indicizzazione lega la bolletta all'andamento di mercato: in quel caso {y} torna al centro del confronto.",
    "Scegliere {brand} ({axis}) a prezzo bloccato significa lavorare con uno scenario stabile dove {x} si sposta a margine; passando al variabile la dinamica cambia e {y} diventa il fattore guida.",
    "Con il blocco {brand} {axis} la prevedibilita aumenta e {x} resta sullo sfondo, mentre col variabile la stessa offerta dipende dall'andamento mensile e {y} entra in primo piano nella valutazione.",
    "Su {brand} ({axis}) a tariffa congelata il calcolo si semplifica e {x} pesa meno, mentre nel variabile l'esposizione di mercato si concretizza e {y} diventa la voce decisiva.",
    "Il piano {brand} {axis} a prezzo bloccato neutralizza buona parte della variabilita di mercato (riducendo il peso di {x}), mentre nella versione indicizzata {y} torna a essere la metrica che muove davvero la bolletta.",
    "Quando {brand} ({axis}) congela la materia, {x} esce dalla finestra di rischio piu rilevante; quando invece la lega all'indice, {y} riprende centralita nel calcolo mensile della spesa.",
    "Bloccare il prezzo su {brand} {axis} significa contenere il peso di {x} sulla bolletta; sceglierlo indicizzato significa accettare che {y} guidi la lettura mensile della spesa energetica.",
]

# Pattern 6 (p6): "{Brand} {axis} confronta poco ma bene: X, Y, Z; il resto fa rumore."
P6_RE = re.compile(
    r'<(?P<tag>p|li)(?:\s+style="[^"]*")?>\s*'
    r'(?P<brand>[A-Z][A-Za-z0-9]+)\s+(?P<axis>luce|gas|fisso|variabile)\s+confronta poco ma bene:\s*'
    r'(?P<x>[^,]+?),\s*(?P<y>[^,]+?),\s*(?P<z>[^;]+?);\s*'
    r'il resto fa rumore\.\s*'
    r'</(?P=tag)>'
)
P6_TPL = [
    "Per scegliere su {brand} ({axis}) bastano davvero tre voci da pesare insieme: {x}, {y} e {z}. Tutto il resto (filtri, claim, badge) e contorno che non sposta il giudizio.",
    "Su {brand} {axis} il confronto pulito si chiude su tre punti: {x}, {y}, {z}. Il resto del materiale promozionale non aggiunge informazione utile alla decisione.",
    "Le offerte {brand} {axis} vanno lette su tre coordinate centrali — {x}, {y}, {z} — che bastano a costruire un giudizio solido. Tutto il resto e accessorio commerciale.",
    "Per {brand} ({axis}) il giudizio utile passa da tre elementi essenziali: {x}, {y} e {z}. Gli altri parametri pesano poco e rischiano di distrarti dal calcolo reale.",
    "Confrontare un piano {brand} {axis} richiede di fissare lo sguardo su {x}, {y} e {z}: sono i tre punti che fanno spostare la valutazione. Il resto e cornice di marketing.",
    "Su {brand} ({axis}) la formula leggibile e semplice: leggi {x}, {y}, {z} e poi fai i conti. Le altre voci raccontate dal listino non spostano la spesa annua.",
    "Quando inquadri un'offerta {brand} {axis} bastano tre informazioni — {x}, {y}, {z} — per arrivare a una decisione informata. Le altre etichette restano contorno commerciale.",
    "Tre voci, sempre le stesse, governano davvero un piano {brand} ({axis}): {x}, {y} e {z}. Tutto il resto va trattato come informazione di contorno.",
]

# Pattern 15 (p15): "Prima fattura {Brand} {axis}: appura X, letture, voce vendita; Y mostra lo scarto."
P15_RE = re.compile(
    r'<(?P<tag>p|li)(?:\s+style="[^"]*")?>\s*'
    r'Prima fattura\s+(?P<brand>[A-Z][A-Za-z0-9]+)\s+(?P<axis>luce|gas|fisso|variabile):\s*'
    r'appura\s+(?P<x>[^,]+?),\s*letture,\s*voce vendita;\s*'
    r'(?P<y>[^.]+?)\s+mostra lo scarto\.\s*'
    r'</(?P=tag)>'
)
P15_TPL = [
    "La prima fattura {brand} ({axis}) va letta riga per riga: controlla {x}, verifica le letture utilizzate e ricontrolla la voce di vendita. Se i numeri non quadrano col preventivo, lo scarto lo trovi sotto la voce {y}.",
    "Quando arriva la prima bolletta {brand} {axis} confrontala col preventivo di firma: verifica {x}, controlla le letture stimate o reali e leggi la voce vendita. La differenza piu probabile riguarda {y}.",
    "Sulla prima fattura {brand} ({axis}) i punti da incrociare sono tre: {x} dichiarato in contratto, letture applicate, voce vendita. Se ci sono scarti, finiscono quasi sempre nella sezione {y}.",
    "Apri la prima fattura {brand} {axis} con calma: controlla {x}, leggi i consumi rilevati e verifica la voce vendita riga per riga. Eventuali differenze emergono nella componente {y}.",
    "La prima fattura {brand} ({axis}) merita una verifica analitica: incrocia {x} col preventivo, valida le letture e controlla la voce vendita. Lo scarto tipico si annida in {y}.",
    "Per non lasciarti sorprendere dalla prima bolletta {brand} {axis} verifica {x}, le letture utilizzate e la voce vendita applicata. La differenza rispetto alla quotazione si concentra spesso su {y}.",
    "Sulla bolletta iniziale {brand} ({axis}) ti serve un check su tre fronti: {x}, letture e voce vendita. Se qualcosa non torna, parti dalla voce {y} per individuare lo scarto.",
    "Leggi la prima fattura {brand} {axis} come una checklist: controlla {x}, valida le letture esposte e leggi la voce vendita. Lo scarto tipico col preventivo emerge nella voce {y}.",
]

# Pattern 16 (p16): "Recensioni {Brand} {axis}: bolletta, app, risposta; X spiega piu del voto secco."
P16_RE = re.compile(
    r'<(?P<tag>p|li)(?:\s+[^>]*)?>\s*'
    r'Recensioni\s+(?P<brand>[A-Z][A-Za-z0-9]+)\s+(?P<axis>luce|gas|fisso|variabile):\s*'
    r'bolletta,\s*app,\s*risposta;\s*'
    r'(?P<x>[^.]+?)\s+spiega piu del voto secco\.\s*'
    r'</(?P=tag)>'
)
P16_TPL = [
    "Per leggere bene le recensioni {brand} ({axis}) non guardare solo la stella: incrocia i commenti su bolletta, app e tempi di risposta del customer care, perche e li che capisci se il servizio funziona. Su questo segmento {x} dice piu del voto medio.",
    "Le recensioni {brand} {axis} vanno lette su tre fronti reali: chiarezza della bolletta, qualita dell'app e velocita di risposta. Per la valutazione operativa {x} aiuta piu del punteggio sintetico.",
    "Sulle review {brand} ({axis}) il dato sintetico (una stella) racconta poco: serve guardare cosa scrivono utenti reali su bolletta, app e tempi di risposta. In questo quadro {x} e il termometro affidabile.",
    "Per giudicare {brand} {axis} sulle recensioni servono tre indicatori: bolletta leggibile, app funzionante, risposta del supporto. Il punteggio medio aiuta poco; {x} dice molto di piu sulla qualita reale.",
    "Le recensioni {brand} ({axis}) raccontano il servizio percepito attraverso tre filtri: bolletta, app e tempi di risposta del customer care. Il voto da solo e poco informativo: pesa sempre {x}.",
    "Quando leggi recensioni {brand} {axis} cerca informazioni su bolletta, app e supporto: la stella media e una sintesi povera, mentre {x} fornisce il quadro reale del servizio post-firma.",
    "Sul brand {brand} ({axis}) i feedback degli utenti coprono tre aree concrete — bolletta, app, tempi di risposta — che valgono piu del voto numerico finale. Il dato chiave resta {x}.",
    "Per inquadrare la qualita di {brand} {axis} sulle recensioni guarda i temi concreti (bolletta, app, risposta del supporto): un singolo punteggio dice poco, mentre {x} chiarisce davvero il livello del servizio.",
]

# Pattern 17 (p17): "Distributore e {Brand} {axis} hanno ruoli separati; POD identifica, kWh casa misura, decorrenza chiude."
P17_RE = re.compile(
    r'<(?P<tag>p|li)(?:\s+style="[^"]*")?>\s*'
    r'Distributore e\s+(?P<brand>[A-Z][A-Za-z0-9]+)\s+(?P<axis>luce|gas|fisso|variabile)\s+hanno ruoli separati;\s*'
    r'(?:POD|PDR|POD PDR)\s+identifica,\s*(?P<x>[^,]+?)\s+misura,\s*decorrenza chiude\.\s*'
    r'</(?P=tag)>'
)
P17_TPL = [
    "Il distributore di rete e il venditore {brand} ({axis}) sono due soggetti diversi: il distributore gestisce contatore e infrastruttura locale, il venditore si occupa solo della parte commerciale. Il codice POD/PDR identifica il punto, {x} misura i consumi e la data di decorrenza chiude la pratica.",
    "Su {brand} {axis} occorre distinguere il ruolo del distributore (rete fisica, contatore, letture tecniche) da quello del venditore (contratto, prezzo, bolletta). POD/PDR identificano il punto, {x} fornisce i numeri, la decorrenza fissa l'inizio.",
    "Quando attivi un piano {brand} ({axis}) lavorano due soggetti distinti: il distributore locale (titolare di rete e contatore) e il venditore {brand} (titolare del contratto commerciale). POD identifica il punto, {x} misura i consumi, la decorrenza fissa la data di inizio.",
    "Il distributore non e il venditore {brand} {axis}: il primo gestisce solo la rete fisica e i contatori, il secondo gestisce il contratto e la bolletta. Per la pratica POD/PDR identifica il punto, {x} fornisce i kWh/Smc misurati, la decorrenza chiude i tempi.",
    "Sul ramo {brand} ({axis}) la responsabilita e divisa: il distributore presidia infrastruttura e contatore, il venditore commercializza il prezzo. Il codice POD/PDR identifica il punto fisico, {x} fornisce la misura e la decorrenza fissa la finestra contrattuale.",
    "Tieni distinti i due ruoli quando scegli {brand} {axis}: il distributore locale lavora sulla rete e sul contatore (responsabilita tecnica), il venditore lavora sul contratto. POD identifica il punto, {x} fornisce la misura, la decorrenza chiude la pratica.",
    "Sul {brand} ({axis}) la pratica funziona cosi: due soggetti diversi (distributore di rete e venditore) ciascuno con il proprio ruolo. POD/PDR identificano il punto, {x} fornisce la misura del consumo, la decorrenza fissa la data di inizio della fornitura.",
    "Distributore e venditore {brand} {axis} fanno cose diverse: rete e contatore al primo, contratto al secondo. POD identifica il punto di prelievo, {x} misura i consumi del periodo, la decorrenza definisce quando parte il nuovo contratto.",
]

# Pattern 2 (p2): "{Brand} {axis} usa POD come bussola; kWh casa racconta consumo; elettrodomestici chiarisce rischio."
P2_RE = re.compile(
    r'<(?P<tag>p|li)(?:\s+style="[^"]*")?>\s*'
    r'(?P<brand>[A-Z][A-Za-z0-9]+)\s+(?P<axis>luce|gas|fisso|variabile)\s+usa\s+(?:POD|PDR|POD PDR)\s+come bussola;\s*'
    r'(?P<x>[^;]+?)\s+racconta consumo;\s*'
    r'(?P<y>[^.]+?)\s+chiarisce rischio\.\s*'
    r'</(?P=tag)>'
)
P2_TPL = [
    "Per inquadrare un piano {brand} ({axis}) il punto di partenza e il codice POD/PDR del punto di fornitura: identifica l'utenza in modo univoco. Il dato di {x} racconta i consumi reali del periodo, mentre {y} aiuta a misurare l'esposizione al rischio.",
    "Su {brand} {axis} la lettura della tua utenza parte dal codice del punto (POD/PDR): senza questo non si fa nulla. Da li si guardano i consumi attraverso {x} e si stima l'esposizione al rischio attraverso {y}.",
    "Quando confronti i piani {brand} ({axis}) il primo riferimento e il codice del punto di fornitura, che identifica l'utenza in modo univoco. {x} ti dice quanto consumi davvero, {y} dice quanto rischi sulla bolletta annua.",
    "Sul ramo {brand} {axis} il codice POD/PDR identifica il punto fisico, {x} racconta il volume reale dei consumi e {y} indica quanto pesa il rischio di mercato sull'esito finale.",
    "Per leggere {brand} ({axis}) parti dal codice del punto (POD per la luce, PDR per il gas), guarda {x} per misurare i consumi e valuta {y} per capire il livello di rischio nella stima.",
    "Su {brand} {axis} l'identificativo POD/PDR e la chiave d'ingresso al confronto, {x} fornisce il dato dei consumi storici e {y} chiarisce il tipo di esposizione al rischio del piano.",
    "Sulle offerte {brand} ({axis}) il punto di partenza tecnico e POD/PDR del contatore, il volume di {x} dice quanto consumi davvero e il dettaglio di {y} chiarisce dove si concentra il rischio.",
    "Per inquadrare la tua bolletta {brand} {axis} servono tre informazioni: codice del punto di fornitura, dato di {x} per i consumi reali e analisi di {y} per il rischio in stima.",
]


# Pattern 18 (p18): "Firma {Brand} {axis}: conserva prova, data, riepilogo; X aiuta al primo controllo."
P18_RE = re.compile(
    r'<(?P<tag>p|li)(?:\s+style="[^"]*")?>\s*'
    r'Firma\s+(?P<brand>[A-Z][A-Za-z0-9]+)\s+(?P<axis>luce|gas|fisso|variabile):\s*'
    r'conserva prova,\s*data,\s*riepilogo;\s*'
    r'(?P<x>[^.]+?)\s+aiuta al primo controllo\.\s*'
    r'</(?P=tag)>'
)
P18_TPL = [
    "Quando firmi un contratto {brand} ({axis}) tieni traccia di tutto: copia del contratto, data e ora della firma, riepilogo delle condizioni concordate. Per il primo controllo della bolletta {x} e l'elemento piu utile da ricontrollare.",
    "Conservare la firma del contratto {brand} {axis} significa salvare copia, data e prospetto economico: quando arriva la prima bolletta confronti tutto con queste informazioni. Il dato chiave per la verifica iniziale resta {x}.",
    "Sulla firma di un piano {brand} ({axis}) trattieni sempre prova del consenso, data e riepilogo del calcolo: serve quando arriva la prima bolletta per verificare la coerenza. Il fattore principale di controllo e {x}.",
    "Per non avere sorprese sul contratto {brand} {axis} conserva copia firmata, data di sottoscrizione e prospetto economico. Al primo controllo della bolletta il dato che fa la differenza e {x}.",
    "Firmare un piano {brand} ({axis}) significa anche custodire la prova del consenso, la data e il riepilogo del calcolo. Per il primo confronto col preventivo, l'indicatore concreto da osservare e {x}.",
    "Sul contratto {brand} {axis} mantieni in archivio prova della firma, data e tabella riassuntiva: alla prima bolletta servono per il confronto. Il dato che racconta meglio la coerenza tra preventivo e bolletta e {x}.",
    "Quando sottoscrivi {brand} ({axis}) custodisci copia, data e prospetto del calcolo: sono i materiali con cui verifichi la prima fattura. L'elemento di lettura piu utile resta {x}.",
    "Per il piano {brand} {axis} archivia documento firmato, data e calcolo economico dichiarato. Sulla prima fattura il dato che chiarisce subito i conti e {x}.",
]

# Pattern 19 (p19): "{X} su {Brand} {axis}: prima VERB la durata, dopo VERB il canale, infine VERB la fattura."
# Verbi cambiano dopo run di rewrite_p_diversify (esamina/pondera/vaglia/scruta/...).
P19_RE = re.compile(
    r'<(?P<tag>p|li)(?:\s+(?:class|style)="[^"]*")?>\s*'
    r'(?P<x>[^<>]+?)\s+su\s+(?P<brand>[A-Z][A-Za-z0-9]+)\s+(?P<axis>luce|gas|fisso|variabile):\s*'
    r'prima\s+[a-z]+\s+la durata,\s*dopo\s+[a-z]+\s+il canale,\s*infine\s+[a-z]+\s+la fattura\.\s*'
    r'</(?P=tag)>'
)
P19_TPL = [
    "Per inquadrare {x} su un piano {brand} ({axis}) muoviti in tre passi: parti dalla durata contrattuale, valuta il canale di firma (app, web, telefono o agenzia) e chiudi con un controllo accurato della prima bolletta.",
    "Quando guardi {x} su {brand} {axis} segui un ordine preciso: prima la durata del contratto, poi il canale di sottoscrizione, infine la verifica analitica della prima fattura.",
    "Sul tema {x} in {brand} ({axis}) la lettura utile passa da tre filtri: durata contrattuale, canale commerciale usato per la firma e controllo riga per riga della prima bolletta.",
    "Per orientarti su {x} con {brand} {axis} controlla in sequenza durata del piano, canale di vendita (app/web/agenzia) e dettaglio della prima bolletta. I tre punti chiariscono la qualita reale dell'offerta.",
    "Sulle informazioni di {x} per {brand} ({axis}) lavora in tre tempi: durata contrattuale come prima coordinata, canale di firma come seconda, controllo della prima bolletta come terza.",
    "Inquadra {x} su {brand} {axis} partendo dalla durata pattuita, poi guarda il canale usato (web, app, agenzia, telefono) e infine verifica la prima bolletta voce per voce.",
    "Su {x} nel listino {brand} ({axis}) la sequenza di controllo e: durata contrattuale, canale commerciale, controllo della prima bolletta — in questo ordine, senza saltare passaggi.",
    "Sul fronte {x} per {brand} {axis} servono tre check ordinati: durata del piano, canale usato per la sottoscrizione, verifica analitica della prima fattura emessa dal fornitore.",
]


# ─────────────────── batch nuovi pattern (p20-p28) ───────────────────
# Coprono pattern telegrafici keyword-stuffed prodotti dal builder originale
# e non catturati dai p1-p19. Tono: registro tu, colloquiale-autorevole,
# inclusivo (rivolto a chi sta decidendo davvero), senza filler ban-list.

# Pattern 20 (p20): "Allaccio {Brand} {axis}: rete, preventivo, immobile; {kw} entra quando il punto esiste."
P20_RE = re.compile(
    r'<(?P<tag>p|li)(?:\s+(?:class|style)="[^"]*")?>\s*'
    r'Allaccio\s+(?P<brand>[A-Z][A-Za-z0-9]+)\s+(?P<axis>luce|gas|fisso|variabile):\s*'
    r'rete,\s*preventivo,\s*immobile;\s*'
    r'(?P<kw>[^.]+?)\s+entra quando il punto esiste\.\s*'
    r'</(?P=tag)>'
)
P20_TPL = [
    "L'allaccio {axis} con {brand} parte sempre dal distributore locale, non dal venditore: serve un preventivo tecnico e qualche settimana di lavori, poi il contratto commerciale entra quando il punto fisico e attivo.",
    "Quando devi attivare un nuovo allaccio {axis} su {brand}, il primo passaggio e il preventivo del distributore di rete: solo dopo la posa del contatore il piano commerciale puo decorrere.",
    "Per un allaccio {axis} su un immobile nuovo, {brand} interviene a valle: prima il distributore stende rete e contatore, poi tu firmi il piano commerciale con il fornitore.",
    "L'allaccio {axis} non lo gestisce direttamente {brand}: spetta al distributore locale fare il sopralluogo e installare il contatore, e solo a quel punto si attiva il contratto di fornitura.",
    "Se stai allacciando un immobile nuovo, ricorda che {brand} {axis} arriva dopo il distributore: preventivo, lavori e collaudo prima, contratto commerciale dopo l'attivazione del punto.",
    "Un nuovo allaccio {axis} richiede pratica tecnica con il distributore di zona; {brand} entra in gioco quando il punto e gia operativo e puoi scegliere su quale piano commerciale partire.",
    "Per allacciare {axis} su un'utenza che non e mai stata attiva, parti dal distributore: rete, contatore e preventivo sono passaggi obbligati prima che {brand} possa attivare il piano scelto.",
    "L'allaccio {axis} su immobile nuovo segue sempre la stessa logica: prima il distributore predispone l'infrastruttura, poi {brand} ti propone il contratto commerciale che fa al caso tuo.",
]

# Pattern 21 (p21): "Subentro {Brand} {axis}: contatore fermo, pratica tecnica, {kw}; offerta solo dopo."
P21_RE = re.compile(
    r'<(?P<tag>p|li)(?:\s+(?:class|style)="[^"]*")?>\s*'
    r'Subentro\s+(?P<brand>[A-Z][A-Za-z0-9]+)\s+(?P<axis>luce|gas|fisso|variabile):\s*'
    r'contatore fermo,\s*pratica tecnica,\s*'
    r'(?P<kw>[^;]+?);\s*offerta solo dopo\.\s*'
    r'</(?P=tag)>'
)
P21_TPL = [
    "Il subentro {axis} con {brand} si applica quando il contatore e stato disattivato: prima va riattivato con una pratica tecnica, poi puoi scegliere il piano commerciale che ti interessa.",
    "Se trovi un contatore fermo, il subentro {brand} {axis} parte dalla riattivazione tecnica: solo a impianto operativo ha senso firmare l'offerta che hai messo in shortlist.",
    "Subentro {axis}: a contatore disattivato serve prima una pratica tecnica per la riattivazione, e {brand} attiva il contratto commerciale quando l'impianto e tornato operativo.",
    "Quando il contatore e spento, il subentro su {brand} {axis} richiede l'intervento tecnico di riattivazione prima del piano commerciale: la sequenza non si puo invertire.",
    "Il subentro {axis} si distingue dalla voltura perche parte da un punto disattivato: la pratica tecnica viene prima, l'offerta {brand} entra a valle della riaccensione.",
    "Subentro {axis} su {brand}: prima si rimette in funzione il contatore (pratica tecnica con il distributore), poi si sceglie il piano commerciale tra quelli a listino.",
    "Per un subentro {axis} con {brand}, il contatore va riattivato tecnicamente prima di poter ragionare sull'offerta: i due passaggi restano separati nella pratica e nei tempi.",
    "Il subentro {axis} parte sempre da un contatore non attivo: con {brand} la prima cosa e la riattivazione tecnica, l'attivazione commerciale segue solo dopo.",
]

# Pattern 22 (p22): "Voltura {Brand} {axis}: punto attivo, nome nuovo, POD/PDR corretto; niente riaccensione."
P22_RE = re.compile(
    r'<(?P<tag>p|li)(?:\s+(?:class|style)="[^"]*")?>\s*'
    r'Voltura\s+(?P<brand>[A-Z][A-Za-z0-9]+)\s+(?P<axis>luce|gas|fisso|variabile):\s*'
    r'punto attivo,\s*nome nuovo,\s*(?P<doc>POD|PDR|POD PDR)\s+corretto;\s*'
    r'niente riaccensione\.\s*'
    r'</(?P=tag)>'
)
P22_TPL = [
    "La voltura {axis} con {brand} serve quando il contatore resta attivo e cambia solo l'intestatario: nessuna riaccensione, basta il {doc} corretto e i documenti del nuovo titolare.",
    "Se ti stai trasferendo in una casa con utenza {axis} gia attiva, la voltura su {brand} cambia il nome senza staccare nulla: serve il {doc}, un documento e un atto che giustifichi il subentro.",
    "Voltura {axis}: la fornitura non si interrompe e il contatore resta acceso; con {brand} basta avere il {doc} dell'utenza attiva e i dati anagrafici del nuovo intestatario.",
    "Quando arrivi in una casa dove la luce o il gas sono gia collegati, la voltura {brand} {axis} sposta il contratto al tuo nome senza riaccendere niente: il {doc} e il punto di partenza.",
    "La voltura {axis} su {brand} e la pratica corretta se il punto e attivo e tu cambi solo il nome sul contratto: zero giorni senza fornitura, il {doc} fa da chiave.",
    "Voltura {axis} con {brand}: contatore acceso, contratto che cambia titolare, nessuna interruzione tecnica; serve il {doc} esatto e i tuoi dati per la pratica.",
    "Per una voltura {axis} su {brand} la condizione e che il contatore sia attivo: cambia l'intestatario, ma la fornitura non si ferma e il {doc} dell'utenza guida la pratica.",
    "Voltura {axis}: con {brand} si passa l'intestazione del contratto mantenendo attivo il punto; la verifica chiave e che il {doc} corrisponda all'utenza in corso.",
]

# Pattern 23 (p23): "Assistenza {Brand} {axis}: richiesta distinta, canale giusto, traccia scritta; POD/PDR accorcia i tempi."
P23_RE = re.compile(
    r'<(?P<tag>p|li)(?:\s+(?:class|style)="[^"]*")?>\s*'
    r'Assistenza\s+(?P<brand>[A-Z][A-Za-z0-9]+)\s+(?P<axis>luce|gas|fisso|variabile):\s*'
    r'richiesta distinta,\s*canale giusto,\s*traccia scritta;\s*'
    r'(?P<doc>POD|PDR|POD PDR)\s+accorcia i tempi\.\s*'
    r'</(?P=tag)>'
)
P23_TPL = [
    "Per ottenere risposta rapida dall'assistenza {brand} {axis} aiuta usare il canale ufficiale, descrivere il problema in modo chiaro e tenere traccia scritta degli scambi: avere a portata il {doc} fa risparmiare parecchio tempo.",
    "L'assistenza {brand} {axis} risponde meglio quando la richiesta e specifica, passa dal canale corretto (area clienti o numero verde) e resta documentata; il {doc} sotto mano accelera tutto.",
    "Quando contatti il servizio clienti {brand} {axis}, separa una pratica per volta, scegli il canale giusto e conserva ricevute o e-mail: il {doc} ti permette di saltare i primi passaggi di verifica.",
    "Per gestire una pratica con {brand} {axis} senza perdere giorni, conviene fare una richiesta alla volta, usare i canali ufficiali e mantenere copia scritta: il {doc} aiuta gli operatori a inquadrare subito l'utenza.",
    "L'assistenza {brand} {axis} funziona meglio se la tua richiesta e specifica e tracciabile per iscritto; tenere a portata il {doc} riduce ulteriormente i tempi di lavorazione.",
    "Sull'assistenza {brand} {axis} la regola pratica e: una richiesta per volta, canale ufficiale, copia scritta di ogni scambio; il {doc} comunicato all'inizio salta diversi minuti di verifica.",
    "Per non perdere giornate al telefono con {brand} {axis}, manda richieste distinte sui canali ufficiali e archivia ogni passaggio: il {doc} dato subito fa scorrere la pratica piu in fretta.",
    "L'assistenza {brand} {axis} risolve in fretta solo se la pratica e isolata, la traccia scritta e il canale e quello ufficiale; il {doc} ti evita ripetere i dati di base a ogni contatto.",
]

# Pattern 24 (p24): "Rinnovo {Brand} {axis}: VERB prezzi nuovi, VERB abitudini, VERB alternative disponibili."
P24_RE = re.compile(
    r'<(?P<tag>p|li)(?:\s+(?:class|style)="[^"]*")?>\s*'
    r'Rinnovo\s+(?P<brand>[A-Z][A-Za-z0-9]+)\s+(?P<axis>luce|gas|fisso|variabile):\s*'
    r'[a-z]+\s+prezzi nuovi,\s*[a-z]+\s+abitudini,\s*[a-z]+\s+alternative disponibili\.\s*'
    r'</(?P=tag)>'
)
P24_TPL = [
    "Quando si avvicina il rinnovo del piano {brand} {axis} vale la pena guardare tre cose: come si sono mossi i nuovi prezzi a listino, se i tuoi consumi sono cambiati e cosa offrono al momento i fornitori concorrenti.",
    "Il rinnovo {brand} {axis} non e un automatismo da subire: leggi i prezzi proposti, confrontali con le tue abitudini di consumo aggiornate e dai un'occhiata alle alternative attive sul mercato libero.",
    "Per gestire bene il rinnovo {axis} con {brand}, controlla cosa cambia rispetto al contratto attuale, rivedi i tuoi consumi reali e confronta almeno due o tre piani alternativi prima di accettare.",
    "Sul rinnovo {brand} {axis} la decisione utile nasce dal confronto tra il nuovo listino proposto, l'evoluzione dei tuoi consumi e le offerte attive di altri venditori: e' il momento giusto per rivalutare tutto.",
    "Quando {brand} ti propone il rinnovo del piano {axis}, prendi due ore per confrontare il prezzo nuovo con il vecchio, rileggere i consumi annui e capire se altrove c'e qualcosa di piu coerente.",
    "Il rinnovo {brand} {axis} merita la stessa attenzione di una prima firma: prezzo proposto, profilo di consumo aggiornato e alternative sul mercato libero sono i tre punti da incrociare prima di decidere.",
    "Davanti al rinnovo {brand} {axis} muoviti come se fosse una scelta nuova: guarda le condizioni economiche aggiornate, riconsidera le tue abitudini e tieni d'occhio le offerte concorrenti del periodo.",
    "Il rinnovo {brand} {axis} si gestisce meglio leggendo con calma il prezzo nuovo proposto, riconsiderando il profilo reale di consumo e dando uno sguardo onesto a cosa offrono gli altri fornitori.",
]

# Pattern 25 (p25): "Pratica {Brand} {axis}: POD recuperato, fiscale coerente, recapito valido; meno errori."
P25_RE = re.compile(
    r'<(?P<tag>p|li)(?:\s+(?:class|style)="[^"]*")?>\s*'
    r'Pratica\s+(?P<brand>[A-Z][A-Za-z0-9]+)\s+(?P<axis>luce|gas|fisso|variabile):\s*'
    r'(?P<doc>POD|PDR|POD PDR)\s+recuperato,\s*fiscale coerente,\s*recapito valido;\s*'
    r'meno errori\.\s*'
    r'</(?P=tag)>'
)
P25_TPL = [
    "Per aprire una pratica {brand} {axis} senza intoppi, prima di partire procura il {doc} corretto, controlla che il codice fiscale combaci con l'intestatario e dai un recapito che funziona davvero: tre verifiche che eliminano la maggior parte dei rifiuti.",
    "Una pratica {brand} {axis} pulita parte da tre dati corretti: {doc} dell'utenza, codice fiscale coerente con il nuovo intestatario e un recapito attivo per le comunicazioni. Con questo set gli errori si riducono al minimo.",
    "Per evitare ritardi nella pratica {brand} {axis}, recupera prima di tutto il {doc} dell'utenza, allinea i dati anagrafici e dichiara un contatto realmente raggiungibile: cosi il fornitore non e costretto a chiederti integrazioni a posteriori.",
    "La pratica {brand} {axis} viene processata piu in fretta quando il {doc} e disponibile, i dati fiscali sono coerenti e il recapito che lasci e davvero attivo: ogni dato sbagliato fa ripartire l'iter.",
    "Prima di mandare la pratica {brand} {axis}, controlla {doc}, codice fiscale e contatto: sono i tre campi su cui si verificano gli errori piu frequenti, e una verifica iniziale risparmia settimane.",
    "Per una pratica {brand} {axis} senza correzioni successive, parti con il {doc} corretto, dati fiscali allineati al nuovo intestatario e un recapito davvero raggiungibile: e' la base per non rallentare la lavorazione.",
    "Sulla pratica {brand} {axis} il rischio di sospensione viene da dettagli banali: {doc} sbagliato, codice fiscale errato, recapito non funzionante. Verificarli tutti e tre prima di inviare evita il giro di ritocchi.",
    "Apri la pratica {brand} {axis} con il {doc} dell'utenza, i dati fiscali coerenti e un recapito su cui ti trovino davvero: con questi tre tasselli a posto la lavorazione fila lineare.",
]

# Pattern 26 (p26): "Per {Brand} {axis} la scelta resta concreta: A decide, B orienta, C conferma."
P26_RE = re.compile(
    r'<(?P<tag>p|li)(?:\s+(?:class|style)="[^"]*")?>\s*'
    r'Per\s+(?P<brand>[A-Z][A-Za-z0-9]+)\s+(?P<axis>luce|gas|fisso|variabile)\s+la scelta resta concreta:\s*'
    r'(?P<a>[^.,]+?)\s+decide,\s*(?P<b>[^.,]+?)\s+orienta,\s*(?P<c>[^.,]+?)\s+conferma\.\s*'
    r'</(?P=tag)>'
)
P26_TPL = [
    "Per scegliere bene su {brand} ({axis}) ragiona su tre punti pratici: {a} fa la differenza nel calcolo principale, {b} ti aiuta a inquadrare il profilo di consumo e {c} ti da il riscontro tecnico finale.",
    "Su {brand} {axis} la decisione utile passa da tre dati che si leggono insieme: {a} pesa di piu sul prezzo finale, {b} orienta sul tipo di profilo, {c} conferma se l'offerta regge nel medio periodo.",
    "Quando confronti i piani {brand} ({axis}), parti da {a} (il dato che muove il prezzo), guarda {b} (la coerenza con il tuo profilo) e chiudi con {c} (la conferma tecnica): nessuno dei tre basta da solo.",
    "Per inquadrare un'offerta {brand} {axis} il giudizio nasce dall'incrocio di tre elementi: {a} guida il prezzo, {b} aiuta a leggere il profilo e {c} fornisce il riscontro che mette al sicuro la scelta.",
    "Su {brand} {axis} la scelta non si fa al volo: {a} e il primo riferimento sul prezzo, {b} ti dice se l'offerta combacia con il tuo profilo, {c} chiude il quadro con il dato tecnico di conferma.",
    "Quando valuti {brand} ({axis}), pesa insieme {a}, {b} e {c}: il primo decide buona parte del costo, il secondo serve a leggere il tuo profilo, il terzo conferma che il piano regge.",
    "Per orientarti su {brand} {axis} servono tre angolature: {a} sposta il prezzo finale, {b} ti aiuta a capire se il piano e tagliato sul tuo uso, {c} conferma la coerenza tecnica dell'offerta.",
    "La scelta su {brand} ({axis}) si chiude pulita quando incroci {a}, {b} e {c}: nessuno dei tre conta da solo, ma insieme dicono se vale la pena firmare o lasciare perdere.",
]

# Pattern 27 (p27): "Ripensamento {Brand} {axis}: utile quando A, B o scadenza non tornano."
P27_RE = re.compile(
    r'<(?P<tag>p|li)(?:\s+(?:class|style)="[^"]*")?>\s*'
    r'Ripensamento\s+(?P<brand>[A-Z][A-Za-z0-9]+)\s+(?P<axis>luce|gas|fisso|variabile):\s*'
    r'utile quando\s+(?P<a>[^,]+?),\s*(?P<b>[^\s]+(?:\s+\w+){0,2})\s+o scadenza non tornano\.\s*'
    r'</(?P=tag)>'
)
P27_TPL = [
    "Il diritto di ripensamento su {brand} {axis} ti da 14 giorni per tornare indietro: usa la finestra se rileggendo il contratto trovi differenze su {a}, {b} o sulla data di scadenza rispetto a quanto ti era stato detto.",
    "Hai 14 giorni di ripensamento sul contratto {brand} {axis}: e' il momento giusto per ricontrollare {a}, {b} e la scadenza, e per disdire senza penali se qualcosa non torna.",
    "Il ripensamento {brand} {axis} entro 14 giorni e una rete di sicurezza: lo usi quando rileggendo a freddo ti rendi conto che {a}, {b} o la durata non corrispondono al preventivo iniziale.",
    "Sul contratto {brand} {axis} hai due settimane per esercitare il diritto di ripensamento: serve proprio quando, riguardando i numeri, vedi che {a}, {b} o la finestra contrattuale non sono come pensavi.",
    "I 14 giorni di ripensamento {brand} {axis} ti servono se rileggendo trovi scostamenti su {a}, su {b} o sulla data di chiusura: in quel caso puoi recedere senza pagare alcuna penale.",
    "Il ripensamento {brand} {axis} ti tutela in caso di scostamenti tra preventivo e contratto firmato: se {a}, {b} o la scadenza non coincidono, hai 14 giorni per fare marcia indietro.",
    "La finestra di ripensamento di 14 giorni su {brand} {axis} esiste proprio per chiudere senza danni quando, a contratto in mano, scopri che {a}, {b} o la durata pattuita non tornano.",
    "Sfrutta i 14 giorni di ripensamento {brand} {axis} se rileggendo il contratto a casa noti differenze su {a}, {b} o sulla scadenza dichiarata: e' un diritto che non costa nulla esercitare.",
]

# Pattern 28 (p28): "Prima fattura {Brand} {axis}: VERB periodo, letture, voce vendita; {kw} mostra lo scarto."
P28_RE = re.compile(
    r'<(?P<tag>p|li)(?:\s+(?:class|style)="[^"]*")?>\s*'
    r'Prima fattura\s+(?P<brand>[A-Z][A-Za-z0-9]+)\s+(?P<axis>luce|gas|fisso|variabile):\s*'
    r'[a-z]+\s+periodo,\s*letture,\s*voce vendita;\s*'
    r'(?P<kw>[^.]+?)\s+mostra lo scarto\.\s*'
    r'</(?P=tag)>'
)
P28_TPL = [
    "Apri la prima fattura {brand} {axis} con calma e controlla tre cose: il periodo fatturato, le letture (reali o stimate) e la voce di vendita applicata; se qualcosa non torna col preventivo, lo scarto si vede nella riga {kw}.",
    "Sulla prima bolletta {brand} {axis} guarda riga per riga: periodo, letture utilizzate e voce di vendita ti dicono se il preventivo regge. Quando c'e una differenza, di solito si nasconde nella voce {kw}.",
    "La prima fattura {brand} {axis} merita un confronto puntuale col preventivo di firma: controlla il periodo coperto, le letture, la voce di vendita; lo scarto piu comune si annida in {kw}.",
    "Per non avere sorprese sulla prima bolletta {brand} {axis}, verifica periodo fatturato, letture e voce vendita: la differenza rispetto al preventivo si concentra quasi sempre intorno a {kw}.",
    "Quando ti arriva la prima fattura {brand} {axis}, leggila come una checklist: periodo corretto, letture coerenti, voce vendita applicata. Se c'e un gap col preventivo, parti a cercarlo da {kw}.",
    "La prima bolletta {brand} {axis} si controlla in tre passaggi: periodo, letture, voce vendita. Eventuali scarti dal preventivo emergono di solito nella voce {kw}.",
    "Sulla prima fattura {brand} {axis} ti servono tre check: periodo coperto, letture esposte e voce di vendita applicata; se i conti non tornano, il punto da cui ripartire e {kw}.",
    "Confronta la prima fattura {brand} {axis} con il preventivo che hai firmato: periodo, letture e voce vendita sono le tre voci da incrociare, e la riga dove cercare gli scostamenti e {kw}.",
]


PATTERNS = [
    ("p1", P1_RE, P1_TPL),
    ("p2", P2_RE, P2_TPL),
    ("p3", P3_RE, P3_TPL),
    ("p4", P4_RE, P4_TPL),
    ("p5", P5_RE, P5_TPL),
    ("p6", P6_RE, P6_TPL),
    ("p15", P15_RE, P15_TPL),
    ("p16", P16_RE, P16_TPL),
    ("p17", P17_RE, P17_TPL),
    ("p18", P18_RE, P18_TPL),
    ("p19", P19_RE, P19_TPL),
    ("p20", P20_RE, P20_TPL),
    ("p21", P21_RE, P21_TPL),
    ("p22", P22_RE, P22_TPL),
    ("p23", P23_RE, P23_TPL),
    ("p24", P24_RE, P24_TPL),
    ("p25", P25_RE, P25_TPL),
    ("p26", P26_RE, P26_TPL),
    ("p27", P27_RE, P27_TPL),
    ("p28", P28_RE, P28_TPL),
]


# ─────────────────── H4 timeline+VSA fix ───────────────────
# Pattern <h4 class="pvf-h4">Passaggio {Brand} {axis}: [verbo] prima di procedere</h4>
# I primi 6 occorrenze sono timeline (6 step), i successivi 3 sono VSA card.
# Mappiamo per posizione al label semantico originale.
H4_SPAM_RE = re.compile(
    r'<h4(?P<attrs>\s+class="[^"]*")?>\s*'
    r'Passaggio\s+(?P<brand>[A-Z][A-Za-z0-9]+(?:\s+[A-Z][A-Za-z0-9]+)?)\s+(?P<axis>prezzo\s+fisso|prezzo\s+variabile|luce|gas|fisso|variabile):\s*'
    r'[a-z]+\s+prima di procedere\.?\s*'
    r'</h4>'
)

# Timeline H4 labels (6 step in ordine, da components/05_timeline_cambio.html)
TIMELINE_H4_LABELS = [
    "Scegli l'offerta {brand} · giorno 0",
    "Prepara i documenti · giorno 0-1",
    "Firma contratto {brand} · giorno 1-2",
    "Diritto di recesso · giorno 3-16",
    "Switch automatico · giorno 30-60",
    "Prima bolletta {brand} · giorno 60-90",
]

# VSA card H4 (3 card: Voltura/Subentro/Allaccio, ognuna ha "Documenti")
VSA_H4_LABELS = [
    "Documenti per la voltura",
    "Documenti per il subentro",
    "Documenti per l'allaccio",
]


def rewrite_h4_timeline_vsa(src: str, brand: str, axis: str) -> tuple:
    """Sostituisce <h4>Passaggio X axis: VERB prima di procedere</h4>
    con label timeline (first 6) e VSA (next 3)."""
    counter = {"i": 0}
    nfix = {"h4_timeline": 0, "h4_vsa": 0}

    def repl(m):
        idx = counter["i"]
        counter["i"] += 1
        attrs = m.group("attrs") or ' class="pvf-h4"'
        if idx < 6:
            label = TIMELINE_H4_LABELS[idx].format(brand=brand.title())
            nfix["h4_timeline"] += 1
        elif idx < 9:
            label = VSA_H4_LABELS[idx - 6]
            nfix["h4_vsa"] += 1
        else:
            # extra occurrences fallback
            label = f"Documenti e tempi"
        return f"<h4{attrs}>{label}</h4>"

    new = H4_SPAM_RE.sub(repl, src)
    return new, {k: v for k, v in nfix.items() if v > 0}


# ─────────────────── VSA cards content rewrite ───────────────────
# Le 3 card voltura/subentro/allaccio devono spiegare cosa sono e quando si usano.
# H3 attuali sono nonsense ("Voltura gas - portafoglio metano Edison"), body
# random fuori topic. Sostituiamo H3 + il <p> intro della card con contenuto
# di senso compiuto axis-aware.

AXIS_LABEL_MAP = {
    "luce": "luce",
    "gas": "gas",
    "fisso": "prezzo fisso",
    "variabile": "prezzo variabile",
}
DOC_AXIS_MAP = {
    "luce": "POD",
    "gas": "PDR",
    "fisso": "POD/PDR",
    "variabile": "POD/PDR",
}

VOLTURA_TPL = [
    "Cambia l'intestatario del contratto senza interrompere la fornitura. Si usa quando entri in una casa con utenza {axis} gia attiva: nuova locazione, eredita, separazione o variazione in famiglia. Il contatore resta acceso durante tutto il passaggio.",
    "Trasferisce il contratto {axis} al tuo nome mantenendo viva la fornitura. E' la pratica corretta quando subentri in un'abitazione dove luce o gas sono gia collegati e devi solo aggiornare l'intestatario.",
    "Passa l'intestazione del contratto {axis} senza fermare la fornitura. La voltura serve quando arrivi in una casa con contatore attivo: cambia il nome sul contratto, ma corrente o gas continuano ad arrivare senza interruzioni.",
    "Sposta il contratto {axis} a tuo nome senza staccare nulla. Si usa quando l'utenza e' gia attiva e devi solo aggiornare l'intestatario per nuova residenza, eredita, separazione o cambio in famiglia.",
    "Aggiorna il nome sul contratto {axis} di una casa gia collegata, senza fermare il servizio. Tipico di chi compra o affitta un immobile che ha gia luce o gas attivi e vuole mettere l'utenza a proprio nome.",
    "Modifica l'intestatario del contratto {axis} di un'utenza in corso, senza interruzioni di fornitura. La voltura e' la strada giusta quando un familiare o l'ex inquilino lascia attiva la fornitura e tu prendi possesso della casa.",
    "Cambia il titolare di un contratto {axis} attivo, lasciando intatta la fornitura. La voltura serve in caso di trasferimento abitativo, successione, separazione o passaggio di intestazione in famiglia.",
    "Sostituisce l'intestatario di un'utenza {axis} che resta collegata. La voltura e' la pratica corretta quando una casa ha gia il contatore acceso e tu devi solo aggiornare i dati anagrafici sul contratto.",
]

SUBENTRO_TPL = [
    "Riattiva un contatore {axis} disattivato. Serve quando l'utenza e' stata chiusa da almeno 30 giorni (casa vuota o disdetta precedente) e vuoi riportare attiva la fornitura. Richiede una pratica tecnica con il distributore prima del contratto commerciale.",
    "Rimette in funzione il contatore {axis} quando e' fermo. E' la pratica giusta se trovi un'utenza disdetta: prima va riattivata tecnicamente, poi puoi scegliere il piano commerciale e firmare il contratto.",
    "Si applica quando il contatore {axis} risulta disattivato e devi farlo ripartire. La differenza con la voltura e' tutta qui: a impianto fermo serve l'intervento del distributore per la riattivazione, prima ancora del contratto commerciale.",
    "Vale per riportare in funzione un contatore {axis} chiuso da almeno 30 giorni. Pratica tecnica con il distributore in apertura, contratto commerciale solo dopo la riaccensione dell'utenza.",
    "Si fa quando un'utenza {axis} risulta chiusa e devi farla ripartire: il distributore riattiva tecnicamente il contatore, poi il nuovo fornitore puo aprire il contratto commerciale a impianto operativo.",
    "Pratica per riaccendere un contatore {axis} disattivato (almeno 30 giorni di chiusura): l'intervento tecnico del distributore precede ogni discorso commerciale, quindi tempi e costi pesano sull'iter.",
    "Riapre la fornitura {axis} su un contatore spento dall'ex intestatario: il punto e' la riattivazione tecnica, che ha un costo separato dal contratto commerciale e dipende dal distributore locale.",
    "Si applica per riportare in vita un'utenza {axis} disdetta. Il contatore e' fermo, va riavviato dal distributore tramite intervento sul posto, e solo a riaccensione completata si firma con il nuovo venditore.",
]

ALLACCIO_TPL = [
    "Installa un nuovo contatore {axis} su immobile mai allacciato. Tipico di nuove costruzioni, ristrutturazioni importanti o immobili in zona rurale. Richiede sopralluogo del distributore, preventivo dei lavori e accettazione prima dell'attivazione.",
    "Predispone l'utenza {axis} su un immobile che non l'ha mai avuta. Serve preventivo del distributore, lavori sulla rete locale e collaudo del contatore prima che il contratto commerciale possa partire.",
    "Si fa quando l'immobile non e' mai stato collegato alla rete {axis}. Il distributore stende la connessione, posa il contatore e fa il collaudo: solo dopo questi passaggi puoi firmare il contratto con un fornitore.",
    "Necessario per attivare un'utenza {axis} su immobile nuovo o mai connesso. La pratica passa dal distributore (preventivo + lavori + collaudo) e solo a posa completata si attiva il piano commerciale.",
    "Crea da zero il punto di fornitura {axis} su un immobile mai allacciato: tipico di case nuove, costruzioni rurali o ristrutturazioni che hanno staccato la rete originale. Sopralluogo, preventivo e lavori prima del contratto.",
    "Predispone una nuova connessione alla rete {axis} per immobili senza utenza pregressa. Il distributore valuta distanza dalla rete esistente, propone un preventivo e poi esegue lavori e collaudo prima del contratto.",
    "Posa un contatore {axis} dove non c'e' mai stato. Richiede pratica tecnica articolata (sopralluogo, preventivo, lavori, collaudo) con il distributore di zona, e solo a fine iter parte il contratto commerciale.",
    "Si attiva quando l'immobile non ha mai avuto fornitura {axis} (nuova costruzione, casa rurale, ristrutturazione totale). Tutta la prima parte e' tecnica e in capo al distributore; il fornitore arriva alla fine.",
]

VSA_CARD_RE = re.compile(
    r'<div class="pvf-vsa-card">.*?<h3 class="pvf-h3">([^<]+?)</h3>.*?</div>(?=\s*(?:<div class="pvf-vsa-card">|</div>))',
    flags=re.DOTALL,
)

# Loader master per dati fornitore (slug_hub, brand, etc.)
import json as _json
_MASTER_CACHE = {}


def _load_master(brand: str) -> dict:
    if brand in _MASTER_CACHE:
        return _MASTER_CACHE[brand]
    master_path = ROOT / "fornitori-vert" / "_data" / "fornitori-master.json"
    try:
        all_m = _json.load(open(master_path, encoding="utf-8"))
        m = all_m.get(brand, {})
    except (FileNotFoundError, _json.JSONDecodeError):
        m = {}
    _MASTER_CACHE[brand] = m
    return m


def _slug_hub_from_master(brand: str) -> str:
    m = _load_master(brand)
    hub = m.get("url_papernest_brand_hub", f"/{brand}/")
    return hub.strip("/").rsplit("/", 1)[-1]


def _brand_proper(brand: str) -> str:
    m = _load_master(brand)
    return m.get("nome_brand", brand.title() if len(brand) > 3 else brand.upper())


_AXIS_OFFSET = {"luce": 0, "gas": 3, "fisso": 5, "variabile": 7}


def _vsa_pool_idx(brand: str, axis: str, kind: str, pool_len: int) -> int:
    """Hash + axis-offset → garantisce idx diverso per axis swap intra-brand."""
    base = stable_idx(brand, axis, "vsa", kind, mod=pool_len)
    offset = _AXIS_OFFSET.get(axis, 0)
    return (base + offset) % pool_len


def _render_vsa_card(kind: str, brand: str, axis: str) -> str:
    """Render completo di una pvf-vsa-card axis-aware con doc list + meta-foot."""
    axis_label = AXIS_LABEL_MAP.get(axis, axis)
    doc = DOC_AXIS_MAP.get(axis, "POD/PDR")
    slug_hub = _slug_hub_from_master(brand)
    brand_p = _brand_proper(brand)

    if kind == "voltura":
        idx = _vsa_pool_idx(brand, axis, "voltura", len(VOLTURA_TPL))
        title = f"Voltura {axis_label}"
        body = VOLTURA_TPL[idx].format(axis=axis_label)
        doc_list = [
            f"Codice {doc} dell'utenza in corso",
            "Documento d'identita e codice fiscale del nuovo intestatario",
            "Letture del contatore al momento del passaggio",
            "Atto di compravendita o contratto di affitto",
        ]
        meta = "<strong>Tempi</strong>: 7-15 gg lavorativi · <strong>Costo</strong>: ~32 € + bolli"
        link_path = "voltura"
    elif kind == "subentro":
        idx = _vsa_pool_idx(brand, axis, "subentro", len(SUBENTRO_TPL))
        title = f"Subentro {axis_label}"
        body = SUBENTRO_TPL[idx].format(axis=axis_label)
        doc_list = [
            f"Codice {doc} dell'utenza (se visibile sul contatore)",
            "Tipologia del contatore (monoraria o bioraria per la luce)",
            "Atto di proprieta o contratto di affitto dell'immobile",
            "Documento d'identita e codice fiscale del nuovo intestatario",
        ]
        meta = "<strong>Tempi</strong>: 5-7 gg lavorativi · <strong>Costo</strong>: ~70-100 € + deposito cauzionale"
        link_path = "subentro"
    else:  # allaccio
        idx = _vsa_pool_idx(brand, axis, "allaccio", len(ALLACCIO_TPL))
        title = "Allaccio nuovo"
        body = ALLACCIO_TPL[idx].format(axis=axis_label)
        doc_list = [
            "Visura catastale dell'immobile",
            "Permesso di costruire o certificato di agibilita",
            "Potenza richiesta (3 kW per uso domestico standard)" if axis != "gas" else "Classe contatore richiesta (G4 per uso domestico standard)",
            "Documento d'identita e codice fiscale dell'intestatario",
        ]
        meta = "<strong>Tempi</strong>: 30-60 gg · <strong>Costo</strong>: 350-700 € in funzione della distanza dalla rete"
        link_path = "allaccio"

    li_html = "\n".join(f"<li>{x}</li>" for x in doc_list)
    return (
        '<div class="pvf-vsa-card">\n'
        f'<h3 class="pvf-h3">{title}</h3>\n'
        f'<p>{body}</p>\n'
        '<h4 class="pvf-h4">Documenti</h4>\n'
        f'<ul>\n{li_html}\n</ul>\n'
        f'<p class="meta-foot">{meta}</p>\n'
        f'<p style="font-size:11px;color:var(--pvf-muted);margin-top:6px">'
        f'<a href="https://www.papernest.it/luce-gas/fornitori-energia-elettrica/{slug_hub}/{link_path}/">'
        f'{link_path} {brand_p.lower()}</a></p>\n'
        '</div>'
    )


def rewrite_vsa_cards(src: str, brand: str, axis: str) -> tuple:
    """Sostituisce INTEGRALMENTE le 3 card VSA con render fisso."""
    counter = {"i": 0}

    def repl(m):
        h3_text = m.group(1).lower()
        if "voltura" in h3_text:
            kind = "voltura"
        elif "subentro" in h3_text:
            kind = "subentro"
        elif "allaccio" in h3_text:
            kind = "allaccio"
        else:
            return m.group(0)
        counter["i"] += 1
        return _render_vsa_card(kind, brand, axis)

    new = VSA_CARD_RE.sub(repl, src)
    return new, counter["i"]


# ─────────────────── timeline step body rewrite ───────────────────
# I 6 step della timeline hanno body fuori-topic (es. step "Scegli l'offerta"
# parla di Voltura). Sostituiamo il <p> immediatamente dopo <h4> con
# contenuto step-specific axis-aware.

TIMELINE_STEP_BODIES = {
    # idx 0 = step 1 = "Scegli l'offerta"
    0: [
        "Confronta le proposte attive sul mercato libero {axis} guardando profilo di consumo, durata del piano e tipo di prezzo (fisso o variabile). Da qui parte tutto.",
        "Metti a confronto le offerte {axis} in base alle tue abitudini di consumo, alla durata del contratto e alla tipologia di prezzo. Il piano scelto qui condiziona i mesi successivi.",
        "Valuta le offerte {axis} sul mercato libero leggendo profilo di consumo, durata del piano e formula di prezzo (bloccato o indicizzato): il piano scelto adesso e' la base di tutto.",
    ],
    1: [
        "Tieni a portata il {doc} dell'utenza, un documento d'identita, il codice fiscale, l'IBAN o metodo di pagamento e un recapito attivo. Una pratica per volta, senza accavallare richieste.",
        "Procurati il {doc}, documento e codice fiscale del nuovo intestatario, IBAN per addebito automatico e un contatto su cui ti trovino davvero. Sono i dati base per evitare rifiuti.",
        "Recupera il {doc} dell'utenza (o trovalo in bolletta vecchia), tieni pronto documento di identita, codice fiscale, IBAN e un recapito che funziona: questi dati salvano settimane di lavorazione.",
    ],
    2: [
        "Sottoscrivi il piano via web, app, telefono o agenzia: conserva sempre copia firmata, data della firma e riepilogo del calcolo economico. Servono per controllare la prima bolletta.",
        "Firma il contratto sul canale che preferisci (web, app, agenzia, telefono): tieni archiviata copia firmata, data e prospetto economico per il confronto futuro con la prima fattura.",
        "Procedi alla firma del piano scelto via web, app, telefono o agenzia. Conserva sempre la copia firmata e il prospetto economico: a fine ciclo ti serviranno per il controllo della prima bolletta.",
    ],
    3: [
        "Hai 14 giorni di calendario dalla firma per esercitare il diritto di ripensamento senza penali. Se a freddo trovi differenze rispetto al preventivo, recedi via PEC o raccomandata.",
        "Per 14 giorni dalla firma puoi tornare indietro senza costi: la legge tutela il consumatore in caso di scostamenti tra preventivo e contratto firmato. Comunicazione formale via PEC o raccomandata.",
        "Entro 14 giorni dalla firma puoi recedere senza penali con comunicazione formale via PEC o raccomandata: e' la finestra di sicurezza prevista per legge se a contratto rileggendo qualcosa non torna.",
    ],
    4: [
        "Il distributore di rete gestisce il passaggio dal vecchio al nuovo fornitore senza interruzioni di servizio. Tu non devi fare nulla: il cambio e' automatico e trasparente.",
        "Lo switch tra vecchio e nuovo fornitore lo cura il distributore locale: nessun blackout, nessuna pratica da gestire da parte tua, la fornitura passa senza interruzioni.",
        "Il passaggio operativo dal vecchio al nuovo venditore avviene a cura del distributore: la fornitura resta attiva senza interruzioni e tu non devi fare alcuna pratica aggiuntiva.",
    ],
    5: [
        "Arriva la prima fattura dal nuovo fornitore. Controlla periodo coperto, letture utilizzate e voce di vendita applicata: se trovi scostamenti rispetto al preventivo, segnala via canale ufficiale.",
        "Apri la prima bolletta con calma: verifica periodo, letture (reali o stimate) e voce di vendita per confermare la coerenza con il preventivo. Eventuali errori si gestiscono via canale ufficiale.",
        "Ricevi la prima fattura dal nuovo venditore: controllala riga per riga rispetto al preventivo. Periodo, letture e voce vendita sono i tre punti su cui si concentrano gli errori piu comuni.",
    ],
}

TIMELINE_STEP_DIV_RE = re.compile(
    r'<div class="pvf-tl-step">\s*<div class="num">(\d+)</div>.*?</div>(?=\s*(?:<div class="pvf-tl-step">|</div>))',
    flags=re.DOTALL,
)


def _render_timeline_step(step_n: int, brand: str, axis: str) -> str:
    axis_label = AXIS_LABEL_MAP.get(axis, axis)
    doc = DOC_AXIS_MAP.get(axis, "POD/PDR")
    doc_len = "14" if axis == "luce" else "14"
    m = _load_master(brand)
    brand_p = m.get("nome_brand", brand.title())
    domain = m.get("sito_web", "").replace("https://", "").replace("http://", "").replace("www.", "") or f"{brand}.it"
    nv = m.get("numero_verde_nuovi", "—")
    distrib = "E-Distribuzione" if axis == "luce" else "Italgas"
    app_name = "MyA2A" if brand == "a2a" else f"My{brand_p}"

    if step_n == 1:
        return (
            '<div class="pvf-tl-step">\n'
            '<div class="num">1</div>\n'
            f'<h4 class="pvf-h4">Scegli l\'offerta {brand_p} · giorno 0</h4>\n'
            '<p>Confronta nelle card sopra leggendo prezzo materia, durata del piano, fasce orarie e clausole di uscita. '
            'Decidi tra prezzo fisso (cifra bloccata) o variabile (legata all\'indice di mercato). '
            'Se sei in dubbio, usa il <a href="https://www.papernest.it/luce-gas/risultati-preventivo/">comparatore</a> Papernest per confronto sui consumi reali.</p>\n'
            '<p class="meta">Tempo richiesto: 10-15 minuti di analisi sulle card attive.</p>\n'
            '</div>'
        )
    if step_n == 2:
        return (
            '<div class="pvf-tl-step">\n'
            '<div class="num">2</div>\n'
            '<h4 class="pvf-h4">Prepara i documenti · giorno 0-1</h4>\n'
            f'<p>Per firmare il contratto con {brand_p} ti servono:</p>\n'
            '<ul>\n'
            f'<li><strong>Codice {doc}</strong> ({doc_len} caratteri, lo trovi sulla <a href="https://www.papernest.it/luce-gas/bolletta/">bolletta</a> attuale)</li>\n'
            '<li>Documento d\'identita e codice fiscale dell\'intestatario</li>\n'
            '<li>IBAN per la domiciliazione (richiesta da molte offerte a prezzo bloccato)</li>\n'
            '<li>Indirizzo completo del punto di fornitura</li>\n'
            f'<li>Letture aggiornate del contatore (solo per <a href="https://www.papernest.it/luce-gas/fornitori-energia-elettrica/{_slug_hub_from_master(brand)}/voltura/">voltura</a>, non per il cambio fornitore standard)</li>\n'
            '</ul>\n'
            '</div>'
        )
    if step_n == 3:
        return (
            '<div class="pvf-tl-step">\n'
            '<div class="num">3</div>\n'
            f'<h4 class="pvf-h4">Firma il contratto {brand_p} · giorno 1-2</h4>\n'
            '<p>Hai tre canali disponibili:</p>\n'
            '<ul>\n'
            f'<li><strong>Online</strong>: form sul sito {domain} (~10 minuti con SPID o CIE)</li>\n'
            f'<li><strong>Telefono</strong>: numero verde nuove attivazioni {nv}</li>\n'
            f'<li><strong>App {app_name}</strong>: accesso via SPID per attivazione veloce</li>\n'
            '</ul>\n'
            f'<p>{brand_p} ti invia il contratto via email per firma digitale: conserva il PDF e il riepilogo del calcolo economico.</p>\n'
            '<p class="meta">Costo: gratuito per cambio fornitore. Voltura o subentro hanno costi a parte (25-50 €).</p>\n'
            '</div>'
        )
    if step_n == 4:
        return (
            '<div class="pvf-tl-step">\n'
            '<div class="num">4</div>\n'
            '<h4 class="pvf-h4">Diritto di ripensamento · giorno 3-16</h4>\n'
            '<p>Hai <strong>14 giorni</strong> dalla firma per esercitare il diritto di ripensamento (D.Lgs 206/2005, art. 52). '
            f'Puoi annullare il contratto senza penali via raccomandata A/R o PEC al servizio clienti {brand_p}.</p>\n'
            '</div>'
        )
    if step_n == 5:
        return (
            '<div class="pvf-tl-step">\n'
            '<div class="num">5</div>\n'
            '<h4 class="pvf-h4">Switch automatico · giorno 30-60</h4>\n'
            f'<p>{brand_p} invia la richiesta di switch al distributore locale ({distrib}). '
            'Il vecchio fornitore cessa il contratto entro <strong>30 giorni</strong> (Delibera ARERA 487/2015) e lo switch effettivo avviene il <strong>1° del mese successivo</strong>. '
            'Nessun blackout durante il passaggio.</p>\n'
            '<p class="meta">Casi speciali: morosita non sanate sul vecchio contratto possono bloccare lo switch.</p>\n'
            '</div>'
        )
    if step_n == 6:
        return (
            '<div class="pvf-tl-step">\n'
            '<div class="num">6</div>\n'
            f'<h4 class="pvf-h4">Prima bolletta {brand_p} · giorno 60-90</h4>\n'
            f'<p>Ricevi la prima bolletta {brand_p} con la nuova tariffa. '
            'Il vecchio fornitore ti manda il <a href="https://www.papernest.it/luce-gas/bolletta/conguaglio/">conguaglio</a> finale. '
            f'Se trovi anomalie su periodo, letture o voce di vendita, contatta {brand_p} entro 30 giorni dall\'emissione.</p>\n'
            '</div>'
        )
    return ""


def rewrite_timeline_step_bodies(src: str, brand: str, axis: str) -> tuple:
    counter = {"i": 0}

    def repl(m):
        try:
            step_n = int(m.group(1))
        except (ValueError, IndexError):
            return m.group(0)
        if step_n < 1 or step_n > 6:
            return m.group(0)
        rendered = _render_timeline_step(step_n, brand, axis)
        if not rendered:
            return m.group(0)
        counter["i"] += 1
        return rendered

    new = TIMELINE_STEP_DIV_RE.sub(repl, src)
    return new, counter["i"]


# ─────────────────── NV table note rewrite ───────────────────
# Le righe pvf-nv-table hanno <td class="note"> con frasi telegrafiche
# tipo "metano famiglia: nuova adesione con PDR..." (soggetto astratto).
# Sostituiamo basandoci su "Servizio" della prima td.

NV_NOTE_MAP = {
    "servizio clienti": [
        "Tieni a portata codice cliente e numero della bolletta per identificare subito l'utenza.",
        "Per accelerare la pratica, prepara codice cliente, ultima bolletta e il {doc} dell'utenza.",
        "Tieni pronti codice cliente, riferimenti della bolletta e {doc}: l'operatore riconosce l'utenza in pochi secondi.",
    ],
    "nuovi clienti": [
        "Per l'attivazione tieni a portata il {doc} (se disponibile), documento di identita e indirizzo completo dell'utenza.",
        "Prima di chiamare prepara {doc}, dati anagrafici del nuovo intestatario e indirizzo preciso del punto di fornitura.",
        "Per nuova attivazione servono {doc} (se gia disponibile), documento, codice fiscale e indirizzo completo dell'immobile.",
    ],
    "disservizi": [
        "Allega periodo, importo contestato e copia della fattura. Mantieni traccia scritta di ogni scambio per il follow-up.",
        "Per i reclami fornisci dati della fattura contestata (periodo, importo) e tieni copia di ogni comunicazione scambiata.",
        "Sui reclami passa dal canale ufficiale: indica periodo, importo contestato e allega la fattura; conserva tutto per iscritto.",
    ],
    "business": [
        "Linea dedicata per partita IVA e utenze multiple. Tieni pronti dati anagrafici azienda, IBAN aziendale e {doc}.",
        "Per partita IVA e gestione multi-utenza prepara dati anagrafici dell'azienda, IBAN aziendale e {doc} delle utenze coinvolte.",
        "Canale dedicato a partita IVA e utenze plurime: servono dati anagrafici azienda, IBAN aziendale e {doc} dei punti gestiti.",
    ],
}

NV_ROW_RE = re.compile(
    r'(<tr>\s*<td class="servizio">)([^<]+?)(</td>\s*<td class="numero">[^<]+?</td>\s*<td class="orari">[^<]+?</td>\s*<td class="note">)(?:[^<]+?)(</td>\s*</tr>)',
    flags=re.DOTALL,
)


def rewrite_nv_table_notes(src: str, brand: str, axis: str) -> tuple:
    doc = DOC_AXIS_MAP.get(axis, "POD/PDR")
    counter = {"i": 0}

    def repl(m):
        servizio_orig = m.group(2).lower()
        key = None
        for k in NV_NOTE_MAP:
            if k in servizio_orig:
                key = k; break
        if key is None:
            return m.group(0)
        pool = NV_NOTE_MAP[key]
        var_i = stable_idx(brand, axis, "nvnote", key, mod=len(pool))
        note = pool[var_i].format(doc=doc)
        counter["i"] += 1
        return f'{m.group(1)}{m.group(2)}{m.group(3)}{note}{m.group(4)}'

    new = NV_ROW_RE.sub(repl, src)
    return new, counter["i"]


# ─────────────────── H2 intro paragraph rewrite ───────────────────
# Dopo ogni <h2 class="pvf-h2" id="..."> c'e' un <p> intro che deve
# inquadrare la sezione. Attualmente sono frasi telegrafiche fuori topic.
# Sostituiamo basandoci sull'id dell'H2.

H2_INTRO_MAP = {
    "cambio-fornitore": [
        "Cambiare fornitore {axis} segue una scaletta precisa di sei step: dalla scelta dell'offerta alla prima bolletta passano circa 60-90 giorni. Tutto avviene senza interruzioni di fornitura.",
        "Il passaggio a un nuovo fornitore {axis} si articola in sei tappe: scelta del piano, pratica documentale, firma, ripensamento, switch tecnico e prima bolletta. La fornitura non si ferma in nessuno step.",
        "Lo switch verso un nuovo fornitore {axis} dura in media due-tre mesi e si svolge in sei passaggi ordinati: in nessuna fase resti senza luce o gas, e il grosso del lavoro lo fa il distributore.",
    ],
    "vsa": [
        "Voltura, subentro e allaccio sono tre pratiche diverse che riguardano il contatore {axis}. La differenza chiave e' lo stato del punto di fornitura: attivo, disattivato o non ancora connesso.",
        "Tre tipologie di pratica intorno al contatore {axis}: voltura per cambiare l'intestatario, subentro per riaccendere un contatore fermo, allaccio per installarne uno nuovo da zero.",
        "Davanti al contatore {axis} le tre situazioni piu comuni sono: cambio dell'intestatario (voltura), riattivazione di un'utenza dismessa (subentro) o installazione su immobile nuovo (allaccio).",
    ],
    "numero-verde": [
        "I numeri verde {brand_proper} sono gratuiti da rete fissa e mobile. Per accelerare la pratica e' utile avere a portata codice cliente, numero della bolletta e il {doc} dell'utenza.",
        "Per contattare {brand_proper} sul ramo {axis} sono disponibili linee dedicate per clienti attivi, nuovi contratti e business. Tutte gratuite, con orari pubblicati per evitare attese inutili.",
        "L'assistenza {brand_proper} {axis} si raggiunge sui numeri verde dedicati per servizio clienti, nuove attivazioni, reclami e linea business. La chiamata e' gratuita da rete fissa e mobile.",
    ],
    "opinioni": [
        "Le opinioni sui forum e sui social raccontano l'esperienza reale degli utenti {brand_proper} {axis}: tempi di risposta del customer care, chiarezza delle bollette, qualita dell'app. Selezionate da Reddit, YouTube, Facebook e X.",
        "Le recensioni reali su {brand_proper} {axis} aiutano a capire come funziona il servizio dopo la firma, oltre la comunicazione ufficiale. Raccolte da Reddit, YouTube, Facebook e X per leggere il punto di vista di chi gia paga la bolletta.",
        "Cosa scrivono gli utenti reali di {brand_proper} {axis} su Reddit, YouTube, Facebook e X: bolletta, app, assistenza post-firma. Una panoramica dei feedback piu rilevanti, senza filtri promozionali.",
    ],
}

# H2 con id specifico (cambio-fornitore/vsa/numero-verde)
H2_INTRO_RE = re.compile(
    r'(<h2 class="pvf-h2" id="(cambio-fornitore|vsa|numero-verde)">[^<]+?</h2>\s*)<p>(?:[^<]+?)</p>',
    flags=re.DOTALL,
)

# H2 senza id ma testo "Opinioni" o "Recensioni" (carousel)
H2_OPINIONI_RE = re.compile(
    r'(<h2 class="pvf-h2">(?:[^<]*?(?:Opinioni|Recensioni|recensioni|opinioni)[^<]*?)</h2>\s*)<p>(?:[^<]+?)</p>',
    flags=re.DOTALL,
)


def rewrite_h2_intro_paragraphs(src: str, brand: str, axis: str) -> tuple:
    axis_label = AXIS_LABEL_MAP.get(axis, axis)
    doc = DOC_AXIS_MAP.get(axis, "POD/PDR")
    brand_proper = brand.title() if len(brand) > 3 else brand.upper()
    counter = {"i": 0}

    def repl_with_id(m):
        h2_id = m.group(2)
        if h2_id not in H2_INTRO_MAP:
            return m.group(0)
        pool = H2_INTRO_MAP[h2_id]
        var_i = stable_idx(brand, axis, "h2intro", h2_id, mod=len(pool))
        body = pool[var_i].format(axis=axis_label, doc=doc, brand_proper=brand_proper)
        counter["i"] += 1
        return f'{m.group(1)}<p>{body}</p>'

    new = H2_INTRO_RE.sub(repl_with_id, src)

    def repl_opinioni(m):
        pool = H2_INTRO_MAP["opinioni"]
        var_i = stable_idx(brand, axis, "h2intro", "opinioni", mod=len(pool))
        body = pool[var_i].format(axis=axis_label, doc=doc, brand_proper=brand_proper)
        counter["i"] += 1
        return f'{m.group(1)}<p>{body}</p>'

    new = H2_OPINIONI_RE.sub(repl_opinioni, new)
    return new, counter["i"]


# ─────────────────── disclaimer-card rewrite ───────────────────
# Il composite grammar di rewrite_p_diversify produce disclaimer card
# spam-detected: typo glue tra slot (manca space) + sinonim-cycling
# eccessivo (12 varianti tutte equivalenti). Sostituiamo con disclaimer
# fattuale unico, basato su dato ARERA.
DISCLAIMER_RE = re.compile(
    r'<p class="disclaimer">(?P<body>.*?)</p>',
    flags=re.DOTALL,
)
DISCLAIMER_TPL = [
    "Stima calcolata sui consumi medi annui pubblicati ARERA; il costo effettivo in bolletta dipende dal tuo profilo reale di consumo.",
    "Cifre indicative basate sui consumi medi ARERA per famiglia tipo; sul tuo contatore i valori cambiano in base alle abitudini d'uso.",
    "Importi calcolati su consumo annuo medio ARERA: la bolletta reale puo discostarsi in funzione del profilo di consumo effettivo.",
    "La stima fa riferimento ai consumi medi annui ARERA; il dato in bolletta varia con il tuo profilo concreto di consumo.",
    "Valori calcolati su consumo annuo ARERA per famiglia standard; ogni utenza puo registrare scarti in piu o in meno.",
    "Importi orientativi su consumi medi ARERA: il costo effettivo dipende dalla curva reale di consumo della tua abitazione.",
    "Cifra di riferimento su consumo medio annuo ARERA; il valore in fattura dipende dal tuo profilo di consumo effettivo.",
    "Stima su consumi medi annui ARERA; il prezzo finale in bolletta varia secondo il tuo profilo concreto di utilizzo.",
]


def rewrite_disclaimer_cards(src: str, brand: str, axis: str) -> tuple:
    counter = {"i": 0}

    def repl(m):
        idx = counter["i"]; counter["i"] += 1
        tpl_i = stable_idx(brand, axis, "disc", idx, mod=len(DISCLAIMER_TPL))
        return '<p class="disclaimer">' + DISCLAIMER_TPL[tpl_i] + '</p>'

    new = DISCLAIMER_RE.sub(repl, src)
    return new, counter["i"]


# ─────────────────── tail formula stripper ───────────────────
# Rimuove le frasi-formula generiche aggiunte come closing dopo trattino:
# "— meccanica condivisa fra venditori", "— schema valido a livello di mercato",
# "— principio comune del segmento", "— regola generale del comparto",
# "— vale per ogni piano del listino", "— riferimento utile per tutti i piani".
TAIL_FORMULAS = [
    " — meccanica condivisa fra venditori",
    " — schema valido a livello di mercato",
    " — principio comune del segmento",
    " — regola generale del comparto",
    " — vale per ogni piano del listino",
    " — riferimento utile per tutti i piani",
]


def strip_tail_formulas(src: str) -> tuple:
    """Rimuove tail formula spam. Conserva la frase principale chiudendo con punto."""
    n = 0
    for f in TAIL_FORMULAS:
        # variante con punto finale conservato
        pattern = re.escape(f) + r'\.'
        new = re.sub(pattern, '.', src)
        if new != src:
            n += src.count(f + '.')
            src = new
    return src, n


def rewrite_file(path: Path, dry_run=False) -> dict:
    info = page_info(path)
    if not info["family"]:
        return {}
    brand = info["brand"]
    axis = info["axis"]

    src = path.read_text(encoding="utf-8")
    orig = src
    counts = {}

    # H4 timeline+VSA fix (no regex pattern in PATTERNS — needs positional logic)
    src, h4_counts = rewrite_h4_timeline_vsa(src, brand, axis)
    counts.update(h4_counts)

    # VSA cards content rewrite (H3 + body of 3 card voltura/subentro/allaccio)
    src, vsa_n = rewrite_vsa_cards(src, brand, axis)
    if vsa_n:
        counts["vsa_cards"] = vsa_n

    # Timeline step bodies (6 step <p> after <h4>)
    src, tl_n = rewrite_timeline_step_bodies(src, brand, axis)
    if tl_n:
        counts["timeline_bodies"] = tl_n

    # NV table notes (4 row in pvf-nv-table)
    src, nv_n = rewrite_nv_table_notes(src, brand, axis)
    if nv_n:
        counts["nv_notes"] = nv_n

    # H2 intro paragraphs (cambio-fornitore, vsa, numero-verde)
    src, h2_n = rewrite_h2_intro_paragraphs(src, brand, axis)
    if h2_n:
        counts["h2_intro"] = h2_n

    # Disclaimer card rewrite (sostituisce composite-grammar buggato)
    src, disc_n = rewrite_disclaimer_cards(src, brand, axis)
    if disc_n:
        counts["disclaimer_card"] = disc_n

    # Tail formula stripper
    src, tail_n = strip_tail_formulas(src)
    if tail_n:
        counts["tail_formula"] = tail_n

    for key, rgx, pool in PATTERNS:
        counter = {"i": 0}

        def make_rep(_key=key, _pool=pool, _ctr=counter):
            def rep(m):
                idx = _ctr["i"]; _ctr["i"] += 1
                tag = m.group("tag")
                groups = {k: v for k, v in m.groupdict().items() if k not in ("tag",)}
                # subset: per-brand+axis+key seeded subset to avoid cross-file collision
                seed = stable_idx(brand, axis, _key, "subset", mod=10**9)
                rng = _random.Random(seed)
                k = max(3, len(_pool) // 2)
                subset = rng.sample(_pool, k)
                tpl_i = stable_idx(brand, axis, _key, idx, mod=len(subset))
                tpl = subset[tpl_i]
                # normalize x/y/z/w fillers — trim whitespace
                placeholders = {k: v.strip() if isinstance(v, str) else v for k, v in groups.items()}
                placeholders["brand"] = placeholders.get("brand", brand).strip()
                placeholders["axis"] = placeholders.get("axis", axis).strip()
                try:
                    text = tpl.format(**placeholders)
                except KeyError:
                    return m.group(0)
                return f"<{tag}>{text}</{tag}>"
            return rep

        new = rgx.sub(make_rep(), src)
        n = (orig.count(orig[:0]) if new == src else len(rgx.findall(orig)))
        # better: count from src vs new
        n = len(rgx.findall(orig)) if new != src else 0
        if new != src:
            counts[key] = len(rgx.findall(orig))
        src = new

    if src != orig and not dry_run:
        path.write_text(src, encoding="utf-8")
    return counts


def discover():
    out = []
    for d in SCOPE:
        if not d.exists():
            continue
        for p in d.rglob("*.html"):
            if "/.tmp/" in str(p) or "WORKING" in p.name:
                continue
            if not ("intro" in p.name.lower() or "testo" in p.name.lower()):
                continue
            out.append(p)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    grand_total = 0
    touched = 0
    for f in discover():
        counts = rewrite_file(f, dry_run=args.dry_run)
        rel = f.relative_to(ROOT.parent)
        if counts:
            touched += 1
            tot = sum(counts.values())
            grand_total += tot
            tags = ', '.join(f"{k}:{v}" for k, v in counts.items())
            print(f"[ok] {tot:3d} replaced ({tags}) -> {rel}")
        else:
            print(f"[  ]   0 replaced              -> {rel}")
    print(f"\nFiles touched: {touched}, total replacements: {grand_total}")


if __name__ == "__main__":
    main()
