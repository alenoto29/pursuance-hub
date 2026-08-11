## ADDED Requirements

### Requirement: Analisi offline su snapshot
L'analisi SHALL operare esclusivamente su uno snapshot già scritto e MUST NOT effettuare chiamate API né consumare crediti. Rieseguirla SHALL essere possibile un numero illimitato di volte.

#### Scenario: Iterazione a costo zero
- **WHEN** si modifica `references/actor-types.json` e si rilancia l'analisi
- **THEN** report ed export sono rigenerati senza alcuna chiamata di rete

#### Scenario: Snapshot inesistente
- **WHEN** si lancia l'analisi indicando uno snapshot che non esiste
- **THEN** il sistema esce con errore che elenca gli snapshot disponibili

### Requirement: Tre metriche di presidio
Il sistema SHALL calcolare per ogni dominio, usando una curva CTR costante del codice identica fra run:
- `presence` = somma dei pesi CTR delle posizioni occupate;
- `traffic_share` = somma di peso CTR × volume della keyword;
- `value_share` = somma di peso CTR × volume × CPC della keyword.

Ciascuna SHALL essere normalizzata a 100 sul dominio leader di quella metrica. `traffic_share` SHALL essere la metrica di ordinamento predefinita.

#### Scenario: Due domini a parità di apparizioni
- **WHEN** il dominio A compare in posizione 1 su 5 keyword e il dominio B in posizione 9 sulle stesse 5 keyword
- **THEN** tutte e tre le metriche di A sono superiori a quelle di B

#### Scenario: Coda lunga contro testa
- **WHEN** il dominio A occupa la posizione 1 su una keyword da 7.900 ricerche e il dominio B la posizione 1 su venti keyword da 50 ricerche
- **THEN** B ha `presence` superiore ad A mentre A ha `traffic_share` superiore a B, ed entrambe le metriche sono mostrate

#### Scenario: Traffico contro valore
- **WHEN** un dominio presidia keyword ad alto CPC e basso volume
- **THEN** il suo `value_share` è sensibilmente superiore al suo `traffic_share` normalizzato

#### Scenario: Normalizzazione
- **WHEN** l'analisi produce la leaderboard
- **THEN** il dominio con valore assoluto più alto di ciascuna metrica ha score 100 su quella metrica

### Requirement: Curva CTR separata in forma e livello
Il sistema SHALL tenere distinte due costanti: la forma del decadimento per posizione e la quota di ricerche che si assume finisca in un clic organico nella top 20. La curva effettiva SHALL essere la forma riscalata su quella quota, e la somma dei pesi sulle posizioni 1-20 SHALL essere pari a quella costante. Entrambe MUST NOT essere configurabili a runtime.

#### Scenario: Somma della curva
- **WHEN** si sommano i pesi CTR dalle posizioni 1 a 20
- **THEN** il totale è pari alla costante di quota organica dichiarata

#### Scenario: La scala non altera i confronti
- **WHEN** si cambia la quota organica assunta
- **THEN** i rapporti fra le posizioni, gli ordinamenti e le metriche normalizzate restano invariati, e cambiano solo i valori assoluti

### Requirement: Assunzione CTR dichiarata nell'output
L'output di analisi SHALL riportare la quota organica assunta e il CTR risultante in prima posizione, così che il report possa dichiararli come assunzione e non come misura.

#### Scenario: Metadati del modello
- **WHEN** si ispeziona l'output di analisi
- **THEN** contiene la quota organica assunta e il CTR di prima posizione

### Requirement: Metriche assolute oltre alle normalizzate
Il sistema SHALL esporre, accanto alle metriche normalizzate, i valori assoluti: clic mensili stimati per dominio e per URL (`Σ CTR(pos) × volume`) e il loro valore in euro (`× CPC`). Il sistema SHALL esporre anche il totale dei clic catturati dalla top 20 sull'intero keyword-set.

#### Scenario: Traffico stimato di un dominio
- **WHEN** un dominio è primo su una keyword da 1.000 ricerche mensili
- **THEN** il suo contributo in clic stimati per quella keyword è circa 280

#### Scenario: Totale catturato
- **WHEN** l'analisi completa
- **THEN** l'output riporta la somma dei clic stimati di tutti i domini, confrontabile col volume totale del set

### Requirement: Pesatura per volume dichiarata e verificabile
Il sistema SHALL emettere nell'output `volume_weighted: true`, il volume totale del keyword-set e la data del file volumi usato. Se lo scarto fra data dei volumi e data della raccolta SERP supera 90 giorni, l'output SHALL contenere un avviso di volumi datati.

#### Scenario: Volumi recenti
- **WHEN** volumi e snapshot SERP distano meno di 90 giorni
- **THEN** l'output riporta `volume_weighted: true` senza avvisi

#### Scenario: Volumi vecchi
- **WHEN** i volumi hanno più di 90 giorni rispetto alla raccolta
- **THEN** l'output contiene un avviso esplicito con entrambe le date

### Requirement: Clustering per Parent Keyword
Il sistema SHALL raggruppare le keyword per `parent_keyword` e SHALL produrre per ogni cluster il volume aggregato, il numero di keyword e i domini che lo presidiano ordinati per `traffic_share` di cluster.

