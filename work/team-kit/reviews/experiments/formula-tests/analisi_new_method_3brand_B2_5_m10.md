# Analisi 3 brand con nuovo metodo (base 5 + bonus 0-5)

## Parametri
- Formula peso commento: `w_i = 0.35 + 0.45*q_i + 0.20*r_i`
- Bonus grezzo cluster: `Bonus_k_raw = 2.5 + 2.5*mu_k`
- Robustezza: `lambda_k = n_k/(n_k+10)`
- Bonus corretto: `Bonus_k = lambda_k*Bonus_k_raw + (1-lambda_k)*2.5`
- Score cluster: `Score_k = 5 + Bonus_k`
- Recenza usata: `r_i=0.80` (data puntuale non disponibile nei file)

## Overall (confronto)
| Brand | Commenti | Overall raw | Overall corretto |
|---|---:|---:|---:|
| Sorgenia | 17 | 8.38 | **7.69** |
| Enel | 79 | 6.15 | **6.74** |
| Plenitude | 134 | 6.40 | **6.70** |

## Dettaglio per cluster

### Sorgenia
- Tariffe e risparmio: `n=5`, `mu=-0.148`, `bonus_raw=2.13`, `lambda=0.333`, `score=7.38`
- Assistenza e cambio tariffa: `n=2`, `mu=0.249`, `bonus_raw=3.12`, `lambda=0.167`, `score=7.60`
- App, bolletta e digitale: `n=4`, `mu=0.717`, `bonus_raw=4.29`, `lambda=0.286`, `score=8.01`
- Attivazione e cambio fornitore: `n=4`, `mu=0.750`, `bonus_raw=4.38`, `lambda=0.286`, `score=8.04`
- Reputazione e trasparenza: `n=2`, `mu=1.000`, `bonus_raw=5.00`, `lambda=0.167`, `score=7.92`

### Enel
- Tariffe e risparmio: `n=16`, `mu=-0.461`, `bonus_raw=1.35`, `lambda=0.615`, `score=6.79`
- Assistenza e cambio tariffa: `n=7`, `mu=-0.708`, `bonus_raw=0.73`, `lambda=0.412`, `score=6.77`
- App, bolletta e digitale: `n=11`, `mu=-0.032`, `bonus_raw=2.42`, `lambda=0.524`, `score=7.46`
- Attivazione e cambio fornitore: `n=29`, `mu=-0.725`, `bonus_raw=0.69`, `lambda=0.744`, `score=6.15`
- Reputazione e trasparenza: `n=16`, `mu=-0.759`, `bonus_raw=0.60`, `lambda=0.615`, `score=6.33`

### Plenitude
- Tariffe e risparmio: `n=25`, `mu=-0.326`, `bonus_raw=1.69`, `lambda=0.714`, `score=6.92`
- Assistenza e cambio tariffa: `n=28`, `mu=-0.579`, `bonus_raw=1.05`, `lambda=0.737`, `score=6.43`
- App, bolletta e digitale: `n=38`, `mu=-0.376`, `bonus_raw=1.56`, `lambda=0.792`, `score=6.76`
- Attivazione e cambio fornitore: `n=18`, `mu=-0.182`, `bonus_raw=2.04`, `lambda=0.643`, `score=7.21`
- Reputazione e trasparenza: `n=25`, `mu=-0.843`, `bonus_raw=0.39`, `lambda=0.714`, `score=5.99`

## Nota metodologica
Con questa versione (`base=5` + bonus con `B=2.5`) i punteggi finali sono strutturalmente centrati verso `7.5` quando i cluster hanno pochi commenti. Per questo i brand con campione ridotto (es. Sorgenia, 17 commenti totali) risultano più “stabilizzati” in alto rispetto al loro raw.

## Script replicabile
- `experiments/formula-tests/analisi_new_method_3brand_B2_5_m10.py`

Comando:
```bash
python3 experiments/formula-tests/analisi_new_method_3brand_B2_5_m10.py
```
