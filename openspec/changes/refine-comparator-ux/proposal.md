# Proposal: refine-comparator-ux

## Why

Review di Alessandro (2026-07-16) sul build `update-comparator-v2` (23/25 task, recuperato da `stash@{0}` il 2026-07-16): restano attriti UX che bloccano il publish sulla pagina simulatore — transizione intake→risultati istantanea (poco credibile), niente loghi fornitori, spaziatura incoerente, barra "Confronta" invisibile su desktop (sticky rotta dagli overflow WP), tabella confronto impilata su mobile (decisione v2 2.7 da annullare), CTA riepilogo non standard papernest.

## What Changes

- **Intake (headless)**: staccare visivamente il primo blocco del funnel (CAP) dalla descrizione in intro (`deliverable-intro.html`: `<p>` + funnel).
- **Loading realistico**: nuova schermata tra intake e risultati — spinner + step progressivi, ~2-2,5s percepiti, anche su re-submit. Solo percezione: numeri identici.
- **Loghi fornitori**: mappa completa da `curated/loghi_fornitori_wordpress.md` (26 fornitori, URL CDN WP fornite da Alessandro 2026-07-16); monogramma fallback solo per fornitori assenti. Visibili in card, tabella confronto, riepilogo.
- **Coerenza spaziale**: scala spacing unica su tutte le schermate; via il gap anomalo nella schermata risultati tra "Modifica dati" e "Offerte adattate al tuo profilo".
- **Compare bar desktop**: da `position:sticky bottom` (rotta in WP, appare solo a fondo pagina) a `position:fixed` al viewport — visibile alla prima selezione. La pill mobile (v2 2.8) resta.
- **BREAKING (annulla v2 2.7 mobile) — Confronto mobile**: via le card impilate; colonne side-by-side sulla stessa riga con scroll orizzontale, come desktop. CTA incollata sopra la tabella (sticky-top best-effort) su entrambi i viewport.
- **BREAKING — CTA riepilogo**: telefono custom + "Oppure fatti richiamare" + form lead inline sostituiti dalla coppia `ppn-cta-block-double` fornita da Alessandro **as-is con placeholder `$IT_*$`** (scelta esplicita 2026-07-16, vedi design § rischi: sostituzione costanti nel campo intro da verificare su pagina test; wording "migliore offerta" segnalato, confermato da Alessandro). Solo variante lead; la variante switch (form conversion-harness) non cambia.
- **Guard `$` aggiornata**: `build_bundle.py` (multi-variante) — divieto assoluto `$` in `<script>`/`<style>`, whitelist `\$IT_[A-Za-z_]+\$` nel solo markup.

NON cambia (già in v2): split deliverable intro/testo, fix CSS 343-345, pill mobile, badge, radar, condizioni partner, variante switch.

## Capabilities

### New Capabilities

<!-- Nessuna: raffinamenti di capability di add-verivox-comparator + update-comparator-v2 -->

### Modified Capabilities

NB: base specs in `add-verivox-comparator`, delta in `update-comparator-v2` (entrambi non archiviati). Ordine archive: add-verivox-comparator → update-comparator-v2 → questo.

- `comparator-intake`: separazione visiva intro↔primo blocco; handoff via schermata loading.
- `comparator-results`: loading progressivo pre-risultati; loghi fornitori; spacing coerente.
- `tariff-comparison`: compare bar desktop fixed al viewport; confronto mobile side-by-side (annulla card impilate v2); CTA sopra la tabella.
- `further-summary`: coppia `ppn-cta-block-double` con `$IT_*$` al posto di telefono + callback + form (variante lead).
- `comparator-data-pipeline`: guard `$` per contesto (script/style vs markup) su tutte le varianti.
- `simulator-page-embed`: verifica sostituzione costanti `$...$` nel campo intro su pagina test = gate bloccante pre-publish.

## Impact

- `work/seo/landing-risparmio/comparator.template.html` + varianti generate (`comparator.html`, `comparator-switch.html`, `comparator-headless.html`) — loading, loghi, spacing, comparebar, confronto, CTA.
- `work/seo/landing-risparmio/tools/build_bundle.py` — guard `$` whitelist.
- `work/seo/landing-risparmio/curated/loghi_fornitori_wordpress.md` — nuova fonte loghi (copiata da Downloads 2026-07-16).
- `deliverable-intro.html` / `deliverable-testo.html` — da rigenerare post-modifiche.
- Vincoli invariati: gate ppn-design-system, zero fetch runtime, wording compliance nel corpo pagina, bundle < 500KB, niente riferimenti interni (O&R/Ops) visibili.
