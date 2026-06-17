# Scoring Method

Metodo operativo per score pagina recensione Papernest.

## Fonte di verità
La formula approvata non è più quella provvisoria basata solo su conteggi positivi/neutri/negativi.

Usare come fonte di verità:

```text
instructions/metodo_punteggio_commenti_operativo.md
```

Guide collegate:

```text
instructions/linee_guida_clustering_commenti_fornitori.md
instructions/linee_guida_sentiment_fornitori.md
```

## Pipeline obbligatoria
Quando l'input è un Excel o Markdown con lista commenti, anche non clusterizzata:

1. clusterizzare i commenti;
2. salvare export clustering;
3. assegnare sentiment `s_i`;
4. salvare export sentiment;
5. calcolare `q_i`, `r_i`, `w_i`;
6. calcolare score di ogni cluster;
7. calcolare overall.

## Output scoring richiesto
Per la pagina servono sempre:

| Campo | Uso pagina |
|---|---|
| `Overall` | rating principale intro/comparatore |
| `Score_k` per cluster | barre/box dei 5 cluster in intro |
| `n_k` per cluster | contesto analisi e QA |
| distribuzione positivi/neutri/negativi | testo analisi cluster |
| export clustering | commenti negli H2 corretti |
| export sentiment | audit score e motivazioni |

## Dove Salvare E Rileggere Gli Score

| Output | Path operativo |
|---|---|
| Score provider singolo | `runs/{fornitore}/scoring/` |
| Score categorie per intro | `runs/{fornitore}/scoring/` |
| Overall usato nel comparatore | `runs/{fornitore}/scoring/` o `runs/_combined/scoring/` |
| Confronti multi-provider | `runs/_combined/scoring/` |

Quando generi la pagina HTML, non ricalcolare a occhio i voti: rileggi gli score già salvati nella run più recente o dichiarata dall'utente.

## Pesi cluster approvati
| Cluster | Peso |
|---|---:|
| Tariffe e risparmio | 0.30 |
| Assistenza e cambio tariffa | 0.30 |
| App, bolletta e digitale | 0.15 |
| Attivazione e cambio fornitore | 0.15 |
| Reputazione e trasparenza | 0.10 |

## Formula approvata
Per ogni cluster:

```text
q_i = (d1_i + d2_i + d3_i + d4_i)/4
w_i = 0.35 + 0.45*q_i + 0.20*r_i
mu_k = sum_i(w_i * s_i) / sum_i(w_i)
Bonus_k_raw = 2.5 + 2.5*mu_k
lambda_k = n_k / (n_k + 10)
Bonus_k = lambda_k * Bonus_k_raw + (1 - lambda_k) * 2.5
Score_k = 5 + Bonus_k
Overall = sum(k=1..5) alpha_k * Score_k
```

## Colori barre
Per barre percentuali:

```text
width = clamp(score * 10, 0, 100)
```

| Score | Colore | Classe template |
|---:|---|---|
| `>= 7.5` | verde | `fill-green` / stato positivo |
| `>= 6.2` e `< 7.5` | arancione | `fill-orange` / stato medio |
| `< 6.2` | rosso | `fill-red` / stato critico |

## Ranking comparatore
Se il ranking non è fornito:
1. ordinare i provider per overall rating discendente;
2. in caso di pari merito, usare `Reputazione e trasparenza` come tie-break;
3. se ancora pari, mantenere l'ordine editoriale del template.

Segnalare nel report se il ranking usa solo i provider già analizzati o se include valori editoriali/esterni.

## Testo metodo punteggio
Il blocco `Come calcoliamo il punteggio` deve essere unico, tecnico e abbastanza approfondito da rendere verificabile la metodologia. Non limitarti a una spiegazione generica.

Deve includere:

1. distinzione tra numero commenti dichiarato in pagina e numero reale usato nello scoring;
2. clustering dei commenti nei 5 temi;
3. sentiment `s_i` su scala `-1 / +1`;
4. qualità `q_i` come media di esperienza diretta, specificità, chiarezza del riferimento al fornitore e utilità decisionale;
5. recenza `r_i`;
6. peso commento `w_i = 0.35 + 0.45*q_i + 0.20*r_i`;
7. media sentiment cluster `mu_k = sum_i(w_i * s_i) / sum_i(w_i)`;
8. trasformazione `Bonus_k_raw = 2.5 + 2.5*mu_k`;
9. robustezza `lambda_k = n_k / (n_k + 10)`;
10. correzione `Bonus_k = lambda_k * Bonus_k_raw + (1 - lambda_k) * 2.5`;
11. overall `Overall = sum(k=1..5) alpha_k * Score_k` con i pesi cluster approvati.

Evita formulazioni che dicano in modo diretto che "partiamo da 5". Puoi spiegare che il risultato è espresso su 10 e che ogni cluster combina segnale osservato, qualità, recenza e robustezza statistica.

Usa accenti corretti nel testo visibile: `è`, `più`, `qualità`, `perché`, `può`.
