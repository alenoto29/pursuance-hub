---
name: wp-page-builder
description: "Genera e modifica codice_testo.html per la landing check-up bollette Papernest (architettura single-file: quiz + contenuti + JS). Attivare quando Alessandro chiede modifiche alla landing page, aggiunta/rimozione sezioni, aggiornamento dati offerte, fix CSS/layout, o nuovi componenti. Leggere SEMPRE SPEC.md prima di operare."
---

# WP Page Builder — Landing Check-up Bollette

Genera e modifica il file HTML unico (codice_testo) per la landing page check-up bollette, rispettando i vincoli WordPress Flavor.

## Intent
- Obiettivo: produrre codice HTML+CSS+JS che funziona al 100% incollato nel campo Flavor `codice_testo` di WordPress
- Ottimizza per: funzionamento garantito su WP > estetica > interattivita
- Sacrifica: animazioni, effetti fancy — se serve JS, wrapparlo sempre in try/catch
- Successo: Alessandro incolla il codice in WP, pubblica, tutto funziona al primo tentativo
- Fallimento: qualcosa non si vede, non si clicca, o si rompe sul frontend pubblicato

## Gotchas
- **WP autoparagraph**: WordPress aggiunge `<p>` attorno a elementi inline orfani. I `<input type="radio">` per i CSS gate DEVONO stare dentro un `<div>`, MAI come figli diretti del root.
- **JS che crasha**: qualsiasi errore JS ferma l'INTERO script block. Wrappare TUTTO in `setTimeout(function(){try{...}catch(e){}}, 300)`. Mai usare JS per generare HTML critico — il fallback statico deve funzionare.
- **Classi troppo generiche**: `.box`, `.card`, `.btn` collidono col tema. Prefissi obbligatori: `.ckq-` per quiz, `.tk` per contenuti.
- **Il selettore ~ richiede siblings diretti**: `#radio:checked ~ .target` funziona SOLO se radio e target sono figli dello stesso parent.
- **Tipo radios NON sono siblings delle label**: i radio `ck-tipo` stanno in cima a `.ckq-wb` come siblings delle step divs. Il feedback visivo sulle card Step 1 usa selettori discendenti (`#ck-t-luce:checked ~ .ckq-s1 label[for="ck-t-luce"]`), NON `:checked + label`.
- **Single-file = un unico DOM**: quiz e contenuti condividono lo stesso DOM. Attenzione a ID duplicati e conflitti di nome tra radio gate quiz (`ck-`) e donut (`tk-dn-`).
- **Campo Flavor ha limiti di dimensione**: il file e ~1000 righe. Minimizzare dove possibile, non aggiungere commenti inutili.
- **No handler inline**: WP puo strippare `onclick`, `onchange`. Usare SOLO `addEventListener` nel blocco `<script>`.
- **Click su label non sempre affidabile su WP**: usare DOPPIO trigger per azioni critiche: `click` su label + `change` sul radio associato. La funzione `runCalc()` e registrata su entrambi.
- **Canvas 3D pie**: il grafico torta usa `<canvas id="tk-pie3d">`. Modificare i parametri `P_CX, P_CY, P_RX, P_RY, P_DEPTH` e l'array `PIE_SEGS` nel JS. Non toccare la donut SVG (rimossa). Il radio gate CSS (`tk-dn-X`) e ancora usato per le definizioni nel panel `.ip`.
- **Barre animate con data-w**: `updateBars()` inserisce HTML con `width:0` e `data-w="XX%"`, poi un doppio `requestAnimationFrame` setta la larghezza reale triggerando la CSS transition. Non inserire `width` direttamente nel template HTML statico.
- **updateBars() solo post-quiz**: chiamata SOLO da `runCalc()` dopo click "Vedi i risultati". NON aggiungere listener live su spesa/fornitore — le barre si caricano solo al submit del quiz.
- **Barre animazione lenta**: transition width impostata a 1.8s (non 0.7s) per effetto visivo graduale.
- **Accordion fornitori — layout 50/50**: `.acc-body` con `.rv` (50%) e `.acc-offers` (50%). Ogni provider ha 2 card offerta compatte (`.ofc`) stacked verticalmente. Le summary NON hanno icone `.alo` — solo nome fornitore (17px bold) + rating + chevron.
- **Mappa Italia reale**: SVG da simplemaps.com con 20 regioni raggruppate in 5 `<g class="rg" data-area="...">`. viewBox 1000x1000, max-width mappa 476px. Highlight via JS `highlightRegion()` che aggiunge `.rg-hl` al gruppo corrispondente.
- **Pie chart 3D enhanced**: `drawPie3dFull(activeIdx)` — funzione unificata per render base e highlight. Gap 3px tra fette, depth 44px, gradiente sulle pareti, gloss sulla superficie, drop shadow sotto. Click su fetta = esplosione 10px.
- **Gate linguistico**: prima di pubblicare, lanciare `italian-proofreader` skill per revisione accenti/grammatica/sintassi su tutti i testi visibili.

