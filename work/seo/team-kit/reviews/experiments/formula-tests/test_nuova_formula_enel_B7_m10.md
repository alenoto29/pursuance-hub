# Test nuova formula su ENEL (`B=7`, `m=10`)

## Input
- File: `data/clustered/commenti_enel_cluster.md`
- Commenti analizzati: 79

## Formula usata
```text
s_i = sentiment etichettato (positivo=+1, neutro=0, negativo=-1)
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
- Tariffe e risparmio: `n=16`, `mu=-0.4610`, `raw=2.70`, `lambda=0.615`, `score=4.35`
- Assistenza e cambio tariffa: `n=7`, `mu=-0.7079`, `raw=1.46`, `lambda=0.412`, `score=4.72`
- App, bolletta e digitale: `n=11`, `mu=-0.0323`, `raw=4.84`, `lambda=0.524`, `score=5.87`
- Attivazione e cambio fornitore: `n=29`, `mu=-0.7254`, `raw=1.37`, `lambda=0.744`, `score=2.82`
- Reputazione e trasparenza: `n=16`, `mu=-0.7590`, `raw=1.21`, `lambda=0.615`, `score=3.43`

## Risultato complessivo
- **Overall raw:** `2.30/10`
- **Overall corretto (con robustezza):** `4.37/10`

## Nota interpretativa
In questo dataset il sentiment etichettato è prevalentemente negativo in più cluster, quindi il punteggio raw è molto basso. La correzione con `B=7` e `m=10` attenua parzialmente la discesa, ma non la annulla nei cluster con volume elevato e forte negatività (es. attivazione/cambio fornitore).

## Script replicabile
- `experiments/formula-tests/test_nuova_formula_enel_B7_m10.py`

Comando:
```bash
python3 experiments/formula-tests/test_nuova_formula_enel_B7_m10.py
```
