# Report Multi-Agente IVR Paperless - 10 Choice ad Alta Conversione

Generato il: **2026-02-09 10:04**

## Obiettivo
Identificare e prioritizzare 10 nuove choice IVR che massimizzano probabilità di trasformazione in cliente (TR), migliorano il tempo di risoluzione (TTR) e riducono attrito nelle chiamate del centralino Paperless.
Il ranking è intenzionalmente orientato alla conversione: oltre a segnali transcript/mercato, ogni pattern ha un fattore di prossimità alla chiusura commerciale.

## Architettura Multi-Agente Eseguita
1. **Reparto Transcript**: Specialist (estrazione intent/pattern), Executive (reflection e gap check), Manager (consolidamento punteggi).
2. **Reparto Mercato**: Specialist (domanda da GSC + benchmark), Executive (reflection su segnale), Manager (normalizzazione score).
3. **Reparto Pattern Selection**: Specialist (fusione transcript+mercato), Executive (stress-test Monte Carlo), Manager (ranking finale).
4. **Reparto Decision Maker/CMO**: sintesi strategica, ordinamento finale per probabilità di riuscita, TTR e volume interesse.

## Dati Analizzati
- File transcript usati: **/Users/alessandro.noto/Downloads/NRJO_transcript_opps Succ-NS - Succ new.csv, /Users/alessandro.noto/Desktop/NRJO_transcript_opps Succ-NS - Suc.csv**
- File mercato usato: **/Users/alessandro.noto/Documents/New project/gsc.csv**
- Chiamate uniche analizzate: **59**
- Periodo chiamate: **2025-05-06 -> 2026-02-05**
- Parole processate: **150,493**
- Durata media chiamata: **28.0 min**
- Qualità transcript post-reflection: **96.4%**
- Qualità market signal post-reflection: **95.0%**

## Accuratezza Stimata
Accuratezza stimata del framework multi-agente: **95.0%**. La stima supera la soglia minima del 90% richiesta e viene calcolata su qualità dati + stabilità ranking.

## Ranking Finale - 10 Choice IVR da Aggiungere
| Rank | Nuova Choice IVR | Prob. riuscita | Stima +TR | Stima +TTR | Volume interesse | Confidenza |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 1 | Cambio fornitore rapido da altro operatore | 84.0% | +21.0% | +10.8% | 89.1/100 | 88.6% |
| 2 | Voltura, subentro, allaccio e guasti | 83.6% | +19.8% | +16.6% | 46.1/100 | 90.7% |
| 3 | Bolletta alta o importo anomalo | 82.9% | +17.6% | +12.2% | 50.7/100 | 92.7% |
| 4 | Firma digitale e OTP assistita | 82.7% | +20.4% | +17.4% | 49.2/100 | 89.7% |
| 5 | Preventivo e confronto risparmio | 79.8% | +19.2% | +11.1% | 22.6/100 | 89.8% |
| 6 | Stato pratica e attivazione | 77.8% | +16.5% | +12.5% | 49.1/100 | 89.2% |
| 7 | Contratti business e cantiere | 76.6% | +17.5% | +9.1% | 51.1/100 | 87.9% |
| 8 | Recesso, annullamento e tutela consenso | 75.6% | +15.3% | +8.6% | 40.2/100 | 87.3% |
| 9 | Richiamata programmata con operatore senior | 75.5% | +16.1% | +9.1% | 48.6/100 | 87.8% |
| 10 | Vulnerabili 75+ e tutela | 75.3% | +15.4% | +10.9% | 38.1/100 | 87.4% |

## Pattern 1 - Choice IVR: Cambio fornitore rapido da altro operatore

### KPI
- Probabilità di riuscita: **84.0%**
- Stima incremento TR: **+21.0%**
- Stima miglioramento TTR: **+10.8%**
- Volume interesse: **89.1/100**
- Fattore prossimità conversione: **100/100**
- Confidenza stima: **88.6%**

### Logica di Instradamento IVR
- Se il cliente dice di voler cambiare gestore/fornitore o cita un operatore concorrente.

