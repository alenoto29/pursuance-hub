# Tasks: add-switch-funnel-landing

## 1. Setup e dati

- [x] 1.1 Creare `work/seo/conversion-harness/landing/` con README (scopo, come si builda, come si deploya in Gutenberg)
- [x] 1.2 Rigenerare `offer_catalog.from_ops.csv` con `normalize_ops_offers.py` dal CSV Ops corrente e verificare i test del normalizzatore
- [x] 1.3 Script build `landing/build_catalog.py`: filtra B2C + `is_currently_available=Yes`, emette JSON compatto con data snapshot da iniettare nel bundle inline
- [x] 1.4 Leggere gate ppn-design-system (`work/seo/design-system/CLAUDE.md`) + token `design_tokens.css`; consultare `ui-ux-pro-max` e `work/seo/ux-guidelines/ux-principles.json` per pattern conversione (reference only, token papernest intoccabili)

## 2. Shell del funnel

- [x] 2.1 Scaffold HTML unico `landing/switch-funnel.html`: root `swf-`, struttura schermate, progress bar persistente, navigazione avanti/indietro con stato conservato
- [x] 2.2 CSS base con token papernest, prefisso `swf-` ovunque, responsive 360px→desktop, target touch ≥44px
- [x] 2.3 JS core wrappato `setTimeout(300)`+try/catch, zero handler inline, radio gate in wrapper — verificare contro vincoli WP di landing-risparmio

## 3. Intake consumi

- [x] 3.1 Hero + schermata bivio: card "Analizza la bolletta" / "Inserisci i consumi"
- [x] 3.2 Dropzone OCR stub: accetta file solo lato UI, nessun upload, messaggio "analisi automatica in arrivo" + instradamento al manuale
- [x] 3.3 Schermate one-tap auto-advance: tipo fornitura, tipo casa, persone, uso energia
- [x] 3.4 Schermata form consumi: spesa mensile + regione + fornitore attuale, validazione inline
- [x] 3.5 Stima deterministica kWh/Smc annui + spesa attuale annualizzata; schermata profilo consumo

## 4. Offerte

- [x] 4.1 Iniettare catalogo baked-in (output 1.3) come `<script>` inline
- [x] 4.2 Ranking client-side: costo annuo = prezzo unitario effettivo × consumi reali + quota fissa annualizzata; ordinamento crescente, filtro luce/gas per tipo scelto
- [x] 4.3 Card offerte: fornitore, nome, fisso/variabile, stima mensile/annua, delta risparmio; wording "adattata al tuo profilo" (MAI "migliore") + disclaimer stima con data snapshot
- [x] 4.4 Selezione offerta → registra nello stato → avanza a step dati 1

## 5. Step dati contratto

- [x] 5.1 Step 1 intestatario: nome/cognome, indirizzo fornitura, residente sì/no, ruolo (proprietario/affittuario/altro) + validazione
- [x] 5.2 Step 2 IBAN condizionale: sì→solo IBAN, no→nome intestatario conto+IBAN; validazione IBAN IT mod-97
- [x] 5.3 Step 3 documenti: scelta CDI/passaporto/patente → numero, data rilascio, data scadenza (no date passate) + campo CF con validazione checksum ufficiale
- [x] 5.4 Riepilogo + submit stub: conferma onesta ("un esperto ti contatterà"), zero richieste di rete, zero persistenza esterna
- [ ] 5.5 ⚠️ Conferma con Alessandro campi esatti step 1 contro la landing paid (assunzione: nome/cognome + indirizzo inclusi)

## 6. CTA sticky

- [x] 6.1 Barra sticky bottom (mobile) / floating (desktop) con `tel:` reale — numero e orari da Alessandro — mai sovrapposta ai controlli
- [x] 6.2 Mini-form callback nome+telefono con validazione e submit stub

## 7. QA e consegna

- [x] 7.1 Gate ppn-design-system su tutto il CSS
- [x] 7.2 Check vincoli WP (stile landing-validator): no handler inline, setTimeout wrap, prefissi, ID univoci, radio gate
- [x] 7.3 Network audit: durante l'intero funnel NESSUNA richiesta di rete; IBAN/documenti/CF mai in uscita
- [x] 7.4 Test responsive 360/768/1280 + peso payload (target: catalogo B2C-only, no librerie/font esterni)
- [x] 7.5 Proofreading italiano (pattern italian-proofreader) su tutto il copy
- [x] 7.6 Test end-to-end manuale: entrambi i path del bivio, tutti i branch condizionali (IBAN sì/no, 3 tipi documento), back-navigation con stato

## 8. Fix produzione WP (2026-07-02, /luce-gas/test-5/)

- [x] 8.1 Purge carattere `$` dall'intero bundle (templating costanti WP inghiotte coppie `$...$`): helper `$`/`$$` → `byId`/`qsa`, regex senza anchor di coda, guard in build_catalog.py, vincolo in README + design.md D8 + spec funnel-shell
- [x] 8.2 Schermata transizione "stiamo calcolando" (~2s, 3 step progressivi) tra form consumi e offerte; back dalle offerte salta la transizione (design.md D9)

## 9. Fix UX produzione round 2 (2026-07-03)

- [x] 9.1 Scroll: `scrollIntoView` a ogni cambio schermata spingeva la pagina in giù → scroll solo se l'inizio del funnel è sopra la viewport (mai verso il basso)
- [x] 9.2 Heading `<h1>/<h2>` → `<div role="heading">`: i tag h2 del funnel finivano nel TOC sidebar di WP
- [x] 9.3 Transizione "stiamo calcolando" allungata: 2.1s → 4.4s (step a 1000/2300/3600ms)
- [x] 9.4 Card offerte: logo fornitore (monogramma fallback + mappa `SUPPLIER_LOGOS` per URL reali), componenti prezzo visibili (luce €/kWh, gas €/Smc, CCV €/mese), `<details>` "Scopri di più" con dettaglio componenti, tipo prezzo, modalità pagamento "Solo addebito diretto SDD", link Portale Offerte ARERA
- [x] 9.5 Rimossa CTA sticky telefono + pannello callback (supersede §6; da riprogettare più avanti)
