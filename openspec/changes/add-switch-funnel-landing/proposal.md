# Proposal: add-switch-funnel-landing

## Why

Il mercato IT converte solo tramite call center (war-room §4: transformation rate = leak provato). Serve una landing su papernest.it dove lo user completa il funnel di acquisizione end-to-end in autonomia: analisi consumi → offerte partner consigliate → inserimento dati contratto. Design lockato 2026-07-02 in `docs/superpowers/specs/2026-06-26-simulatore-funnel-architecture-design.md` (grill-me, 7 decisioni): v1 = struttura UI completa con submit stub; endpoint lead reale = fase 2.

## What Changes

- Nuova landing funnel come **HTML unico per blocco Gutenberg** (pattern `codice_testo.html`: zero plugin, JS in `setTimeout`+try/catch, no handler inline), in `work/seo/conversion-harness/landing/`
- Funnel a schermate: hero + bivio (OCR stub / manuale) → consumi (tap one-step auto-advance + form) → offerte ranked → step dati 1-2-3 (intestatario → IBAN → documenti+CF) → submit stub
- Catalogo offerte B2C **baked-in a build time** da `scripts/normalize_ops_offers.py` (fonte CSV ONR) → bundle JS inline; ranking client-side deterministico sui consumi reali dello user
- Validazione codice fiscale checksum client-side (calcolatore completo = fase 2)
- CTA sticky sempre visibile: `tel:` reale + callback stub (mini-form nome+telefono)
- Gate **ppn-design-system** obbligatorio su tutto il CSS; token papernest mai sovrascritti
- NESSUN invio dati reale in v1: tutti i submit (lead, callback, upload bolletta) sono stub. IBAN/documenti mai verso Google Apps Script/Sheet (GDPR, vincolo fase 2)

## Capabilities

### New Capabilities

- `funnel-shell`: struttura landing Gutenberg-safe — schermate, progress bar persistente, navigazione avanti/indietro, vincoli WP, responsive mobile/desktop
- `consumption-intake`: bivio OCR-stub/manuale + raccolta consumi (tap auto-advance per scelte, form per spesa/regione/fornitore) + stima kWh/Smc
- `offer-recommendation`: catalogo offerte baked-in dal normalizzatore harness + ranking client-side sui consumi reali + card offerte partner
- `contract-data-steps`: i 3 step dati contratto (intestatario, IBAN condizionale, documenti + validazione CF checksum) con submit stub
- `persistent-call-cta`: CTA sticky tel: reale + callback stub su tutte le schermate

### Modified Capabilities

_(nessuna — `openspec/specs/` non contiene capability esistenti toccate da questa change)_

## Impact

- **Nuovo codice**: `work/seo/conversion-harness/landing/` (HTML unico + eventuale build script per iniettare il catalogo)
- **Riuso**: `work/seo/conversion-harness/scripts/normalize_ops_offers.py` + `fixtures/offer_catalog.from_ops.csv`; pattern UI/vincoli da `work/seo/landing-risparmio/cta-simulatore.html` (prefisso classi NUOVO, no `.ckq-`)
- **Dipendenze dati**: `work/seo/landing-risparmio/Italy O&R __ Ops offers overview - Energy.csv` (fonte Ops, refresh manuale)
- **Design**: gate ppn-design-system; reference UX `ui-ux-pro-max` + `work/seo/ux-guidelines/ux-principles.json`
- **Fuori scope v1**: OCR engine, endpoint lead `/admin`, e-sign, calcolatore CF completo, invio callback — tutti fase 2 (apre con spike `/it/cambio`)