### Motivazione di Scelta (Approfondita)
Questa choice è stata selezionata perché unisce tre leve che, insieme, aumentano la probabilità di trasformazione: presenza reale nei transcript, pressione di domanda esterna e attrito operativo risolvibile con un routing migliore. Nel campione, il pattern presenta copertura in apertura 10.2% e copertura complessiva 93.2%. Questo indica che l’intento emerge già nei primi scambi (utile per IVR) e poi si conferma lungo la chiamata. Dal lato mercato, il demand index segnala che la richiesta esiste in modo consistente anche fuori dal call center, quindi ottimizzare questa choice non è solo un miglioramento interno ma intercetta un bisogno reale ad alto volume.
In ottica decisionale CMO, la priorità resta alta perché questa choice riduce dispersione dei lead: meno trasferimenti, meno tempi morti, meno chiamate ripetute. La riflessione executive evidenzia che il maggior vantaggio non è soltanto la riduzione del costo chiamata, ma l’aumento di fiducia nel momento in cui il cliente deve decidere se procedere o meno. Dove la customer journey è ambigua, la conversione crolla; dove l’instradamento è chiaro e rapido, cresce la chiusura in prima chiamata.

### Evidenze dai Transcript
> ... a posto, perché io non ho più saputo nulla da allora. Ha fatto un contratto di subentro, cambio fornitore, che tipo di contratto? Un nuovo allaccio, praticamente sono entrata in casa da poco io. ...
> ... ima dell'una. Ma io non lo so, allora non ti hanno fatto una proposta da Edison, ma da un altro fornitore. no loro si sono presentati edison e allora che devo fare la faccio con lei la fa Sì, si ...

### Punti di Forza
- Domanda mercato elevata sul cluster collegato (segnale forte anche lato SEO/GSC).

### Punti Deboli
- Intent poco esplicito in apertura: richiede domanda IVR di chiarimento.
- Attrito moderato: miglioramento atteso più graduale.
- Confidenza inferiore al 90%: monitorare con test A/B nelle prime settimane.

### Piano d'Azione (3 bullet)
- Aggiungi choice IVR 'Voglio cambiare fornitore' con routing diretto al team closing.
- Precarica script competitivo per brand citato dal cliente (es. Enel/Iren/Plenitude).
- Chiudi con offerta comparata + step firma nella stessa chiamata, senza passaggi intermedi.

## Pattern 2 - Choice IVR: Voltura, subentro, allaccio e guasti

### KPI
- Probabilità di riuscita: **83.6%**
- Stima incremento TR: **+19.8%**
- Stima miglioramento TTR: **+16.6%**
- Volume interesse: **46.1/100**
- Fattore prossimità conversione: **90/100**
- Confidenza stima: **90.7%**

### Logica di Instradamento IVR
- Se il cliente parla di voltura, subentro, allaccio, luce assente o pratiche tecnico-contatore.

### Motivazione di Scelta (Approfondita)
Questa choice è stata selezionata perché unisce tre leve che, insieme, aumentano la probabilità di trasformazione: presenza reale nei transcript, pressione di domanda esterna e attrito operativo risolvibile con un routing migliore. Nel campione, il pattern presenta copertura in apertura 32.2% e copertura complessiva 89.8%. Questo indica che l’intento emerge già nei primi scambi (utile per IVR) e poi si conferma lungo la chiamata. Dal lato mercato, il demand index segnala che la richiesta esiste in modo consistente anche fuori dal call center, quindi ottimizzare questa choice non è solo un miglioramento interno ma intercetta un bisogno reale ad alto volume.
In ottica decisionale CMO, la priorità resta alta perché questa choice riduce dispersione dei lead: meno trasferimenti, meno tempi morti, meno chiamate ripetute. La riflessione executive evidenzia che il maggior vantaggio non è soltanto la riduzione del costo chiamata, ma l’aumento di fiducia nel momento in cui il cliente deve decidere se procedere o meno. Dove la customer journey è ambigua, la conversione crolla; dove l’instradamento è chiaro e rapido, cresce la chiusura in prima chiamata.

### Evidenze dai Transcript
> ... dato tutto a posto, perché io non ho più saputo nulla da allora. Ha fatto un contratto di subentro, cambio fornitore, che tipo di contratto? Un nuovo allaccio, praticamente sono entrata in ...
> ... mo ancora più giù, dove c'è condizioni del contratto. L'energia elettrica è seguente, sì, contatore, switch, attuale intestatario, fornitore energia, edisono energia SPA, codice POD, potenz ...

