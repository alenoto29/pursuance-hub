# Linee Guida Clustering - Commenti Fornitori

## 1) Scopo del documento
Questo documento standardizza l'assegnazione del **cluster tematico** ai commenti sui fornitori energia/telco/servizi collegati.

Il clustering risponde alla domanda:

```text
Qual è il tema principale del commento?
```

Non assegna il sentiment e non calcola il punteggio finale.

Documenti collegati:
1. clustering: `instructions/linee_guida_clustering_commenti_fornitori.md`
2. sentiment: `instructions/linee_guida_sentiment_fornitori.md`
3. formula finale: `instructions/metodo_punteggio_commenti_operativo.md`

## 2) Pipeline completa
Il flusso standard è:

1. ricevere commenti grezzi;
2. pulire duplicati tecnici, righe vuote e contenuti non utilizzabili;
3. applicare queste linee guida per assegnare il cluster;
4. salvare un export dei commenti clusterizzati;
5. applicare le linee guida sentiment per assegnare `s_i`;
6. assegnare `q_i` e `r_i`;
7. applicare la formula finale.

Regola importante:
- un commento deve avere **un solo cluster primario**;
- eventuali temi secondari vanno salvati in `cluster_secondario` o `note_cluster`, ma non entrano nei pesi della formula.
- l'export clustering è obbligatorio perché serve anche per mostrare i commenti negli H2 corretti della pagina recensione.

## 3) Output richiesto
L'output clustering deve essere salvato come file auditabile, preferibilmente in Excel leggibile e Markdown/CSV.

Esempi:

```text
fornitore_clustering_export_v1_readable.xlsx
fornitore_clustering_export_v1.md
fornitore_clustering_export_v1.csv
```

Per ogni commento assegnare:

| Campo | Obbligatorio | Note |
|---|---|---|
| `cluster` | sì | Uno dei 5 cluster ammessi |
| `cluster_confidence` | consigliato | `alta`, `media`, `bassa` |
| `cluster_motivo` | consigliato | 1 riga con il motivo dell'assegnazione |
| `cluster_secondario` | facoltativo | Solo se il commento ha un tema forte ma non prevalente |
| `review_cluster` | consigliato | `true` per casi ambigui |

Formato consigliato:

```text
comment_id | cluster | cluster_confidence | cluster_secondario | cluster_motivo | review_cluster
```

## 4) Cluster ammessi
Ogni commento incluso deve essere assegnato a uno solo di questi cluster:

| Cluster | Peso formula | Tema principale |
|---|---:|---|
| Tariffe e risparmio | 0.30 | prezzo, costo, bolletta alta/bassa, convenienza, rincari, offerte |
| Assistenza e cambio tariffa | 0.30 | servizio clienti, canali di contatto, reclami, PEC, rateizzazioni, cambio tariffa sullo stesso fornitore |
| App, bolletta e digitale | 0.15 | app, sito, area clienti, login, bolletta/fattura come documento, autolettura digitale |
| Attivazione e cambio fornitore | 0.15 | switch, voltura, subentro, allaccio, disdetta, cessazione, migrazione, nuova attivazione |
| Reputazione e trasparenza | 0.10 | fiducia, accuse generali, pratiche scorrette, telemarketing, truffa, sostenibilità, serietà aziendale |

## 5) Principio guida
Assegnare il cluster in base al **problema o beneficio principale raccontato**, non alla parola più frequente.

Operativamente, leggere il commento e chiedersi:
1. qual è la frase senza cui il commento cambierebbe significato?
2. quale beneficio/problema l'utente sta usando come motivo principale per consigliare o sconsigliare?
3. quale tema è solo supporto o dettaglio secondario?

Esempi:
1. `bolletta altissima e nessuno risponde` -> se il focus è l'importo, `Tariffe e risparmio`; se il focus è l'assenza di risposta, `Assistenza e cambio tariffa`.
2. `non riesco ad accedere all'app per vedere la bolletta` -> `App, bolletta e digitale`, anche se cita bolletta.
3. `voltura ferma da un mese e call center inutile` -> `Attivazione e cambio fornitore`, perché il problema principale è la voltura.
4. `mi chiamano ogni giorno per farmi cambiare contratto` -> `Reputazione e trasparenza`, perché è pratica commerciale/telemarketing.
5. `ottimo fornitore, se esce tariffa migliore te la cambiano senza storie; bollette chiare e assistenza veloce` -> `Assistenza e cambio tariffa`, con `App, bolletta e digitale` come secondario, perché il beneficio distintivo è il cambio tariffa gestito bene.

