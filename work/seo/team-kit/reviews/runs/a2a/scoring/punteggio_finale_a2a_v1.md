# Punteggio finale A2A v1

- Fonte raw: `data/raw/commenti social fornitori - A2A.csv`
- Righe grezze: `31`
- Commenti inclusi nel calcolo: `28`
- Commenti esclusi: `3`
- Regola recenza: usate note tipo '2 mesi fa', '2 anni fa' e '3 anni fa' quando presenti; data mancante: r_i=0.80
- Overall A2A: **7.32/10**

## Esclusioni

- 1x: duplicato esatto di a2a-009; mantenuta la riga con data relativa
- 1x: riga vuota
- 1x: duplicato quasi identico di a2a-014 dello stesso autore

## Conteggi cluster

| Cluster | Primari | Secondari |
|---|---:|---:|
| Tariffe e risparmio | 15 | 7 |
| Assistenza e cambio tariffa | 3 | 1 |
| App, bolletta e digitale | 2 | 2 |
| Attivazione e cambio fornitore | 1 | 7 |
| Reputazione e trasparenza | 7 | 8 |

## Score cluster

| Cluster | n | Score | mu_k | lambda | Positivi | Neutri | Negativi |
|---|---:|---:|---:|---:|---:|---:|---:|
| Tariffe e risparmio | 15 | 6.97 | -0.3516 | 0.6000 | 3 | 2 | 10 |
| Assistenza e cambio tariffa | 3 | 7.55 | 0.0870 | 0.2308 | 2 | 0 | 1 |
| App, bolletta e digitale | 2 | 7.31 | -0.4500 | 0.1667 | 0 | 0 | 2 |
| Attivazione e cambio fornitore | 1 | 7.60 | 0.4500 | 0.0909 | 1 | 0 | 0 |
| Reputazione e trasparenza | 7 | 7.21 | -0.2778 | 0.4118 | 3 | 0 | 4 |

## Distribuzione sentiment

- Positivi: `9`
- Neutri: `2`
- Negativi: `17`