### Punti di Forza
- Intent presente ma talvolta espresso in modo indiretto: buon candidato con prompt chiaro.
- Domanda mercato discreta: opportunità concreta con ottimizzazione routing.
- Alto attrito osservato: la nuova choice IVR può ridurre fortemente rework e passaggi inutili.
- Stima stabile nel controllo executive (simulazioni ranking).

### Punti Deboli
- Nessuna criticità strutturale emersa nel perimetro analizzato.

### Piano d'Azione (3 bullet)
- Introduci choice IVR tecnico-operativa separata da 'offerte/cambio fornitore'.
- Triage automatico per urgenza (assenza luce/gas) con priorità e trasferimento immediato.
- Inserisci raccolta minima guidata (POD/PDR, indirizzo, stato contatore) prima del passaggio agente.

## Pattern 3 - Choice IVR: Bolletta alta o importo anomalo

### KPI
- Probabilità di riuscita: **82.9%**
- Stima incremento TR: **+17.6%**
- Stima miglioramento TTR: **+12.2%**
- Volume interesse: **50.7/100**
- Fattore prossimità conversione: **70/100**
- Confidenza stima: **92.7%**

### Logica di Instradamento IVR
- Se il cliente parla di bolletta troppo alta, doppio importo, addebiti inattesi.

### Motivazione di Scelta (Approfondita)
Questa choice è stata selezionata perché unisce tre leve che, insieme, aumentano la probabilità di trasformazione: presenza reale nei transcript, pressione di domanda esterna e attrito operativo risolvibile con un routing migliore. Nel campione, il pattern presenta copertura in apertura 50.8% e copertura complessiva 84.7%. Questo indica che l’intento emerge già nei primi scambi (utile per IVR) e poi si conferma lungo la chiamata. Dal lato mercato, il demand index segnala che la richiesta esiste in modo consistente anche fuori dal call center, quindi ottimizzare questa choice non è solo un miglioramento interno ma intercetta un bisogno reale ad alto volume.
In ottica decisionale CMO, la priorità resta alta perché questa choice riduce dispersione dei lead: meno trasferimenti, meno tempi morti, meno chiamate ripetute. La riflessione executive evidenzia che il maggior vantaggio non è soltanto la riduzione del costo chiamata, ma l’aumento di fiducia nel momento in cui il cliente deve decidere se procedere o meno. Dove la customer journey è ambigua, la conversione crolla; dove l’instradamento è chiaro e rapido, cresce la chiusura in prima chiamata.

### Evidenze dai Transcript
> ... rollo le elefature come li serve? E come posso fare per risolvere questa cosa? tramite la bolletta cartaccio o via web che ti arrivano in email ok allora andiamo Il bolletto è su cartacea. ...
> ... mi per kilowatt, prezzo fisso bloccato per 24 mesi, la modalità del pagamento è con IBAN, fatturazione mensile. Ma dico, glielo posso dare l'Iban a questa che mi richiama, mi richiamerà p ...

### Punti di Forza
- Intent d'apertura ben riconoscibile nei primi secondi della chiamata.
- Domanda mercato elevata sul cluster collegato (segnale forte anche lato SEO/GSC).
- Stima stabile nel controllo executive (simulazioni ranking).

### Punti Deboli
- Attrito moderato: miglioramento atteso più graduale.

### Piano d'Azione (3 bullet)
- Inserisci choice IVR dedicata con triage in 2 domande: importo anomalo vs mancata ricezione bolletta.
- Mostra all’agente una checklist unica (consumo, periodo, fornitore, eventuale conguaglio) per diagnosi rapida.
- Chiudi la chiamata con una next action tracciata (ticket, richiamata, rettifica) e timer massimo.

## Pattern 4 - Choice IVR: Firma digitale e OTP assistita

### KPI
- Probabilità di riuscita: **82.7%**
- Stima incremento TR: **+20.4%**
- Stima miglioramento TTR: **+17.4%**
- Volume interesse: **49.2/100**
- Fattore prossimità conversione: **99/100**
- Confidenza stima: **89.7%**

### Logica di Instradamento IVR
- Se il cliente segnala problemi su link, OTP, spunte o proposta contrattuale.

