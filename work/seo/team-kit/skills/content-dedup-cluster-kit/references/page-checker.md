# Page Checker Gate Reference

Questo kit deve passare da un gate finale ispirato alla skill `page-checker` prima di consegnare l'output.

## Ordine ultimo della pipeline

1. Similarity/dedup checker.
2. Report macro.
3. Italian Proofreader QA.
4. Page Checker Gate.

Il Page Checker Gate è sempre l'ultimo blocco nel report.

## Cosa controlla

- Heading quality: H1 presente, lunghezza ragionevole, H2 non ripetitivi.
- Fact-check risk: presenza di prezzi, numeri di telefono o claim verificabili da controllare.
- Qualità italiano: riusa il controllo deterministico di `proofread_output.py`.
- Handoff: se non sono stati forniti URL live, il report deve dire `MANUAL_REQUIRED`.

## Uso con URL live

Passare uno o più URL:

```bash
python3 skills/content-dedup-cluster-kit/scripts/run_content_dedup_cluster.py \
  --cluster site \
  --page-check-url https://www.example.com/pagina/
```

Il gate fetch-a gli URL e allega note sintetiche. Il fact-check resta prudenziale: i claim sono classificati come `DA VERIFICARE` quando richiedono fonte ufficiale.
