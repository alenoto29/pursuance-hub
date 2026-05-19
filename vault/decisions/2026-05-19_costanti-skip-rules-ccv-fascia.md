# Costanti: skip rules R1 (CCV annuale<10€) e R2 (fascia<0.001 solo fisse)

**Data**: 2026-05-19
**Status**: accepted
**Contesto**: `work/costanti/skills/costanti-updater/`

Pipeline scarta entry ARERA che falliscono questi check di sanità:

- **R1**: `CCV_annuale (col Q) < 10€` → skip. Applica a TUTTE le offerte (fissa + variabile). Soglia 10€/anno = pavimento abbonamento realistico.
- **R2**: prezzo componente fascia `< 0.001 €/kWh` (o `€/Smc`) → skip. Applica SOLO a offerte fissa (TIPO_OFFERTA 01).
- **R2-exc**: offerte variabili (TIPO_OFFERTA 02) **non** soggette a R2 — spread variabile basso intrinseco (es. 0.005 €/kWh sopra PUN è lecito).

Entry skippate finiscono in `output/<date>/skipped.json` con `{"reason": "ccv_below_10" | "fascia_below_0001", ...}`. NON entrano in `updates_only.csv` né `added_only.csv`. QA agent verifica skip rate <5% snapshot (BLOCK se >20%).

## Perché

- Dati ARERA sporchi sono real: offerte test, importazioni broken, residui legacy con CCV=0 o prezzo 0 → contaminano CSV WP se passate.
- Variabili devono passare R2 per design: pricing variabile dichiara solo spread (componente F1+PUN+CCV). Spread fisiologicamente <0.001 lecito.
- CCV<10 universale: nessuna offerta legittima ha quota fissa annua <10€ (commissione gestione comunque presente).

## Alternative considerate

- Soglia CCV mensile <1€ invece di annuale <10€ → rifiutato (annuale è valore primario col Q nel CSV, mensile è derivato col R).
- R2 anche su variabili → rifiutato (false positive massivi, perdita offerte legittime).
- Nessuno skip, accetta tutto + flag in qa_report → rifiutato (rumore in updates_only.csv, peggior segnale).

## Conseguenze

- Soglie esposte in `config.yaml`: `min_ccv_annuale: 10`, `min_fascia_price: 0.001`.
- Skip rate monitorato in RUNLOG.md per snapshot.
- Se ARERA cambia formato col Q (es. include IVA), soglia da ricalibrare.
