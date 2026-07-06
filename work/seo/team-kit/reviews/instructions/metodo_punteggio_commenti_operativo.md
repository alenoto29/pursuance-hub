# Metodo operativo - Punteggio da commenti social

## 1) Scopo
Questo documento è la versione operativa del metodo.
Serve a trasformare un input di commenti social in un punteggio finale su 10 per fornitore.

L'input può essere:
1. un foglio Excel con lista commenti non clusterizzata;
2. un file Markdown con lista commenti non clusterizzata;
3. un file già clusterizzato, da validare e correggere se necessario.

Il clustering e la sentiment analysis non si fanno qui: devono essere completati prima usando:

```text
instructions/linee_guida_clustering_commenti_fornitori.md
instructions/linee_guida_sentiment_fornitori.md
```

## 2) Regole non negoziabili
1. I commenti grezzi non entrano direttamente nella formula.
2. Ogni commento incluso deve prima passare dalla guida clustering.
3. Ogni commento incluso deve poi passare dalla guida sentiment.
4. I commenti esclusi dalle guide operative non entrano nel calcolo.
5. Un commento escluso non va trasformato in `s_i = 0`.
6. `n_k` conta solo commenti validi inclusi nel cluster.
7. `cluster` misura il tema principale del commento, non il tono.
8. `s_i` misura il sentiment verso il fornitore analizzato, non verso competitor, mercato o situazione generale.
9. `target_scope` serve per decidere bene `s_i`, ma non entra direttamente nella formula.
10. La formula, i pesi cluster, `m=10` e `B=2.5` restano invariati tra fornitori.
11. Ogni output finale deve conservare un file intermedio con commenti, cluster, score sentiment e motivazioni.

## 3) Pipeline standard
1. Raccogliere commenti grezzi.
2. Rimuovere righe vuote, duplicati tecnici e contenuti non utilizzabili.
3. Assegnare ogni commento a uno dei 5 cluster con la guida clustering.
4. Salvare un export dei commenti clusterizzati.
5. Rimuovere commenti esclusi secondo le guide operative.
6. Calcolare/assegnare `s_i` con la guida sentiment.
7. Salvare un export commento-per-commento con cluster, sentiment e motivazioni.
8. Assegnare `q_i` e `r_i`.
9. Calcolare `w_i`.
10. Calcolare `mu_k` per cluster.
11. Applicare robustezza con `lambda_k`.
12. Calcolare `Score_k` per ogni cluster.
13. Calcolare `Overall`.
14. Salvare summary, controlli QA e file intermedio.

Nota editoriale:
- l'export dei commenti clusterizzati serve anche per costruire le sezioni H2 della pagina recensione;
- lo score per cluster serve anche per l'intro della pagina, oltre all'overall.

## 4) Cluster ammessi
Ogni commento incluso deve appartenere a uno e un solo cluster:

1. Tariffe e risparmio
2. Assistenza e cambio tariffa
3. App, bolletta e digitale
4. Attivazione e cambio fornitore
5. Reputazione e trasparenza

Pesi cluster:

| Cluster | Peso `alpha_k` |
|---|---:|
| Tariffe e risparmio | `0.30` |
| Assistenza e cambio tariffa | `0.30` |
| App, bolletta e digitale | `0.15` |
| Attivazione e cambio fornitore | `0.15` |
| Reputazione e trasparenza | `0.10` |

La somma dei pesi deve essere `1.00`.

## 5) Input minimo richiesto
Ogni riga commento inclusa deve avere questi campi:

| Campo | Obbligatorio | Note |
|---|---|---|
| `comment_id` | sì | ID stabile del commento |
| `fornitore` | sì | Brand/fornitore analizzato |
| `cluster` | sì | Uno dei 5 cluster ammessi |
| `commento` | sì | Testo originale o normalizzato |
| `s_i` | sì | Score sentiment da guida, `[-1,+1]` |
| `label_sentiment` | sì | `positivo`, `neutro`, `negativo` |
| `target_scope` | sì | `diretto`, `misto`, `indiretto` |
| `motivazione_sentiment` | sì | Motivo breve dello score |
| `q_i` | sì | Qualità commento, `0..1` |
| `r_i` | sì | Recenza, `0..1` |

Campi consigliati:

