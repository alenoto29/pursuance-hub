# Metodo trasparente per stimare un punteggio da commenti social (senza stelle)

## Spiegazione semplice e discorsiva
L'idea di base è trattare ogni commento come un "segnale" che può alzare o abbassare la valutazione del fornitore.

In pratica, per ogni commento facciamo 5 passaggi:

1. Capiamo di quale tema parla (tariffe, assistenza, digitale, attivazione, reputazione).
2. Stimiamo il tono del commento (positivo, neutro o negativo) su una scala continua da -1 a +1.
3. Pesiamo il commento in base alla sua utilità:
   - se è dettagliato e concreto pesa di più,
   - se è molto generico pesa meno,
   - se è vecchio pesa un po' meno,
   - se sembra poco affidabile (spam/duplicato) pesa meno.
4. Facciamo la media pesata per ogni tema e convertiamo in una scala 0-10.
5. Facciamo il punteggio finale combinando i temi con pesi fissi (es. tariffe e assistenza contano di più).

Per evitare risultati troppo "nervosi" quando i commenti sono pochi, applichiamo una correzione statistica: il punteggio viene leggermente riportato verso 5/10 (neutro) finché il campione non cresce. Questo rende il ranking più prudente e difendibile.

## Formula usata nella prova
Per il commento i sul tema t:

- sentiment: `s_i,t` in [-1, 1]
- qualità: `q_i` in [0, 1]
- rilevanza: `rel_i,t` in [0, 1]
- recenza: `r_i` in [0, 1]
- engagement: `e_i` in [0, 1]
- autenticità: `a_i` in [0, 1]

Peso commento:

`w_i,t = rel_i,t * (0.45 + 0.35*q_i + 0.20*e_i) * r_i * a_i`

Punteggio tema grezzo:

`S_t = sum(w_i,t * s_i,t) / sum(w_i,t)`

`score_t_raw = 5 + 5*S_t`   (scala 0-10)

Correzione robustezza (shrinkage):

`N_eff = (sum(w)^2) / sum(w^2)`

`score_t_adj = (N_eff/(N_eff+30))*score_t_raw + (30/(N_eff+30))*5`

Overall:

`Overall = 0.30*Tariffe + 0.30*Assistenza + 0.15*Digitale + 0.15*Attivazione + 0.10*Reputazione`

## Prova su `data/clustered/octopus_commenti_master_backup_per_cluster.md`
Campione analizzato: 46 commenti.

Nota importante su questa prova:
- nel file non ci sono date puntuali per ogni commento, quindi la recenza è stata impostata a 1.0 (tranne due commenti indicati come backup: 0.9);
- non ci sono metriche di upvote/reply, quindi engagement è stato impostato a 0.5 uguale per tutti;
- il sentiment è stato stimato con dizionario lessicale italiano (regola esplicita e replicabile).

### Risultati

- Tariffe e risparmio: `raw 7.22` -> `adj 5.63` (n=12, pos/neu/neg=9/2/1)
- Assistenza e cambio tariffa: `raw 7.17` -> `adj 5.68` (n=14, pos/neu/neg=10/1/3)
- App, bolletta e digitale: `raw 8.76` -> `adj 5.44` (n=4, pos/neu/neg=4/0/0)
- Attivazione e cambio fornitore: `raw 6.48` -> `adj 5.31` (n=8, pos/neu/neg=6/1/1)
- Altro/brand/trasparenza: `raw 6.89` -> `adj 5.39` (n=8, pos/neu/neg=6/1/1)

Punteggio complessivo aggiustato (prudente): **5.54/10**

Lettura corretta del risultato:
- i punteggi grezzi indicano sentiment mediamente positivo;
- il valore aggiustato resta vicino al neutro perché il campione è piccolo per alcuni cluster (specie digitale con 4 commenti);
- questo è voluto: è un meccanismo anti-sovrastima utile quando il ranking deve essere pubblicabile e difendibile.

## File e script della prova
- Script replicabile: `runs/octopus/scoring/calc_octopus_social_score.py`
- Report prova: `runs/octopus/scoring/prova_octopus_scoring.md`

Per una versione "production" conviene aggiungere:
- data precisa di ogni commento,
- numero di upvote/reply,
- deduplica utenti/commenti simili,
- validazione manuale su un campione (per controllare il sentiment automatico).
