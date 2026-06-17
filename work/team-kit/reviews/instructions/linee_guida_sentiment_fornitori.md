# Linee Guida Sentiment - Commenti Fornitori

## 1) Scopo del documento
Questo documento serve solo a standardizzare il **voto sentiment del singolo commento** (`s_i` in `[-1,+1]`).

Non copre il clustering tematico né la formula finale di ranking/overall, gestiti in documenti separati:

```text
instructions/linee_guida_clustering_commenti_fornitori.md
instructions/metodo_punteggio_commenti_operativo.md
```

## 2) Output richiesto
Per ogni commento assegnare:
1. `s_i` (numero tra `-1` e `+1`)
2. `label` (`positivo`, `neutro`, `negativo`)
3. `motivazione breve` (1 riga: parole/segnali che hanno determinato il voto)

Soglie label consigliate:
1. `positivo` se `s_i > 0.15`
2. `negativo` se `s_i < -0.15`
3. `neutro` altrimenti

## 3) Principio di valutazione
Il sentiment misura il **tono verso il fornitore** nel commento:
1. Valutazione positiva dell'esperienza -> `s_i` > 0
2. Valutazione negativa dell'esperienza -> `s_i` < 0
3. Nessuna valutazione o domanda pura -> `s_i` ~ 0

### 3.1 Target del sentiment
Prima di assegnare il voto, identificare a chi è riferito il giudizio.
1. Contare solo il sentiment verso il fornitore analizzato.
2. Non penalizzare il fornitore per critiche rivolte a competitor, vecchio gestore, mercato, call center generici, marketing ESG in generale o altri utenti.
3. Se il commento contiene rumore polemico ma chiude con una valutazione esplicita positiva del fornitore, dare priorità alla valutazione diretta.
4. Se il bersaglio della critica è ambiguo, evitare estremi e aggiungere `review manuale`.

## 4) Scala pratica consigliata
Usare questa griglia per ridurre arbitrarietà:
1. `+1.00` molto positivo netto (elogio forte, nessuna criticità)
2. `+0.70` positivo forte
3. `+0.40` positivo moderato
4. `+0.20` positivo lieve
5. `0.00` neutro/informativo
6. `-0.20` negativo lieve
7. `-0.40` negativo moderato
8. `-0.70` negativo forte
9. `-1.00` molto negativo netto (grave disservizio/rifiuto totale)

### 4.1 Calibrazione dell'intensità
Non comprimere tutti i commenti positivi dettagliati intorno a `+0.40`.
1. Un elogio breve senza dettagli resta di solito tra `+0.20` e `+0.45`.
2. Due o più evidenze concrete positive (`prezzi`, `assistenza`, `chiarezza`, `cambio tariffa`, `risparmio`) portano spesso a `+0.60` / `+0.80`.
3. Esperienza lunga, raccomandazione esplicita e assenza di problemi possono arrivare a `+0.80` / `+0.95`.
4. Limiti minori o caveat non centrali abbassano leggermente, ma non devono cancellare il sentiment principale.

### 4.2 Coerenza relativa tra commenti
Prima di finalizzare un batch, confrontare commenti simili tra loro.
1. `molto bene + risparmio` deve stare almeno nella fascia positivo forte se il beneficio è diretto (`+0.65` / `+0.75`).
2. `mai avuto problemi` su esperienza lunga vale più di un generico `mi trovo bene`.
3. `cambio tariffa riuscito/facile` è un segnale operativo concreto, non solo lessico positivo.
4. `consigliato` aumenta il voto solo se supportato da esperienza o benefici concreti.
5. Un caveat come `non i più bassi`, `non hanno un'app`, `offerte migliori altrove` di solito riduce di `0.05` / `0.10`, non di più, se il giudizio principale resta positivo.
6. Se due commenti hanno pari intensità lessicale, dare più peso a quello con più prove osservabili: durata, risparmio quantificato, assistenza, assenza di problemi, processo completato.
7. Un consiglio operativo utile ai clienti esistenti (`basta un messaggio`, `farsela applicare`, `condizioni migliori`) è almeno positivo moderato/forte (`+0.55` / `+0.65`) anche senza formule come `mi trovo benissimo`.
8. `mi trovo bene` + mancata risposta dell'assistenza resta vicino al neutro (`0.00` / `+0.10`), perché il giudizio positivo è compensato da una criticità diretta sul servizio.

