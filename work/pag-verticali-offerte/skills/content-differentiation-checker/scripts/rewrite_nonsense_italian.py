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

# Pattern 19 (p19): "{X} su {Brand} {axis}: prima esamina la durata, dopo pondera il canale, infine appura la fattura."
P19_RE = re.compile(
    r'<(?P<tag>p|li)(?:\s+(?:class|style)="[^"]*")?>\s*'
    r'(?P<x>[^<>]+?)\s+su\s+(?P<brand>[A-Z][A-Za-z0-9]+)\s+(?P<axis>luce|gas|fisso|variabile):\s*'
    r'prima esamina la durata,\s*dopo\s+[a-z]+\s+il canale,\s*infine\s+[a-z]+\s+la fattura\.\s*'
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
]


def rewrite_file(path: Path, dry_run=False) -> dict:
    info = page_info(path)
    if not info["family"]:
        return {}
    brand = info["brand"]
    axis = info["axis"]

    src = path.read_text(encoding="utf-8")
    orig = src
    counts = {}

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
