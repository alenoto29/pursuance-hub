# Punteggio finale E.ON v1

- Fonte raw: `data/raw/commenti social fornitori - E.ON.csv`
- Commenti grezzi: `31`
- Commenti inclusi nel calcolo: `28`
- Commenti esclusi: `3`
- Pos/Neu/Neg: `11/11/6`
- Raw senza robustezza: `7.030/10`
- Overall finale: `7.512/10`
- Posizione ipotetica: `#4 su 15`

## Conteggi cluster

| Cluster | Primario | Secondario |
|---|---:|---:|
| Tariffe e risparmio | 19 | 7 |
| Assistenza e cambio tariffa | 1 | 0 |
| App, bolletta e digitale | 1 | 2 |
| Attivazione e cambio fornitore | 2 | 11 |
| Reputazione e trasparenza | 5 | 4 |

## Score cluster

| Cluster | n | Pos/Neu/Neg | Raw | Lambda | Finale |
|---|---:|---:|---:|---:|---:|
| Tariffe e risparmio | 19 | 8/9/2 | 7.82 | 0.655 | 7.71 |
| Assistenza e cambio tariffa | 1 | 0/0/1 | 6.38 | 0.091 | 7.40 |
| App, bolletta e digitale | 1 | 0/0/1 | 6.38 | 0.091 | 7.40 |
| Attivazione e cambio fornitore | 2 | 0/1/1 | 6.88 | 0.167 | 7.40 |
| Reputazione e trasparenza | 5 | 3/1/1 | 7.84 | 0.333 | 7.61 |

## Esclusioni

- `eon-013`: riferimento esplicito a wattene.it, escluso secondo guida operativa
- `eon-023`: riferimento esplicito a wattene.it, escluso secondo guida operativa
- `eon-024`: non valuta E.ON come fornitore energia: cita solo Kraken in un confronto su Octopus
