# SPEC - Conversion Harness

## Obiettivo

Costruire un harness deterministico per aumentare il transformation rate del funnel energia/gas su papernest.it, partendo da upload bolletta e arrivando a una raccomandazione commerciale verificabile.

Success metric iniziale:

- lead generati
- TR landing > 10%

## Funnel

```text
Landing papernest.it
-> upload PDF/foto bolletta
-> consenso trattamento dati
-> OCR self-hosted/backend
-> bill_input.json normalizzato
-> confidence gate >= 0.90 sui campi critici
-> scoring offerte partner da CSV normalizzato
-> mostra prima offerta gratis
-> form contatto per sbloccare altre 3 offerte
-> lead_export.csv + email automatica via n8n
```

## Assunzioni

- Il primo deploy reale sara un tool separato nostro, non una feature nativa del CMS.
- "OCR locale" significa self-hosted sul backend del tool, non per forza nel browser dell'utente.
- La bolletta grezza non e necessaria come output persistente del core: il core salva JSON estratto e audit trail.
- L'LLM puo spiegare, ma non puo cambiare numeri, ranking o idoneita.

## Contratti

### `bill_input.json`

Rappresenta i dati estratti dalla bolletta e le confidence per campo.

Campi critici MVP:

- `service_type`
- `annual_kwh` per luce
- `annual_smc` per gas
- `annual_spend_eur`
- `current_supplier`
- `billing_period_days`
- `extraction_confidence.overall`

### `offer_catalog.csv`

Catalogo normalizzato offerte partner.

Colonne minime:

- `offer_id`
- `supplier`
- `offer_name`
- `service_type`
- `pricing_type`
- `estimated_annual_cost_eur`
- `commercial_priority`
- `is_partner`
- `cta_url`
- `compliance_note`

### `recommendation_output.json`

Output unico per dashboard, email e audit interno.

Contiene:

- offerta primaria visibile
- altre 3 offerte bloccate
- risparmio stimato
- pain point bolletta
- copy commerciale controllato
- disclaimer
- stato fallback

### `lead_export.csv`

Output minimo per Ops/Salesforce import iniziale.

Colonne:

- `created_at`
- `first_name`
- `last_name`
- `email`
- `phone`
- `source`
- `service_type`
- `recommended_offer_id`
- `consent_status`

## Confidence Gate

Soglia iniziale: `0.90`.

Se `extraction_confidence.overall < 0.90`, oppure un campo critico manca, il sistema non mostra una raccomandazione piena. Deve produrre un output fallback con:

- `status = "fallback_required"`
- motivi del fallback
- campi da recuperare

## Ranking Offerte

Il ranking MVP usa regole deterministiche:

1. considera solo offerte partner attive
2. filtra per `service_type`, includendo offerte `dual` quando compatibili
3. calcola risparmio annuo stimato: `annual_spend_eur - estimated_annual_cost_eur`
4. combina risparmio e priorita commerciale
5. mostra la prima offerta, blocca le altre tre

## Ruolo LLM

Input consentito:

- `bill_input.json`
- pain point calcolati
- offerte gia rankate
- istruzioni tono/compliance

Output consentito:

- spiegazione dashboard
- subject/body email
- microcopy CTA

Output vietato:

- nuovi numeri
- ranking alternativo
- modifiche a idoneita o risparmio
- promesse di risparmio garantito

## Adapter Futuri

- OCR: PaddleOCR/Tesseract/EasyOCR/docTR da benchmarkare su fixture bollette italiane.
- Email: n8n webhook.
- Salesforce/Ops: prima CSV, poi webhook/API se richiesto.
- Frontend: WordPress-compatible embed con template fisso.

## QA Gates

- Test core passano con `python3 tests/test_harness.py`
- Output JSON valido e stabile
- Fallback scatta sotto confidence `0.90`
- Lead export contiene telefono obbligatorio
- Nessun LLM nel path di calcolo
