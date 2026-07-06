---
name: cta-simulatore
description: "Genera e modifica la CTA simulatore self-contained (cta-simulatore.html) per la landing check-up bollette. Quiz 5 step + risultati inline (profilo consumo + top 3 offerte partner) da incollare come costante WP in qualsiasi pagina. Nessun redirect: l'intero funnel si completa nella CTA. Attivare quando Alessandro chiede: modifica CTA simulatore, aggiorna box quiz, cambia step CTA, aggiungi step, modifica offerte CTA, aggiorna fallback CTA."
---

# CTA Simulatore — Self-contained funnel

Genera e modifica il box simulatore compatto (`cta-simulatore.html`) usato come costante WP in altre pagine. Il funnel si completa interamente nella CTA: raccolta dati (5 step) + calcolo consumo + top 3 offerte partner + CTA `tel:` — niente redirect.

## Intent
- Obiettivo: CTA che vive autonoma in qualsiasi pagina WP e produce risultati + offerte senza inviare l'utente altrove
- Ottimizza per: conversione inline (chiamata fornitore) > compattezza (max 468px) > dati live dal Sheet
- Sacrifica: ricchezza visiva (niente mappa/torta/grafico barre — restano sulla landing completa)
- Successo: utente compila 5 step, vede profilo consumo + stima risparmio + top 3 offerte, clicca `tel:` per chiamare
- Fallimento: fetch Sheet lento/fallisce → deve comunque mostrare offerte (fallback bundle); validazione step 5 rompe UX; classi `.ckq-*` collidono con quiz landing sulla stessa pagina

## Gotchas

**Sibling combinator obbligatorio per radios**: tipo, casa, persone sono hoisted a livello `.ckq-wb` (fuori dai div step) perché il CSS `~` funziona solo tra siblings diretti. Le label stanno dentro i div step → highlight richiede selettore esplicito: `#ck-p-1:checked ~ .ckq-s3 label[for="ck-p-1"]`.

**Checkbox NON vanno hoisted**: step 4 (uso energia) usa `input:checked + label` che funziona solo se adiacenti dentro `.ckq-s4`. Hoistarli rompe l'highlight.

**Stesse classi `.ckq-*` del quiz landing**: la CTA **non va MAI** nella stessa pagina di `codice_testo.html`. Gli ID `ck-g1..ck-gr`, `ck-tipo`, `ck-casa`, `ck-pers`, `ck-spesa`, `ck-reg`, `ck-forn`, `ckq-restart`, `ckq-cta-calc` collidono. Il CSS gate salterebbe tra i due quiz.

**Gate results via JS, non CSS**: il bottone "Vedi risultati" è `<span id="ckq-cta-calc">` + event listener, **non** `<label for="ck-gr">`. Motivo: la label checkerebbe `ck-gr` anche con input invalidi. Il JS valida prima, poi flippa `ck-gr.checked = true` + `runCalc()`.

**Fetch Sheet upgrade silenzioso**: `normalizeOffers(_getFallbackBundle())` gira subito al boot così `runCalc()` ha dati anche se Sheet è lento. Poi `fetch(...).then(normalizeOffers)` aggiorna `_partnerOffers` in place. Se l'utente arriva ai results prima del Sheet, vede prezzi fallback; non c'è re-render automatico dopo l'upgrade (accettabile per CTA).

**`cache:'no-store'` nel fetch**: Apps Script risponde con cache header aggressivi; senza no-store i prezzi restano vecchi per ore nel browser.

**Affiliate partners (Plenitude, Sorgenia)**: `normalizeOffers` li aggiunge esplicitamente a `_partners` anche se il Sheet `fornitori` tab non li marca `partner=true`. Sono inclusi nel ranking top 3 ma senza badge "partner".

**Min spinner 600ms**: `.ckq-loaded` si applica con `setTimeout(...,600)` per dare percezione di "calcolo in corso". Ridurre sotto 400ms fa sembrare finto.

