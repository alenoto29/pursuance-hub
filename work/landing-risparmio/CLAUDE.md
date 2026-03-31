# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Cosa è questo progetto

Landing page verticale ad alta conversione per papernest.it — "Check-up Bollette". Combina quiz interattivo + tool visivi + confronto fornitori. Obiettivo: da "sto pagando troppo?" a chiamata con team sales.

**Leggi SPEC.md prima di qualsiasi operazione.** Contiene l'intera architettura, vincoli WP, palette, struttura sezioni, flusso dati quiz, e pattern CSS/JS.

**Design System**: prima di modificare CSS, leggere `design-system/DESIGN_SYSTEM_SPEC.md` e attivare la skill `personal/skills/ppn-design-system/SKILL.md`. I token CSS sono in `design-system/design_tokens.css`.

## File

```
codice_intro.html   → SEMPRE VUOTO (H1 manuale in WP, non toccare)
codice_testo.html   → output unico: quiz + contenuti + JS + CTA (~1400 righe)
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
| Aggiornare card accordion | Le card sono generate dal JS via renderOfferCard(). Aggiornare dati in Offerte_DB |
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

## Stato tecnico (2026-03-30 — versione v1.2)

| Componente | Stato |
|---|---|
| Accordion layout | `.rv` chiuso con `</div>` prima di `.acc-offers` (siblings, non nested). `flex-wrap:nowrap` + `min-width:0`. Mobile < 580px |
| Accordion summary | Solo nome fornitore + chevron. Rating stelle rimosso |
| Accordion rv | `.rv-rt{display:none}` — rating e conteggio recensioni nascosti |
| Partner logo | `<img class="alo-logo">` sostituisce `.alo` per Engie/Illumia/Iren/Magis. Non-partner mantengono `.alo` colorato |
| Accordion card format | `.ofc` (vecchio) rimosso. Tutte le card ora `.tk-ofc`. Partner: 2 card (1 luce + 1 gas) da offerte_db via JS. Non-partner: 4 card statiche (2 luce + 2 gas, 1 fisso + 1 variabile) con nomi reali — JS non le sovrascrive |
| Non-partner cards | 4 card statiche per fornitore (2 luce + 2 gas, 1 fisso + 1 variabile ciascuno) con nomi offerte reali. JS NON sovrascrive le card non-partner — solo `applyTipoFilter()` le filtra. Offerte: A2A (Start/Easy), Acea (Fix/Sprint Web), Edison (Web/Dynamic), Enel (Fix Web/Flex Web), Eni (Fixa Time Smart/Trend Casa), Sorgenia (Smart/Sunlight) |
| Offerte_DB | Nuovo tab Sheet — 1 riga per offerta. 2 luce + 2 gas per partner (fisso + variabile) |
| buildQuizOffers | Template-based da offerte_db. Top 3 partner per stima mensile. Fallback a legacy HTML parsing |
| buildAccordion | Template-based da offerte_db via renderOfferCard(). 2 card compatte .tk-ofc per partner. Fallback a legacy HTML injection |
| applyTipoFilter | JS filtering accordion cards by data-tipo attribute. Listener su ck-tipo radio change |
| Bar chart fallback | `_fbCosts` hardcoded (non moltiplicatori `annual*X`). Partners-only + calcEstimate() |
| Metodologia papernest | `.ckq-disc <details>` FUORI dal box quiz (tra chiusura quiz e `.tk`). 10 punti: formula, consumo, esclusioni ~56%, fonti con link (ARERA/GME/Snam), aggiornamento, disclaimer recensioni, team editoriale, modello business gratuito + commissioni partner, trasparenza ranking. No dati societari/reclami/diritti |
| Pie chart | Centro canvas vuoto (nessun testo €/mese) |
| Quiz header | `.ckq-wh h3{color:#fff}` esplicito |
| CSS quiz offers | `display:flex` solo quando radio checked (no normalize rule separata → evita duplicazione 3x) |
| Accordion comments | Commenti reali da Reddit/X/YouTube con link alla fonte. Badge piattaforma: `r/` (#ff4500), `𝕏` (#000), `▶` (#ff0000). Autore + link "fonte ↗" o "guarda ↗". Nessuna data. `.rv-expand` per testo lungo (Edison, Enel, Engie). Magis: commenti placeholder (nessun URL fornito) |

## Sezioni in codice_testo.html (ordine)

1. Quiz "Check-up energia" (5 step, CSS radio gate)
2. Grafico barre — confronto costo annuale (Canvas, animato post-quiz)
3. Metodologia papernest (`.ckq-disc <details>` — FUORI dal box quiz, 10 punti trasparenza/legal)
4. Callout — perché i prezzi variano
5. Accordion fornitori (8 fornitori, layout rv 38% + acc-offers flex:1, flex-wrap:nowrap, mobile breakpoint 580px)
6. Callout — cambio fornitore gratis
7. Mappa Italia SVG — prezzi per macro-area (5 aree, highlight via JS)
8. Torta 3D — composizione bolletta (Canvas API, no librerie)
9. CTA finale `<ppn-cta-block-double>`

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
