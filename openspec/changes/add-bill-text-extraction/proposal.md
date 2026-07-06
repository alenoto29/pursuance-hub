# Proposal: add-bill-text-extraction

## Why

Il percorso "Analizza la bolletta" del switch-funnel è uno stub: l'upload degrada subito al wizard manuale con la promessa "l'analisi automatica arriverà a breve". La maggior parte delle bollette italiane sono PDF con text-layer (verificato su fixture Iren/E.ON/Plenitude): i dati sono estraibili senza OCR e senza backend, direttamente nel browser. Attivare l'estrazione riduce friction nel punto di ingresso del funnel mantenendo la promessa V1 "nessun dato lascia la pagina".

## What Changes

- Estrattore text-layer PDF client-side in vanilla JS, inline nel bundle Gutenberg `switch-funnel.html` (FlateDecode via `DecompressionStream` nativo, operatori testo Tj/TJ, CMap ToUnicode per font CID). Zero librerie esterne, zero fetch: il PDF non lascia il browser.
- Gate qualità estrazione: se il testo estratto è sotto soglia o privo di label riconoscibili (foto, scansioni, PDF non testuali), il funnel degrada al wizard manuale esistente — stesso esito, nessun vicolo cieco.
- Analisi fixture reali (`.tmp/raw-bills/`): per ciascuna bolletta si documenta quali campi sono estraibili e con quali pattern → `references/bill-fixtures-inventory.md` (decide COSA tirare da ciascuna bolletta, base per il mapping).
- Mapping minimo testo → prefill wizard: supplier, tipo fornitura (luce/gas), consumo annuo, spesa — solo i campi che l'inventory conferma affidabili; il resto resta al wizard.
- Copy del percorso upload aggiornato (rimozione "sarà disponibile a breve").
- Supera il requirement "Percorso upload (stub)" di `consumption-intake` (change `add-switch-funnel-landing`, non ancora archiviata).

Fuori scope: OCR (resta fallback futuro, trigger ADR 25%), backend/endpoint di estrazione (opzione fase 2 se hit-rate client-side insufficiente), parsing universale di ogni fornitore.

## Capabilities

### New Capabilities

- `bill-text-extraction`: estrazione client-side del text-layer da PDF bolletta nel bundle Gutenberg, gate di qualità con degrado al percorso manuale, mapping dei campi confermati dall'inventory verso il prefill del wizard consumi.

### Modified Capabilities

<!-- Nessuna capability archiviata in openspec/specs/ viene modificata.
     Nota: il requirement "Bivio di ingresso OCR/manuale — Percorso upload (stub)" vive nella
     change add-switch-funnel-landing (pending): questa change lo supera; riconciliare in fase di archive. -->

## Impact

- `work/conversion-harness/landing/switch-funnel.html` — nuovo modulo JS estrattore + wiring dropzone + prefill; vincoli non negoziabili invariati: **zero carattere `$`** (attenzione: niente template literal, niente `$` come anchor regex), zero fetch, prefisso `swf-`, JS in `setTimeout` + try/catch.
- `work/conversion-harness/references/bill-fixtures-inventory.md` — nuovo (inventory campi estraibili per fixture).
- `work/conversion-harness/landing/README.md` — sezione upload aggiornata.
- Fixture `.tmp/raw-bills/` non committate: servono localmente per i test; `bolletta-luce-fac-simile.pdf` resta caso negativo atteso (degrada a manuale).
- Nessun impatto su core harness (`scripts/run_harness.py`), schema o catalogo offerte: l'estrazione alimenta solo il prefill del wizard, i numeri del ranking restano deterministici dal core.
- Gate ppn-design-system per ogni modifica visibile (stati dropzone, messaggi).
