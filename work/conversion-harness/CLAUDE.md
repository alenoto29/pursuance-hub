# CLAUDE.md - conversion-harness

## Scope

Tool separato per progettare e testare il funnel di conversione bolletta -> analisi -> offerta consigliata -> lead per Ops.

Canale iniziale: landing embeddabile su papernest.it.

## Principi

- I numeri non li decide un LLM.
- OCR, LLM, email e n8n sono adapter sostituibili.
- Il motore core lavora solo su JSON/CSV normalizzati.
- Se la confidence OCR sui campi critici e sotto `0.90`, si attiva fallback prima di mostrare l'analisi.
- La dashboard e un template fisso alimentato da `recommendation_output.json`.
- Il lead minimo nasce dopo upload/consenso: nome, cognome, email, telefono.

## Entry Point

Leggere in ordine:

1. `SPEC.md`
2. `docs/adr/2026-06-26-initial-architecture.md`
3. `schemas/bill_input.schema.json`
4. `schemas/recommendation_output.schema.json`

## Comandi

```bash
python3 scripts/run_harness.py \
  --bill fixtures/bill_input.sample.json \
  --offers fixtures/offer_catalog.sample.csv \
  --lead fixtures/lead_input.sample.json \
  --out outputs/recommendation_output.sample.json \
  --lead-out outputs/lead_export.sample.csv

python3 tests/test_harness.py
```

## Fonti Dati

Fonte offerte Ops individuata nel repo:

- `work/landing-risparmio/Italy O&R __ Ops offers overview - Energy.csv`

Quel CSV e una fonte operativa grezza, non ancora un contratto stabile per questo harness. Prima dell'uso runtime va normalizzato in un `offer_catalog.csv` con colonne esplicite.

## Decisioni Bloccate

- Nome progetto: `work/conversion-harness`
- Backend target: tool separato nostro
- Frontend target: landing papernest.it
- Lead capture: dopo prima offerta
- Telefono: obbligatorio
- Output dashboard: template fisso
- WhatsApp: fuori scope iniziale
- Email: automaticabile via n8n, ma adapter dopo core

## Fuori Scope Iniziale

- Integrazione Salesforce diretta
- API WhatsApp
- OCR production-ready
- UI WordPress finale
- Parsing universale di ogni formato bolletta senza fallback