## 6) Regole di priorità per commenti multi-tema
Quando un commento parla di più temi, usare questa gerarchia decisionale.

### 6.1 Processo bloccato batte canale di assistenza
Se il commento riguarda un processo operativo non completato, assegnare al processo anche se cita assistenza.

Esempi:
1. voltura, subentro, allaccio, attivazione, disdetta, cessazione -> `Attivazione e cambio fornitore`;
2. cambio tariffa interno, rateizzazione, rettifica, reclamo, PEC, risposta operatore -> `Assistenza e cambio tariffa`.

Nota:
- la frase `sono passato a X` da sola non basta per usare `Attivazione e cambio fornitore`;
- usare `Attivazione e cambio fornitore` solo se il commento parla del processo di passaggio/attivazione o lo usa come informazione principale;
- se `sono passato a X` introduce una valutazione generale dopo anni di esperienza, valutare `Reputazione e trasparenza` o il tema concreto citato.

### 6.1.1 Cambio tariffa interno batte bolletta chiara/app
Se il commento elogia o critica la possibilità di cambiare tariffa/offerta restando con lo stesso fornitore, usare `Assistenza e cambio tariffa` anche quando cita bollette chiare, app o assistenza veloce.

Esempi:
1. `se esce una tariffa migliore te la cambiano senza fare storie` -> `Assistenza e cambio tariffa`;
2. `basta un messaggio WhatsApp per farsi applicare la nuova offerta` -> `Assistenza e cambio tariffa`;
3. `ho visto un'offerta più conveniente, ho scritto e dal mese dopo era attiva` -> `Assistenza e cambio tariffa`;
4. `bollette chiare e app ok, ma il vero vantaggio è cambiare tariffa facilmente` -> `Assistenza e cambio tariffa`, con `App, bolletta e digitale` secondario.

Usare `Tariffe e risparmio` solo se il commento si concentra soprattutto sul prezzo dell'offerta, non sul processo di cambio.

### 6.2 Strumento digitale batte tema visualizzato nello strumento
Se il problema è accesso, app, sito, portale o area clienti, assegnare a `App, bolletta e digitale` anche se l'utente vuole vedere bollette o consumi.

Esempi:
1. `non entro nell'area riservata per vedere le fatture` -> `App, bolletta e digitale`;
2. `l'app si blocca durante la ricarica` -> `App, bolletta e digitale`;
3. `non posso scaricare l'ultima bolletta dopo cessazione` -> `App, bolletta e digitale`, salvo che il focus sia la cessazione stessa.

### 6.3 Prezzo esplicito batte reputazione generica
Se il commento contiene importi, tariffe, rincari, prezzo kWh/Smc, costi fissi o confronto economico, di norma usare `Tariffe e risparmio`.

Eccezione:
- se il prezzo è usato come prova di truffa/pratica scorretta più ampia, e il focus è l'accusa reputazionale, usare `Reputazione e trasparenza`.

### 6.4 Accuse gravi e pratiche commerciali vanno in reputazione
Usare `Reputazione e trasparenza` quando il commento parla soprattutto di:
1. truffa, frode, denuncia, Antitrust, pratiche aggressive;
2. telemarketing insistente, chiamate moleste, privacy;
3. serietà aziendale, fiducia, affidabilità generale;
4. sostenibilità, green claim, etica, immagine pubblica;
5. raccomandazioni generali tipo `state lontani`, se non legate a un singolo processo più specifico.

### 6.5 Bolletta come importo vs bolletta come documento
Distinguere due casi:
1. `bolletta alta`, `bolletta da 500 euro`, `costi fissi`, `prezzo al kWh` -> `Tariffe e risparmio`;
2. `non vedo la bolletta`, `fattura non scaricabile`, `voci poco chiare`, `bolletta errata da rettificare` -> valutare tra `App, bolletta e digitale` e `Assistenza e cambio tariffa`.

Regola pratica:
- se il problema è capire/visualizzare/scaricare -> `App, bolletta e digitale`;
- se il problema è contestare/rettificare/farsi rispondere -> `Assistenza e cambio tariffa`;
- se il problema è quanto costa -> `Tariffe e risparmio`.

### 6.6 Commenti a lista di pregi o difetti
Quando un commento elenca molti aspetti positivi o negativi, non scegliere il cluster sommando keyword.

Regola operativa:
1. cercare il tema introdotto da formule come `il vantaggio è`, `il problema è`, `il punto è`, `soprattutto`, `per questo`, `anche queste cose hanno valore`;
2. se c'è un esempio operativo concreto, preferirlo a elogi generici;
3. se nessun tema prevale, usare il primo tema concreto e mettere gli altri in `cluster_secondario`;
4. se due temi sono equivalenti, usare `cluster_confidence = bassa` e `review_cluster = true`.