### 4.3 Calibrazione dei commenti negativi
Per dataset con prevalenza negativa, non comprimere tutto tra `-0.60` e `-0.90`.
1. Costo alto semplice o dubbio su prezzo/bolletta -> negativo lieve/moderato (`-0.20` / `-0.45`).
2. Prezzo più alto della concorrenza + consiglio di cambiare/scappare -> negativo forte (`-0.55` / `-0.75`).
3. Costi fissi percepiti come abuso, `salasso`, fine offerta cara -> negativo forte (`-0.65` / `-0.85`).
4. Assistenza inefficace con chiamate ripetute, nessuna risposta o informazioni assenti -> negativo moderato/forte (`-0.45` / `-0.70`).
5. Accuse di truffa, denuncia, Antitrust, metodi estortivi, switch illecito -> negativo molto forte (`-0.80` / `-1.00`).
6. Critica reputazionale generica o insulto non legato a esperienza cliente -> negativo moderato (`-0.30` / `-0.55`), salvo accuse gravi.
7. Utenza bloccata, distacco, assenza di luce/gas, attivazione ferma o disservizio grave con impatto familiare/lavorativo -> negativo molto forte (`-0.80` / `-1.00`).
8. Telemarketing insistente, molestie telefoniche, sospetta violazione privacy o chiamate dopo variazioni contrattuali -> negativo forte/molto forte (`-0.65` / `-0.95`) se attribuito al fornitore.

### 4.4 Casi FUI, doppia fatturazione e responsabilità mista
Quando il commento parla di Fornitura di Ultima Istanza, doppie fatture o passaggi tra operatori, separare il disagio generale dal giudizio verso il fornitore analizzato.
1. Fornitore citato solo come FUI/operatore tecnico, senza colpa diretta -> neutro o quasi neutro (`-0.05` / `+0.05`).
2. Situazione negativa con responsabilità incerta o condivisa -> negativo lieve (`-0.10` / `-0.35`).
3. Bolletta inattesa o timore di doppio pagamento attribuito anche al fornitore -> negativo lieve/moderato (`-0.20` / `-0.45`).
4. Se il commento attribuisce chiaramente la causa a un altro operatore, non trasferire automaticamente il sentiment negativo al fornitore analizzato.
5. Se il fornitore analizzato è accusato direttamente di pratica scorretta nel passaggio, applicare le fasce negative forti della sezione precedente.

## 5) Regole linguistiche (core)

### 5.1 Lessico positivo
Esempi: `ottimo`, `impeccabile`, `consiglio`, `chiaro`, `veloce`, `trasparente`, `risparmio`, `mai avuto problemi`.

### 5.2 Lessico negativo
Esempi: `brutta esperienza`, `errore`, `fatturazione errata`, `conciliazione`, `non rispondono`, `problema`, `spam`, `non il massimo`.

### 5.3 Intensificatori
Parole che aumentano intensità:
- positivi: `molto`, `super`, `stra`, `davvero`
- negativi: `mai`, `assolutamente`, `terribile`, `inaccettabile`

### 5.4 Negazioni
La negazione può ribaltare il senso:
1. `non è male` -> lieve positivo
2. `non è trasparente` -> negativo
3. `mai avuto problemi` -> positivo forte (eccezione lessicale già nota)

### 5.5 Frasi avversative ("ma", "però", "tuttavia")
Dare più peso alla parte conclusiva se è chiaramente valutativa.
Esempi:
1. `prezzi buoni ma assistenza pessima` -> tendenzialmente negativo
2. `avevo dubbi, però mi sono trovato bene` -> tendenzialmente positivo

### 5.6 Domande pure
Se il testo è solo domanda/informazione senza giudizio: `s_i = 0`.

### 5.7 Pattern emersi da audit (prioritari)
Questi pattern hanno priorità superiore al semplice conteggio lessicale.
1. `tutto ok` + `grande vantaggio` + beneficio concreto -> positivo moderato/forte (`+0.30` a `+0.60`)
2. `spendo meno della metà` o riduzione molto forte del costo -> positivo forte (`+0.60` a `+0.90`)
3. `cambia oggi senza pensarci` / `consiglio netto di switch` -> positivo (`+0.40` a `+0.70`)
4. `non il massimo della trasparenza` + riferimento a prezzo/IVA/condizioni -> negativo moderato/forte (`-0.45` a `-0.75`)
5. `dubbio forte su onestà/claim` (es. green claim percepito come poco credibile) -> negativo moderato (`-0.40` a `-0.70`)
6. `miglior fornitore` / elogio assoluto non ambiguo -> positivo forte (`+0.70` a `+1.00`)

