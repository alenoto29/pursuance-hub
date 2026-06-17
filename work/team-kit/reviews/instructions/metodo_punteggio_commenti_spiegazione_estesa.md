# Metodo di punteggio da commenti social - spiegazione estesa

## Obiettivo
Questo documento spiega il metodo con cui trasformiamo commenti social testuali, privi di stelle o voti numerici, in un punteggio finale su 10.

Il punto di partenza può essere un foglio Excel o un file Markdown con una semplice lista di commenti non ancora clusterizzati. In quel caso il processo deve produrre prima un export dei commenti clusterizzati, poi sentiment e formula.

La formula non interpreta direttamente il testo grezzo. Prima servono due fasi operative:

```text
instructions/linee_guida_clustering_commenti_fornitori.md
instructions/linee_guida_sentiment_fornitori.md
```

In breve:
- la guida clustering assegna ogni commento valido a uno dei 5 cluster;
- la guida sentiment trasforma ogni commento valido in `s_i`;
- questo documento spiega come usare `s_i`, `q_i`, `r_i` e `w_i` per calcolare i punteggi cluster e l'overall.

## I 5 cluster
Ogni commento incluso deve appartenere a uno dei 5 cluster:

1. Tariffe e risparmio
2. Assistenza e cambio tariffa
3. App, bolletta e digitale
4. Attivazione e cambio fornitore
5. Reputazione e trasparenza

I pesi dei cluster sono:

```text
Tariffe 0.30
Assistenza 0.30
Digitale 0.15
Attivazione 0.15
Reputazione 0.10
```

La somma dei pesi `alpha_k` è sempre `1`.

## Flusso metodologico
Il processo corretto è:

1. raccogliere i commenti grezzi;
2. rimuovere righe vuote, duplicati tecnici e contenuti non utilizzabili;
3. assegnare ogni commento a un cluster con `linee_guida_clustering_commenti_fornitori.md`;
4. salvare un export dei commenti clusterizzati;
5. rimuovere esclusioni e rumore secondo le guide operative;
6. valutare il sentiment con `linee_guida_sentiment_fornitori.md`;
7. creare una tabella intermedia con commento, cluster, `s_i`, label, `target_scope` e motivazione;
8. assegnare qualità `q_i` e recenza `r_i`;
9. calcolare il peso `w_i`;
10. aggregare i commenti in score cluster;
11. combinare gli score cluster nell'overall.

Questa separazione è importante: il clustering è una fase tematica, il sentiment è una fase interpretativa, mentre la formula è una fase di calcolo.

L'export dei commenti clusterizzati non è solo tecnico: serve anche per costruire le sezioni H2 della pagina recensione. Lo score di ogni cluster non è solo un passaggio intermedio: va salvato perché viene mostrato nell'intro della pagina insieme all'overall.

## Regole non negoziabili
1. I commenti esclusi non entrano nel calcolo.
2. Un commento escluso non va trattato come neutro (`s_i = 0`).
3. `n_k` conta solo commenti validi inclusi nel cluster.
4. `cluster` deve essere assegnato secondo la guida clustering corrente.
5. `s_i` deve essere assegnato secondo la guida sentiment corrente.
6. `target_scope` non entra direttamente nella formula, ma aiuta a decidere `s_i` e a fare QA.
7. La stessa formula va usata per tutti i fornitori.
8. La formula, i pesi cluster, `m=10` e `B=2.5` non cambiano tra analisi.

## Input richiesto
Ogni commento incluso dovrebbe avere almeno:

```text
comment_id
fornitore
cluster
commento
s_i
label_sentiment
target_scope
motivazione_sentiment
q_i
r_i
```

Sono utili anche:

```text
autore
fonte
data_commento
data_indicata_nel_testo
pattern_sentiment
cluster_confidence
cluster_motivo
cluster_secondario
review_priority
note_review
```

I commenti rimossi dalla guida sentiment, ad esempio off-topic, duplicati esclusi, commenti non riferiti al fornitore o riferimenti a `wattene.it`, non devono essere presenti nella tabella di calcolo.

## Formula completa
L'overall è una media pesata degli score dei 5 cluster:

```text
Overall = sum(k=1..5) alpha_k * Score_k
```