Esempi:
1. `prezzi buoni, bollette chiare, assistenza veloce` -> se non c'è focus prevalente, `Tariffe e risparmio` come primario e gli altri secondari.
2. `prezzi buoni, ma il vero vantaggio è che ti cambiano tariffa via WhatsApp` -> `Assistenza e cambio tariffa`.
3. `app ottima, bollette chiare, mai avuto problemi` -> `App, bolletta e digitale`.
4. `società seria, prezzi buoni e assistenza presente` -> se il focus è fiducia/serietà, `Reputazione e trasparenza`; se il focus è prezzo, `Tariffe e risparmio`.

### 6.7 Problemi tecnici di fornitura già attiva
Se il commento parla di potenza, contatore che salta, letture tecniche, guasti o qualità della fornitura già attiva, scegliere il cluster in base all'azione principale richiesta.

Regola pratica:
1. se è un problema da segnalare o far risolvere al fornitore -> `Assistenza e cambio tariffa`;
2. se riguarda un nuovo allaccio, una riattivazione o un aumento potenza richiesto -> `Attivazione e cambio fornitore`;
3. se riguarda solo il costo collegato al problema -> `Tariffe e risparmio`.

Esempi:
1. `ho un contratto da 6 kW e il contatore salta con il condizionatore` -> `Assistenza e cambio tariffa`, perché è un reclamo tecnico su fornitura attiva.
2. `aumento potenza chiesto da due mesi e non completato` -> `Attivazione e cambio fornitore`.
3. `nuovo contatore e bolletta stimata troppo alta` -> `Tariffe e risparmio` se il focus è il costo; `Assistenza e cambio tariffa` se il focus è la rettifica.

## 7) Definizione operativa dei cluster

### 7.1 Tariffe e risparmio
Usare quando il cuore del commento è economico.

Segnali tipici:
- prezzo, costo, tariffa, offerta, materia energia, kWh, Smc, commercializzazione;
- bollette alte/basse, rincari, salasso, risparmio, convenienza;
- confronto economico tra fornitori;
- cambio fornitore motivato principalmente da prezzo;
- promozioni, prezzo fisso/variabile, offerte migliori.

Esempi:
1. `Pago 500 euro al mese vivendo da sola` -> `Tariffe e risparmio`.
2. `Ho bloccato luce a 0,11 €/kWh e gas a 0,37 €/Smc` -> `Tariffe e risparmio`.
3. `Sono passato a X perché costava la metà` -> `Tariffe e risparmio`.
4. `Costi fissi assurdi anche senza consumi` -> `Tariffe e risparmio`.

Non usare se:
- la bolletta è citata solo perché non scaricabile o non visibile;
- l'importo è secondario rispetto a un'accusa di truffa o pratica scorretta.

### 7.2 Assistenza e cambio tariffa
Usare quando il cuore del commento è l'interazione con il fornitore dopo o durante il contratto.

Segnali tipici:
- servizio clienti, call center, chat, WhatsApp, email, PEC, negozio fisico;
- operatori competenti/incompetenti, maleducati, assenti;
- reclami, solleciti, risposte mancate, ticket;
- rateizzazioni, rettifiche, rimborsi, diffide, recupero crediti;
- cambio tariffa con lo stesso fornitore.

Esempi:
1. `Ho scritto su WhatsApp e mi hanno cambiato tariffa dal mese dopo` -> `Assistenza e cambio tariffa`.
2. `Non rispondono alle PEC e ogni operatore dice una cosa diversa` -> `Assistenza e cambio tariffa`.
3. `Mi hanno concesso la rateizzazione ma continuo a ricevere solleciti` -> `Assistenza e cambio tariffa`.
4. `Assistenza eccezionale, informazioni chiare` -> `Assistenza e cambio tariffa`.

Non usare se:
- l'assistenza è citata solo come conseguenza di una voltura/subentro/allaccio bloccato: in quel caso spesso prevale `Attivazione e cambio fornitore`.

### 7.3 App, bolletta e digitale
Usare quando il cuore del commento è l'esperienza digitale o documentale.

Segnali tipici:
- app, sito, portale, area clienti, area riservata, login, migrazione account;
- visualizzazione bollette, fatture, consumi, autolettura;
- blocchi tecnici, errori, aggiornamenti app, ricariche da app;
- chiarezza delle voci in bolletta;
- fatture non accessibili dopo cessazione.