### 5.8 Pattern di contrasto (pro + cambio fornitore)
Caso tipico: `mi sono trovato bene, però/ma sono passato a X per tariffe`.
1. Non classificare come positivo forte.
2. Assegnare un voto vicino al neutro con lieve tilt negativo (`-0.20` a `-0.05`).
3. Se il testo mantiene elogio netto senza critica operativa, usare neutro-positivo lieve (`+0.05` a `+0.20`).

### 5.9 Problema risolto dal fornitore
Se il commento cita un errore/problema ma racconta che il fornitore lo ha intercettato, risolto o compensato bene, non trattare automaticamente il commento come negativo.
1. Problema grave non risolto o gestito male -> negativo (`-0.50` a `-1.00`).
2. Problema reale ma risolto correttamente, con tono finale positivo -> neutro/positivo lieve o moderato (`+0.10` a `+0.40`).
3. Problema risolto in modo eccellente con proattività/sconto/assistenza chiara -> positivo moderato/forte (`+0.40` a `+0.70`).
4. Frasi come `niente da dire`, `se ne sono accorti loro`, `mi hanno fatto uno sconto` sono segnali di recupero positivo.

### 5.10 Parole negative riferite ad altri target
Termini negativi come `spam`, `fregarti`, `greenwashing`, `bollette milionarie`, `rotture`, `problemi` non bastano da soli per abbassare `s_i`.
1. Se descrivono competitor, vecchio gestore o mercato: peso nullo o molto basso sul sentiment del fornitore.
2. Se descrivono un rischio evitato grazie al fornitore: possono rafforzare il sentiment positivo.
3. Se descrivono direttamente il fornitore: applicare il peso negativo normale.
4. Se descrivono una situazione di sistema (`FUI`, doppia fattura, passaggio tecnico, distributore, ARERA), annotare `target_scope` come `misto` o `indiretto` e ridurre l'intensità se manca accusa diretta.

### 5.11 Elogio breve ma netto
Commenti brevi con giudizio diretto non sono automaticamente estremi, ma non vanno sottostimati.
1. `ottimo`, `consiglio`, `mi trovo bene` senza altri dettagli -> positivo lieve/moderato (`+0.20` a `+0.45`).
2. `ottima esperienza` + `mai avuto problemi` -> positivo moderato/forte (`+0.50` a `+0.75`).
3. `miglior fornitore`, `perfetto`, `impeccabile` con tono assoluto -> positivo forte/molto forte (`+0.70` a `+1.00`).

### 5.12 Pattern negativi operativi ricorrenti
Questi casi vanno trattati come segnali concreti, non come semplice sfogo lessicale.
1. Account/app/area riservata bloccati che impediscono di vedere o pagare bollette -> negativo moderato/forte (`-0.45` a `-0.75`).
2. Cessazione/disdetta/voltura/subentro non completati dopo molte chiamate o PEC -> negativo forte (`-0.65` a `-0.85`).
3. Installazioni, caldaie, climatizzatori, fotovoltaico o wallbox pagati ma non completati -> negativo forte/molto forte (`-0.70` a `-0.95`).
4. Rateizzazione negata, recupero crediti o diffide su importi contestati -> negativo forte (`-0.65` a `-0.90`).
5. `complimenti`, `bravi`, `divertimento`, `grazie` accompagnati da disservizio o bolletta anomala sono spesso sarcasmo: applicare il senso implicito negativo.

## 6) Casi misti (pro + contro)
Quando ci sono aspetti positivi e negativi nello stesso commento:
1. non usare estremi
2. assegnare valore intermedio (`-0.30`, `+0.20`, ecc.)
3. motivare quale parte pesa di più

Regola rapida:
1. pro prevalenti -> `+0.10` a `+0.40`
2. contro prevalenti -> `-0.10` a `-0.40`
3. equilibrio reale -> `0`