| Campo | Uso |
|---|---|
| `autore` | Audit e deduplica |
| `fonte` | Audit sorgente |
| `data_commento` | Calcolo recenza |
| `data_indicata_nel_testo` | Solo supporto interpretativo |
| `pattern_sentiment` | QA sentiment |
| `cluster_confidence` | QA clustering |
| `cluster_motivo` | Motivo dell'assegnazione cluster |
| `cluster_secondario` | Tema forte ma non prevalente |
| `review_priority` | Priorità revisione |
| `note_review` | Override e decisioni manuali |

## 6) Esclusioni prima del calcolo
Escludere a monte i commenti che la guida sentiment considera non validi.

Esempi:
1. commenti off-topic;
2. commenti non riferiti al fornitore analizzato;
3. duplicati rimossi;
4. commenti con riferimento a `wattene.it`;
5. domande o scambi tecnici completamente fuori target.

Regola critica:
- non inserire questi commenti con `s_i = 0`;
- se entrano come neutri, alterano `n_k`, `mu_k` e la robustezza.

## 7) Sentiment `s_i`
`s_i` è lo score sentiment del singolo commento.

Range:

```text
-1 <= s_i <= +1
```

Interpretazione:

| Valore | Significato |
|---:|---|
| `+1` | completamente positivo |
| `0` | neutro o bilanciato |
| `-1` | completamente negativo |

Metodo standard:
1. usare `instructions/linee_guida_sentiment_fornitori.md`;
2. assegnare uno score continuo, non solo `+1/0/-1`;
3. salvare sempre una motivazione.

Nota storica/opzionale:
- in versioni precedenti o in esperimenti NLP, `s_i` poteva essere stimato come `p_pos - p_neg`;
- oggi questa è solo una possibile base automatica;
- lo standard operativo è la calibrazione con la guida sentiment.

## 8) Qualità `q_i`
`q_i` misura quanto il commento è utile e concreto.

Formula:

```text
q_i = (d1_i + d2_i + d3_i + d4_i)/4
```

Indicatori binari:

| Indicatore | Vale `1` se... | Vale `0` se... |
|---|---|---|
| `d1` esperienza diretta | l'utente racconta esperienza propria/familiare o uso reale | commento generico, opinione astratta, voce |
| `d2` dettaglio verificabile | ci sono prezzi, date, importi, canali, offerte, tempi, documenti, fonte | resta vago o sloganistico |
| `d3` esito concreto | c'è un risultato: risparmio, problema risolto, switch, fattura, rimborso, disservizio | non si capisce cosa sia successo |
| `d4` utilità decisionale | aiuta altri a decidere, evitare rischio, confrontare, capire cosa fare | non aggiunge informazione azionabile |

Esempi rapidi:

| Caso | d1 | d2 | d3 | d4 | `q_i` |
|---|---:|---:|---:|---:|---:|
| “Ottimo fornitore” | 0 | 0 | 0 | 0 | `0.00` |
| “Mi trovo bene e risparmio” | 1 | 0 | 1 | 1 | `0.75` |
| “Bolletta da 477 euro con 1607 kWh” | 1 | 1 | 1 | 1 | `1.00` |
| “Qualcuno sa dove vedere il prezzo?” | 0 | 0 | 0 | 1 | `0.25` |

Regola pratica:
- non usare `q_i` per correggere il sentiment;
- `q_i` pesa l'affidabilità/utilità del commento, non quanto è positivo o negativo.

## 9) Recenza `r_i`
`r_i` pesa il commento in base alla data.

| Età commento | `r_i` |
|---|---:|
| ultimi 180 giorni | `1.00` |
| 181-270 giorni | `0.90` |
| 271 giorni - 1 anno | `0.80` |
| 1-2 anni | `0.65` |
| 2-3 anni | `0.50` |
| oltre 3 anni | `0.35` |
| data mancante | `0.80` |

Regola data mancante:
- usare `r_i = 0.80`;
- dichiararlo nel report;
- non provare a inferire date da segnali deboli se non sono affidabili.

## 10) Peso commento `w_i`
Formula:

```text
w_i = 0.35 + 0.45*q_i + 0.20*r_i
```

Interpretazione:
1. `0.35`: peso base, ogni commento incluso conta;
2. `0.45*q_i`: qualità, fattore principale;
3. `0.20*r_i`: recenza, fattore secondario.

Range:

| Caso | `w_i` |
|---|---:|
| `q_i=0`, `r_i=0.35` | `0.42` |
| `q_i=1`, `r_i=1` | `1.00` |