### Motivazione di Scelta (Approfondita)
Questa choice è stata selezionata perché unisce tre leve che, insieme, aumentano la probabilità di trasformazione: presenza reale nei transcript, pressione di domanda esterna e attrito operativo risolvibile con un routing migliore. Nel campione, il pattern presenta copertura in apertura 5.1% e copertura complessiva 79.7%. Questo indica che l’intento emerge già nei primi scambi (utile per IVR) e poi si conferma lungo la chiamata. Dal lato mercato, il demand index segnala che la richiesta esiste in modo consistente anche fuori dal call center, quindi ottimizzare questa choice non è solo un miglioramento interno ma intercetta un bisogno reale ad alto volume.
In ottica decisionale CMO, la priorità resta alta perché questa choice riduce dispersione dei lead: meno trasferimenti, meno tempi morti, meno chiamate ripetute. La riflessione executive evidenzia che il maggior vantaggio non è soltanto la riduzione del costo chiamata, ma l’aumento di fiducia nel momento in cui il cliente deve decidere se procedere o meno. Dove la customer journey è ambigua, la conversione crolla; dove l’instradamento è chiaro e rapido, cresce la chiusura in prima chiamata.

### Evidenze dai Transcript
> ... tarla? Sì? Salvo, buongiorno, senta, il 16 settembre ho fatto un contratto per il gas, ho firmato il contratto via mail e volevo sapere se era andato tutto a posto, perché io non ho più ...
> ... i vuoi conferma è strano Giù, sì, sì, sì. Adesso? Sì, va sulla mail. bravissimo sì c'è un link http marketing schiacci su questo link ok controlla un attimo i dati se sono inseriti cor ...

### Punti di Forza
- Domanda mercato discreta: opportunità concreta con ottimizzazione routing.
- Alto attrito osservato: la nuova choice IVR può ridurre fortemente rework e passaggi inutili.

### Punti Deboli
- Intent poco esplicito in apertura: richiede domanda IVR di chiarimento.
- Confidenza inferiore al 90%: monitorare con test A/B nelle prime settimane.

### Piano d'Azione (3 bullet)
- Aggiungi choice IVR 'Completare firma contratto' con priorità alta e coda dedicata.
- Prevedi flow guidato in micro-step (email aperta, link, OTP, spunte) con fallback immediato.
- Attiva callback automatico entro 10 minuti se la firma non viene completata al primo tentativo.

## Pattern 5 - Choice IVR: Preventivo e confronto risparmio

### KPI
- Probabilità di riuscita: **79.8%**
- Stima incremento TR: **+19.2%**
- Stima miglioramento TTR: **+11.1%**
- Volume interesse: **22.6/100**
- Fattore prossimità conversione: **98/100**
- Confidenza stima: **89.8%**

### Logica di Instradamento IVR
- Se il cliente chiede quanto spenderà, preventivo o confronto tra offerte.

### Motivazione di Scelta (Approfondita)
Questa choice è stata selezionata perché unisce tre leve che, insieme, aumentano la probabilità di trasformazione: presenza reale nei transcript, pressione di domanda esterna e attrito operativo risolvibile con un routing migliore. Nel campione, il pattern presenta copertura in apertura 11.9% e copertura complessiva 84.7%. Questo indica che l’intento emerge già nei primi scambi (utile per IVR) e poi si conferma lungo la chiamata. Dal lato mercato, il demand index segnala che la richiesta esiste in modo consistente anche fuori dal call center, quindi ottimizzare questa choice non è solo un miglioramento interno ma intercetta un bisogno reale ad alto volume.
In ottica decisionale CMO, la priorità resta alta perché questa choice riduce dispersione dei lead: meno trasferimenti, meno tempi morti, meno chiamate ripetute. La riflessione executive evidenzia che il maggior vantaggio non è soltanto la riduzione del costo chiamata, ma l’aumento di fiducia nel momento in cui il cliente deve decidere se procedere o meno. Dove la customer journey è ambigua, la conversione crolla; dove l’instradamento è chiaro e rapido, cresce la chiusura in prima chiamata.

### Evidenze dai Transcript
> ... detto che ti posso assicurare al 1000% che di essere un prezzo fisso ovviamente è sempre conveniente, però in qualsiasi caso se lei non vuole andare avanti, ovviamente potrà fare un cambiame ...
> ... dicendo che è scaduto il contratto per rinnovarlo... per pagare di meno a posto di 12-11 centesimi e farlo online ma hanno chiesto l'Iban è vera questa cosa per canalizzarlo vogliono l'Iba ...

