## ADDED Requirements

### Requirement: Report HTML self-contained
Il sistema SHALL produrre un singolo file HTML con tutti i dati inlined, apribile da `file://` senza server né dipendenze di rete.

#### Scenario: Apertura da file system
- **WHEN** si apre il report con doppio click, offline
- **THEN** tutte le tabelle, i dati e le interazioni funzionano

#### Scenario: Condivisione
- **WHEN** il file HTML viene inviato a un collega
- **THEN** si apre completo, senza file di supporto

### Requirement: Intestazione metodologica
Il report SHALL dichiarare in testa, prima di qualsiasi tabella, che la classifica è pesata per volume di ricerca, con il volume totale del keyword-set e la data dei volumi usati. Se l'analisi segnala volumi datati, l'avviso SHALL comparire nella stessa posizione.

#### Scenario: Prima schermata
- **WHEN** il report si apre
- **THEN** volume totale del set e data dei volumi sono visibili senza scorrere, sopra la leaderboard

#### Scenario: Volumi datati
- **WHEN** l'analisi segnala uno scarto superiore a 90 giorni
- **THEN** l'avviso è mostrato in evidenza in testa al report

### Requirement: Sezione leaderboard domini
Il report SHALL mostrare la leaderboard domini con `traffic_share`, `presence` e `value_share`, numero keyword, coverage, quota di volume presidiato, posizione mediana, numero di #1, numero URL distinti e tipo attore, ordinata per `traffic_share` discendente, con toggle fra "tutte le keyword" e "solo generiche".

#### Scenario: Coda lunga leggibile a colpo d'occhio
- **WHEN** un dominio ha `presence` alta e `traffic_share` bassa
- **THEN** entrambe le colonne sono visibili sulla stessa riga, così che lo scarto sia leggibile senza calcoli

#### Scenario: Toggle segmento
- **WHEN** si passa a "solo generiche"
- **THEN** la tabella si ricalcola sui dati del segmento senza ricaricare la pagina

#### Scenario: Filtro per tipo attore
- **WHEN** si filtra per tipo `comparator`
- **THEN** la tabella mostra i soli domini di quel tipo mantenendo l'ordinamento per visibility

### Requirement: Sezione URL con copia
Il report SHALL mostrare la tabella URL-level con URL, dominio, numero keyword servite, volume presidiato, `traffic_share`, posizione migliore e mediana, e per ogni riga un controllo di copia dell'URL negli appunti. Le keyword servite da un URL, con posizione e volume, SHALL essere consultabili dalla riga.

#### Scenario: Copia singola
- **WHEN** si preme il controllo di copia su una riga
- **THEN** l'URL è negli appunti e la riga dà conferma visiva

#### Scenario: Keyword di un URL
- **WHEN** si espande una riga URL
- **THEN** si vedono le keyword che quell'URL serve, con posizione

### Requirement: Copia bulk chunkata
Il report SHALL offrire la copia in blocco degli URL, suddivisa in blocchi da 200 URL ordinati per visibility discendente, con blocchi etichettati in modo che il blocco corrente sia identificabile. La copia bulk SHALL rispettare i filtri attivi.

#### Scenario: 340 URL nel report
- **WHEN** si usa la copia bulk
- **THEN** sono offerti 2 blocchi, il primo con i 200 URL a visibility più alta

#### Scenario: Bulk su tipo filtrato
- **WHEN** è attivo il filtro sul tipo `comparator` e si usa la copia bulk
- **THEN** vengono copiati i soli URL dei domini di quel tipo

### Requirement: Copia resiliente in contesto non sicuro
Ogni azione di copia SHALL tentare l'API clipboard del browser e, in caso di indisponibilità o errore, SHALL ricorrere a un meccanismo di fallback; se anche il fallback fallisce, il report SHALL mostrare il testo già selezionato in un'area pronta per la copia manuale.

#### Scenario: Clipboard API non disponibile da file://
- **WHEN** il browser nega l'accesso agli appunti perché la pagina non è in secure context
- **THEN** la copia riesce comunque tramite fallback, oppure il testo è mostrato selezionato per la copia manuale, e mai un fallimento silenzioso

### Requirement: Export su file
Il sistema SHALL scrivere `exports/<YYYY-MM-DD>__<set-name>/urls.txt`, con un URL normalizzato per riga ordinato per visibility discendente, e `exports/<YYYY-MM-DD>__<set-name>/keywords.txt`, con una keyword per riga.

#### Scenario: Export generati
- **WHEN** l'analisi completa
- **THEN** entrambi i file esistono, senza righe vuote né duplicati

#### Scenario: Upload su Ahrefs
- **WHEN** `urls.txt` viene caricato in Ahrefs
- **THEN** ogni riga è un URL valido, senza virgolette, prefissi o numerazione

### Requirement: Avviso sul modello CTR
Il report SHALL dichiarare in testa che la curva CTR è un'assunzione e non una misura, riportando la quota organica assunta e il CTR di prima posizione, e SHALL spiegare che essendo un fattore di scala uniforme non influenza ordinamenti, quote e confronti.

#### Scenario: Lettura dei numeri assoluti
- **WHEN** il report si apre
- **THEN** l'avviso sul modello CTR è visibile prima delle tabelle, con la costante usata e dove modificarla

### Requirement: Legende delle colonne
Ogni tabella con metriche derivate SHALL essere accompagnata da una legenda che spiega ciascuna colonna, la formula che la produce e come leggerla. La legenda della tabella URL SHALL dichiarare che la colonna delle keyword del set è quella da incrociare col traffic value di Ahrefs.

#### Scenario: Colonna non ovvia
- **WHEN** si legge una colonna derivata come i clic stimati o la posizione mediana
- **THEN** la legenda sotto la tabella ne spiega formula e interpretazione, senza uscire dal report

### Requirement: Colonne assolute nelle tabelle
Le tabelle domini e URL SHALL mostrare i clic mensili stimati in valore assoluto, e la tabella domini anche il loro valore in euro, accanto alle metriche normalizzate.

#### Scenario: Lettura senza confronti
- **WHEN** si guarda un singolo dominio senza confrontarlo col leader
- **THEN** si legge quanto traffico stimato porta a casa in valore assoluto

### Requirement: Sezione cluster per topic
Il report SHALL mostrare i cluster `Parent Keyword` con volume aggregato, numero di keyword, traffic potential deduplicato e i domini che li presidiano, ordinati per volume di cluster discendente.

#### Scenario: Topic più grande
- **WHEN** si consulta la sezione cluster
- **THEN** il topic con volume aggregato maggiore è in cima, con i domini che lo presidiano

#### Scenario: Traffic potential di cluster
- **WHEN** un cluster raggruppa otto keyword
- **THEN** il suo traffic potential è mostrato una volta sola, non moltiplicato per il numero di keyword

### Requirement: Sezione domini da classificare
Il report SHALL elencare i domini con tipo `unclassified`, ordinati per visibility discendente, indicando il file da aggiornare per classificarli.

#### Scenario: Nessun dominio classificato
- **WHEN** `actor-types.json` è vuoto
- **THEN** il report funziona comunque e mostra tutti i domini nell'elenco da classificare, ordinati per visibility

### Requirement: Provenienza del report
Il report SHALL indicare data del run, nome del keyword-set, geo e lingua usate, numero di keyword raccolte, numero di keyword in errore e crediti consumati.

#### Scenario: Verifica della fonte
- **WHEN** si consulta l'intestazione del report
- **THEN** si legge quale snapshot lo ha generato e in che condizioni
