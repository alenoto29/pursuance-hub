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

## Comparatore Verivox-style (2026-07)

Sostituisce il quiz sulla pagina simulatore. Change: `openspec/changes/add-verivox-comparator` + `update-comparator-v2` + `refine-comparator-ux` (hub root). **MAI editare a mano le varianti generate**: si lavora su `comparator.template.html` e si rigenera.

```
comparator.template.html   → sorgente unica (marker CMP:V:lead/switch + CMP:HEADLESS:STRIP)
comparator.html            → variante lead (tel/wcb via ppn-cta-block-double)
comparator-switch.html     → variante switch (form conversion-harness, test A/B)
comparator-headless.html   → variante lead senza titoli (parte dal CAP)
deliverable-intro.html     → campo WP INTRO pagina simulatore = <p> breve + headless
deliverable-testo.html     → campo WP TESTO = H2 "Cosa rende unico…" + contenuto live
curated/loghi_fornitori_wordpress.md → URL loghi CDN (fonte mappa CMP_LOGOS nel template)
```

Build: `python3 tools/build_comparator_data.py` → `python3 tools/build_bundle.py` (guard: zero `$` in script/style, whitelist `$IT_*$` solo nel markup, <500KB, no O&R/Ops) → `python3 .tmp/assemble_simulator_deliverables.py` (rigenera i deliverable). Test: `python3 tools/tests/test_pipeline.py`.

Gate pre-publish (refine-comparator-ux task 8.3): verificare su pagina test WP che il campo INTRO sostituisca le costanti `$...$`; se no, CTA in versione valori-risolti (fallback in design della change).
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

Quiz 5 step **self-contained**, da usare come costante WP (`$...$`) in altre pagine. L'intero funnel (raccolta dati + stima consumo + top 3 offerte partner) si completa nella CTA — **nessun redirect**. Fetch live di `LANDING_DATA_URL` (Google Sheet) in background con fallback bundle hardcoded.

| Aspetto | Dettaglio |
|---------|-----------|
| Step | 5: tipo → casa → persone → uso energia → spesa/regione/fornitore attuale |
| Risultati inline | Profilo consumo (kWh/Smc stimati) + spesa attuale/anno + stima con migliore offerta partner + banner risparmio + top 3 offerte partner con CTA `tel:` |
| Dimensione | `max-width:468px` — compact, no mappa/torta/grafico barre (stanno solo sulla landing) |
| No redirect | Funnel completato inline. Bottone "Ricomincia" per reset |
| CSS | Stesse classi `.ckq-*` del quiz landing — **mai sulla stessa pagina del quiz completo** (collisione ID) |
| Radios hoisted | tipo, casa, persone a livello `.ckq-wb` per sibling combinator CSS. Checkbox (step 4) dentro div step |
| Progress dots | 5 dots, avanzamento 1/5 → 5/5 → tutti verdi in results |
| Gate risultati | `<span id="ckq-cta-calc">` con JS: valida spesa+regione+fornitore, se ok flip `ck-gr` checked + `runCalc()`. Se invalid aggiunge `.err` ai field mancanti |
| Calcolo | `runCalc()` → consumo kWh/Smc (CB tipo_casa × PM persone + UB uso_energia), poi ranking partner con `calcEstimate()` + `bestOffer()` |
| Fetch Sheet | `fetch(LANDING_DATA_URL+'?t='+Date.now(),{cache:'no-store'})` in background, upgrade silenzioso via `normalizeOffers(data)` |
| Fallback bundle | `_fallbackConfig` + `_fallbackPartners` (5: Iren/Engie/Magis + affiliate Plenitude/Sorgenia) + `_fallbackOffers` inline — mantiene funnel funzionante senza Sheet |
| Gate CSS | Gate radios `ck-g1..ck-g5`, `ck-gr` per results |
| Spinner | Min 600ms visibile prima di rivelare `.ckq-loaded` (percezione "calcolo") |

**Per modificare il CTA**: editare `cta-simulatore.html`, poi aggiornare la costante su WP.
**Aggiornamento prezzi**: vivono nel Google Sheet (`LANDING_DATA_URL`). Fallback `_fallbackOffers`/`_fallbackConfig` inline nel file vanno aggiornati solo se il Sheet cambia struttura o per allineare prezzi di emergenza.
**CTA statica alternativa**: `cta-simulatore-statica.html` (link diretto alla landing, crawlabile, no JS) — per pagine dove serve SEO link anchor invece del funnel.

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
| `ckq-cta-calc` | Span in cta-simulatore.html Step 5 | JS validate + flip `ck-gr` + `runCalc()` inline |
| `ckq-res-body` | Div in cta-simulatore.html SR | Target `innerHTML` per profilo consumo + stima |
| `ckq-off-list` | Div in cta-simulatore.html SR | Target `innerHTML` per top 3 offerte partner |
| `ckq-restart` | Button "Ricomincia" in SR | Reset radios/inputs + rimuove `.ckq-loaded` |
