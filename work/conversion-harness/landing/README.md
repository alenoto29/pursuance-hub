# landing/ — Switch Funnel Landing (Gutenberg)

Landing funnel di acquisizione end-to-end per papernest.it: consumi → offerte partner → dati contratto → submit stub.
Design lockato: `docs/superpowers/specs/2026-06-26-simulatore-funnel-architecture-design.md` (decision log 2026-07-02).
Change OpenSpec: `openspec/changes/add-switch-funnel-landing/`.

## File

```
landing/
├── README.md            ← questo file
├── build_catalog.py     ← inietta il catalogo offerte nel bundle HTML
└── switch-funnel.html   ← DELIVERABLE: HTML unico da incollare in blocco Gutenberg
```

## V1 = struttura UI con submit stub

Nessun dato lascia la pagina: lead finale e upload bolletta sono stub (zero richieste di rete).
CTA sticky telefono + callback rimosse il 2026-07-03 (da riprogettare più avanti).
Logo fornitori: monogramma colorato di fallback; per i loghi reali popolare `SUPPLIER_LOGOS` nel JS con URL dalla media library WP.
L'endpoint reale arriva in fase 2 (spike `/it/cambio`). **IBAN/documenti MAI verso Google Apps Script/Sheet.**

## Build (refresh prezzi)

```bash
cd work/conversion-harness
python3 scripts/normalize_ops_offers.py          # CSV Ops → fixtures/offer_catalog.from_ops.csv
python3 landing/build_catalog.py                 # catalogo B2C disponibile → iniettato in switch-funnel.html
```

`build_catalog.py` riscrive il blocco tra i marker `/*SWF_CATALOG_START*/` e `/*SWF_CATALOG_END*/`
dentro `switch-funnel.html`, con data snapshot. Idempotente.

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
- Zero plugin, zero librerie/font esterni, zero fetch runtime
- JS wrappato in `setTimeout(fn, 300)` + try/catch, nessun handler inline
- Prefisso `swf-` su tutte le classi/ID (coesistenza con `.ckq-` altrove)
- CSS solo con token papernest (gate ppn-design-system)
- Wording offerte: "adattata al tuo profilo", MAI "migliore"