Correzione pratica:
1. Se ci sono molti segnali positivi concreti (`assistenza rapida`, `chiara`, `onesta`, `prezzi bassi`, `mai avuto problemi`, `consiglio`) e un solo limite minore, restare positivi (`+0.40` a `+0.70`).
2. Se il limite è solo assenza di app, prezzo non il migliore o cambio per offerta più bassa altrove, non trasformare il commento in negativo forte.
3. Se l'ultima frase è una valutazione diretta del fornitore, usarla come segnale forte ma non ignorare il resto del testo.

## 7) Ambiguità, ironia e rumore

### 7.1 Ironia/sarcasmo
Se ironia chiara, valutare il significato implicito.
Se dubbio reale, evitare estremi e segnalare `review manuale`.

### 7.2 Commenti off-topic
Se non giudicano il fornitore, classificare neutro (`0`) o escludere a monte secondo policy dataset.

### 7.3 Commenti duplicati/quasi duplicati
Non cambiano il voto del singolo commento, ma vanno marcati per deduplica in fase successiva.

### 7.4 Esclusioni pre-annotazione
Prima di assegnare `s_i`, escludere i commenti che non devono entrare nel dataset sentiment.
1. Se il commento contiene riferimenti a `wattene.it` o `Wattene.it`, rimuovere il commento dall'analisi.
2. Non assegnare score neutro a questi casi: vanno proprio esclusi a monte.
3. Motivazione esclusione consigliata: `riferimento a wattene.it`.

## 8) Errori comuni da evitare
1. Falso neutro per varianti morfologiche (`miglior` vs `migliore`)
2. Dare `0` a un commento con giudizio forte implicito
3. Ignorare negazioni (`non chiaro` ≠ `chiaro`)
4. Sovrastimare slogan brevi (`top`, `ottimo`) senza contesto: positivo sì, ma non sempre estremo
5. Trattare come negativo una semplice richiesta informazioni
6. Trattare come neutri frasi con segnale economico molto forte (`spendo meno della metà`)
7. Trattare come neutri call-to-action esplicite (`cambia subito`, `senza pensarci`)
8. Sottostimare critiche di trasparenza con elementi concreti (IVA, condizioni poco chiare, fattura)
9. Penalizzare il fornitore per parole negative riferite a competitor o contesto generale
10. Classificare come negativo un errore risolto bene e raccontato con tono positivo
11. Abbassare troppo commenti molto positivi solo perché includono un limite minore (`non il più basso`, `non hanno un'app`)
12. Far dominare una premessa polemica quando la valutazione diretta finale verso il fornitore è chiara

## 9) Dizionario minimo consigliato (da versionare)

### Positivo (seed)
`ottimo`, `ottima`, `ottimi`, `ottime`, `bene`, `benissimo`, `consiglio`, `consigliato`, `impeccabile`, `veloce`, `rapida`, `chiara`, `trasparente`, `onesto`, `onesta`, `oneste`, `risparmio`, `conveniente`, `competitivo`, `perfetto`, `soddisfatto`, `miglior`, `migliore`, `migliori`, `mai avuto problemi`, `niente da dire`, `tutto ok`, `grande vantaggio`, `spendo meno della metà`, `cambia oggi`, `senza pensarci`, `senza sorprese`, `persone vere`, `meno frizioni`.

### Negativo (seed)
`brutta esperienza`, `errore`, `errata`, `conciliazione`, `non mi hanno mai risposto`, `non rispondono`, `non il massimo`, `non il massimo della trasparenza`, `problema`, `problemi`, `spam`, `fregatura`, `fregarti`, `pessimo`, `inaccettabile`, `dubitato`, `difficile da pensare`, `greenwashing`, `bollette milionarie`, `non hanno un'app`.

Nota target: le parole negative del seed vanno applicate solo quando si riferiscono al fornitore valutato. Se sono riferite a competitor/mercato o a un rischio evitato, non devono abbassare automaticamente `s_i`.

Nota: il dizionario va aggiornato periodicamente con termini osservati nei vostri dati reali.

## 10) Procedura operativa consigliata
1. Leggere il commento completo
2. Evidenziare segnali positivi/negativi
3. Verificare negazioni e connettivi avversativi
4. Identificare il target del giudizio (`diretto`, `misto`, `indiretto`)
5. Assegnare `s_i` dalla scala
6. Salvare una motivazione breve