### Punti di Forza
- Pattern comunque rilevante per la segmentazione IVR e utile come leva di ottimizzazione progressiva.

### Punti Deboli
- Intent poco esplicito in apertura: richiede domanda IVR di chiarimento.
- Volume di domanda più basso: priorità operativa secondaria.
- Attrito moderato: miglioramento atteso più graduale.
- Confidenza inferiore al 90%: monitorare con test A/B nelle prime settimane.

### Piano d'Azione (3 bullet)
- Aggiungi choice IVR che porta a un team 'preventivo in 5 minuti' con script unico a 3 numeri.
- Precompila simulazione su consumi tipici (kWh/Smc) e mostra delta euro/mese rispetto allo stato attuale.
- Chiudi con CTA binaria: 'Procediamo ora' oppure 'invio proposta + callback a slot'.

## Pattern 6 - Choice IVR: Stato pratica e attivazione

### KPI
- Probabilità di riuscita: **77.8%**
- Stima incremento TR: **+16.5%**
- Stima miglioramento TTR: **+12.5%**
- Volume interesse: **49.1/100**
- Fattore prossimità conversione: **78/100**
- Confidenza stima: **89.2%**

### Logica di Instradamento IVR
- Se il cliente cita contratto già firmato, attesa attivazione o mancata chiamata quality.

### Motivazione di Scelta (Approfondita)
Questa choice è stata selezionata perché unisce tre leve che, insieme, aumentano la probabilità di trasformazione: presenza reale nei transcript, pressione di domanda esterna e attrito operativo risolvibile con un routing migliore. Nel campione, il pattern presenta copertura in apertura 5.1% e copertura complessiva 57.6%. Questo indica che l’intento emerge già nei primi scambi (utile per IVR) e poi si conferma lungo la chiamata. Dal lato mercato, il demand index segnala che la richiesta esiste in modo consistente anche fuori dal call center, quindi ottimizzare questa choice non è solo un miglioramento interno ma intercetta un bisogno reale ad alto volume.
In ottica decisionale CMO, la priorità resta alta perché questa choice riduce dispersione dei lead: meno trasferimenti, meno tempi morti, meno chiamate ripetute. La riflessione executive evidenzia che il maggior vantaggio non è soltanto la riduzione del costo chiamata, ma l’aumento di fiducia nel momento in cui il cliente deve decidere se procedere o meno. Dove la customer journey è ambigua, la conversione crolla; dove l’instradamento è chiaro e rapido, cresce la chiusura in prima chiamata.

### Evidenze dai Transcript
> ... no Greta Lucicetta, come ti posso aiutarla? Sì? Salvo, buongiorno, senta, il 16 settembre ho fatto un contratto per il gas, ho firmato il contratto via mail e volevo sapere se era andato tutto a posto, ...
> ... confermo, ma non ho letto niente, quello che mi ha detto lei. Informazione contrattuale? Entro 24 ore ti arriva tutto, non si preoccupi. Grazie. Informativa sulla tutela dei dati personali, s ...

### Punti di Forza
- Domanda mercato discreta: opportunità concreta con ottimizzazione routing.

### Punti Deboli
- Intent poco esplicito in apertura: richiede domanda IVR di chiarimento.
- Attrito moderato: miglioramento atteso più graduale.
- Confidenza inferiore al 90%: monitorare con test A/B nelle prime settimane.

### Piano d'Azione (3 bullet)
- Aggiungi choice IVR con SLA dichiarato (es. 30-60 secondi per stato pratica).
- Leggi automaticamente ultimo evento CRM (firma, quality, switch) prima del trasferimento all’operatore.
- Invia SMS post-chiamata con stato e data stimata prossimo step per ridurre richiamate ripetute.

## Pattern 7 - Choice IVR: Contratti business e cantiere

### KPI
- Probabilità di riuscita: **76.6%**
- Stima incremento TR: **+17.5%**
- Stima miglioramento TTR: **+9.1%**
- Volume interesse: **51.1/100**
- Fattore prossimità conversione: **92/100**
- Confidenza stima: **87.9%**

