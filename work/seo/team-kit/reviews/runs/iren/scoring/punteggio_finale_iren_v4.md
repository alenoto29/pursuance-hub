# Punteggio finale Iren v4

- Fonte raw: `data/raw/commenti social fornitori - IREN.csv`
- Righe grezze: `30`
- Commenti inclusi nel calcolo: `30`
- Commenti esclusi: `0`
- Regola recenza: campo DATE relativo normalizzato: mesi <=6 => 1.00, 10 mesi => 0.80, 1 anno => 0.65, 2 anni => 0.50, 3 anni => 0.35
- Overall Iren: **7.40/10**

## Conteggi cluster

| Cluster | Primari | Secondari |
|---|---:|---:|
| Tariffe e risparmio | 13 | 5 |
| Assistenza e cambio tariffa | 4 | 5 |
| App, bolletta e digitale | 5 | 3 |
| Attivazione e cambio fornitore | 3 | 4 |
| Reputazione e trasparenza | 5 | 5 |

## Score cluster

| Cluster | n | Score | mu_k | lambda | Positivi | Neutri | Negativi |
|---|---:|---:|---:|---:|---:|---:|---:|
| Tariffe e risparmio | 13 | 7.76 | 0.1855 | 0.5652 | 9 | 1 | 3 |
| Assistenza e cambio tariffa | 4 | 7.05 | -0.6241 | 0.2857 | 0 | 0 | 4 |
| App, bolletta e digitale | 5 | 7.37 | -0.1609 | 0.3333 | 2 | 0 | 3 |
| Attivazione e cambio fornitore | 3 | 7.25 | -0.4302 | 0.2308 | 1 | 0 | 2 |
| Reputazione e trasparenza | 5 | 7.58 | 0.1013 | 0.3333 | 3 | 1 | 1 |

## Esclusioni

- Nessuna esclusione obbligatoria rilevata.

## QA

- Tutti i commenti inclusi hanno cluster valido, `s_i`, `q_i`, `r_i` e `w_i`.
- La somma dei pesi cluster è 1.00.
- Tutti i 5 cluster hanno almeno un commento incluso.
- I conteggi secondari includono solo `cluster_secondario` non vuoti.