Formato suggerito per riga:
`comment_id | s_i | label | target_scope | trigger_positivi | trigger_negativi | nota`

## 11) QA minimo (consigliato)
1. Doppia annotazione su campione (10-20%)
2. Revisione disaccordi > `0.30` su `s_i`
3. Aggiornamento lessico con i casi di errore
4. Versionamento (`sentiment_guidelines_v1`, `v1.1`, ...)
5. Dopo ogni batch, verificare se sono emersi nuovi pattern utili e aggiornare questa guida prima dell'analisi successiva.

## 12) Esempi rapidi
1. "Assistenza impeccabile, rispondono subito" -> `+0.70`
2. "Prezzi non male ma bolletta poco chiara" -> `-0.20` o `0.00` (misto)
3. "Fatturazione errata, ho dovuto fare conciliazione" -> `-0.90`
4. "Qualcuno sa dove vedere il costo kWh in bolletta?" -> `0.00`
5. "Miglior fornitore della storia" -> `+0.70` / `+1.00` a seconda del contesto
6. "Tutto ok, grande vantaggio cambiare tariffa in 2 minuti" -> `+0.40` / `+0.60`
7. "Con l'elettricità uguale, col gas spendo meno della metà" -> `+0.60` / `+0.80`
8. "Io mi sono trovato bene, ma sono passato a X per tariffe" -> `-0.20` / `-0.05`
9. "Non il massimo della trasparenza su clienti privati" -> `-0.50` / `-0.70`
10. "Avevano commesso un errore ma mi hanno contattato loro, quindi niente da dire" -> `+0.10` / `+0.35`
11. "Non rischi bollette milionarie o fregature; con loro mi trovo benissimo" -> `+0.40` / `+0.70`
12. "Critico il green marketing in generale, comunque ce l'ho ed è ottimo" -> `+0.30` / `+0.60`
13. "Molto bene, assistenza ottima e chiara, unico limite: non hanno un'app" -> `+0.45` / `+0.70`
14. "Consiglio ai clienti di guardare le tariffe nuove: basta un messaggio per farsele applicare" -> `+0.55` / `+0.65`
15. "Mi trovo bene, anche se non mi hanno mai risposto su WhatsApp" -> `0.00` / `+0.10`
16. "Prezzo più alto della concorrenza, scappa" -> `-0.65` / `-0.80`
17. "Antitrust/sanzione/pratiche aggressive" -> `-0.80` / `-0.95`
18. "Sono finito in FUI con X, ma il casino lo ha fatto Y" -> `-0.05` / `-0.25` verso X, più negativo verso Y
19. "Bolletta inattesa da X e rischio doppio pagamento" -> `-0.20` / `-0.45`

## 13) Audit Excel Octopus - lezioni operative
Dall'audit di `octopus_sentiment_scores_revised_v2.xlsx` emergono controlli utili prima di congelare un dataset:
1. Verificare righe con molti trigger positivi ma `s_i < +0.50`.
2. Verificare righe con trigger positivi e `s_i <= 0`, perché spesso c'è un falso negativo dovuto a parole negative fuori target.
3. Verificare grandi delta (`|delta| >= 0.35`) tra versione precedente e nuova.
4. Separare `problema citato` da `problema non risolto`: non sono equivalenti.
5. Per ogni override manuale, compilare `note_review` con il pattern usato.

## 14) Miglioramento continuo della guida
Questa guida è operativa e deve migliorare con i dati reali.
1. Durante ogni nuova analisi, è consentito proporre e applicare piccoli perfezionamenti alle regole se emergono pattern ricorrenti o inconsistenze.
2. Ogni modifica deve restare generale, riutilizzabile e non cucita su un singolo commento isolato.
3. Se una modifica cambia il comportamento di scoring, indicarla nel report dell'analisi.
4. Non cambiare retroattivamente score già consegnati senza generare una nuova versione del file.

## 15) Parametri correnti per sentiment (oggi)
1. Range voto: `[-1,+1]`
2. Soglie label: `>0.15`, `<-0.15`, altrimenti neutro
3. Metodo: regole linguistiche + lessico versionato + revisione manuale casi ambigui

Questa guida deve restare focalizzata sul voto sentiment del singolo commento.