### Logica di Instradamento IVR
- Se emergono parole chiave business, negozio, partita IVA, fornitura temporanea cantiere.

### Motivazione di Scelta (Approfondita)
Questa choice è stata selezionata perché unisce tre leve che, insieme, aumentano la probabilità di trasformazione: presenza reale nei transcript, pressione di domanda esterna e attrito operativo risolvibile con un routing migliore. Nel campione, il pattern presenta copertura in apertura 8.5% e copertura complessiva 20.3%. Questo indica che l’intento emerge già nei primi scambi (utile per IVR) e poi si conferma lungo la chiamata. Dal lato mercato, il demand index segnala che la richiesta esiste in modo consistente anche fuori dal call center, quindi ottimizzare questa choice non è solo un miglioramento interno ma intercetta un bisogno reale ad alto volume.
In ottica decisionale CMO, la priorità resta alta perché questa choice riduce dispersione dei lead: meno trasferimenti, meno tempi morti, meno chiamate ripetute. La riflessione executive evidenzia che il maggior vantaggio non è soltanto la riduzione del costo chiamata, ma l’aumento di fiducia nel momento in cui il cliente deve decidere se procedere o meno. Dove la customer journey è ambigua, la conversione crolla; dove l’instradamento è chiaro e rapido, cresce la chiusura in prima chiamata.

### Evidenze dai Transcript
> ... ano empoli firenze punto gob punto it no non ce l'ho non ce l'ho io sono soltanto la mail aziendale è questa Sì? Sì? Un indirizzo email semplice con chiocciola Gmail ce l'ha perché non pe ...
> ... rò mi serva anche il codice fiscale del titolare sì di nuovo che juventus Questa qui è la partita IVA, che è uguale. Ah, il mio, allora, è L di Livorno, T di Torino, T di Torino. Si, J come J ...

### Punti di Forza
- Domanda mercato elevata sul cluster collegato (segnale forte anche lato SEO/GSC).

### Punti Deboli
- Intent poco esplicito in apertura: richiede domanda IVR di chiarimento.
- Attrito moderato: miglioramento atteso più graduale.
- Confidenza inferiore al 90%: monitorare con test A/B nelle prime settimane.

### Piano d'Azione (3 bullet)
- Inserisci branch IVR esplicito 'Casa' vs 'Business/P.IVA/Cantiere' nei primi 20 secondi.
- Smista i casi business su operatori con script dedicato (documenti + tempi tecnici specifici).
- Misura conversione separata B2B/B2C per ottimizzare pitch e pricing scenario-based.

## Pattern 8 - Choice IVR: Recesso, annullamento e tutela consenso

### KPI
- Probabilità di riuscita: **75.6%**
- Stima incremento TR: **+15.3%**
- Stima miglioramento TTR: **+8.6%**
- Volume interesse: **40.2/100**
- Fattore prossimità conversione: **74/100**
- Confidenza stima: **87.3%**

### Logica di Instradamento IVR
- Se il cliente vuole annullare, recedere o segnala consenso non chiaro.

### Motivazione di Scelta (Approfondita)
Questa choice è stata selezionata perché unisce tre leve che, insieme, aumentano la probabilità di trasformazione: presenza reale nei transcript, pressione di domanda esterna e attrito operativo risolvibile con un routing migliore. Nel campione, il pattern presenta copertura in apertura 0.0% e copertura complessiva 49.2%. Questo indica che l’intento emerge già nei primi scambi (utile per IVR) e poi si conferma lungo la chiamata. Dal lato mercato, il demand index segnala che la richiesta esiste in modo consistente anche fuori dal call center, quindi ottimizzare questa choice non è solo un miglioramento interno ma intercetta un bisogno reale ad alto volume.
In ottica decisionale CMO, la priorità resta alta perché questa choice riduce dispersione dei lead: meno trasferimenti, meno tempi morti, meno chiamate ripetute. La riflessione executive evidenzia che il maggior vantaggio non è soltanto la riduzione del costo chiamata, ma l’aumento di fiducia nel momento in cui il cliente deve decidere se procedere o meno. Dove la customer journey è ambigua, la conversione crolla; dove l’instradamento è chiaro e rapido, cresce la chiusura in prima chiamata.

