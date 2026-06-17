# Punteggio finale Enel v1

- Fonte raw: `data/raw/commenti social fornitori - ENEL.csv`
- Annotazioni base: `runs/enel/sentiment/enel_sentiment_scores_v1_readable.xlsx`
- Righe grezze: `156`
- Commenti inclusi nel calcolo: `79`
- Commenti esclusi: `77`
- Regola recenza: data_commento assente nel CSV: r_i=0.80 per tutti i commenti inclusi
- Overall Enel: **7.16/10**

## Score cluster

| Cluster | n | Score | mu_k | lambda | Positivi | Neutri | Negativi |
|---|---:|---:|---:|---:|---:|---:|---:|
| Tariffe e risparmio | 16 | 7.15 | -0.2287 | 0.6154 | 3 | 3 | 10 |
| Assistenza e cambio tariffa | 7 | 7.04 | -0.4482 | 0.4118 | 0 | 2 | 5 |
| App, bolletta e digitale | 11 | 7.62 | 0.0940 | 0.5238 | 4 | 3 | 4 |
| Attivazione e cambio fornitore | 29 | 7.23 | -0.1474 | 0.7436 | 0 | 15 | 14 |
| Reputazione e trasparenza | 16 | 6.72 | -0.5076 | 0.6154 | 2 | 0 | 14 |

## Esclusioni

- 3: riferimento a wattene.it/Wattene escluso da guida sentiment
- 74: off-topic o non selezionato: non contiene giudizio utilizzabile verso Enel come fornitore

## QA

- Tutti i commenti inclusi hanno cluster valido, `s_i`, `q_i`, `r_i` e `w_i`.
- I commenti con riferimento a Wattene sono esclusi a monte, come da guida sentiment.
- La somma dei pesi cluster e' 1.00.
