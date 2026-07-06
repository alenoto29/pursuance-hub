# Punteggio finale E.ON v2

- Fonte raw: `data/raw/commenti social fornitori - E.ON.csv`
- Commenti grezzi: `46`
- Commenti inclusi nel calcolo: `43`
- Commenti esclusi: `3`
- Pos/Neu/Neg: `16/12/15`
- Raw senza robustezza: `7.148/10`
- Overall finale: `7.445/10`
- Posizione ipotetica: `#5 su 15`

## Conteggi cluster

| Cluster | Primario | Secondario |
|---|---:|---:|
| Tariffe e risparmio | 20 | 10 |
| Assistenza e cambio tariffa | 6 | 4 |
| App, bolletta e digitale | 2 | 2 |
| Attivazione e cambio fornitore | 4 | 13 |
| Reputazione e trasparenza | 11 | 9 |

## Score cluster

| Cluster | n | Pos/Neu/Neg | Raw | Lambda | Finale |
|---|---:|---:|---:|---:|---:|
| Tariffe e risparmio | 20 | 8/10/2 | 7.80 | 0.667 | 7.70 |
| Assistenza e cambio tariffa | 6 | 2/0/4 | 7.05 | 0.375 | 7.33 |
| App, bolletta e digitale | 2 | 0/0/2 | 6.51 | 0.167 | 7.33 |
| Attivazione e cambio fornitore | 4 | 0/1/3 | 6.31 | 0.286 | 7.16 |
| Reputazione e trasparenza | 11 | 6/1/4 | 7.71 | 0.524 | 7.61 |

## Esclusioni

- `eon-013`: riferimento esplicito a wattene.it, escluso secondo guida operativa
- `eon-023`: riferimento esplicito a wattene.it, escluso secondo guida operativa
- `eon-024`: non valuta E.ON come fornitore energia: cita solo Kraken in un confronto su Octopus
