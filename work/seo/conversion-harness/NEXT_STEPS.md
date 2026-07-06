# NEXT_STEPS - 2026-06-26

## Stato

Abbiamo creato `work/seo/conversion-harness` come tool separato per il funnel:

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
  - source: `work/seo/landing-risparmio/Italy O&R __ Ops offers overview - Energy.csv`
  - output: `fixtures/offer_catalog.from_ops.csv`
- Test:
  - `tests/test_harness.py`
  - `tests/test_normalize_ops_offers.py`
- Reference campi comparabili:
  - `references/bill-comparable-fields.md`

## Bollette Trovate

Copie temporanee in:

```text
work/seo/conversion-harness/.tmp/raw-bills/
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

> **Aggiornamento 2026-07-06** (change OpenSpec `add-bill-text-extraction`): step 1, 2, 4, 5
> assorbiti dalla change — l'estrazione è stata implementata client-side in JS
> (`landing/extract_pdf_text.js`, inline nel bundle Gutenberg) invece che come script Python;
> l'inventory è in `references/bill-fixtures-inventory.md`; i parser E.ON/Plenitude/Iren vivono
> nel mapping dell'estrattore. Restano aperti: step 3 (schema `bill_input`) e step 6 (OCR).

1. ~~Creare `scripts/extract_bill_text.py`~~ **ASSORBITO 2026-07-06**: estrazione fatta
   client-side in `landing/extract_pdf_text.js` (text-layer nel browser, gate `needs_manual`
   al posto di `needs_ocr`). Ground truth `pdftotext` comunque generata in
   `.tmp/extracted-text/` per l'harness.
   - Input: PDF.
   - Output: testo normalizzato in `.tmp/extracted-text/<slug>.txt`.
   - Regola: se testo estratto sotto soglia, marcare `needs_ocr`.

2. ~~Creare inventory automatica fixture bollette~~ **ASSORBITO 2026-07-06**: inventory
   compilata in `references/bill-fixtures-inventory.md` (supplier, luce/gas, text-extractable,
   coverage, campi + pattern per fixture, decisione prefill 3.2).

3. Aggiornare `schemas/bill_input.schema.json`.
   - Allinearlo a `references/bill-comparable-fields.md`.
   - Separare campi core, analysis fields, ops fields.
   - Aggiungere `field_confidence`.

4. ~~Scrivere primo parser text-first per E.ON luce~~ **ASSORBITO 2026-07-06**: mapping
   nell'estrattore JS estrae supplier, tipo fornitura, consumo annuo (spesa solo Iren) — il
   sottoinsieme che il wizard landing chiede. Campi estesi (POD, period, offer_name, ...)
   restano per la fase harness core (vedi step 3).

5. ~~Generalizzare parser su E.ON gas e Plenitude gas~~ **ASSORBITO 2026-07-06**: pattern
   E.ON gas + Plenitude gas confermati nell'inventory e implementati nel mapping. Regola
   rispettata: solo pattern dichiarati in reference, niente hardcoding oltre.

6. Solo dopo scegliere OCR.
   - Candidato forte: PaddleOCR PP-OCRv6 medium det + rec.
   - Nota: `PP-OCRv6_medium_det_safetensors` da solo fa detection, non OCR completo.
   - Benchmark su `bolletta-luce-fac-simile.pdf` e foto/scansioni future.

## Comandi Verificati

```bash
cd work/seo/conversion-harness
python3 scripts/normalize_ops_offers.py
python3 tests/test_harness.py
python3 tests/test_normalize_ops_offers.py
```

Tutti passavano il 2026-06-26.