#### Scenario: Topic presidiato
- **WHEN** più keyword condividono lo stesso `parent_keyword`
- **THEN** compaiono in un unico cluster con il volume sommato delle sue keyword

### Requirement: Traffic potential deduplicato per parent
Quando il sistema aggrega il `traffic_potential`, SHALL contarlo una sola volta per `parent_keyword`. Il sistema MUST NOT sommare il `traffic_potential` riga per riga sulle keyword.

#### Scenario: Cluster con più keyword
- **WHEN** otto keyword condividono un `parent_keyword` con `traffic_potential` 12.000
- **THEN** il contributo aggregato di quel cluster è 12.000 e non 96.000

### Requirement: Leaderboard domini
Il sistema SHALL produrre per ogni dominio presente nello snapshot: `presence`, `traffic_share` e `value_share` normalizzate, numero di keyword in cui compare, coverage come frazione delle keyword totali, quota del volume di ricerca presidiato, posizione mediana, numero di posizioni 1, numero di URL distinti e tipo attore.

#### Scenario: Dominio su metà del set
- **WHEN** un dominio compare in 38 keyword su 76
- **THEN** la sua coverage è 0.5 e le altre metriche sono calcolate sulle sole 38 keyword in cui compare

### Requirement: Aggregazione URL-level
Il sistema SHALL produrre per ogni URL normalizzato: dominio, numero di keyword servite, lista delle keyword con la rispettiva posizione e volume, posizione migliore, posizione mediana, `traffic_share` e volume totale presidiato dalla pagina. Gli URL SHALL essere ordinabili per `traffic_share` discendente.

#### Scenario: Pagina pilastro
- **WHEN** un singolo URL ranka su 22 keyword del set
- **THEN** compare con `keyword_count: 22` e l'elenco completo delle 22 keyword con posizione

### Requirement: Normalizzazione URL
Il sistema SHALL normalizzare gli URL rimuovendo query string, fragment e trailing slash finale (eccetto la root) e abbassando a minuscolo schema e host, prima di deduplicare e aggregare.

#### Scenario: Varianti dello stesso URL
- **WHEN** lo snapshot contiene `https://X.es/alarmas/`, `https://X.es/alarmas?utm_source=a` e `https://X.es/alarmas`
- **THEN** l'analisi li tratta come un unico URL con le keyword unite

### Requirement: Estrazione dominio
Il sistema SHALL derivare il dominio dall'host dell'URL rimuovendo il prefisso `www.`, mantenendo distinti i sottodomini diversi da `www`.

#### Scenario: Sottodominio
- **WHEN** un risultato ha host `blog.esempio.es`
- **THEN** il dominio è `blog.esempio.es` e non viene fuso con `esempio.es`

### Requirement: Tipizzazione attori
Il sistema SHALL assegnare a ogni dominio un tipo letto da `references/actor-types.json` fra `vendor`, `comparator`, `marketplace`, `media`, `installer`, `other`. I domini non presenti nel file SHALL ricevere il tipo `unclassified`. Il sistema MUST NOT inferire il tipo con euristiche o modelli.

#### Scenario: Dominio non mappato
- **WHEN** un dominio con visibility alta non è in `actor-types.json`
- **THEN** riceve tipo `unclassified` e compare nell'elenco "da classificare" ordinato per visibility discendente

#### Scenario: Aggregazione per tipo
- **WHEN** l'analisi completa
- **THEN** produce anche la visibility totale per ciascun tipo attore

### Requirement: Rollup di gruppo opzionale
Quando `references/actor-types.json` assegna a un dominio un campo `group`, il sistema SHALL produrre anche una leaderboard aggregata per gruppo, sommando la visibility dei domini appartenenti. In assenza di qualsiasi `group`, la leaderboard di gruppo SHALL essere omessa.

#### Scenario: Due domini stesso gruppo
- **WHEN** due domini dichiarano `"group": "Gruppo X"`
- **THEN** la leaderboard di gruppo mostra una riga `Gruppo X` con la somma delle loro visibility

### Requirement: Segmentazione generiche vs brand-bearing
Il sistema SHALL produrre la leaderboard domini due volte: su tutte le keyword e sulle sole keyword con `brand_bearing: false`.

#### Scenario: Marketplace gonfiato dalle query retailer
- **WHEN** un marketplace deve gran parte della sua visibility a keyword `brand_bearing: true`
- **THEN** la sua posizione nella leaderboard sole-generiche è sensibilmente più bassa che in quella su tutte le keyword

### Requirement: Vista per keyword
Il sistema SHALL produrre, per ogni keyword, l'elenco ordinato dei primi 10 risultati con posizione, dominio, URL e titolo.

#### Scenario: Ispezione puntuale
- **WHEN** si consulta una singola keyword
- **THEN** si vedono i suoi primi 10 risultati nell'ordine della SERP

### Requirement: Keyword con errore escluse dai calcoli
Le keyword che nello snapshot portano un campo `error` MUST NOT contribuire ai calcoli di visibility e coverage, e il denominatore della coverage SHALL essere il numero di keyword raccolte con successo.

#### Scenario: Snapshot parziale
- **WHEN** 3 keyword su 76 hanno `error`
- **THEN** la coverage è calcolata su 73 e l'output riporta le 3 keyword escluse
