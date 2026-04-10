# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Cosa è questo progetto

Landing page verticale ad alta conversione per papernest.it — "Check-up Bollette". Combina quiz interattivo + tool visivi + confronto fornitori. Obiettivo: da "sto pagando troppo?" a chiamata con team sales.

**Leggi SPEC.md prima di qualsiasi operazione.** Contiene l'intera architettura, vincoli WP, palette, struttura sezioni, flusso dati quiz, e pattern CSS/JS.

**Design System**: prima di modificare CSS, leggere `design-system/DESIGN_SYSTEM_SPEC.md` e attivare la skill `personal/skills/ppn-design-system/SKILL.md`. I token CSS sono in `design-system/design_tokens.css`.

## File

```
codice_intro.html   → SEMPRE VUOTO (H1 manuale in WP, non toccare)
codice_testo.html   → output unico: quiz + contenuti + JS + CTA (~1850 righe)
cta-simulatore.html        → CTA interattiva del quiz (4 step) da incollare come costante WP in altre pagine
cta-simulatore-statica.html → CTA statica (no JS) con link diretto alla pagina simulatore, crawlabile
Italy O&R __ Ops offers overview - Energy.csv → prezzi offerte partner da Ops (fonte di verità)
SPEC.md             → spec completa, leggere sempre
it.svg              → SVG mappa Italia (simplemaps, 20 regioni)
design-system/
  DESIGN_SYSTEM_SPEC.md  → Design System CAT completo (estratto da Figma, 94 pagine)
  design_tokens.css      → CSS variables pronte all'uso (colori, spacing, radius, font, shadow)
tools/
  xml_extractor.py       → parser XML Arera, genera output_luce.csv / output_gas.csv
  figma_extractor.py     → estrae token da singolo nodo Figma (API read-only)
  figma_full_extractor.py → estrae tutte le pagine del file Figma (API, batch)
  figma_process_full.py  → processa dump JSON locale in DESIGN_SYSTEM_SPEC.md
google-sheets-setup/
  apps_script.gs    → Apps Script Web App (deploy su Google)
  sheet_structure.md → guida setup Sheet (struttura colonne, aggiornamento mensile)
skills/
  wp-page-builder/      → skill per modificare codice_testo.html
  italian-proofreader/  → gate linguistico finale pre-publish
  landing-validator/    → audit pre-publish su 9 check (WP compat, JS binding, Sheet, prezzi, canvas, partner consistency)
  card-offerta/         → genera le 2 card HTML (luce + gas) per un fornitore nell'accordion
  cta-simulatore/       → skill per modificare cta-simulatore.html (quiz compatto 4 step + handoff landing)
```

## Workflow di modifica

1. Leggi `SPEC.md`
2. Leggi `codice_testo.html` (o la sezione rilevante)
3. Applica modifiche con `Edit` (chirurgico) o `Write` solo per riscritture complete
4. Esegui `italian-proofreader` prima di pubblicare

**Per qualsiasi modifica al codice**: attivare skill `skills/wp-page-builder/SKILL.md`.
**Per aggiungere/aggiornare card offerta nell'accordion**: attivare skill `skills/card-offerta/SKILL.md`.
**Prima di pubblicare**: attivare skill `skills/italian-proofreader/SKILL.md`.

## Regole dati (non negoziabili)

| Operazione | Come |
|------------|------|
| Aggiornare prezzi mensili | Modifica `PUN_corrente` e `PSV_corrente` nel tab Config del Google Sheet |
| Aggiornare card accordion | Partner: 4 card statiche in HTML (2 luce + 2 gas). Dati da CSV O&R. JS sovrascrive solo se offerte_db nel Sheet è popolato. Non-partner: 4 card statiche, JS non le tocca |
| Aggiornare offerte quiz | Le offerte nel quiz vengono dalla prima `desktop-card` dei fornitori `rec:true` nel Sheet |
| Aggiornare offerte partner | Modifica tab Offerte_DB nel Google Sheet (CSV import) |
| Aggiungere partner | Nuova riga in Fornitori (partner=TRUE) + 4 righe in Offerte_DB + flip data-partner attr in HTML |
| Nuovo fornitore | Aggiungi riga in tab Fornitori + riga in tab Offerte |
| Nuovo XML Arera | Esegui `tools/xml_extractor.py`, leggi i CSV, aggiorna tab Fornitori |
| Cambiare URL endpoint | Modifica `LANDING_DATA_URL` in `codice_testo.html` (top del blocco `<script>`) |
| Pre-publish check | Esegui `skills/landing-validator/SKILL.md` — audit su 9 categorie di problemi |

## Vincoli WP critici (non negoziabili)

