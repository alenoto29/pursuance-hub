---
name: wp-page-builder
description: "Genera e modifica codice_testo.html per la landing check-up bollette Papernest (architettura single-file: quiz + contenuti + JS). Attivare quando Alessandro chiede modifiche alla landing page, aggiunta/rimozione sezioni, aggiornamento dati offerte, fix CSS/layout, o nuovi componenti. Leggere SEMPRE SPEC.md prima di operare."
---

# WP Page Builder — Landing Check-up Bollette

Genera e modifica il file HTML unico (codice_testo) per la landing page check-up bollette, rispettando i vincoli WordPress Flavor.

## Intent
- Obiettivo: produrre codice HTML+CSS+JS che funziona al 100% incollato nel campo Flavor `codice_testo` di WordPress
- Ottimizza per: funzionamento garantito su WP > estetica > interattività
- Sacrifica: animazioni, effetti fancy — se serve JS, wrapparlo sempre in try/catch
- Successo: Alessandro incolla il codice in WP, pubblica, tutto funziona al primo tentativo
- Fallimento: qualcosa non si vede, non si clicca, o si rompe sul frontend pubblicato

## Gotchas

### WP / DOM
- **WP autoparagraph**: WordPress aggiunge `<p>` attorno a elementi inline orfani. I `<input type="radio">` per i CSS gate DEVONO stare dentro un `<div>`, MAI come figli diretti del root.
- **JS che crasha**: qualsiasi errore JS ferma l'INTERO script block. Wrappare TUTTO in `setTimeout(function(){try{...}catch(e){}}, 300)`. Mai usare JS per generare HTML critico — il fallback statico deve funzionare.
- **Classi troppo generiche**: `.box`, `.card`, `.btn` collidono col tema. Prefissi obbligatori: `.ckq-` per quiz, `.tk` per contenuti.
- **Il selettore ~ richiede siblings diretti**: `#radio:checked ~ .target` funziona SOLO se radio e target sono figli dello stesso parent.
- **No handler inline**: WP può strippare `onclick`, `onchange`. Usare SOLO `addEventListener` nel blocco `<script>`.
- **WP override su color ereditato**: WP può sovrascrivere `color:#fff` ereditato dal parent. Aggiungere sempre il colore esplicitamente sull'elemento (es. `.ckq-wh h3{color:#fff}`).

### Accordion layout
- **flex-wrap su acc-body**: se `.acc-body` ha `flex-wrap:wrap` + `min-width` troppo alti sulle colonne, i flex items wrappano quando il container WP è stretto (es. 600-700px). Usare SEMPRE `flex-wrap:nowrap` + `min-width:0` su `.rv` e `flex:1;min-width:0` su `.acc-offers`. Mobile breakpoint: `max-width:580px`.
- **Accordion layout 40/60**: `.rv` = `flex:0 0 38%;min-width:0;overflow:hidden`, `.acc-offers` = `flex:1;min-width:0`. Gap: 12px. Breakpoint mobile: 580px (non 768px — troppo alto per WP).
- **align-items:stretch** su `.acc-body` per height matching tra review card e offer cards.

### Sheet data — buildAccordion
- **`<style>` iniettati dal Sheet**: se il Sheet HTML contiene `<style>` tags, vengono iniettati nel DOM e sovrascrivono il CSS. Sempre `.replace(/<style[\s\S]*?<\/style>/gi,'')` prima di `innerHTML`. Stesso per `<script>`.
- **Carte troppo larghe da Sheet**: `pn-altre-desktop` cards hanno `max-width:900px` → overflow. Dopo sanitize, trovare `[class*="desktop"],[class*="pn-"]` e forzare `max-width:100%;width:100%;box-sizing:border-box`.
- **renderOfferCard() genera .tk-ofc cards**: tutte le classi CSS usano prefisso `.tk-` per evitare conflitti col tema WP. Mai usare classi generiche `.ofc`.
- **Commenti accordion reali**: i commenti in `.rv-q` sono estratti da fonti reali (Reddit, X, YouTube) con link alla fonte. Struttura: `.rv-cmt` con badge piattaforma (`r/`, `𝕏`, `▶`), testo tra virgolette, `.au` con autore + link. Per testo lungo usare `<details class="rv-expand">`. Mai aggiungere date ai commenti.
- **normalizeOffers() deve essere chiamata nel fetch callback PRIMA di buildAccordion/buildQuizOffers**: senza normalizzazione, i dati offerte_db non hanno il formato atteso.
- **offerte_db fallback**: se offerte_db è vuoto, il JS fa fallback al formato legacy offerte HTML. Testare sempre entrambi i path.
- **applyTipoFilter() è JS-only**: il CSS radio gate non può filtrare l'accordion perché è fuori `.ckq-wb`. Il filtro tipo usa `addEventListener` su `ck-tipo` radio change.

### Sheet data — buildQuizOffers
- **Container offerte quiz vuoti di default**: i div `.ckq-off-luce`, `.ckq-off-gas`, `.ckq-off-both` sono vuoti nell'HTML statico. Le card vengono iniettate solo da `buildQuizOffers` (partner only) dopo risposta Sheet. MAI inserire card statiche non-partner — causano flash di contenuto sbagliato prima che il Sheet risponda.
- **Formato Sheet imprevedibile**: non normalizzare la carta Sheet esistente — estrarre i dati chiave (nome, prezzo, badge, URL, logo) e renderizzare in un formato standardizzato garantito.
- **Rating che appare due volte**: il primo elemento bold nel card Sheet potrebbe essere il rating ("4.3 / 5"). Filtrare: skip se il testo matcha `/^\d+[.,\/]/` o contiene `"/ 5"` o `"★"`.
- **"Stima mensile" sempre visibile**: usare `"Stima mensile"` come priceLabel di default se non trovato altro. Non lasciare mai la sezione prezzo senza etichetta.
- **Logo**: tentare `fc.querySelector('img[src]')` per logo reale. Se assente, usare initial del nome fornitore con brand color mappato (`_brandBg`). Mai rendere card senza logo.
- **advText — filtrare ratings**: `advEl` può matchare il box rating. Se `advText` contiene `"/ 5"` o `"★"` o è > 80 char, ignorare.

