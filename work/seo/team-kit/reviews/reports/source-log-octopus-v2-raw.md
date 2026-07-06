# Source log Octopus Energy v2 raw

| Uso | Fonte | Nota |
|---|---|---|
| CSV commenti raw | `data/raw/commenti social fornitori - OCTOPUS.csv` | Fonte primaria richiesta dall'utente |
| Audit clustering | `runs/octopus/clustering/octopus_clustering_export_v1.csv` | Usato come mappa validata perché i testi coincidono con il raw |
| Audit sentiment | `tmp/octopus_sentiment_v5_rows.json` | Usato per `s_i` e motivazioni calibrate v5 |
| Recenza | CSV raw | Date assenti, applicato `r_i = 0.80` come da metodo operativo |
| Formula scoring | `instructions/metodo_punteggio_commenti_operativo.md` | Formula cluster e overall corrente |
| Guide clustering/sentiment | `instructions/linee_guida_clustering_commenti_fornitori.md`, `instructions/linee_guida_sentiment_fornitori.md` | Criteri interpretativi della run |

Output summary: `runs/octopus/scoring/punteggio_finale_octopus_v2_raw.md`.