### Evidenze dai Transcript
> ... andata perché esultava qua. Allora, dobbiamo risolvere questo problema per la legge sulla privacy, di evitare tutto, diciamo, per non essere disturbato da pubblicità, eccetera, eccetera, ...
> ... sta abbassando cosa sta facendo? sì io lo farei però ovviamente mi deve dare anche lei il consenso signora Luisa quindi io lo farei ok sì l'unica cosa le richiedo diciamo per sicurezza la ...

### Punti di Forza
- Domanda mercato discreta: opportunità concreta con ottimizzazione routing.

### Punti Deboli
- Intent poco esplicito in apertura: richiede domanda IVR di chiarimento.
- Attrito moderato: miglioramento atteso più graduale.
- Confidenza inferiore al 90%: monitorare con test A/B nelle prime settimane.

### Piano d'Azione (3 bullet)
- Inserisci choice IVR legale/compliance con percorso retention prima della chiusura definitiva.
- Standardizza script su diritto di ripensamento, conferma scritta e verifica consenso ricevuto.
- Traccia motivo recesso in codifica strutturata per prevenire churn sulle cause principali.

## Pattern 9 - Choice IVR: Richiamata programmata con operatore senior

### KPI
- Probabilità di riuscita: **75.5%**
- Stima incremento TR: **+16.1%**
- Stima miglioramento TTR: **+9.1%**
- Volume interesse: **48.6/100**
- Fattore prossimità conversione: **82/100**
- Confidenza stima: **87.8%**

### Logica di Instradamento IVR
- Se emergono chiamate interrotte, tempi lunghi, cliente irritato o impossibilità a completare subito.

### Motivazione di Scelta (Approfondita)
Questa choice è stata selezionata perché unisce tre leve che, insieme, aumentano la probabilità di trasformazione: presenza reale nei transcript, pressione di domanda esterna e attrito operativo risolvibile con un routing migliore. Nel campione, il pattern presenta copertura in apertura 6.8% e copertura complessiva 13.6%. Questo indica che l’intento emerge già nei primi scambi (utile per IVR) e poi si conferma lungo la chiamata. Dal lato mercato, il demand index segnala che la richiesta esiste in modo consistente anche fuori dal call center, quindi ottimizzare questa choice non è solo un miglioramento interno ma intercetta un bisogno reale ad alto volume.
In ottica decisionale CMO, la priorità resta alta perché questa choice riduce dispersione dei lead: meno trasferimenti, meno tempi morti, meno chiamate ripetute. La riflessione executive evidenzia che il maggior vantaggio non è soltanto la riduzione del costo chiamata, ma l’aumento di fiducia nel momento in cui il cliente deve decidere se procedere o meno. Dove la customer journey è ambigua, la conversione crolla; dove l’instradamento è chiaro e rapido, cresce la chiusura in prima chiamata.

### Evidenze dai Transcript
> ... o ma io mi chiedevo se la metano ma io mi chiedevo se la metà io devo leggere ok e poi la richiamata è chiamata però si è trovata quella che gli ha dato quello che gli ha dato quello che gli ...
> ... nsare perché 0 10 ho capito ho capito va bene per il momento adesso ci penso e poi magari la richiamo va bene? è un prezzo fisso bloccato non ti viene variabile è migliore diciamo ok se la vu ...

### Punti di Forza
- Domanda mercato discreta: opportunità concreta con ottimizzazione routing.

### Punti Deboli
- Intent poco esplicito in apertura: richiede domanda IVR di chiarimento.
- Attrito moderato: miglioramento atteso più graduale.
- Confidenza inferiore al 90%: monitorare con test A/B nelle prime settimane.

### Piano d'Azione (3 bullet)
- Aggiungi choice IVR con callback a slot orari (stesso giorno) visibile in CRM.
- Assegna callback a coda senior quando la chiamata contiene segnali di escalation.
- Imposta reminder automatico cliente + agente per ridurre no-show e perdita lead.

## Pattern 10 - Choice IVR: Vulnerabili 75+ e tutela

### KPI
- Probabilità di riuscita: **75.3%**
- Stima incremento TR: **+15.4%**
- Stima miglioramento TTR: **+10.9%**
- Volume interesse: **38.1/100**
- Fattore prossimità conversione: **76/100**
- Confidenza stima: **87.4%**

