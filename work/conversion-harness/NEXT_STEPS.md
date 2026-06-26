# NEXT_STEPS - 2026-06-26

## Stato

Abbiamo creato `work/conversion-harness` come tool separato per il funnel:

```text
upload bolletta -> JSON normalizzato -> ranking offerte -> dashboard/email/lead export
```

Il core e deterministico. LLM/OCR/n8n sono adapter futuri, non decidono numeri o ranking.

## Cosa Funziona Gia

- Scaffold progetto con `CLAUDE.md`, `SPEC.md`, ADR iniziale e contratti.
- Harness eseguibile:
  - `scripts/run_harness.py`
  - input: `bill_input.json`, `offer_catalog.csv`, `lead_input.json`
  - output: `recommendation_output.json`, `lead_export.csv`
- Normalizzatore offerte Ops:
  - `scripts/normalize_ops_offers.py`
  - source: `work/landing-risparmio/Italy O&R __ Ops offers overview - Energy.csv`
  - output: `fixtures/offer_catalog.from_ops.csv`
- Test:
  - `tests/test_harness.py`
  - `tests/test_normalize_ops_offers.py`
- Reference campi comparabili:
  - `references/bill-comparable-fields.md`

## Bollette Trovate

Copie temporanee in:

```text
work/conversion-harness/.tmp/raw-bills/
```

Non committate, perche `.tmp/` e ignorata.

Set utile:

- `iren-bolletta-fac-simile.pdf`: Iren luce, PDF testuale.
- `11089752.pdf`: E.ON luce, PDF testuale.
- `30841311.pdf`: E.ON gas, PDF testuale.
- `20939925_calle-comelli.pdf`: Plenitude gas, PDF testuale.
- `edison_bolletta.PDF`: guida/fac-simile Edison gas, testuale ma meno utile per dati reali.
- `bolletta-luce-fac-simile.pdf`: estrae solo `INTERNAL`, candidato OCR vero.

## Decisioni Prese

- Prima pipeline: text-first con `pdftotext`.
- OCR solo fallback per scansioni/foto o PDF non testuali.
- Confidence gate core: `0.90`.
- Ranking solo su offerte partner normalizzate.
- Offerte `only in bundle` escluse dal catalogo MVP.
- Dual sintetico: combinazione deterministica migliore luce + migliore gas per stesso supplier, da confermare con Ops prima di produzione.

## Prossimi Step Domani

1. Creare `scripts/extract_bill_text.py`.
   - Input: PDF.
   - Output: testo normalizzato in `.tmp/extracted-text/<slug>.txt`.
   - Regola: se testo estratto sotto soglia, marcare `needs_ocr`.

2. Creare inventory automatica fixture bollette.
   - File target: `references/bill-fixtures-inventory.md`.
   - Per ogni PDF: supplier, luce/gas, pagine, text-extractable, campi visibili.

3. Aggiornare `schemas/bill_input.schema.json`.
   - Allinearlo a `references/bill-comparable-fields.md`.
   - Separare campi core, analysis fields, ops fields.
   - Aggiungere `field_confidence`.

4. Scrivere primo parser text-first per E.ON luce.
   - Target: `11089752.pdf`.
   - Estrarre almeno: supplier, service_type, market_type, bill_total, period, annual_kwh, period_kwh, offer_name, POD se disponibile.

5. Generalizzare parser su E.ON gas e Plenitude gas.
   - Non fare provider-specific hardcoding oltre pattern dichiarati.
   - Se pattern diverge, registrare in reference prima di ampliare codice.

6. Solo dopo scegliere OCR.
   - Candidato forte: PaddleOCR PP-OCRv6 medium det + rec.
   - Nota: `PP-OCRv6_medium_det_safetensors` da solo fa detection, non OCR completo.
   - Benchmark su `bolletta-luce-fac-simile.pdf` e foto/scansioni future.

## Comandi Verificati

```bash
cd work/conversion-harness
python3 scripts/normalize_ops_offers.py
python3 tests/test_harness.py
python3 tests/test_normalize_ops_offers.py
```

Tutti passavano il 2026-06-26.
