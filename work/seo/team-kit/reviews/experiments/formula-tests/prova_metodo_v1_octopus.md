# Prova metodo v1 su `data/clustered/octopus_commenti_master_backup_per_cluster.md`

## Dataset
- File: `data/clustered/octopus_commenti_master_backup_per_cluster.md`
- Commenti analizzati: 46
- Cluster: 5

## Formula applicata

```text
s_i = sentiment in [-1, +1]
q_i = (d1 + d2 + d3 + d4) / 4
r_i = 1 (mancano date puntuali per singolo commento)
w_i = (0.60 + 0.40*q_i) * r_i
mu_k = sum(w_i*s_i) / sum(w_i)
Score_k_raw = 5 + 5*mu_k
lambda_k = n_k / (n_k + 15)
Score_k = lambda_k*Score_k_raw + (1-lambda_k)*5
Overall = sum(alpha_k * Score_k)
```

Pesi cluster (`alpha_k`):
- Tariffe e risparmio: 0.30
- Assistenza e cambio tariffa: 0.30
- App, bolletta e digitale: 0.15
- Attivazione e cambio fornitore: 0.15
- Reputazione e trasparenza: 0.10

## Risultati
- Tariffe e risparmio: `n=12`, `mu_k=0.4076`, `raw=7.04`, `lambda_k=0.444`, `score=5.91`
- Assistenza e cambio tariffa: `n=14`, `mu_k=0.3739`, `raw=6.87`, `lambda_k=0.483`, `score=5.90`
- App, bolletta e digitale: `n=4`, `mu_k=0.7101`, `raw=8.55`, `lambda_k=0.211`, `score=5.75`
- Attivazione e cambio fornitore: `n=8`, `mu_k=0.2914`, `raw=6.46`, `lambda_k=0.348`, `score=5.51`
- Reputazione e trasparenza: `n=8`, `mu_k=0.3704`, `raw=6.85`, `lambda_k=0.348`, `score=5.64`

## Punteggio complessivo
**Overall: 5.80 / 10**

## Lettura del risultato
- I punteggi grezzi (`raw`) sono tutti sopra 6, quindi il tono medio dei commenti è positivo.
- La correzione di robustezza abbassa i valori verso 5 quando i commenti nel cluster sono pochi (es. cluster digitale con n=4).
- Il risultato finale è volutamente prudente e più difendibile in un contesto pubblico.

## Riproducibilità
Script usato:
- `experiments/formula-tests/prova_metodo_v1_octopus.py`

Comando:
```bash
python3 experiments/formula-tests/prova_metodo_v1_octopus.py
```