| Vincolo | Regola |
|---------|--------|
| `codice_intro` | Sempre vuoto |
| JS | Wrappare in `setTimeout(fn, 300) + try/catch`. NO handler inline (`onclick`/`onchange`) |
| Radio gate | Dentro `<div>` wrapper, mai figli diretti del root |
| Classi CSS | Prefissi obbligatori: `.ckq-` (quiz), `.tk` (contenuti). No classi generiche |
| Selettore `~` | Funziona solo tra siblings diretti dello stesso parent |
| Plugin | Zero — non si possono installare |

## Workflow di pubblicazione

1. Modifica con `wp-page-builder` skill
2. Esegui `landing-validator` skill (pre-publish audit, 9 check)
3. Esegui `italian-proofreader` skill
4. Copia in WP

## Stato tecnico (2026-04-08 — versione v1.5)

| Componente | Stato |
|---|---|
| Accordion layout | `.rv` chiuso con `</div>` prima di `.acc-offers` (siblings, non nested). `flex-wrap:nowrap` + `min-width:0`. Mobile < 580px |
| Accordion summary | Solo nome fornitore + chevron. Rating stelle rimosso |
| Accordion rv | `.rv-rt{display:none}` — rating e conteggio recensioni nascosti |
| Partner (3) | Engie, Iren, Magis. Illumia rimossa (non ancora live). Logo: `<img class="alo-logo">`. 4 card statiche ciascuno (2 luce + 2 gas, 1 fisso + 1 variabile). Badge `.tk-partner-badge` SOTTO le card: "[nome] è partner di papernest" |
| Non-partner (6) | A2A, Acea, Edison, Enel, Eni, Sorgenia. 4 card statiche ciascuno. Badge `.tk-np-badge` SOTTO le card: "[nome] non è partner di papernest" |
| Partner card names | Engie: Ok Punto Fisso + Vedo Chiaro Smile. Iren: Quick Web Luce/Gas Top + 10x3 Verde Variabile. Magis: Scudo Casa Smeraldo Luce + Mia Smeraldo Gas |
| Non-partner cards | A2A (Start/Easy), Acea (Fix/Sprint Web), Edison (Web/Dynamic), Enel (Fix Web/Flex Web), Eni (Fixa Time Smart/Trend Casa), Sorgenia (Smart/Sunlight) |
| Offerte_DB | Tab Sheet — 1 riga per offerta. Offerte partner aggiornate da CSV O&R |
| buildQuizOffers | Template-based da offerte_db. Top 3 partner per stima mensile. Container HTML vuoti (no card statiche) — popolati solo da JS dopo risposta Sheet |
| buildAccordion | Template-based da offerte_db via renderOfferCard(). Card per partner + ri-appende `.tk-partner-badge` dopo innerHTML. Fallback a legacy HTML injection |
| applyTipoFilter | JS filtering accordion cards by data-tipo attribute. Listener su ck-tipo radio change |
| Bar chart fallback | `_fbPartnerCosts` hardcoded per Iren/Engie/Magis (no Illumia). Partners-only + calcEstimate() |
| CTA wording | "offerta adattata al tuo profilo" (legal compliance — MAI "offerta migliore") |
| Metodologia papernest | `.ckq-disc <details>` FUORI dal box quiz. 10 punti: formula, consumo, nota costi aggiuntivi (% esatta in arrivo da Andrea), fonti ARERA/GME/Snam, disclaimer recensioni, modello business, trasparenza ranking |
| Pie chart | Centro canvas vuoto (nessun testo €/mese) |
| Quiz header | `.ckq-wh h3{color:#fff}` esplicito. Titolo: "Simula la tua bolletta" (senza "luce e gas") |
| H2 font-weight | `.tk h2{font-weight:700}` — allineato a standard papernest (era 800, corretto in v1.5) |
| Intro pre-quiz | 2 paragrafi `.tk` prima del quiz: cosa fa il tool + nota formula/fonti. Nessun H2 |
| Sezione mercato libero | H2 "Mercato libero e mercato tutelato: cosa cambia nel 2026" — tra CTA pre-accordion e accordion. 4 internal link |
| Sezione costo medio | H2 "Quanto costa la bolletta luce e gas in Italia nel 2026" — tra mappa e torta. 2 internal link |
| CSS quiz offers | `display:flex` solo quando radio checked (no normalize rule separata → evita duplicazione 3x) |
| Accordion comments | Commenti reali da Reddit/X/YouTube con link alla fonte. Badge piattaforma: `r/` (#ff4500), `𝕏` (#000), `▶` (#ff0000). Magis: commenti placeholder (nessun URL fornito) |

## CTA Simulatore (`cta-simulatore.html`)

Quiz in 4 step in formato compatto, da usare come costante WP (`$...$`) in altre pagine. L'utente compila tipo/casa/persone/elettrodomestici nella CTA, poi viene rimandato alla landing dove trova solo Step 5 (spesa/regione/fornitore) da completare. Così il Google Sheet ha tempo di caricare mentre l'utente compila l'ultimo step.

| Aspetto | Dettaglio |
|---------|-----------|
| Step | 4: tipo energia → tipo casa → persone → uso energia |
| Dimensione | `max-width:468px` (35% più compatto del quiz originale a 720px) |
| Redirect | Al click "Avanti" su Step 4 → `simulatore-bolletta-luce-gas/?tipo={val}&casa={val}&pers={val}&cta=4` |
| Persistenza scelte | `sessionStorage` (4 chiavi: `ckq-tipo`, `ckq-casa`, `ckq-pers`, `ckq-uso` JSON array) + URL params essenziali come fallback |
| Flag `cta=4` | Distingue CTA 4-step da legacy 2-step. Con `cta=4` il pre-fill salta a Step 5 |
| CSS | Stesse classi `.ckq-*` del quiz — non va MAI nella stessa pagina del quiz completo |
| Radios hoisted | tipo, casa e persone a livello `ckq-wb` per sibling combinator CSS. Checkbox (step 4) dentro il div step |
| Progress dots | 5 dots, avanzamento 1/5 → 4/5 |
| ID JS redirect | `#ckq-cta-go` — `<span>` con event listener su Step 4 |
| Handoff lato landing | `codice_testo.html` legge URL params + sessionStorage a `setTimeout(400)`. Se `cta=4`: pre-fill step 1-4, salta a Step 5 (`ck-g5`). Se no `cta`: fallback legacy (salta a Step 3) |

**Per modificare il CTA**: editare `cta-simulatore.html`, poi aggiornare la costante su WP.
**Se cambi gli ID/name dei radio nel quiz**: aggiornare anche i mapping nel CTA e nel pre-fill JS in `codice_testo.html` (`tipoMap`, `casaMap`, `persMap`).

## Sezioni in codice_testo.html (ordine)

1. Intro pre-quiz (2 `<p>` dentro `.tk` — cosa fa il tool + nota formula)
2. Quiz "Check-up energia" (5 step, CSS radio gate)
3. Grafico barre — confronto costo annuale (Canvas, animato post-quiz)
4. Metodologia papernest (`.ckq-disc <details>` — FUORI dal box quiz, 10 punti trasparenza/legal)
5. Callout — perché i prezzi variano
6. Mercato libero e mercato tutelato (H2 + 2 paragrafi, 4 internal link)
7. Accordion fornitori (9 fornitori: 3 partner + 6 non-partner. Layout rv 38% + acc-offers flex:1, flex-wrap:nowrap, mobile breakpoint 580px)
8. Callout — cambio fornitore gratis
9. Mappa Italia SVG — prezzi per macro-area (5 aree, highlight via JS)
10. Quanto costa la bolletta in Italia nel 2026 (H2 + 2 paragrafi, 2 internal link)
11. Torta/Donut — composizione bolletta (SVG statico + legenda interattiva)
12. CTA finale `<ppn-cta-block-double>`
13. URL param pre-fill JS (`setTimeout 400ms`) — legge `?tipo=&casa=&pers=&uso=` + sessionStorage, avanza quiz

## ID/name critici (non rinominare)

| ID/name | Dove | Usato da |
|---------|------|---------|
| `ck-tipo` (name) | Radio step 1 | CSS toggle set offerte |
| `ck-spesa` | Input spesa | JS calcolo prezzi + barre |
| `ck-forn` | Select fornitore | JS highlight barra "Tu" |
| `ck-reg` | Select regione | JS highlight mappa |
| `ck-gr` | Radio risultati | Trigger doppio `runCalc()` |
| `tk-dn-1..5` | Radio donut | CSS gate + `drawPie3dFull()` |
| `tk-pie3d` | Canvas | Pie chart 3D |
| `data-partner` | Attr su `<details>` accordion | JS `applyTipoFilter()` + CSS filtering |
| `data-tipo` | Attr su `.tk-ofc` cards | JS `applyTipoFilter()` — filtra luce/gas/fisso/variabile |
| `ckq-cta-go` | Span in cta-simulatore.html Step 4 | JS redirect con step 1-4 verso landing |
| `ckq-tipo` / `ckq-casa` / `ckq-pers` | sessionStorage keys | Handoff CTA → landing (radios) |
| `ckq-uso` | sessionStorage key (JSON array) | Handoff CTA → landing (checkboxes uso energia) |
| `cta` | URL param | Flag CTA 4-step: se `4`, pre-fill step 1-4 e salta a Step 5 |