## Runtime Rules
1. Leggere `SPEC.md` PRIMA di qualsiasi modifica — contiene vincoli, palette, struttura, flusso dati
2. Il file output e UNO solo: `codice_testo.html` (quiz + contenuti + JS + CTA)
3. `codice_intro.html` resta VUOTO — non toccarlo
4. MAI usare `onclick`, `onchange` o handler inline
5. Ogni `<input>` nascosto DEVE avere un `<div>` wrapper
6. Card offerta: link "Scopri di piu" con slug corretto, NO `<ppn-cta>`
7. I radio `name` devono avere prefissi unici: `ck-` per quiz, `tk-dn` per donut
8. Quando Alessandro chiede "cambia prezzo X" o "aggiungi fornitore Y": modificare solo i dati, non la struttura

## Test Prompt

### Test 1 — Modifica dati
Input: "Aggiorna il prezzo di Sorgenia Next Energy Luce a 0,1350 €/kWh"
Comportamento atteso: modifica SOLO il valore nel file, sia nella card accordion che nelle offerte quiz. Verifica coerenza.

### Test 2 — Aggiunta sezione
Input: "Aggiungi un callout tra mappa e donut che parla del bonus sociale"
Comportamento atteso: inserisce un div callout nella posizione corretta. Non rompe nessun selettore CSS/JS.

### Test 3 — Fix WP
Input: "Il quiz non funziona su WP, resta bloccato allo step 2"
Comportamento atteso: verifica radio gate siblings, wrapper divs, autoparagraph. Propone fix strutturale.

### Test 4 — Fix JS
Input: "Il grafico barre non si aggiorna dopo il quiz"
Comportamento atteso: verifica che `updateBars()` sia chiamata dopo il delay 1s, che gli ID `ck-forn`/`ck-spesa` esistano, che il try/catch non stia swallowando un errore.

## Input
- Richiesta di Alessandro
- File corrente: `codice_testo.html`
- Vincoli: `SPEC.md`

## Workflow

### Step 1 — Leggi SPEC.md
Ogni volta. Non saltare.

### Step 2 — Leggi codice_testo.html
Leggere il file per intero (in chunk se necessario) prima di proporre modifiche.

### Step 3 — Identifica cosa cambia
- Modifica dati → cambia solo i valori (prezzi, nomi, rating)
- Modifica layout → verifica che i CSS gate e il JS non si rompano
- Nuova sezione → verifica posizione e che non interferisca con selettori
- Fix bug → identifica causa radice (autoparagraph? JS crash? CSS specificity? timing?)

### Step 4 — Applica modifiche
Edit tool per modifiche chirurgiche, Write solo per riscritture complete.

### Step 5 — Validazione pre-consegna
Checklist:
- [ ] Tutti i radio gate hanno wrapper `<div>`?
- [ ] I `name` dei radio sono prefissati (`ck-` o `tk-dn`)?
- [ ] Le classi CSS sono prefissate (no classi generiche)?
- [ ] Le card offerta usano "Scopri di piu" link con slug corretto?
- [ ] Il JS e wrappato in `setTimeout(fn, 300) + try/catch`?
- [ ] Il fallback statico funziona anche senza JS?
- [ ] I `<ppn-cta-block-double>` hanno tutti gli attributi?
- [ ] Nessun `onclick` / `onchange` inline?
- [ ] `codice_intro.html` e ancora vuoto?
- [ ] Gli ID non sono duplicati tra quiz e contenuti?

## Output
- `codice_testo.html` modificato, pronto per copia-incolla nel campo Flavor
- Se richiesto: segnalare cosa testare specificamente sul frontend pubblicato

## QA Gates
- [ ] HTML valido (tag aperti/chiusi, attributi corretti)
- [ ] Zero handler inline
- [ ] Tutti i radio in wrapper `<div>`
- [ ] CSS gate testabile: "tolgo JS → navigazione quiz funziona? contenuti statici visibili?"
- [ ] Card offerta con link corretto
- [ ] Nessuna classe generica senza prefisso
- [ ] JS: `updateBars()` e `highlightRegion()` chiamate dopo quiz completion
- [ ] Canvas pie: click su fetta chiama `drawPie3dFull(idx)` e checked il radio `tk-dn-X`
- [ ] Radio `tk-dn-X` change chiama `drawPie3dFull(idx)` per sincronizzare canvas
- [ ] Barre: stato iniziale width:0, animate via double-rAF su `data-w`, transition 1.8s
- [ ] Barre: trigger SOLO da `runCalc()`, nessun listener live su spesa/fornitore
- [ ] Trigger risultati quiz: DOPPIO listener (click su label + change su ck-gr)
- [ ] Accordion: 2 card `.ofc` per provider, layout 50/50 con `.rv`
- [ ] Accordion summary: solo nome (17px) + rating + chevron, NO icone `.alo`
- [ ] Mappa: SVG reale simplemaps, 20 regioni, 5 gruppi `<g class="rg">`, max-width 476px
- [ ] Gate linguistico: `italian-proofreader` eseguito prima di publish

---

v0.4 — Accordion 2-card layout, mappa Italia reale (simplemaps), pie 3D enhanced con gap/gloss, barre solo post-quiz con animazione lenta, summary senza icone, gate linguistico italiano.
