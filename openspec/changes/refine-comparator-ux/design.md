# Design: refine-comparator-ux

## Context

Review round 2 sul comparatore. Stato di partenza = build `update-comparator-v2` recuperato da `stash@{0}` (stashato 2026-07-15 allo switch verso `feature/attribution-flows`, mai ripristinato): `comparator.html`/`build_bundle.py`/`build_comparator_data.py` modificati (WIP tracked), più untracked `comparator.template.html`, `comparator-switch.html`, `comparator-headless.html`, `deliverable-intro.html`, `deliverable-testo.html`, `curated/partner_terms.json`, change `openspec/changes/update-comparator-v2/` (23/25 task). Restano nello stash (non ripristinati): file appsflyer, CLAUDE.md root, `work/seo/Untitled`.

Architettura deliverable (decisa in v2, NON toccarla): pagina simulatore live = campo **intro** (`deliverable-intro.html`: `<p>` breve + comparatore headless senza H1, parte dal CAP) + campo **testo** (`deliverable-testo.html`: H2 "Cosa rende unico il comparatore di Papernest" + contenuto editoriale live). H1 manuale in WP (confermato da Alessandro 2026-07-16).

Stato rilevante del build v2:

- `.cmp-comparebar` desktop: `position:sticky; bottom:0` (riga ~286) — dentro WP gli overflow degli ancestor rompono sticky → su desktop appare solo a fondo pagina. Su mobile è `display:none`, sostituita dalla pill `position:fixed` (v2 2.8) — che infatti funziona.
- Confronto mobile: render doppio, card impilate sotto 768px (v2 2.7) — Alessandro lo annulla: side-by-side come desktop.
- Nessuna schermata loading, nessun logo fornitore.
- Riepilogo (variante lead): `renderFurther()` genera via JS telefono custom + toggle callback + form inline.

## Goals / Non-Goals

**Goals:** loading percepito ~2s; loghi 26 fornitori; spacing coerente; compare bar desktop nel viewport; confronto side-by-side su mobile con CTA sopra; CTA ppn standard nel riepilogo lead; guard `$` compatibile coi placeholder.

**Non-Goals:** dati/prezzi/ranking/radar/tab invariati; architettura intro/testo invariata; variante switch (form conversion-harness) invariata salvo modifiche condivise dal template; niente endpoint lead reale.

## Decisions

### 1. CTA `ppn-cta-block-double` con `$IT_*$` as-is — markup STATICO, mai in JS

Scelta esplicita di Alessandro (2026-07-16, contro raccomandazione valori-risolti): coppia `show-call-opened`/`show-call-closed` con placeholder `$IT_NRJ_BOX_Orari_Apertura$`, `$IT_CTA_Stars$`, `$IT_CTA_Info_Hover_Text$`, `$IT_CTA_Testo$` e title "Chiama Papernest e attiva la migliore offerta luce del momento…" (wording "migliore" segnalato come rischio legal, confermato da lui).

Vincolo duro: se un `$IT_*$` finisse nelle stringhe JS di `renderFurther()`, la sostituzione costanti WP corromperebbe il JS (incidente test-5 2026-07-02). → CTA inserita come **HTML statico** in `<section id="cmp-s-further">` dopo `#cmp-further-body` (che resta JS-rendered per la card riepilogo). Stessa coppia, statica, sopra `#cmp-compare-wrap` nella schermata confronto.

**Gate bloccante pre-publish**: verificare su pagina test WP che il campo **intro** esegua la sostituzione `$...$` (il funnel vive lì; il precedente deliverable usava valori risolti proprio per questo dubbio). Se il campo intro NON sostituisce → fallback documentato: valori risolti a testo pieno (come `.tmp/assemble_simulator_deliverables.py` righe 54-57), mantenendo il layout ppn.

### 2. Guard `$` per contesto in `build_bundle.py` (multi-variante)

Per ogni variante generata: estrai blocchi `<script>`/`<style>` → zero `$` assoluto lì dentro; sul markup residuo rimuovi le occorrenze `\$IT_[A-Za-z_]+\$` e pretendi zero `$` residui. Errore con contesto (variante + script/style vs markup). La whitelist vale per tutte le varianti (la CTA sta nel template condiviso).

### 3. Compare bar desktop: `position:fixed`

Stesso rimedio già validato dalla pill mobile (v2 2.8, funziona perché `fixed` ignora gli overflow degli ancestor): comparebar desktop `position:fixed; bottom:0`, larghezza allineata a `.cmp-root` (`left:50%; transform:translateX(-50%); width:min(100%, maxwidth)`), z-index alto, visibile da 1+ selezione. Mobile invariato (pill).

