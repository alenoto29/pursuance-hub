# Punteggio finale Dolomiti Energia v1

- Fonte raw: `data/raw/commenti social fornitori - DOLOMITI.csv`
- Righe grezze: `23`
- Commenti inclusi nel calcolo: `23`
- Commenti esclusi: `0`
- Regola recenza: data_commento assente nel CSV: r_i=0.80 per tutti i commenti inclusi
- Overall Dolomiti Energia: **7.68/10**

## Score cluster

| Cluster | n | Score | mu_k | lambda | Positivi | Neutri | Negativi |
|---|---:|---:|---:|---:|---:|---:|---:|
| Tariffe e risparmio | 11 | 7.94 | 0.3364 | 0.5238 | 9 | 0 | 2 |
| Assistenza e cambio tariffa | 5 | 7.68 | 0.2119 | 0.3333 | 3 | 0 | 2 |
| App, bolletta e digitale | 1 | 7.68 | 0.8000 | 0.0909 | 1 | 0 | 0 |
| Attivazione e cambio fornitore | 1 | 7.31 | -0.8500 | 0.0909 | 0 | 0 | 1 |
| Reputazione e trasparenza | 5 | 7.51 | 0.0153 | 0.3333 | 3 | 0 | 2 |

## Esclusioni

- Nessuna esclusione obbligatoria rilevata.

## QA

- Tutti i commenti inclusi hanno cluster valido, `s_i`, `q_i`, `r_i` e `w_i`.
- Date commento assenti nel CSV: applicato `r_i = 0.80`.
- La somma dei pesi cluster è 1.00.
- Tutti i 5 cluster hanno almeno un commento incluso.
