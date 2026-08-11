## ADDED Requirements

### Requirement: Keyword-set input
Il sistema SHALL leggere le keyword da un file di testo nominato sotto `keywords/`, una keyword per riga, ignorando righe vuote e righe che iniziano con `#`. Il nome del set SHALL derivare dal nome del file senza estensione ed essere usato per nominare snapshot ed export.

#### Scenario: File con commenti e righe vuote
- **WHEN** `keywords/es-alarmas.txt` contiene 76 keyword, 2 righe di commento e 3 righe vuote
- **THEN** il sistema raccoglie esattamente 76 keyword e nomina il set `es-alarmas`

#### Scenario: File assente o vuoto
- **WHEN** il file di keyword indicato non esiste, oppure non contiene keyword usabili
- **THEN** il sistema esce con errore esplicito che nomina il path atteso, prima di qualsiasi chiamata API

### Requirement: Geo e lingua configurabili
Il sistema SHALL leggere `gl` e `hl` da `config.json` e passarli a ogni query SERP. Il sistema MUST NOT avere geo o lingua hardcoded nel codice di fetch.

#### Scenario: Mercato spagnolo
- **WHEN** `config.json` contiene `{"gl": "es", "hl": "es"}`
- **THEN** ogni richiesta a Serper include `gl=es` e `hl=es`

#### Scenario: Config mancante o incompleta
- **WHEN** `config.json` non esiste o non contiene `gl`/`hl`
- **THEN** il sistema esce con errore che indica le chiavi mancanti, prima di qualsiasi chiamata API

### Requirement: Raccolta top-20 organici per keyword
Per ogni keyword il sistema SHALL recuperare 2 pagine SERP e persistere i risultati organici fino alla posizione assoluta 20, con posizione assoluta calcolata come `(page-1)*10 + position`. Il sistema MUST NOT paginare oltre 2 pagine.

#### Scenario: Posizione assoluta cross-page
- **WHEN** un risultato compare alla `position` 3 della pagina 2
- **THEN** viene persistito con posizione assoluta 13

#### Scenario: Solo risultati organici
- **WHEN** la risposta Serper contiene ads, knowledge panel, AI overview o altre SERP feature
- **THEN** vengono persistiti solo gli elementi organici, e nessuna feature non organica

### Requirement: Chiave API con fail-fast
Il sistema SHALL leggere `SERPER_API_KEY` da `serper.env` nella directory del progetto e SHALL uscire con messaggio esplicito se la chiave manca o è un placeholder, prima di qualsiasi chiamata API.

#### Scenario: Chiave assente
- **WHEN** `serper.env` non esiste
- **THEN** il sistema esce indicando di copiare `serper.env.example` e nessun credito viene consumato

### Requirement: Resilienza per keyword
Il sistema SHALL ritentare le richieste fallite con status 402, 429, 500, 502, 503, 504 fino a 3 tentativi con backoff esponenziale. In caso di fallimento persistente su una keyword, il sistema SHALL registrare un campo `error` per quella keyword e SHALL proseguire con le keyword restanti.

#### Scenario: Una keyword fallisce
- **WHEN** la keyword 12 su 76 fallisce dopo 3 retry
- **THEN** lo snapshot contiene quella keyword con `error` valorizzato, le altre 75 con risultati, e il run termina con exit code 0 segnalando il conteggio degli errori

### Requirement: Trasparenza sui costi
Il sistema SHALL stampare una stima dei crediti prima di iniziare il run e i crediti effettivamente consumati al termine, con il costo stimato in dollari.

#### Scenario: Stima pre-run
- **WHEN** si lancia un run su 76 keyword
- **THEN** il sistema stampa una stima di 152 crediti prima della prima chiamata

### Requirement: Snapshot immutabile datato
Il sistema SHALL scrivere lo snapshot in `data/runs/<YYYY-MM-DD>__<set-name>.json`. Un nuovo run nella stessa data sullo stesso set SHALL sovrascrivere quel file. Gli snapshot MUST NOT essere modificati dopo la scrittura da alcuno step successivo.

#### Scenario: Re-run stesso giorno
- **WHEN** si rilancia la raccolta su `es-alarmas` lo stesso giorno
- **THEN** `data/runs/<oggi>__es-alarmas.json` viene sovrascritto e nessun altro snapshot è toccato

#### Scenario: Analisi non muta lo snapshot
- **WHEN** l'analisi viene eseguita su uno snapshot esistente
- **THEN** il file dello snapshot resta byte-identico

### Requirement: Nessun dominio privilegiato
Lo snapshot MUST NOT contenere campi specifici di un dominio proprietario (rank, url o flag "nostro"). Tutti i domini SHALL essere trattati in modo identico nella raccolta.

#### Scenario: papernest.es nei risultati
- **WHEN** `papernest.es` compare fra i risultati organici
- **THEN** è persistito come qualsiasi altro dominio, senza campi o flag dedicati

### Requirement: Import metriche Ahrefs
Il sistema SHALL leggere un export Ahrefs Keywords Explorer da `data/volumes/<set>__ahrefs-<YYYY-MM-DD>.csv`, codificato UTF-16 e delimitato da tabulazione, e SHALL associare a ogni keyword dello snapshot i campi `volume`, `cpc`, `difficulty`, `parent_keyword`, `traffic_potential`, `intents` e `serp_features`. Il join SHALL avvenire sul testo esatto della keyword.

#### Scenario: Export UTF-16 tab-separated
- **WHEN** il CSV è UTF-16 LE con campi quotati separati da tab
- **THEN** viene letto correttamente e le keyword con accenti (`alarma hogareña`, `cámaras y alarmas para casas`) sono associate senza corruzione

#### Scenario: Metriche nello snapshot
- **WHEN** lo snapshot è scritto
- **THEN** ogni keyword riuscita porta `volume` numerico e le altre metriche importate, e nessuna porta `volume: null`

### Requirement: Join volumi completo o errore
Il sistema SHALL confrontare l'insieme delle keyword del file e quello del CSV e SHALL uscire con errore, elencando le keyword orfane in entrambe le direzioni, se i due insiemi differiscono. Il sistema MUST NOT proseguire con un join parziale né degradare il mismatch a warning.

#### Scenario: Keyword senza volume
- **WHEN** una keyword di `keywords.txt` non compare nel CSV
- **THEN** il sistema esce con errore nominando quella keyword, prima di consumare crediti

#### Scenario: Match completo
- **WHEN** le 76 keyword del file corrispondono alle 76 righe del CSV
- **THEN** il sistema procede alla raccolta

### Requirement: Data dei volumi tracciata
Lo snapshot SHALL registrare il nome del file volumi usato e la sua data, così che l'analisi possa rilevare uno scarto temporale fra volumi e raccolta SERP.

#### Scenario: Metadati volumi
- **WHEN** si ispeziona uno snapshot
- **THEN** contiene il riferimento al file volumi e alla sua data

### Requirement: Tagging keyword brand-bearing
Il sistema SHALL taggare ogni keyword con `brand_bearing: true` quando contiene uno dei termini elencati in `config.json` sotto `brand_terms`, altrimenti `false`. Nessuna keyword SHALL essere esclusa dalla raccolta per effetto del tag.

#### Scenario: Keyword con retailer
- **WHEN** la keyword è `alarmas para casa leroy merlin` e `brand_terms` contiene `leroy merlin`
- **THEN** la keyword è taggata `brand_bearing: true` ed è comunque interrogata e persistita
