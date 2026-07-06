# Riepilogo punteggi fornitori

Data riepilogo: 2026-05-26

Aggiornamento: Illumia usa la run `v2` generata dal nuovo file commenti `data/raw/commenti social fornitori - ILLUMIA.csv`. Gli altri fornitori restano allineati alla classifica del 2026-05-22.

## Metodo

Nel riepilogo, `Raw senza robustezza` indica lo score overall calcolato usando i `Bonus_k_raw` dei cluster, quindi prima della correzione di robustezza `lambda_k = n_k / (n_k + 10)`.

`Finale formula` indica lo score overall salvato nei file `punteggio_finale_*.json`, dopo applicazione completa della formula approvata.

## Punteggi

| Rank | Fornitore | Commenti inclusi | Pos/Neu/Neg | Raw senza robustezza | Finale formula | Delta |
|---:|---|---:|---:|---:|---:|---:|
| 1 | Octopus Energy | 44 | 39/1/4 | 9.14 | 8.19 | -0.95 |
| 2 | Dolomiti Energia | 28 | 20/0/8 | 7.95 | 7.70 | -0.24 |
| 3 | Sorgenia | 25 | 17/0/8 | 8.29 | 7.69 | -0.60 |
| 4 | ILLUMIA | 29 | 15/1/13 | 7.04 | 7.40 | +0.36 |
| 5 | EDISON | 30 | 12/3/15 | 6.79 | 7.39 | +0.60 |
| 6 | Estra | 24 | 9/2/13 | 6.67 | 7.39 | +0.71 |
| 7 | ACEA | 24 | 10/0/14 | 6.52 | 7.35 | +0.83 |
| 8 | A2A | 28 | 9/2/17 | 7.23 | 7.32 | +0.08 |
| 9 | Iren | 31 | 13/2/16 | 6.82 | 7.31 | +0.49 |
| 10 | Hera | 44 | 9/3/32 | 7.18 | 7.21 | +0.03 |
| 11 | Enel | 79 | 9/23/47 | 6.85 | 7.16 | +0.31 |
| 12 | Plenitude | 216 | 9/69/138 | 6.31 | 6.54 | +0.23 |

## Voti per intro

Valori finali dopo applicazione completa della formula. Sono i voti da usare per rating overall e barre/box dei cluster nella intro.

| Fornitore | Overall | Tariffe e risparmio | Assistenza e cambio tariffa | App, bolletta e digitale | Attivazione e cambio fornitore | Reputazione e trasparenza |
|---|---:|---:|---:|---:|---:|---:|
| Octopus Energy | 8.19 | 8.38 | 8.46 | 7.69 | 7.89 | 7.98 |
| Dolomiti Energia | 7.70 | 8.06 | 7.68 | 7.68 | 7.13 | 7.60 |
| Sorgenia | 7.69 | 7.57 | 7.57 | 7.88 | 7.81 | 7.94 |
| ILLUMIA | 7.40 | 7.65 | 7.17 | 7.41 | 7.35 | 7.43 |
| EDISON | 7.39 | 7.61 | 7.38 | 7.17 | 7.19 | 7.41 |
| Estra | 7.39 | 7.59 | 7.32 | 7.18 | 7.31 | 7.38 |
| ACEA | 7.35 | 7.78 | 7.17 | 7.25 | 6.87 | 7.44 |
| A2A | 7.32 | 6.97 | 7.55 | 7.31 | 7.60 | 7.21 |
| Iren | 7.31 | 7.54 | 7.05 | 7.37 | 7.13 | 7.58 |
| Hera | 7.21 | 6.80 | 7.73 | 7.31 | 7.18 | 6.74 |
| Enel | 7.16 | 7.15 | 7.04 | 7.62 | 7.23 | 6.72 |
| Plenitude | 6.54 | 6.82 | 6.10 | 6.93 | 6.31 | 6.82 |

## File sorgente punteggi

| Fornitore | File JSON |
|---|---|
| Octopus Energy | `runs/octopus/scoring/punteggio_finale_octopus_v2_raw.json` |
| Dolomiti Energia | `runs/dolomiti/scoring/punteggio_finale_dolomiti_v2.json` |
| Sorgenia | `runs/sorgenia/scoring/punteggio_finale_sorgenia_v2.json` |
| EDISON | `runs/edison/scoring/punteggio_finale_edison_v1.json` |
| Estra | `runs/estra/scoring/punteggio_finale_estra_v1.json` |
| ACEA | `runs/acea/scoring/punteggio_finale_acea_v1.json` |
| A2A | `runs/a2a/scoring/punteggio_finale_a2a_v1.json` |
| Iren | `runs/iren/scoring/punteggio_finale_iren_v2.json` |
| ILLUMIA | `runs/illumia/scoring/punteggio_finale_illumia_v2.json` |
| Hera | `runs/hera/scoring/punteggio_finale_hera_v3.json` |
| Enel | `runs/enel/scoring/punteggio_finale_enel_v1.json` |
| Plenitude | `runs/plenitude/scoring/punteggio_finale_plenitude_v1.json` |

## Lettura rapida

Octopus resta primo anche dopo la correzione di robustezza. Con il nuovo file commenti, Illumia sale a 7.40 e passa dal nono al quarto posto: il miglioramento dipende soprattutto dai nuovi commenti positivi su tariffe, prezzo fisso e condizioni economiche. Edison ed Estra restano molto vicine, entrambe a 7.39.
