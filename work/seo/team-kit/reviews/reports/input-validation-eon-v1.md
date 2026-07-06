# Input validation E.ON v1

## Sintesi
- Commenti grezzi: `31`
- Commenti inclusi nel calcolo: `28`
- Commenti esclusi: `3`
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

## Esclusioni

- `eon-013`: riferimento esplicito a wattene.it, escluso secondo guida operativa
- `eon-023`: riferimento esplicito a wattene.it, escluso secondo guida operativa
- `eon-024`: non valuta E.ON come fornitore energia: cita solo Kraken in un confronto su Octopus

## Limiti

- Il dataset è molto concentrato su tariffe e convenienza; app, assistenza e attivazione hanno pochi commenti primari.
- Le date relative sono state normalizzate rispetto al 2026-06-02, data corrente del thread.
- La posizione in classifica è ipotetica perché aggiunge E.ON al riepilogo del 2026-05-26 senza rigenerare le altre run.