Per ogni commento `i` del cluster `k`:

```text
s_i = sentiment_score_i
q_i = (d1_i + d2_i + d3_i + d4_i)/4
r_i = recenza a soglie
w_i = 0.35 + 0.45*q_i + 0.20*r_i
mu_k = sum_i(w_i * s_i) / sum_i(w_i)
Bonus_k_raw = 2.5 + 2.5*mu_k
lambda_k = n_k / (n_k + 10)
Bonus_k = lambda_k * Bonus_k_raw + (1 - lambda_k) * B
Score_k = 5 + Bonus_k
con B = 2.5
```

Nota su `s_i`:
- operativamente `s_i` arriva dalla guida sentiment;
- storicamente o in esperimenti NLP può essere stimato come `p_pos - p_neg`, ma va comunque calibrato con la guida.

## `s_i`: sentiment del commento
`s_i` è il tono del commento verso il fornitore analizzato.

Range:

```text
-1 <= s_i <= +1
```

Esempi:
- `+0.80`: esperienza molto positiva e concreta;
- `+0.20`: positivo lieve;
- `0.00`: neutro, informativo o bilanciato;
- `-0.45`: critica moderata;
- `-0.90`: accusa grave o disservizio molto forte.

Il punto fondamentale è che `s_i` non misura il tono generale del testo, ma il tono verso il fornitore analizzato. Se un commento è negativo verso competitor, mercato, FUI, ARERA o situazione generale, ma non verso il fornitore, va ridotto o escluso secondo la guida sentiment.

## `q_i`: qualità del commento
`q_i` misura quanto il commento è concreto, verificabile e utile.

Formula:

```text
q_i = (d1_i + d2_i + d3_i + d4_i)/4
```

I quattro indicatori sono binari:

1. `d1` esperienza diretta: vale `1` se l'utente racconta esperienza propria, familiare o d'uso reale.
2. `d2` dettaglio verificabile: vale `1` se include prezzo, data, importo, canale, offerta, tempi, documento o fonte.
3. `d3` esito concreto: vale `1` se racconta un risultato, per esempio risparmio, switch, rimborso, problema risolto o disservizio.
4. `d4` utilità decisionale: vale `1` se aiuta altri utenti a scegliere, evitare un rischio, confrontare o capire cosa fare.

Esempio:
- un commento con esperienza diretta, prezzo e risultato concreto, ma senza utilità decisionale esplicita, ha `q_i = 0.75`.

`q_i` non corregge il sentiment. Un commento può essere molto negativo e molto qualitativo, oppure molto positivo ma poco informativo.

## `r_i`: recenza
`r_i` pesa quanto il commento è recente.

```text
r_i = 1.00  se il commento è degli ultimi 180 giorni
r_i = 0.90  se è tra 181 e 270 giorni
r_i = 0.80  se è tra 271 giorni e 1 anno
r_i = 0.65  se è tra 1 e 2 anni
r_i = 0.50  se è tra 2 e 3 anni
r_i = 0.35  se è oltre 3 anni
r_i = 0.80  se la data manca
```

La regola della data mancante (`0.80`) è una scelta prudente: evita di penalizzare troppo commenti senza data, ma va dichiarata nel report.

## `w_i`: peso del commento
Il peso del commento combina base, qualità e recenza:

```text
w_i = 0.35 + 0.45*q_i + 0.20*r_i
```

Interpretazione:
- `0.35` è la base: ogni commento incluso conta;
- `0.45*q_i` dà più peso ai commenti concreti;
- `0.20*r_i` dà più peso ai commenti recenti.

Range del peso:
- se `q_i=0` e `r_i=0.35`, allora `w_i=0.42`;
- se `q_i=1` e `r_i=1`, allora `w_i=1.00`.

Questa forma evita che un commento vecchio venga schiacciato eccessivamente, ma premia comunque qualità e recenza.

## Aggregazione cluster
Per ogni cluster calcoliamo la media pesata del sentiment:

```text
mu_k = sum_i(w_i*s_i)/sum_i(w_i)
```

`mu_k` resta nel range `[-1,+1]`.

Poi convertiamo `mu_k` nella parte variabile `0..5`:

