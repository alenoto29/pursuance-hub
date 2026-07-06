# Source log Illumia v1

## Input principale

| fonte | path | uso |
|---|---|---|
| CSV commenti social Illumia | `data/raw/commenti social fornitori - ILLUMIA.csv` | Input grezzo per clustering, sentiment e scoring |

## Guide operative usate

| documento | uso |
|---|---|
| `references/comments-input-format.md` | Formato input/export commenti |
| `instructions/linee_guida_clustering_commenti_fornitori.md` | Assegnazione cluster primario e secondario |
| `instructions/linee_guida_sentiment_fornitori.md` | Assegnazione sentiment `s_i` |
| `instructions/metodo_punteggio_commenti_operativo.md` | Calcolo `q_i`, `r_i`, `w_i`, score cluster e overall |

## Output generati

| output | path |
|---|---|
| Clustering CSV | `runs/illumia/clustering/illumia_clustering_export_v1.csv` |
| Clustering Markdown | `runs/illumia/clustering/illumia_clustering_export_v1.md` |
| Clustering Excel leggibile | `runs/illumia/clustering/illumia_clustering_export_v1_readable.xlsx` |
| Sentiment CSV | `runs/illumia/sentiment/illumia_sentiment_per_commento_v1.csv` |
| Sentiment Markdown | `runs/illumia/sentiment/illumia_sentiment_per_commento_v1.md` |
| Sentiment Excel leggibile | `runs/illumia/sentiment/illumia_sentiment_per_commento_v1_readable.xlsx` |
| Score cluster | `runs/illumia/scoring/illumia_score_cluster_v1.md` |
| Punteggio finale | `runs/illumia/scoring/punteggio_finale_illumia_v1.md` |
| Validazione input | `reports/input-validation-illumia-v1.md` |
