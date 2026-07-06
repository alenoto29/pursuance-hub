# Test nuova formula su Octopus (`B=7`, `m=10`)

## Input
- File: `data/clustered/octopus_commenti_master_backup_per_cluster.md`
- Commenti analizzati: 46

## Formula usata
```text
s_i = p_pos,i - p_neg,i
q_i = (d1_i + d2_i + d3_i + d4_i)/4
r_i = 0.80 (default: data puntuale non disponibile)
w_i = 0.35 + 0.45*q_i + 0.20*r_i
mu_k = sum_i(w_i*s_i)/sum_i(w_i)
Score_k_raw = 5 + 5*mu_k
lambda_k = n_k/(n_k+10)
Score_k = lambda_k*Score_k_raw + (1-lambda_k)*7
Overall = sum(alpha_k*Score_k)
```

Pesi cluster:
- Tariffe e risparmio: 0.30
- Assistenza e cambio tariffa: 0.30
- App, bolletta e digitale: 0.15
- Attivazione e cambio fornitore: 0.15
- Reputazione e trasparenza: 0.10

## Risultati per cluster
- Tariffe e risparmio: `n=12`, `mu=0.4584`, `raw=7.29`, `lambda=0.545`, `score=7.16`
- Assistenza e cambio tariffa: `n=14`, `mu=0.4088`, `raw=7.04`, `lambda=0.583`, `score=7.03`
- App, bolletta e digitale: `n=4`, `mu=0.7087`, `raw=8.54`, `lambda=0.286`, `score=7.44`
- Attivazione e cambio fornitore: `n=8`, `mu=0.2944`, `raw=6.47`, `lambda=0.444`, `score=6.77`
- Reputazione e trasparenza: `n=8`, `mu=0.3669`, `raw=6.83`, `lambda=0.444`, `score=6.93`

## Risultato complessivo
- **Overall raw:** `7.24/10`
- **Overall corretto (con robustezza):** `7.08/10`

## Nota interpretativa
Con `B=7` e `m=10`, i cluster con pochi commenti vengono stabilizzati verso 7 invece che verso 5. In questo dataset l'effetto di correzione è moderato e l'overall resta vicino al valore osservato.

## Script replicabile
- `experiments/formula-tests/test_nuova_formula_octopus_B7_m10.py`

Comando:
```bash
python3 experiments/formula-tests/test_nuova_formula_octopus_B7_m10.py
```
