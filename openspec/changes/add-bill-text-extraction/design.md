# Design: add-bill-text-extraction

## Context

Il switch-funnel (`work/conversion-harness/landing/switch-funnel.html`) è un bundle HTML unico incollato in un blocco Gutenberg su papernest.it. Il percorso "Analizza la bolletta" mostra una dropzone ma nessun file viene letto: stub che degrada al wizard manuale. Le fixture reali in `.tmp/raw-bills/` (Iren luce, E.ON luce/gas, Plenitude gas) sono PDF con text-layer; solo `bolletta-luce-fac-simile.pdf` è un'immagine (caso OCR, fuori scope).

Vincoli ereditati dal bundle (non negoziabili, da `landing/README.md`):

- **MAI il carattere `$` nel file** — niente template literal `${}`, niente `$` come anchor nelle regex (usare `(?=\n)|` fine-stringa via slice, o `[\s\S]` con lookahead alternativi), niente jQuery-style. `grep -c '\$' switch-funnel.html` deve dare 0.
- Zero librerie/font esterni, zero fetch runtime → pdf.js escluso (~2MB, impossibile inline), estrattore va scritto vanilla.
- JS wrappato in `setTimeout(fn, 300)` + try/catch, nessun handler inline, prefisso `swf-`.
- CSS solo token papernest (gate ppn-design-system).

Decisione architetturale (2026-07-06, conversazione): estrazione **client-side nel browser** — vincolo posto da Alessandro: tutto deve stare nel blocco Gutenberg. Il PDF non lascia mai il browser: nessun upload, nessun tema GDPR lato server, coerente con la promessa V1 "nessun dato lascia la pagina". Backend endpoint (Flask/Fly.io + pdfplumber) resta opzione fase 2 se l'hit-rate client-side è insufficiente.

## Goals / Non-Goals

**Goals:**

- Da PDF bolletta con text-layer, estrarre testo leggibile nel browser senza librerie.
- Capire, fixture per fixture, quali campi sono estraibili in modo affidabile e con quali pattern (inventory) — questo decide COSA prefillare.
- Prefill del wizard consumi per i soli campi confermati: supplier, tipo fornitura, consumo annuo, spesa.
- Degrado senza vicolo cieco: qualsiasi fallimento (foto, scansione, font illeggibile, browser vecchio) porta al wizard manuale esistente con messaggio onesto.

**Non-Goals:**

- OCR (scansioni/foto): resta il percorso manuale; rivalutare se fallback rate > 25% (trigger ADR).
- Backend di estrazione o qualsiasi richiesta di rete.
- Parsing universale di ogni fornitore italiano: solo pattern dichiarati dall'inventory sulle fixture disponibili.
- Modifiche al core deterministico (`run_harness.py`, schema, catalogo): il prefill alimenta il wizard, non il ranking.

## Decisions

### D1 — Estrattore vanilla JS con DecompressionStream

Parser PDF minimale: xref/oggetti → content stream con filtro FlateDecode decompresso via `DecompressionStream('deflate')` (API nativa, Chrome 80+/Safari 16.4+/Firefox 113+) → operatori testo `Tj`/`TJ`/`'`/`"` → stringhe `(...)` e `<hex>`.

Font CID/Type0 (comuni nei PDF enterprise dei fornitori): i byte sono glyph ID, serve la CMap **ToUnicode** (`bfchar`/`bfrange`) per mappare a Unicode. La CMap è essa stessa uno stream parsabile: il parser la supporta, altrimenti gran parte delle bollette vere produce testo illeggibile.

Alternative considerate:
- **pdf.js inline**: robusto ma ~2MB minificato + `$` ovunque nel sorgente → incompatibile col bundle. Escluso.
- **Backend pdfplumber**: più robusto ma rompe zero-fetch, richiede infra + GDPR. Rimandato a fase 2.
- **Parser senza ToUnicode**: metà lavoro, ma fallirebbe proprio sulle bollette reali. Escluso.

`DecompressionStream` assente (browser vecchi) → feature-detect all'avvio, percorso upload degrada subito a manuale.

### D2 — Sviluppo test-first fuori dal bundle, poi inline

L'estrattore si sviluppa come modulo standalone (`landing/extract_pdf_text.js`, committato) con harness Node (`node --test` o script semplice) che gira sulle fixture `.tmp/raw-bills/` e confronta con l'output `pdftotext` di riferimento. Solo a estrattore verde lo si inlinea nel bundle (sezione marcata con commenti `SWF_EXTRACTOR_START/END`, stesso pattern dei marker catalogo).

