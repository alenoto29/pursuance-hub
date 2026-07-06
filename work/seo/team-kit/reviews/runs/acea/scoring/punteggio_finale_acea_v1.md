# Punteggio finale ACEA v1

- Fonte raw: `data/raw/commenti social fornitori - ACEA.csv`
- Righe grezze: `25`
- Commenti inclusi nel calcolo: `24`
- Commenti esclusi: `1`
- Regola recenza: usate note tipo '1 mese fa' quando presenti; data mancante: r_i=0.80
- Overall ACEA: **7.35/10**

## Conteggi cluster

| Cluster | Primari | Secondari |
|---|---:|---:|
| Tariffe e risparmio | 12 | 0 |
| Assistenza e cambio tariffa | 2 | 3 |
| App, bolletta e digitale | 2 | 1 |
| Attivazione e cambio fornitore | 5 | 5 |
| Reputazione e trasparenza | 3 | 5 |

## Score cluster

| Cluster | n | Score | mu_k | lambda | Positivi | Neutri | Negativi |
|---|---:|---:|---:|---:|---:|---:|---:|
| Tariffe e risparmio | 12 | 7.78 | 0.2046 | 0.5455 | 8 | 0 | 4 |
| Assistenza e cambio tariffa | 2 | 7.17 | -0.8017 | 0.1667 | 0 | 0 | 2 |
| App, bolletta e digitale | 2 | 7.25 | -0.5988 | 0.1667 | 0 | 0 | 2 |
| Attivazione e cambio fornitore | 5 | 6.87 | -0.7561 | 0.3333 | 0 | 0 | 5 |
| Reputazione e trasparenza | 3 | 7.44 | -0.1088 | 0.2308 | 2 | 0 | 1 |

## Esclusioni

- 1: duplicato tecnico del commento acea-024: mantenuta la versione con URL sorgente piu' completo

## QA

- Tutti i commenti inclusi hanno cluster valido, `s_i`, `q_i`, `r_i` e `w_i`.
- La riga duplicata e' esclusa a monte e non entra in `n_k`.
- La somma dei pesi cluster e' 1.00.
