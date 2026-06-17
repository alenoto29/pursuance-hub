# Punteggio finale Octopus Energy v2_raw

- Fonte raw: `data/raw/commenti social fornitori - OCTOPUS.csv`
- Righe grezze: `45`
- Commenti inclusi nel calcolo: `44`
- Commenti esclusi: `0`
- Regola recenza: data_commento assente nel CSV: r_i=0.80 per tutti i commenti inclusi
- Overall Octopus Energy: **8.19/10**

## Score cluster

| Cluster | n | Score | mu_k | lambda | Positivi | Neutri | Negativi |
|---|---:|---:|---:|---:|---:|---:|---:|
| Tariffe e risparmio | 10 | 8.38 | 0.7019 | 0.5000 | 10 | 0 | 0 |
| Assistenza e cambio tariffa | 17 | 8.46 | 0.6087 | 0.6296 | 15 | 1 | 1 |
| App, bolletta e digitale | 1 | 7.69 | 0.8500 | 0.0909 | 1 | 0 | 0 |
| Attivazione e cambio fornitore | 3 | 7.89 | 0.6780 | 0.2308 | 3 | 0 | 0 |
| Reputazione e trasparenza | 13 | 7.98 | 0.3386 | 0.5652 | 10 | 0 | 3 |

## Esclusioni

- Nessuna esclusione obbligatoria rilevata tra i 44 commenti non vuoti del CSV raw.
- La riga vuota finale del CSV è stata ignorata come riga tecnica non commento.

## QA

- Tutti i commenti inclusi hanno cluster valido, `s_i`, `q_i`, `r_i` e `w_i`.
- Date commento assenti nel CSV: applicato `r_i = 0.80`.
- La somma dei pesi cluster è 1.00.
- Tutti i 5 cluster hanno almeno un commento incluso.
- Il clustering e il sentiment derivano dagli audit Octopus storici sugli stessi testi del raw; la formula usata è quella operativa corrente.
