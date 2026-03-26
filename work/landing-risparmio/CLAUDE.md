# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Cosa è questo progetto

Landing page verticale ad alta conversione per papernest.it — "Check-up Bollette". Combina quiz interattivo + tool visivi + confronto fornitori. Obiettivo: da "sto pagando troppo?" a chiamata con team sales.

**Leggi SPEC.md prima di qualsiasi operazione.** Contiene l'intera architettura, vincoli WP, palette, struttura sezioni, flusso dati quiz, e pattern CSS/JS.

## File

```
codice_intro.html   → SEMPRE VUOTO (H1 manuale in WP, non toccare)
codice_testo.html   → output unico: quiz + contenuti + JS + CTA (~1400 righe)
SPEC.md             → spec completa, leggere sempre
it.svg              → SVG mappa Italia (simplemaps, 20 regioni)
tools/
  xml_extractor.py  → parser XML Arera, genera output_luce.csv / output_gas.csv
google-sheets-setup/
  apps_script.gs    → Apps Script Web App (deploy su Google)
  sheet_structure.md → guida setup Sheet (struttura colonne, aggiornamento mensile)
skills/
  wp-page-builder/      → skill per modificare codice_testo.html
  italian-proofreader/  → gate linguistico finale pre-publish
  landing-validator/    → audit pre-publish su 8 check (WP compat, JS binding, Sheet, prezzi, canvas)
```

## Workflow di modifica

1. Leggi `SPEC.md`
2. Leggi `codice_testo.html` (o la sezione rilevante)
3. Applica modifiche con `Edit` (chirurgico) o `Write` solo per riscritture complete
4. Esegui `italian-proofreader` prima di pubblicare

**Per qualsiasi modifica al codice**: attivare skill `skills/wp-page-builder/SKILL.md`.
**Prima di pubblicare**: attivare skill `skills/italian-proofreader/SKILL.md`.

## Regole dati (non negoziabili)

| Operazione | Come |
|------------|------|
| Aggiornare prezzi mensili | Modifica `PUN_corrente` e `PSV_corrente` nel tab Config del Google Sheet |
| Aggiornare card accordion | Modifica `accordion_html` nel tab Offerte del Google Sheet |
| Aggiornare offerte quiz | Le offerte nel quiz vengono dalla prima `desktop-card` dei fornitori `rec:true` nel Sheet |
| Nuovo fornitore | Aggiungi riga in tab Fornitori + riga in tab Offerte |
| Nuovo XML Arera | Esegui `tools/xml_extractor.py`, leggi i CSV, aggiorna tab Fornitori |
| Cambiare URL endpoint | Modifica `LANDING_DATA_URL` in `codice_testo.html` (top del blocco `<script>`) |
| Pre-publish check | Esegui `skills/landing-validator/SKILL.md` — audit su 8 categorie di problemi |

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
2. Esegui `landing-validator` skill (pre-publish audit, 8 check)
3. Esegui `italian-proofreader` skill
4. Copia in WP

## Stato tecnico (2026-03-26 — versione v0.9)

| Componente | Stato |
|---|---|
| Accordion layout | `.rv` chiuso con `</div>` prima di `.acc-offers` (siblings, non nested). `flex-wrap:nowrap` + `min-width:0`. Mobile < 580px |
| Accordion summary | Solo nome fornitore + chevron. Rating stelle rimosso |
| Accordion rv | `.rv-rt{display:none}` — rating e conteggio recensioni nascosti |
| buildQuizOffers | Logo + nome + **Prezzo luce** (€/kWh) + **Prezzo gas** (€/Smc) + **Prezzo fisso mensile** (CCV €/mese) + stima mensile luce+gas combinata + CTA |
| buildAccordion | Sanitizza `<style>`/`<script>` + forza `max-width:100%` + auto-append CTA su card senza link papernest. Max 2 card per fornitore |
| Bar chart fallback | `_fbCosts` hardcoded (non moltiplicatori `annual*X`) |
| Pie chart | Centro canvas vuoto (nessun testo €/mese) |
| Quiz header | `.ckq-wh h3{color:#fff}` esplicito |
| CSS quiz offers | `display:flex` solo quando radio checked (no normalize rule separata → evita duplicazione 3x) |

## Sezioni in codice_testo.html (ordine)

1. Quiz "Check-up energia" (5 step, CSS radio gate)
2. Grafico barre — confronto costo annuale (Canvas, animato post-quiz)
3. Callout — perché i prezzi variano
4. Accordion fornitori (8 fornitori, layout rv 38% + acc-offers flex:1, flex-wrap:nowrap, mobile breakpoint 580px)
5. Callout — cambio fornitore gratis
6. Mappa Italia SVG — prezzi per macro-area (5 aree, highlight via JS)
7. Torta 3D — composizione bolletta (Canvas API, no librerie)
8. CTA finale `<ppn-cta-block-double>`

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