Motivo: debug di un parser binario dentro un file Gutenberg da incollare a mano è cieco; le fixture non sono committate quindi il test resta locale (documentato nel README).

### D3 — Gate qualità prima del prefill

Due soglie in serie:
1. **Testo estratto**: lunghezza minima + presenza di almeno una label àncora ("POD", "PDR", "kWh", "Smc", "consumo"). Sotto soglia → `needs_manual`, degrado immediato.
2. **Campo estratto**: ogni campo prefillato deve matchare un pattern dichiarato nell'inventory; niente match → campo lasciato vuoto nel wizard (mai inventare valori). Coerente col principio "i numeri non li decide un LLM" — qui i numeri li decide una regex dichiarata, verificabile.

Il prefill è sempre **editabile**: il wizard mostra i valori estratti come precompilati, l'utente conferma/corregge. Nessun salto di schermata automatico sui dati estratti.

### D4 — Inventory prima del mapping

`references/bill-fixtures-inventory.md` si compila PRIMA di scrivere il mapping: per ogni fixture → supplier, luce/gas, text-extractable sì/no, campi visibili nel testo estratto, pattern proposto per campo. Il mapping implementa solo i pattern che l'inventory conferma su ≥1 fixture reale. Ordine imposto dal brief di Alessandro: "dopo capiamo quali dati tirare da ciascuna bolletta".

### D5 — Scrittura `$`-free

Regole di codice per l'estrattore inline:
- Concatenazione stringhe, mai template literal.
- Regex senza anchor `$`: fine riga gestita con `\n` esplicito o `slice`.
- Nomi variabili/funzioni senza `$`.
- Check finale già esistente: `grep -c '\$' switch-funnel.html` → 0 (bloccante, stesso gate di build_catalog.py).

## Risks / Trade-offs

- [Font CID senza ToUnicode o encoding custom → testo garbage] → gate D3 lo intercetta (label àncora assenti), degrado a manuale. Fixture negativa già nota (`bolletta-luce-fac-simile.pdf`).
- [Parser vanilla fragile su PDF esotici (xref stream, object stream, LZW)] → supporto dichiarato: FlateDecode + xref classico + xref stream se le fixture lo richiedono; tutto il resto degrada. L'inventory documenta la copertura reale.
- [Peso bundle cresce (~15-25KB stimati di JS estrattore)] → accettabile per un blocco Gutenberg; misurare a fine implementazione, riportare nel README.
- [Mobile: parsing PDF multi-MB nel main thread → jank] → limite dimensione file (es. 15MB), parsing dentro `setTimeout` a chunk; se inaccettabile, valutare Web Worker inline via Blob (verificare compatibilità CSP WP prima).
- [Hit-rate reale basso su bollette fuori dal set fixture] → misurabile solo in produzione; se degrado > 25% scatta trigger ADR → fase 2 backend.
- [Divergenza estrattore standalone vs inline] → l'inline è generato copiando il file standalone tra i marker; mai editare a mano dentro il bundle.

## Migration Plan

1. Deploy = ricopiare `switch-funnel.html` nel blocco Gutenberg (procedura invariata, README).
2. Rollback = incollare la versione precedente del bundle (git) o svuotare il blocco.
3. Nessuna migrazione dati: tutto client-side, nessuno stato persistito.

## Open Questions

- ~~Le fixture E.ON/Iren/Plenitude usano xref classico o xref stream?~~ **Risolto 2026-07-06 (task 1.3)**: E.ON = xref classico; Iren + Plenitude = xref stream (con predictor PNG); Plenitude usa anche ObjStm. Il parser deve supportare xref classico + xref stream + ObjStm + predictor PNG Up. Filtri: solo FlateDecode (DCTDecode = immagini, ignorate). ToUnicode presente su tutte le fixture utili; Edison ne è privo per i runs Type0 (testo semplice WinAnsi ok, il resto degrada via gate). Dettaglio: `work/conversion-harness/.tmp/pdf-structure-notes.md`.
- Web Worker inline consentito dalla CSP di papernest.it? (rilevante solo se il parsing nel main thread risulta lento su mobile)
- Quali dati esattamente da ciascuna bolletta → risposta = inventory (D4), non decidibile a priori.