### 4. Schermata loading `cmp-s-loading`

Nuova `cmp-screen`: spinner + 3 step con check progressivo ("Analizziamo il tuo profilo" → "Confronto con le offerte dei partner" → "Preparo il tuo confronto"), ~700ms/step (~2,1s), poi `show('results')`. Attiva anche su re-submit da "Modifica dati". `computeResults()` gira subito; delay solo percettivo. Vive nel template → identica in tutte le varianti.

### 5. Loghi: mappa completa da file curato

`curated/loghi_fornitori_wordpress.md` (26 fornitori, URL CDN WP) → mappa `CMP_LOGOS` in JS (chiave = nome fornitore come appare nel dataset; risolvere alias tipo "Eni Plenitude" vs "Plenitude", scegliere la variante logo: Plenitude con scritta, Acea quadrata per le card). Monogramma colorato deterministico solo per fornitori fuori lista. Render: card offerta, header colonne confronto, card riepilogo — `<img loading="lazy" alt="{fornitore}">`, box altezza fissa (~24-28px, `object-fit:contain`), zero layout shift. URL in JS = nessun `$`, guard ok.

### 6. Confronto mobile: side-by-side, via le card impilate

Annulla v2 2.7 (parte mobile): si torna a UNA tabella per tutti i viewport. Colonne class-based (`.cmp-cols-2/-3` — niente inline style, WP-safe), mobile: label ~110px + min ~150px/colonna offerta dentro `.cmp-compare-wrap{overflow-x:auto}`. Rimuovere il render card mobile + CSS relativo (orphan cleanup). Troncamento testi lunghi (v2 2.7 desktop) resta.

### 7. CTA sopra la tabella confronto: incollata, sticky-top best-effort

Coppia CTA statica subito sopra `#cmp-compare-wrap`, margine ridotto ("incollata"). Wrapper `position:sticky; top:0` con degrado accettabile a statico se gli overflow WP la rompono. Due istanze ppn sulla stessa pagina (confronto + riepilogo): verificare su pagina test che il wcb non collida; se collide → CTA solo nel riepilogo, bottone-anchor nel confronto.

### 8. Spacing scale

Variabili `--cmp-space-*` (8/16/24/32) su tutte le transizioni tra blocchi. Intake headless: ≥32px tra `<p>` intro e blocco CAP (dentro `deliverable-intro.html` la giuntura è nel markup del funnel). Results: normalizzare il salto "Modifica dati" → heading → benchmark → lista.

## Risks / Trade-offs

- [Campo intro non sostituisce `$...$` → placeholder letterali in pagina] → gate bloccante su pagina test (Decisione 1); fallback valori risolti già pronto.
- [Sostituzione costanti corrompe JS] → CTA solo statica + guard per-contesto che fallisce il build.
- ["migliore offerta" nella CTA] → rischio compliance segnalato 2026-07-16, Alessandro conferma as-is; wording nel corpo pagina resta "adattata al tuo profilo".
- [Doppia istanza ppn-cta (confronto + riepilogo)] → test wcb su pagina test; fallback anchor.
- [`fixed` con ancestor `transform`ati] → già validato dalla pill mobile in v2; ricontrollare su pagina test desktop.
- [Alias nomi fornitori ≠ chiavi loghi] → task dedicata di mapping con eyeball test su tutte le card.

## Migration Plan

1. Modifiche su `comparator.template.html` + `tools/build_bundle.py` → rebuild tutte le varianti (guard nuova).
2. Rigenerare `deliverable-intro.html` (headless nuovo) e verificare `deliverable-testo.html` invariato.
3. Test locale desktop + 375px (CTA ppn inerte in locale — atteso).
4. Pagina test WP: sostituzione `$IT_*$` nel campo intro (GATE), render CTA + orari, wcb doppia istanza, comparebar fixed, confronto mobile.
5. Review visiva Alessandro → publish pagina simulatore. Rollback: ripristino campi WP precedenti.

Ordine archive: `add-verivox-comparator` → `update-comparator-v2` → `refine-comparator-ux`.

## Open Questions

- Il campo intro della pagina simulatore esegue la sostituzione costanti? (determina CTA placeholder vs valori risolti — gate al punto 4)
- "CTA incollata sopra" = sticky durante scroll o solo adiacente? Implemento sticky con degrado; conferma alla review visiva.
- Loghi con due varianti (Plenitude, Acea): scelta proposta in Decisione 5, conferma alla review.
