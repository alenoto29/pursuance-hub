# Punteggio finale NeN v1

- Fonte raw: `data/raw/commenti social fornitori - NeN.csv`
- Righe grezze: `51`
- Commenti inclusi nel calcolo: `39`
- Commenti esclusi: `12`
- Regola recenza: date assolute e relative normalizzate rispetto al 2026-06-05; data mancante: r_i=0.80
- Overall NeN: **7.35/10**

## Conteggi cluster

| Cluster | Primari | Secondari |
|---|---:|---:|
| Tariffe e risparmio | 29 | 4 |
| Assistenza e cambio tariffa | 2 | 8 |
| App, bolletta e digitale | 2 | 2 |
| Attivazione e cambio fornitore | 2 | 3 |
| Reputazione e trasparenza | 4 | 15 |

## Score cluster

| Cluster | n | Score | mu_k | lambda | Positivi | Neutri | Negativi |
|---|---:|---:|---:|---:|---:|---:|---:|
| Tariffe e risparmio | 29 | 7.65 | 0.0810 | 0.7436 | 13 | 7 | 9 |
| Assistenza e cambio tariffa | 2 | 7.12 | -0.9000 | 0.1667 | 0 | 0 | 2 |
| App, bolletta e digitale | 2 | 7.55 | 0.1250 | 0.1667 | 1 | 1 | 0 |
| Attivazione e cambio fornitore | 2 | 7.23 | -0.6500 | 0.1667 | 0 | 0 | 2 |
| Reputazione e trasparenza | 4 | 6.99 | -0.7080 | 0.2857 | 0 | 0 | 4 |

## Esclusioni

- 1: non valuta NeN: confronto generico su Octopus, altri gestori e costo effettivo kWh
- 1: non valuta NeN: commento centrato sull'offerta Italia Gas e Luce
- 1: riferimento a Wattene!/wattene.it, escluso secondo guida operativa
- 1: non valuta NeN: richiesta su passaggio a Italia Gas e Luce e cashback IGL
- 1: riferimento a wattene.it, escluso secondo guida operativa
- 4: ripetizione dello stesso episodio NeN già incluso con nen-003
- 1: non valuta NeN con esperienza propria: confronto risolto a favore di INREN
- 1: ripetizione dello stesso caso economico già incluso con nen-008
- 1: non valuta NeN: commento centrato sulle condizioni dell'offerta Italia Gas e Luce

## QA

- Tutti i commenti inclusi hanno cluster valido, `s_i`, `q_i`, `r_i` e `w_i`.
- La somma dei pesi cluster è 1.00.
- Tutti i 5 cluster hanno almeno un commento incluso.
- I conteggi secondari includono solo `cluster_secondario` non vuoti.