```text
Bonus_k_raw = 2.5 + 2.5*mu_k
```

Se `mu_k = 0`, il bonus grezzo è `2.5`, cioè il centro della parte variabile.

## Robustezza
La robustezza evita che pochi commenti spostino troppo il punteggio.

```text
lambda_k = n_k / (n_k + 10)
Bonus_k = lambda_k*Bonus_k_raw + (1-lambda_k)*B
Score_k = 5 + Bonus_k
in questa variante: B = 2.5
```

Dove:
- `n_k` è il numero di commenti validi inclusi nel cluster;
- `10` è il parametro di prudenza, cioè `m=10`;
- `B=2.5` è il punto centrale della quota variabile.

Con pochi commenti, il punteggio cluster viene avvicinato al centro della quota variabile. Con più commenti, pesa di più il sentiment osservato.

## Score cluster e overall
Ogni cluster ha:

```text
Score_k = 5 + Bonus_k
```

L'overall è:

```text
Overall = sum(k=1..5) alpha_k * Score_k
```

In questa impostazione il punteggio operativo tende a stare tra `5` e `10`, perché la base fissa è `5` e la parte variabile è `0..5`.

## Cosa fare se manca un dato
- Data commento mancante: usare `r_i=0.80` e dichiararlo.
- Engagement mancante: non usarlo; non è parte della formula corrente.
- Sentiment ambiguo: usare `s_i` vicino a `0` e segnare `review manuale`.
- Target ambiguo: usare `target_scope = misto` e ridurre l'intensità del sentiment se manca un giudizio diretto.
- Commento escluso dalla guida sentiment: rimuoverlo dal calcolo.

## QA prima del calcolo
Prima di calcolare `mu_k`, `Score_k` e `Overall`, controllare che:

1. tutti i commenti inclusi abbiano `s_i`, `q_i`, `r_i`;
2. nessun commento escluso sia rimasto nel dataset;
3. nessun escluso sia stato trasformato in neutro;
4. ogni cluster sia valido;
5. `target_scope` sia valorizzato nei casi ambigui;
6. i casi con `review_priority = alta` siano stati controllati;
7. `n_k` conti solo commenti validi;
8. la somma dei pesi cluster sia `1`.

## Output intermedio consigliato
Prima del calcolo finale, salvare sempre due tabelle intermedie.

### Export clustering

Esempio:

```text
fornitore_clustering_export_v1_readable.xlsx
fornitore_clustering_export_v1.md
```

Questo file contiene commento originale, cluster assegnato, eventuale cluster secondario, confidence clustering, motivo clustering e flag review/esclusione.

Serve per:
- audit umano del clustering;
- costruzione delle sezioni H2 corrette nella pagina recensione;
- input controllato alla sentiment analysis.

### Export sentiment

Esempio:

```text
fornitore_sentiment_scores_v1_readable.xlsx
```

Questo file è l'input auditabile per il calcolo finale e dovrebbe contenere commenti, `s_i`, label, `target_scope`, motivazione e flag di review.

## Output finale consigliato
Il report finale deve includere:

1. `Overall` del fornitore;
2. `Score_k` per ognuno dei 5 cluster;
3. numero commenti inclusi/esclusi;
4. distribuzione positivi/neutri/negativi;
5. link o riferimento agli export intermedi.

Gli score cluster sono obbligatori perché servono alla pagina recensione, in particolare all'intro e alle barre/box dei 5 cluster.

## Versione operativa
Per eseguire il metodo in modo più rapido e controllabile, usare anche:

```text
instructions/metodo_punteggio_commenti_operativo.md
```

La versione operativa contiene checklist, campi richiesti, regole non negoziabili e output attesi.

## Riferimenti
1. Guida clustering corrente: `instructions/linee_guida_clustering_commenti_fornitori.md`.
2. Guida sentiment corrente: `instructions/linee_guida_sentiment_fornitori.md`.
3. Nota storica/opzionale NLP: VADER, https://pypi.org/project/vader-sentiment/.
4. Weighted average con prior/shrinkage: https://help.imdb.com/article/imdb/track-movies-tv/weighted-average-ratings/GWT2DSBYVT2F25SK.