### Bar chart fallback
- **Costi hardcoded `_fbCosts`**: il fallback statico usa costi annuali reali per tipo (l/g/b), indipendenti dalla spesa dichiarata dall'utente. MAI usare moltiplicatori `annual * 0.88` — l'utente apparirebbe sempre più costoso di tutti.

### Canvas / JS
- **Click su label non sempre affidabile su WP**: usare DOPPIO trigger per azioni critiche: `click` su label + `change` sul radio. La funzione `runCalc()` è registrata su entrambi.
- **Barre animate con data-w**: `updateBars()` inserisce HTML con `width:0` e `data-w="XX%"`, poi doppio `requestAnimationFrame` anima. Transition 1.8s.
- **Pie chart centro**: mostra solo `€` (senza numero) + `/mese`. Rimosso "100" perché fuorviante.

## Runtime Rules
1. Leggere `SPEC.md` PRIMA di qualsiasi modifica — contiene vincoli, palette, struttura, flusso dati
2. Il file output è UNO solo: `codice_testo.html` (quiz + contenuti + JS + CTA)
3. `codice_intro.html` resta VUOTO — non toccarlo
4. MAI usare `onclick`, `onchange` o handler inline
5. Ogni `<input>` nascosto DEVE avere un `<div>` wrapper
6. Card offerta: link "Scopri →" con URL da `_offerteUrl[sf.nome]` — no URL hardcoded sul fornitore sbagliato
7. I radio `name` devono avere prefissi unici: `ck-` per quiz, `tk-dn` per donut
8. Per `buildAccordion`: sanitizzare SEMPRE `<style>`/`<script>` prima di `innerHTML`

## Workflow

### Step 1 — Leggi SPEC.md
Ogni volta. Non saltare.

### Step 2 — Leggi codice_testo.html
Leggere il file per intero (in chunk se necessario) prima di proporre modifiche.

### Step 3 — Identifica cosa cambia
- Modifica dati → cambia solo i valori (prezzi, nomi, rating)
- Modifica layout → verifica che i CSS gate e il JS non si rompano
- Nuova sezione → verifica posizione e che non interferisca con selettori
- Fix bug → identifica causa radice (autoparagraph? JS crash? CSS specificity? flex-wrap? min-width?)

### Step 4 — Applica modifiche
Edit tool per modifiche chirurgiche, Write solo per riscritture complete.

### Step 5 — Validazione pre-consegna
Checklist:
- [ ] Accordion: `flex-wrap:nowrap` su `.acc-body`, `min-width:0` su `.rv` e `.acc-offers`
- [ ] `buildAccordion`: `<style>` strips + width constraint su wide cards
- [ ] `buildQuizOffers`: logo presente, rating filtrato, "Stima mensile" sempre visibile
- [ ] `_fbCosts` hardcoded nel fallback (no moltiplicatori random)
- [ ] `.ckq-wh h3` ha `color:#fff` esplicito
- [ ] Pie chart: centro mostra `€` senza numero
- [ ] Tutti i radio gate hanno wrapper `<div>`?
- [ ] Le classi CSS sono prefissate (no classi generiche)?
- [ ] Il JS è wrappato in `setTimeout(fn, 300) + try/catch`?
- [ ] `codice_intro.html` è ancora vuoto?
- [ ] normalizeOffers() chiamata nel fetch callback prima di buildAccordion
- [ ] `_quizOffersRendered` flag previene double-render
- [ ] applyTipoFilter() chiamata in runCalc() E su ck-tipo radio change
- [ ] Tutte le nuove classi CSS usano prefisso .tk-ofc (non generico .ofc)
- [ ] `data-partner="true/false"` presente su tutti gli accordion `<details>`

## Output
- `codice_testo.html` modificato, pronto per copia-incolla nel campo Flavor
- Se richiesto: segnalare cosa testare specificamente sul frontend pubblicato

## QA Gates
- [ ] HTML valido (tag aperti/chiusi, attributi corretti)
- [ ] Zero handler inline
- [ ] Accordion: layout affiancato (rv sinistra, acc-offers destra) a ≥580px
- [ ] Quiz result cards: logo + nome offerta senza rating duplicato + prezzo + "Stima mensile" + bottone
- [ ] Accordion cards: 2 `.tk-ofc` per provider, affiancate alla review card
- [ ] Bar chart: costi da `_fbCosts`, non da moltiplicatori `annual * X`
- [ ] Canvas pie: centro mostra solo `€` + `/mese`
- [ ] Tutti i `<style>` Sheet sanitizzati prima di `innerHTML` in buildAccordion
- [ ] Radio `tk-dn-X` change chiama `drawPie3dFull(idx)`
- [ ] Barre: trigger SOLO da `runCalc()`, nessun listener live su spesa/fornitore
- [ ] Gate linguistico: `italian-proofreader` eseguito prima di publish

---

v1.0 (2026-03-27) — Offerte_DB: nuovo tab Sheet, renderOfferCard() template-based, normalizeOffers() + fallback legacy. applyTipoFilter() JS-only per ck-tipo. Legal disclaimer .ckq-disc. _quizOffersRendered anti-double-render. Tutte le card usano prefisso .tk-ofc. data-partner/data-tipo attributes.