## 11) Formula cluster
Per ogni cluster `k`:

```text
mu_k = sum_i(w_i * s_i) / sum_i(w_i)
Bonus_k_raw = 2.5 + 2.5*mu_k
lambda_k = n_k / (n_k + 10)
Bonus_k = lambda_k * Bonus_k_raw + (1 - lambda_k) * B
Score_k = 5 + Bonus_k
con B = 2.5
```

Dove:
- `n_k` = numero di commenti validi inclusi nel cluster;
- `mu_k` = media pesata del sentiment nel cluster;
- `Bonus_k_raw` = conversione di `mu_k` nella quota variabile `0..5`;
- `lambda_k` = fiducia nei dati osservati;
- `B = 2.5` = baseline della quota variabile;
- `Score_k` = punteggio cluster su scala `5..10`.

## 12) Formula overall
Formula:

```text
Overall = sum(k=1..5) alpha_k * Score_k
```

Controlli:
1. tutti i 5 cluster devono avere uno `Score_k`;
2. i pesi `alpha_k` devono sommare a `1.00`;
3. l'overall deve restare su scala `0..10`, operativamente `5..10` con questa formula.

## 13) QA obbligatorio prima dell'output
Prima di consegnare il punteggio finale, verificare:

1. nessun commento escluso è rimasto nel calcolo;
2. nessun commento valido manca di `s_i`, `q_i`, `r_i`;
3. ogni `s_i` è tra `-1` e `+1`;
4. ogni `q_i` e `r_i` è tra `0` e `1`;
5. ogni commento ha un cluster valido;
6. `target_scope` è valorizzato almeno nei casi ambigui;
7. `n_k` conta solo commenti inclusi;
8. non ci sono cluster con `sum(w_i)=0`;
9. i casi `review_priority = alta` sono stati controllati;
10. la somma dei pesi cluster è `1.00`;
11. il report indica eventuali regole aggiornate nella guida sentiment;
12. esiste un file intermedio auditabile con commenti e motivazioni.

## 14) Output consigliato
Produrre almeno quattro livelli di output.

### 14.1 Export commenti clusterizzati
Esempio:

```text
fornitore_clustering_export_v1_readable.xlsx
fornitore_clustering_export_v1.md
```

Serve prima della sentiment analysis e deve contenere:
- commento originale;
- cluster assegnato;
- `cluster_secondario`, se presente;
- `cluster_confidence`;
- `cluster_motivo`;
- `review_cluster`;
- flag `excluded`, se il commento non deve entrare nel calcolo.

Uso editoriale:
- questo export è la base per mostrare i commenti negli H2 corretti della pagina recensione;
- i commenti esclusi non vanno mostrati come recensioni valide, salvo decisione editoriale esplicita.

### 14.2 Commenti annotati con sentiment
Esempio:

```text
fornitore_sentiment_scores_v1_readable.xlsx
```

Contiene:
- commento;
- `s_i` colorato;
- label;
- `target_scope`;
- motivazione;
- eventuali flag review.

### 14.3 Calcolo cluster
Contiene:
- `n_k`;
- media `s_i` semplice;
- `mu_k` pesato;
- `Bonus_k_raw`;
- `lambda_k`;
- `Bonus_k`;
- `Score_k`.

Uso editoriale:
- questi `Score_k` devono essere disponibili per l'intro della pagina recensione e per eventuali barre/score dei 5 cluster.

### 14.4 Summary finale
Contiene:
- `Overall`;
- score per cluster;
- distribuzione positivi/neutri/negativi;
- numero commenti inclusi/esclusi;
- note metodologiche.

Output minimo atteso in una run completa:
1. export clustering commenti;
2. export sentiment commenti;
3. tabella score cluster;
4. summary overall;
5. report QA con esclusioni e assunzioni.

## 15) Riferimenti
1. Guida clustering operativa: `instructions/linee_guida_clustering_commenti_fornitori.md`.
2. Guida sentiment operativa: `instructions/linee_guida_sentiment_fornitori.md`.
3. Nota storica/opzionale NLP: VADER, https://pypi.org/project/vader-sentiment/.
4. Logica robustezza/shrinkage: weighted average con prior, https://help.imdb.com/article/imdb/track-movies-tv/weighted-average-ratings/GWT2DSBYVT2F25SK.