Esempi:
1. `App 9/10, mai avuto problemi` -> `App, bolletta e digitale`.
2. `Non riesco ad accedere all'area personale da mesi` -> `App, bolletta e digitale`.
3. `Non vedo le fatture dopo la cessazione` -> `App, bolletta e digitale`.
4. `Bolletta chiara nelle voci di costo` -> `App, bolletta e digitale`.

Non usare se:
- il tema è solo il prezzo della bolletta, non il documento;
- il problema digitale è marginale rispetto a una pratica di attivazione bloccata.

### 7.4 Attivazione e cambio fornitore
Usare quando il cuore del commento è un processo di ingresso, uscita o modifica anagrafica/tecnica della fornitura.

Segnali tipici:
- attivazione, switch, cambio fornitore, passaggio da/a altro operatore;
- voltura, subentro, allaccio, nuovo contatore, aumento potenza;
- disdetta, cessazione, recesso, chiusura contratto;
- FUI, doppia fatturazione da passaggio, contratto in limbo;
- migrazione fibra, modem, installazione nuova linea se il focus è il passaggio.

Esempi:
1. `Mi hanno attivato tutto senza telefonate, zero problemi` -> `Attivazione e cambio fornitore`.
2. `Voltura ferma da 4 mesi` -> `Attivazione e cambio fornitore`.
3. `Allaccio gas bloccato e siamo senza fornitura` -> `Attivazione e cambio fornitore`.
4. `Sono passato da Enel a Eni e ora ho problemi di disdetta` -> `Attivazione e cambio fornitore`.

Non usare se:
- il commento parla di cambio tariffa restando con lo stesso fornitore: usare `Assistenza e cambio tariffa`;
- il cambio fornitore è citato solo perché l'offerta costa meno: spesso prevale `Tariffe e risparmio`.

### 7.5 Reputazione e trasparenza
Usare quando il cuore del commento è fiducia, correttezza o percezione complessiva del brand.

Segnali tipici:
- serio, affidabile, trasparente, onesto, garanzia;
- truffa, frode, denuncia, Antitrust, pratiche aggressive;
- telemarketing, chiamate moleste, privacy, call center sospetti;
- sostenibilità, energia green, etica, iniziative sociali;
- consigli generali non ancorati a un singolo tema operativo.

Esempi:
1. `Società molto seria, ha rispettato il contratto durante la pandemia` -> `Reputazione e trasparenza`.
2. `Attenzione ai call center, mi sembra una truffa` -> `Reputazione e trasparenza`.
3. `Antitrust ha sanzionato il fornitore per pratiche aggressive` -> `Reputazione e trasparenza`.
4. `Li scelgo anche per sostenibilità e iniziative sociali` -> `Reputazione e trasparenza`.

Non usare se:
- il commento contiene un problema operativo specifico più forte: bolletta, app, voltura, assistenza.

## 8) Casi speciali

### 8.1 FUI, doppie fatture e operatori multipli
Per FUI, liquidazioni operatori, doppie fatture o passaggi forzati:
1. se il focus è il passaggio/fornitura temporanea -> `Attivazione e cambio fornitore`;
2. se il focus è pagare due bollette/importi anomali -> `Tariffe e risparmio`;
3. se il focus è assistenza/reclamo/storno -> `Assistenza e cambio tariffa`;
4. se il commento accusa pratica scorretta o illecita -> `Reputazione e trasparenza`.

### 8.2 Domande pure
Le domande pure vanno comunque clusterizzate se hanno un tema chiaro.

Esempi:
1. `Dove vedo il prezzo kWh in bolletta?` -> `App, bolletta e digitale` o `Tariffe e risparmio` secondo focus.
2. `Conviene questa offerta?` -> `Tariffe e risparmio`.
3. `Come faccio una voltura?` -> `Attivazione e cambio fornitore`.

Il sentiment potrà poi essere `0`, ma il cluster resta utile per la distribuzione tematica.

### 8.3 Commenti brevissimi
Se il commento è brevissimo ma tematico, assegnare il cluster disponibile.

Esempi:
1. `Assistenza vergognosa` -> `Assistenza e cambio tariffa`.
2. `Bolletta altissima` -> `Tariffe e risparmio`.
3. `App pessima` -> `App, bolletta e digitale`.
4. `Società seria` -> `Reputazione e trasparenza`.

### 8.4 Commenti con competitor
Se il commento confronta più fornitori:
1. assegnare il cluster in base al tema del confronto;
2. annotare il competitor in `note_cluster` se utile;
3. non cambiare cluster solo perché compare un altro brand.

