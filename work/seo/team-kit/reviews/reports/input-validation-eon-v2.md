# Input validation E.ON v2

## Sintesi
- Commenti grezzi: `46`
- Commenti inclusi nel calcolo: `43`
- Commenti esclusi: `3`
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

## Esclusioni

- `eon-013`: riferimento esplicito a wattene.it, escluso secondo guida operativa
- `eon-023`: riferimento esplicito a wattene.it, escluso secondo guida operativa
- `eon-024`: non valuta E.ON come fornitore energia: cita solo Kraken in un confronto su Octopus

## Limiti

- Il dataset è molto concentrato su tariffe e convenienza; app, assistenza e attivazione hanno pochi commenti primari.
- Le date relative sono state normalizzate rispetto al 2026-06-02, data corrente del thread.
- La posizione in classifica è ipotetica perché aggiunge E.ON al riepilogo del 2026-05-26 senza rigenerare le altre run.
