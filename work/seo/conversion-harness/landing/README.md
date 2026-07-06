# landing/ — Switch Funnel Landing (Gutenberg)

Landing funnel di acquisizione end-to-end per papernest.it: consumi → offerte partner → dati contratto → submit stub.
Design lockato: `docs/superpowers/specs/2026-06-26-simulatore-funnel-architecture-design.md` (decision log 2026-07-02).
Change OpenSpec: `openspec/changes/add-switch-funnel-landing/`.

## File

```
landing/
├── README.md                    ← questo file
├── build_catalog.py             ← inietta il catalogo offerte nel bundle HTML
├── build_extractor.py           ← inietta l'estrattore PDF nel bundle HTML
├── extract_pdf_text.js          ← modulo estrattore PDF standalone (fonte dell'inline)
├── test_extract_pdf_text.mjs    ← harness Node per l'estrattore (fixture locali)
└── switch-funnel.html           ← DELIVERABLE: HTML unico da incollare in blocco Gutenberg
```

## V1 = lettura bolletta client-side, lead finale stub

Nessun dato lascia la pagina: zero richieste di rete a runtime.

- **Upload bolletta**: NON più stub (change OpenSpec `add-bill-text-extraction`, 2026-07-06).
  Il PDF viene letto direttamente nel browser (text-layer, vanilla JS, zero librerie): il file
  non viene mai inviato da nessuna parte. Vedi § Percorso upload.
- **Lead finale**: resta stub. L'endpoint reale arriva in fase 2 (spike `/it/cambio`).
  **IBAN/documenti MAI verso Google Apps Script/Sheet.**

CTA sticky telefono + callback rimosse il 2026-07-03 (da riprogettare più avanti).
Logo fornitori: monogramma colorato di fallback; per i loghi reali popolare `SUPPLIER_LOGOS` nel JS con URL dalla media library WP.

## Percorso upload (come funziona)

1. L'utente seleziona/trascina un PDF → `window.swfPdfExtract.analyzeBill(file)` estrae il
   text-layer nel browser (FlateDecode via `DecompressionStream`, xref classico + xref stream +
   ObjStm, operatori Tj/TJ, CMap ToUnicode per font CID).
2. Gate qualità: min 400 caratteri di testo + almeno una label àncora (POD/PDR/kWh/Smc/consumo)
   + max 15MB + feature-detect `DecompressionStream`. Gate fallito (foto, scansione, browser
   vecchio) → messaggio onesto + wizard manuale, nessun vicolo cieco.
3. Gate passato → schermata `#swf-s-bill` ("Ecco la tua bolletta"): **box read-only** con tutti i
   dati letti (fornitore, fornitura, consumo, fasce F1/F2/F3, prezzo energia e quota fissa in
   bolletta, spesa media mensile) — tono di certezza, niente campi aperti. Matita "Modifica i
   dati" in fondo al box → apre i campi editabili (tipo/consumo/spesa). Se manca un dato portante
   (tipo o consumo) i campi sono aperti da subito. Conferma → DIRETTO a calc/offerte: niente
   domande di stima, niente form spesa (quel form resta solo per il percorso manuale). Senza
   spesa le offerte escono senza chip "spesa attuale" e senza badge risparmio. Consumo mancante
   o dual → fallback alle domande di stima.
4. Campi estratti (decisione 3.2 + estensioni, `references/bill-fixtures-inventory.md`): tipo
   fornitura, consumo annuo, fornitore attuale, fasce (E.ON/Iren luce), prezzi attuali quota
   consumi + quota fissa (E.ON/Plenitude; informativi, MAI nel badge risparmio — perimetro
   diverso), spesa mensile con rotte per-supplier (Iren annua/12; E.ON storico spesa annua / mesi
   periodo; Plenitude totale bolletta riportato ad annuo con pesi stagionali gas). Campo senza
   match = assente dal box, mai stimato. OCR fuori scope (fallback = wizard manuale).

## Build

### Refresh prezzi (catalogo)

```bash
cd work/seo/conversion-harness
python3 scripts/normalize_ops_offers.py          # CSV Ops → fixtures/offer_catalog.from_ops.csv
python3 landing/build_catalog.py                 # catalogo B2C disponibile → iniettato in switch-funnel.html
```

`build_catalog.py` riscrive il blocco tra i marker `/*SWF_CATALOG_START*/` e `/*SWF_CATALOG_END*/`
dentro `switch-funnel.html`, con data snapshot. Idempotente.

### Estrattore PDF

```bash
python3 landing/build_extractor.py               # extract_pdf_text.js → iniettato tra i marker SWF_EXTRACTOR_*
```

Da rilanciare dopo OGNI modifica a `extract_pdf_text.js`. MAI editare a mano il blocco inline tra
`/*SWF_EXTRACTOR_START*/` e `/*SWF_EXTRACTOR_END*/` nel bundle: viene sovrascritto. Idempotente,
blocca se il modulo contiene il carattere dollar.

### Harness estrattore (test locale)

```bash
node landing/test_extract_pdf_text.mjs
```

Richiede fixture locali NON committate: PDF in `.tmp/raw-bills/` + ground truth in
`.tmp/extracted-text/` (generata con `pdftotext -layout <pdf> .tmp/extracted-text/<slug>.txt`).
Fixture assenti → exit 2 con messaggio chiaro (niente falsi verdi). Copre coverage testo vs
pdftotext + valori attesi per campo (Iren 4314 kWh, E.ON 2267,67 kWh / 246,2 Smc, Plenitude
585 Smc; spesa 87,46 / 80,95 / 42,42 / 73,68 €/mese; fasce E.ON e Iren) + caso negativo
(PDF immagine respinto dal gate).

Peso bundle: ~98,6KB totali, di cui ~35KB estrattore.

## Deploy

1. Rigenerare il catalogo (sopra) se il CSV Ops è cambiato
2. Copiare TUTTO il contenuto di `switch-funnel.html`
3. Incollare in un blocco **HTML personalizzato** (Gutenberg) sulla pagina WP dedicata
4. Rollback = svuotare il blocco

## Vincoli (non negoziabili)

- **MAI il carattere `$` nel file** (né JS, né CSS, né commenti): il sistema costanti WP papernest
  interpreta le coppie `$...$` come placeholder e inghiotte il testo in mezzo → JS corrotto in produzione
  (scoperto su /luce-gas/test-5/ 2026-07-02: `var $$` → `var  =` → SyntaxError). Check: `grep -c '\$' switch-funnel.html` deve dare 0.
  `build_catalog.py` blocca cataloghi contenenti `$`.
  Il vincolo si estende a `extract_pdf_text.js` (viene inlinato nel bundle): niente template
  literal, niente `$` come anchor nelle regex (fine riga = `\n` esplicito). `build_extractor.py`
  lo blocca comunque. NB: `test_extract_pdf_text.mjs` può contenere `$` — non finisce mai nel bundle.
- Zero plugin, zero librerie/font esterni, zero fetch runtime
- JS wrappato in `setTimeout(fn, 300)` + try/catch, nessun handler inline
- Prefisso `swf-` su tutte le classi/ID (coesistenza con `.ckq-` altrove)
- CSS solo con token papernest (gate ppn-design-system)
- Wording offerte: "adattata al tuo profilo", MAI "migliore"