Esempi:
1. `Con Octopus spendo la metà rispetto a Sorgenia` -> `Tariffe e risparmio`.
2. `Con X assistenza rapida, con Y nessuno risponde` -> `Assistenza e cambio tariffa`.
3. `Sono passato da X a Y senza problemi` -> `Attivazione e cambio fornitore`.

### 8.5 Riferimenti a `wattene.it`
La policy dataset prevede esclusione dei commenti con riferimenti a `wattene.it`.

Regola:
- segnare `excluded = true`;
- non assegnare cluster definitivo;
- non mandare il commento alla formula.

## 9) Confidence e review manuale
Usare `cluster_confidence` per rendere auditabile la scelta.

| Confidence | Quando usarla |
|---|---|
| `alta` | Il tema principale è evidente e unico |
| `media` | Ci sono due temi, ma uno prevale chiaramente |
| `bassa` | Il commento è ambiguo, molto lungo, ironico o multi-tema |

Impostare `review_cluster = true` quando:
1. due cluster sono quasi equivalenti;
2. il commento è lungo e contiene più episodi;
3. ci sono più fornitori e il target non è chiaro;
4. il cluster scelto può cambiare il peso finale in modo rilevante;
5. il commento è molto negativo ma non è chiaro se parli del fornitore analizzato.

## 10) QA minimo prima del sentiment
Prima di passare alla sentiment analysis, controllare:

1. ogni commento incluso ha un solo `cluster` primario;
2. tutti i cluster appartengono alla lista ammessa;
3. i commenti esclusi non hanno cluster finale e non entrano nel calcolo;
4. i casi `cluster_confidence = bassa` sono stati rivisti;
5. non ci sono cluster usati come sentiment mascherato: positivo/negativo non decide il cluster;
6. domande pure e commenti neutri hanno comunque cluster se sono tematici;
7. i commenti multi-tema hanno `cluster_secondario` o `note_cluster` se utile;
8. il report finale indica eventuali regole nuove emerse dal batch.

## 11) Errori comuni da evitare
1. Mettere tutto ciò che cita `bolletta` in `Tariffe e risparmio`: prima capire se parla di importo, documento, accesso o rettifica.
2. Mettere tutto ciò che cita `call center` in `Assistenza`: se il problema principale è voltura/allaccio/subentro, può essere `Attivazione e cambio fornitore`.
3. Usare `Reputazione e trasparenza` come cestino per commenti difficili: usarlo solo quando il tema principale è fiducia/correttezza/pratica commerciale.
4. Lasciare commenti informativi senza cluster: se il tema è chiaro, clusterizzare anche se sentiment sarà neutro.
5. Cambiare cluster in base al sentiment: un elogio sui prezzi e una critica sui prezzi stanno entrambi in `Tariffe e risparmio`.
6. Duplicare lo stesso commento in più cluster nella formula: usare un solo cluster primario.
7. Penalizzare o premiare un cluster perché il commento è lungo: lunghezza e qualità si gestiscono dopo con `q_i`.

## 12) Esempi rapidi
| Commento sintetico | Cluster | Motivo |
|---|---|---|
| `Pago 500 euro al mese da sola` | Tariffe e risparmio | Focus su costo/importo |
| `Prezzo fisso 24 mesi, mi trovo bene` | Tariffe e risparmio | Focus su offerta/tariffa |
| `WhatsApp: mi hanno cambiato tariffa subito` | Assistenza e cambio tariffa | Cambio tariffa interno tramite assistenza |
| `Non rispondono alle PEC` | Assistenza e cambio tariffa | Canale reclamo/risposta |
| `Non entro nell'area riservata` | App, bolletta e digitale | Accesso digitale |
| `Bolletta chiara e app funziona` | App, bolletta e digitale | Documento/app |
| `Voltura ferma da mesi` | Attivazione e cambio fornitore | Processo di voltura |
| `Allaccio gas bloccato` | Attivazione e cambio fornitore | Processo tecnico di attivazione |
| `Antitrust, pratiche aggressive` | Reputazione e trasparenza | Accusa/pratica commerciale |
| `Call center mi stalkerizza` | Reputazione e trasparenza | Telemarketing/molestie |
| `Società molto seria` | Reputazione e trasparenza | Fiducia generale |

## 13) Miglioramento continuo
Questa guida va aggiornata quando emergono pattern ricorrenti.

Regole per aggiornare:
1. aggiungere solo regole generali e riutilizzabili;
2. non creare eccezioni per un singolo commento isolato;
3. documentare nel report se una nuova regola ha cambiato assegnazioni;
4. non modificare retroattivamente analisi già consegnate senza nuova versione.
