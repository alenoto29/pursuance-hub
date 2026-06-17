# Punteggio finale Sorgenia - v2

## Metodo
- Fonte: `data/raw/commenti social fornitori - SORGENIA.csv`.
- Clustering secondo `instructions/linee_guida_clustering_commenti_fornitori.md`.
- Sentiment secondo `instructions/linee_guida_sentiment_fornitori.md`.
- Formula secondo `instructions/metodo_punteggio_commenti_operativo.md`.
- `r_i = 0.80` perché la colonna data del CSV non contiene date affidabili per commento.

## Sintesi
- Righe CSV: 26
- Commenti inclusi: 25
- Commenti esclusi: 1
- Distribuzione sentiment: {'negativo': 8, 'positivo': 17}
- Media semplice `s_i`: 0.258
- Mediana `s_i`: 0.550
- Media `q_i`: 0.830

## Punteggio
- Overall finale: **7.689/10**
- Overall raw senza robustezza: 8.292/10

| Cluster | Peso | n | Pos/Neu/Neg | mu pesata | lambda | Score cluster |
|---|---:|---:|---:|---:|---:|---:|
| Tariffe e risparmio | 0.30 | 12 | 6/0/6 | 0.048 | 0.545 | 7.565 |
| Assistenza e cambio tariffa | 0.30 | 4 | 2/0/2 | 0.100 | 0.286 | 7.571 |
| App, bolletta e digitale | 0.15 | 3 | 3/0/0 | 0.654 | 0.231 | 7.877 |
| Attivazione e cambio fornitore | 0.15 | 2 | 2/0/0 | 0.750 | 0.167 | 7.812 |
| Reputazione e trasparenza | 0.10 | 4 | 4/0/0 | 0.618 | 0.286 | 7.941 |

## Esclusioni e assunzioni
- `sorgenia-019` escluso: commento su E.ON e sconto Amazon, non contiene giudizio utilizzabile su Sorgenia.
- URL assenti in alcune righe: i commenti restano inclusi se il testo è attribuibile al dataset Sorgenia e contiene esperienza/giudizio utile.
- Le date non sono valorizzate: usata recenza default `r_i = 0.80` per tutti i commenti inclusi.
