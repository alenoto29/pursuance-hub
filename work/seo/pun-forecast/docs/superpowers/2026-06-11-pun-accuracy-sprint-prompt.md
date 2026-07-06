# PROMPT — PUN forecast accuracy sprint (incolla in nuova chat Claude Code)

Progetto: `work/seo/pun-forecast/` (repo `/Users/alessandro.noto/pursuance-hub`). Leggi CLAUDE.md root (riga pun-forecast) prima di operare.

## Stato attuale (2026-06-11, tutto committato e pushato)

- Pipeline v2 live: LightGBM quantile ×3 (p10/p50/p90), direct-horizon D+1..D+7, CQR per-orizzonte, walk-forward 52 origini settimanali `rolling_3y`, gate vs seasonal-naive-7d (soglie D+1-2 ≥15%, D+3-4 ≥10%, D+5-7 ≥5% — MAI abbassarle).
- **30 feature adottate**: base 24 + ENTSO-E load/gen (A65/A71, adottate 2026-06-10, mean MAE −1,32%) + ENTSO-E wind/solar (A69, adottate 2026-06-11, mean MAE −0,46%, D+1 −5,14%, gate D+4 salvato 7,8%→10,2%).
- Ultima run (origine 2026-06-11): gate PASS 7/7, MAE daily D+1 5,30 | D+2 7,90 | D+3 9,23 | D+4 11,40 | D+5 10,37 | D+6 10,60 | D+7 10,38. Coverage [84,6 / 78,8 / **88,5 out** / **86,5 out** / 80,8 / 82,7 / 80,8] — target 75-85, n=52 = rumore ±10pt.
- Track record live: 1 punto (11 giu: reale 127,23 vs p50 135,72, dentro banda, meglio dei baseline). Archivio `data/forecasts/` = append-only, IMMUTABILE.
- 67 test verdi (`source .venv/bin/activate && python3 -m pytest tests/`).
- Confronti A/B: pattern consolidato in `scratch/compare_entsoe.py` e `scratch/compare_entsoe_a69.py` (stessa matrice, stesse origini, verdetto JSON in `.tmp/`).

## Obiettivo sprint: ridurre MAE, priorità D+3..D+7 (dove il modello è debole: 9-11 €/MWh)

Esegui gli esperimenti IN ORDINE. Ognuno segue il protocollo collaudato:
spec OpenSpec (`openspec-propose`, root hub già inizializzato) → implementazione flag-gated (default off) → confronto walk-forward 52 origini su matrice identica → **adozione solo se mean MAE migliora E gate PASS 7/7** → commit (inglese, prefisso `add|update|fix|...`) → archive change. Esito negativo = riportato onesto, feature resta dormiente.

### Esperimento 1 — Recency-weighted training (costo: basso, 1-2h)
Ispirazione: DoorDash "Retraining ML Models in the Wake of COVID-19" (regime change → pesare il recente). Il mercato elettrico 2022 (crisi gas) è un regime diverso dal 2026.
- `sample_weight` esponenziale in LightGBM: `w = 0.5 ** (age_days / half_life)`, mezza-vita da config (`v2.recency_half_life_days`, testare 365 e 730).
- Tocca solo `lib/model_q.py` fit + `lib/backtest_v2.run_walk_forward` (passare weights del train slice).
- Confronto: `scratch/compare_recency.py` (clone pattern compare_entsoe_a69).

### Esperimento 2 — Feature festività estese (costo: basso, 1-2h)
Ispirazione: Greykite (LinkedIn) e Grubhub — gli eventi di calendario dominano gli errori grossi.
- Nuove colonne deterministiche (lag 0): `is_bridge` (giorno feriale tra festivo e weekend — i "ponti" italiani), `days_to_holiday` / `days_from_holiday` (clip ±3), `is_august_weeks` (settimane ISO 32-34, shutdown industriale).
- Tocca `lib/matrix.py` (CALENDAR_COLS o gruppo nuovo flag-gated), test su date note (es. 2 giugno 2026 = martedì → lunedì 1 giugno è ponte).
- Confronto stesso pattern.

### Esperimento 3 — Blend per-orizzonte con seasonal-naive (costo: medio, 2-3h)
Ispirazione: Uber "Forecasting at Uber: An Introduction" — combinare stat+ML batte quasi sempre il singolo modello.
- p50_blend = α_h · p50_model + (1−α_h) · seasonal_naive_7d, con α_h stimato per orizzonte sulle origini walk-forward (griglia 0..1 step 0.1, scelto su MAE out-of-sample con crossfit: α stimato su metà origini, valutato sull'altra metà — MAI in-sample).
- Su D+5-7 il naive è competitivo (impr solo 8-21%): blend può guadagnare dove il modello è debole.
- Bande: ricalibrare CQR sul blend. Attenzione anti-crossing.

### Esperimento 4 — Gas forward: futures TTF/PSV (costo: alto, mezza giornata, fare per ultimo)
Il gas spot lag≥2g è informazione vecchia per D+5-7. La curva forward dà l'aspettativa di mercato per i giorni target.
- PRIMA spike di fattibilità fonte dati: serve fonte gratuita e storicizzabile per backfill 2022→oggi della curva forward day-by-day (candidati: GME MGP-GAS prodotti forward se presenti negli zip già scaricati — controllare `lib/fetch_gas.py` e gli xml negli zip; oppure barchart/ICE = a pagamento, probabilmente NO-GO). **Se non esiste storico honest della curva (cosa vedevi quel giorno), l'esperimento è NO-GO: dichiararlo e fermarsi.** Niente proxy ricostruiti a posteriori (leakage).

### Poi (non esperimenti modello, manutenzione accuratezza):
- CQR con origini giornaliere (~365 punti di calibrazione invece di 52) per stabilizzare la coverage che balla (71%→88% tra run). Solo compute, zero rischio.
- Error analysis dopo ≥10 origini live nel track record: errori per tipo giorno (festivi/lunedì/rampe).

## Vincoli HARD (identici a sempre)
- Token ENTSO-E: `docs/superpowers/entsoe.env` (key `Entsoen_APIKEY`), gitignored — MAI committare/loggare/stampare.
- `data/forecasts/*.json` committati = immutabili. Nuova origine = nuovo file, mai riscrivere.
- MAI force-push main. Commit inglese con prefisso. `dashboard.json` è gitignored (artifact rigenerato).
- Run lunghi (walk-forward ~10-15 min): lanciare con `nohup ... > .tmp/<log> 2>&1 & disown` + Monitor sul log — i task background del harness vengono killati a fine turno.
- Gate thresholds intoccabili. Adozione = mean delta MAE < 0 E gate PASS 7/7. Esito onesto sempre, anche se negativo.
- Ogni esperimento committato separatamente coi numeri nel messaggio.

## Riferimenti letture (facoltative, da applied-ml di Eugene Yan)
- https://eng.uber.com/forecasting-introduction/ (backtest + ensemble)
- https://doordash.engineering/2020/09/15/retraining-ml-models-covid-19/ (regime change / recency)
- https://engineering.linkedin.com/blog/2021/greykite--a-flexible--intuitive--and-fast-forecasting-library (changepoint + holiday features)
- https://bytes.grubhub.com/forecasting-grubhub-order-volume-at-scale-a966c2f901d2 (calendario/eventi)

## Al termine
`git add` mirato + commit + `git pull --rebase origin main` + push. Aggiornare la riga `entsoe_res_features`-style in `config.yaml` con numeri di ogni adozione. Se adottato qualcosa: rigenerare origine live SOLO se è una data nuova.