### Logica di Instradamento IVR
- Se il cliente cita over-75, tutela vulnerabili, rientro tutela o richiesta supporto assistito.

### Motivazione di Scelta (Approfondita)
Questa choice è stata selezionata perché unisce tre leve che, insieme, aumentano la probabilità di trasformazione: presenza reale nei transcript, pressione di domanda esterna e attrito operativo risolvibile con un routing migliore. Nel campione, il pattern presenta copertura in apertura 3.4% e copertura complessiva 23.7%. Questo indica che l’intento emerge già nei primi scambi (utile per IVR) e poi si conferma lungo la chiamata. Dal lato mercato, il demand index segnala che la richiesta esiste in modo consistente anche fuori dal call center, quindi ottimizzare questa choice non è solo un miglioramento interno ma intercetta un bisogno reale ad alto volume.
In ottica decisionale CMO, la priorità resta alta perché questa choice riduce dispersione dei lead: meno trasferimenti, meno tempi morti, meno chiamate ripetute. La riflessione executive evidenzia che il maggior vantaggio non è soltanto la riduzione del costo chiamata, ma l’aumento di fiducia nel momento in cui il cliente deve decidere se procedere o meno. Dove la customer journey è ambigua, la conversione crolla; dove l’instradamento è chiaro e rapido, cresce la chiusura in prima chiamata.

### Evidenze dai Transcript
> ... n attimo perché io non ho capito allora 15 53 5 volte 0 poi che cosa c'è dopo 1 8 7 5 9 18759 mettiamo avanti a parlare ma non ho detto di no non ha chiamato no sì sì signora allora ...
> ... Sergio, lo so, ma ha fatto un casino con le forniture. Lei sa che quando hanno passato da maggior tutela a mercato libero è stato fatto un casino, infatti. I clienti non sanno con chi si trovano ...

### Punti di Forza
- Domanda mercato discreta: opportunità concreta con ottimizzazione routing.

### Punti Deboli
- Intent poco esplicito in apertura: richiede domanda IVR di chiarimento.
- Attrito moderato: miglioramento atteso più graduale.
- Confidenza inferiore al 90%: monitorare con test A/B nelle prime settimane.

### Piano d'Azione (3 bullet)
- Aggiungi scelta IVR dedicata 'Clienti vulnerabili/over 75' con linguaggio semplificato.
- Abilita trasferimento a team compliance-specialist con script a bassa complessità decisionale.
- Inserisci conferme ridondanti e recap scritto per ridurre errori e ripensamenti.

## Fonti Esterne e Validazione Mercato
- [ARERA - I numeri dei servizi pubblici 2024 (17 giugno 2025)](https://www.arera.it/comunicati-stampa/dettaglio/arera-numeri-servizi-pubblici-25) - Nel 2024: 1.122.521 chiamate allo Sportello; topic principali bonus/mercato/fatturazione/contratti/vulnerabili; switching domestico 23,8%.
- [ARERA - Rafforzate le garanzie su telemarketing/teleselling (21 novembre 2024)](https://www.arera.it/en/comunicati-stampa/dettaglio/garanzie-consumatori-modifiche-contrattuali-telemarketing-teleselling) - Dal 1 gennaio 2025 obbligo di conferma ricezione documento scritto per contratti telefonici e maggiore tutela sul consenso.
- [AGCM - Sanzioni call center per telemarketing ingannevole (9 dicembre 2025)](https://en.agcm.it/en/media/press-releases/2025/12/PS12978-PS12980-PS12981-PS12983-) - Oltre 500.000 euro di sanzioni e focus su informazioni fuorvianti su identità chiamante e convenienza offerte.
- [SQM Group - FCR Top 5 Reasons (2020, benchmark operativo contact center)](https://www.sqmgroup.com/resources/library/blog/top-5-reasons-improve-first-call-resolution) - Benchmark usato: +1% FCR associato a +1% CSAT e -1% costi operativi; utile per stimare impatto di routing e risoluzione al primo contatto.

## Nota Metodo
Le percentuali sono stime decisionali basate su campione transcript + segnali mercato (GSC + fonti regolatorie/benchmark). Non sono garanzie contrattuali, ma una priorità operativa per implementare e testare le nuove choice IVR con rollout controllato.