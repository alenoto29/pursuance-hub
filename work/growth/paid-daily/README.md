# paid-daily

Dashboard giornaliera Paid EDL Francia. Prima di lavorarci leggere
[`DASHBOARD.md`](DASHBOARD.md): è la memoria canonica per obiettivi, stato, formule,
source of truth, limiti e protocollo di modifica.

## Comandi

```bash
python3 -m pytest tests/
python3 run_all.py --config .tmp/manifest.local.json
```

Per il giro completo export → deploy usare
[`skills/paid-daily-update/SKILL.md`](skills/paid-daily-update/SKILL.md). Gli export, i
checkpoint `.tmp/` e `outputs/` sono locali e gitignored. Non editare gli output generati.

## Entry point

- `paid_daily.py`: ingest, normalizzazione, analisi e shell HTML.
- `dashboard.js`: interazioni e grafici, inlinato in fase di render.
- `references/input-contracts.md`: contratti e autorità delle fonti.
- `references/output-schema.md`: schema e semantica degli output.
- `tests/test_pipeline.py`: regressioni deterministiche.
