# Analisi sentiment Sorgenia - v1

## Metodo
- Sentiment assegnato secondo `instructions/linee_guida_sentiment_fornitori.md`.
- Commenti con riferimento a `wattene.it` esclusi prima del calcolo.
- `q_i` calcolato con indicatori binari operativi; `r_i = 0.80` perché nei dati non c'è una data affidabile uniforme per ogni commento.
- Punteggio finale calcolato con `instructions/metodo_punteggio_commenti_operativo.md`, senza modificare formula o pesi cluster.

## Sintesi sentiment
- Commenti totali: 17
- Commenti inclusi: 17
- Commenti esclusi: 0
- Media semplice sentiment: 0.400
- Mediana sentiment: 0.700
- Distribuzione label: {'negativo': 4, 'positivo': 13}

## Cluster sentiment
| Cluster | n | Pos | Neu | Neg | Media s_i | Mediana s_i |
|---|---:|---:|---:|---:|---:|---:|
| Tariffe e risparmio | 5 | 2 | 0 | 3 | -0.100 | -0.550 |
| Assistenza e cambio tariffa | 2 | 1 | 0 | 1 | 0.175 | 0.175 |
| App, bolletta e digitale | 4 | 4 | 0 | 0 | 0.750 | 0.775 |
| Attivazione e cambio fornitore | 4 | 4 | 0 | 0 | 0.662 | 0.725 |
| Reputazione e trasparenza | 2 | 2 | 0 | 0 | 0.650 | 0.650 |

## Punteggio finale
- Overall finale: **7.678/10**
- Overall raw senza robustezza: 8.279/10
- Media `s_i`: 0.400
- Media `q_i`: 0.691

| Cluster | Peso | n | Pos/Neu/Neg | mu pesata | lambda | Score cluster |
|---|---:|---:|---:|---:|---:|---:|
| Tariffe e risparmio | 0.30 | 5 | 2/0/3 | -0.122 | 0.333 | 7.398 |
| Assistenza e cambio tariffa | 0.30 | 2 | 1/0/1 | 0.227 | 0.167 | 7.594 |
| App, bolletta e digitale | 0.15 | 4 | 4/0/0 | 0.748 | 0.286 | 8.035 |
| Attivazione e cambio fornitore | 0.15 | 4 | 4/0/0 | 0.661 | 0.286 | 7.972 |
| Reputazione e trasparenza | 0.10 | 2 | 2/0/0 | 0.688 | 0.167 | 7.787 |

## Note QA
- I casi con label diversa dal markdown originale sono marcati in Excel con `label_changed_vs_md = TRUE`.
- I casi estremi, misti o esclusi sono marcati con `review_priority = alta` per controllo rapido.