## Runtime Rules
1. Leggere `SPEC.md` e la sezione "CTA Simulatore" del `CLAUDE.md` progetto PRIMA di modificare
2. CSS `.ckq-*` in cima al file, prima dell'HTML — vincolo WP (style tag prima del div)
3. Radios (tipo, casa, persone) hoisted a livello `.ckq-wb`; checkbox dentro il div step
4. JS wrappato in `setTimeout(fn, 300) + try/catch` — vincolo WP. Ogni funzione critica wrappata in try/catch interno
5. Se aggiungi/rimuovi step: aggiornare gate radios (`ck-g1..ck-g5`), CSS gate rules, progress dots (span count), e selettori di highlight
6. Modifiche a formula consumo (`CB`, `PM`, `UB` in `runCalc()`) devono restare in sync con `codice_testo.html` — stessa formula o diverge il significato tra CTA e landing
7. Gli ID form di Step 5 (`ck-spesa`, `ck-reg`, `ck-forn`) e il radio `ck-gr` **non rinominare** senza aggiornare il JS e la tabella ID in `CLAUDE.md`
8. Fetch endpoint: `LANDING_DATA_URL` uguale a `codice_testo.html`. Non hardcodare copie divergenti

## Test Prompt
1. **Happy path**: "Aggiungi un nuovo fornitore partner 'Tate' con offerta luce a 0.140 €/kWh fissa" → aggiornare `_fallbackPartners` + `_fallbackOffers`, verificare appare nel ranking top 3 se il prezzo è competitivo, logo caricato
2. **Edge case**: "Togli step 3 (persone)" → gate si rinumera (`ck-g4 → ck-g3`), progress passa a 4 dots, `runCalc()` usa default `pers='2-3'`, nessun riferimento residuo a `ck-pers`
3. **Sync check**: "Aggiorna la formula di consumo luce per appartamento a 2400 kWh" → modifica `CB.luce.appartamento` in `runCalc()` nel CTA E nel quiz landing (`codice_testo.html` line ~1132)
4. **Fallback check**: "Se il Sheet è down, cosa vede l'utente?" → dovrebbe vedere comunque top 3 offerte da `_fallbackOffers` con config PUN/PSV da `_fallbackConfig`

## Input
- Richiesta di modifica (aggiunta/rimozione step, cambio opzioni, aggiornamento fallback, fix UI)
- Se aggiunta step: domanda, opzioni con valori, se radio o checkbox
- Se aggiornamento offerte fallback: nome fornitore, offer_name, tipo, pricing_type, prezzo_unitario, CCV_mensile, cta_url

## Workflow
1. Leggere `cta-simulatore.html`
2. Applicare la modifica (CSS gate + HTML + JS)
3. Verificare coerenza: ID form, gate radios, progress dots count, formula consumo (se toccata)
4. Se cambia la formula consumo o aggiungi un uso energia: propagare a `codice_testo.html` (`runCalc()` del quiz landing) per mantenere i due simulatori allineati
5. Aggiornare la sezione "CTA Simulatore" nel `CLAUDE.md` del progetto se cambiano step/ID/endpoint/fallback
6. Smoke test locale: aprire `cta-simulatore.html` in browser, completare i 5 step, vedere results popolati

## Output
- `cta-simulatore.html` aggiornato
- Eventuale aggiornamento `codice_testo.html` (solo se formula consumo o uso energia toccate)
- Sezione "CTA Simulatore" + tabella ID in `CLAUDE.md` aggiornate

## QA Gates
- [ ] Tutti gli step navigabili avanti/indietro
- [ ] Card highlight visibile al click su ogni step
- [ ] Progress dots corretti (N/5 per ogni step, tutti verdi in results)
- [ ] Bottone "Avanti" nascosto finché selezione non fatta (step 1-3)
- [ ] Step 5: bottone "Vedi risultati" `ckq-dis` finché spesa + regione + fornitore non compilati
- [ ] Validazione step 5: campi vuoti → `.err` (border rosso) al click
- [ ] Results: profilo consumo mostrato, top 3 offerte ranked, CTA `tel:` cliccabile
- [ ] Fallback funziona con Sheet irraggiungibile (simula con `LANDING_DATA_URL='https://invalid.example.com'`)
- [ ] Ricomincia resetta quiz correttamente
- [ ] Nessun conflitto CSS/ID se incollato in pagina WP generica (diversa dalla landing simulatore)

---

*v0.2 — Passaggio da CTA-redirect a CTA self-contained (2026-04-22). Aggiornare solo con evidenze da usi reali.*
