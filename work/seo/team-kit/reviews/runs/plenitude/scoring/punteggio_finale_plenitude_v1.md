# Punteggio finale Plenitude v1

- Fonte raw: `data/raw/commenti social fornitori - PLENITUDE.csv`
- Supporto cluster legacy: `.claude/worktrees/interesting-chatterjee-7e7687/plenitude_commenti_cluster.md`
- Righe grezze: `235`
- Commenti inclusi nel calcolo: `216`
- Commenti esclusi: `19`
- Regola recenza: data_commento assente nel CSV: r_i=0.80 per tutti i commenti inclusi
- Overall Plenitude: **6.54/10**

## Score cluster

| Cluster | n | Score | mu_k | lambda | Positivi | Neutri | Negativi |
|---|---:|---:|---:|---:|---:|---:|---:|
| Tariffe e risparmio | 64 | 6.82 | -0.3165 | 0.8649 | 3 | 26 | 35 |
| Assistenza e cambio tariffa | 47 | 6.10 | -0.6812 | 0.8246 | 0 | 6 | 41 |
| App, bolletta e digitale | 56 | 6.93 | -0.2710 | 0.8485 | 4 | 25 | 27 |
| Attivazione e cambio fornitore | 27 | 6.31 | -0.6496 | 0.7297 | 0 | 5 | 22 |
| Reputazione e trasparenza | 22 | 6.82 | -0.3984 | 0.6875 | 2 | 7 | 13 |

## Esclusioni

- 3: commento escluso per riferimento a wattene
- 1: critica il video e non Plenitude
- 1: consiglio generico sulla lettura bollette senza giudizio su Plenitude
- 1: esperienza generica su SDD senza giudizio su Plenitude
- 1: commento generale sull'auto elettrica, non sul fornitore
- 1: parla di errore su app Electroverse, non di Plenitude
- 1: promuove offerta Electra e non valuta Plenitude
- 1: racconto su roaming CoopVoce, non su Plenitude
- 1: commento su iPhone e Wi-Fi, non sul servizio Plenitude
- 1: descrive PosteMobile/fibra in generale, non Plenitude
- 1: messaggio al creator senza giudizio sul fornitore
- 1: insulto al video/creator senza giudizio su Plenitude
- 1: domanda su Iliad fibra, non Plenitude
- 1: risposta generale su truffe/call center, non esperienza con Plenitude
- 1: consiglio generico su numero separato, non giudizio su Plenitude
- 1: discussione sul data breach/call center senza giudizio diretto su Plenitude
- 1: ipotesi su agenzie e CRM, non giudizio diretto su Plenitude

## QA

- Tutti i commenti inclusi hanno cluster valido, `s_i`, `q_i`, `r_i` e `w_i`.
- I commenti con riferimento a Wattene sono esclusi a monte, come da guida sentiment operativa usata negli script precedenti.
- La somma dei pesi cluster è 1.00.
