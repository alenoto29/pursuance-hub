# Punteggio finale Edison - v1

## Metodo
- Fonte: `data/raw/commenti social fornitori - EDISON.csv`.
- Clustering secondo `instructions/linee_guida_clustering_commenti_fornitori.md`.
- Sentiment secondo `instructions/linee_guida_sentiment_fornitori.md`.
- Formula secondo `instructions/metodo_punteggio_commenti_operativo.md`.
- Date relative mappate quando presenti; per date mancanti usato `r_i = 0.80`.
- Il commento con indicazione testuale `una decina di anni fa` usa `r_i = 0.35`.

## Sintesi
- Righe CSV incluse nel parsing: 30
- Commenti inclusi: 30
- Commenti esclusi: 0
- Distribuzione sentiment: {'positivo': 12, 'negativo': 15, 'neutro': 3}
- Media semplice `s_i`: -0.092
- Media `q_i`: 0.800
- Media `r_i`: 0.822

## Punteggio
- Overall finale: **7.392/10**
- Overall raw senza robustezza: 6.790/10
| Cluster | Peso | n | Pos/Neu/Neg | mu pesata | lambda | Score cluster |
|---|---|---|---|---|---|---|
| Tariffe e risparmio | 0.30 | 20 | 11/2/7 | 0.068 | 0.667 | 7.613 |
| Assistenza e cambio tariffa | 0.30 | 2 | 0/1/1 | -0.295 | 0.167 | 7.377 |
| App, bolletta e digitale | 0.15 | 2 | 0/0/2 | -0.803 | 0.167 | 7.165 |
| Attivazione e cambio fornitore | 0.15 | 3 | 0/0/3 | -0.530 | 0.231 | 7.194 |
| Reputazione e trasparenza | 0.10 | 3 | 1/0/2 | -0.160 | 0.231 | 7.408 |

## Esclusioni e assunzioni
- Nessun commento escluso: tutti i 30 record contengono un riferimento utilizzabile a Edison.
- URL mancanti in 2 righe: commenti inclusi perche' presenti nel dataset raw Edison e attribuiti a piattaforma/autore.
- Le colonne extra del CSV non hanno intestazione: il primo campo extra e' stato conservato come `raw_flag`, il secondo come `data_commento` quando valorizzato.
- Le righe senza data esplicita usano la recenza default prevista dalla formula operativa.
