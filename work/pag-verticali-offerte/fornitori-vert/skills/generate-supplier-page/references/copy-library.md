# copy-library.md — variants per axis (anti-overlap)

Lo skill `assemble.py` seleziona una variante via hash deterministico `(fornitore + axis)` per evitare overlap >50% tra le 4 pagine sibling dello stesso fornitore. Le variants devono essere intercambiabili — stessa info, parole diverse.

Convenzione: `{fornitore}` placeholder → sostituito con `nome_brand` da `_data/fornitori-master.json`. `{INDEX}` → PUN (luce) o PSV (gas) o "indice" (axis trasversali).

## Template A (commodity-axis: luce, gas)

### Axis: luce — H2 #2 intro paragraph variants

#### v1
La differenza più importante tra le offerte {fornitore} luce non è il prezzo nominale, ma come quel prezzo viene calcolato in bolletta. {fornitore} propone due strutture tariffarie completamente diverse: prezzo fisso (€/kWh bloccato) e prezzo variabile (€/kWh = PUN + spread fisso). Capire quale conviene dipende da tre fattori: la tua tolleranza al rischio, l'orizzonte temporale del contratto e le aspettative sul mercato all'ingrosso italiano.

#### v2
Scegliere tra prezzo fisso e variabile {fornitore} significa decidere se proteggere il budget mensile o cogliere ribassi del PUN. Il fisso blocca il €/kWh per 12-24 mesi (zero sorprese). Il variabile lega il prezzo al PUN orario (paghi meno se PUN scende, di più se sale). Nessuna delle due è universalmente migliore — dipende dal tuo profilo.

#### v3
Le offerte {fornitore} luce si dividono in due strutture tariffarie: fisso (prezzo bloccato) e variabile (PUN + spread). Capire la differenza è il primo passo per scegliere consapevolmente. Sotto trovi le formule precise di calcolo bolletta per entrambe e la tabella pro/contro per confrontarle aspetto per aspetto.

### Axis: gas — H2 #2 intro paragraph variants

#### v1
Le offerte gas {fornitore} si dividono per struttura tariffaria: fisso bloccato 12-24 mesi vs indicizzato PSV con spread. Sul gas il PSV è l'equivalente del PUN per la luce — l'indice di riferimento del mercato all'ingrosso italiano. Capire come funziona il PSV è fondamentale per valutare se conviene fisso o variabile.

#### v2
Decidere tra fisso e variabile gas {fornitore} dipende da quanto pesa la voce gas in bolletta e dalla tua tolleranza al rischio prezzi. La voce gas è meno volatile della luce ma più esposta a shock geopolitici (es. inverno russo 2022). Scegli fisso se vuoi protezione, variabile se accetti la volatilità per cogliere ribassi.

#### v3
Le offerte gas {fornitore} si distinguono per come trattano il PSV (Punto di Scambio Virtuale, indice di prezzo gas all'ingrosso). Fisso = €/Smc bloccato. Variabile = €/Smc legato a PSV + spread. Sotto le formule di calcolo + tabella confronto per orientarti.

## Template B (tariffa-axis: prezzo-fisso, prezzo-variabile)

### Axis: prezzo-fisso — H2 #2 explanation variants

#### v1
Un'offerta a prezzo fisso {fornitore} blocca il valore €/kWh (luce) o €/Smc (gas) per 12 o 24 mesi, indipendentemente dalle oscillazioni del PUN o PSV. È la scelta tipica di chi vuole prevedibilità in bolletta e protezione contro shock geopolitici. Il prezzo fisso è in genere leggermente più alto della media variabile (premio per la stabilità).

#### v2
Le offerte fisse {fornitore} congelano il prezzo dell'energia per tutto il periodo contrattuale (12-24 mesi tipici). Vantaggio principale: bolletta uguale ogni mese, zero sorprese. Svantaggio: se il mercato all'ingrosso scende, paghi più della media. Adatte a famiglie con budget rigido o a chi non vuole monitorare il mercato.

### Axis: prezzo-variabile — H2 #2 explanation variants

#### v1
Le offerte variabili {fornitore} indicizzano il prezzo dell'energia al PUN (luce) o PSV (gas) più uno spread fisso definito in contratto. Quando l'indice scende, paghi meno. Quando sale (shock geopolitico, freddo intenso), paghi di più. Vantaggio: cogli automaticamente i ribassi. Svantaggio: bolletta volatile da mese a mese.

#### v2
Una tariffa variabile {fornitore} non blocca il €/kWh: lega il prezzo al PUN orario o medio mensile più uno spread (es. 0,025 €/kWh). Per decidere se conviene devi guardare lo spread (più basso è, meglio è) e l'andamento del PUN nei mesi precedenti — se sta scendendo e ti aspetti che continui, variabile vince. Se ti aspetti rincari, meglio il fisso.

## Selezione variante (hash deterministico)

`assemble.py` usa `hash(fornitore + axis)` modulo numero variants per ottenere un indice 0..N-1. Stessa pagina ricostruita = stessa variante. Pagine diverse dello stesso fornitore = variants diverse → no overlap interno.

Quando il dataset variants si espande (>3 per axis), riequilibrare la distribuzione modificando l'hash seed nel commit message del refactor.
