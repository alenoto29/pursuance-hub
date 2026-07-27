# Tasks: refine-comparator-ux

NB: si lavora su `comparator.template.html` (sorgente unica v2) + `tools/build_bundle.py`; le varianti (`comparator.html`, `comparator-switch.html`, `comparator-headless.html`) si rigenerano, mai editate a mano.

## 1. Guard + build

- [x] 1.1 `build_bundle.py`: guard `$` per contesto su ogni variante — zero `$` in `<script>`/`<style>`, whitelist `\$IT_[A-Za-z_]+\$` nel solo markup, errore con variante+contesto; rebuild su stato attuale (deve passare)

## 2. Loading

- [x] 2.1 Schermata `cmp-s-loading` nel template: spinner + 3 step con check progressivo, ~700ms/step; submit intake → `show('loading')` → `show('results')`; attiva anche su re-submit da "Modifica dati"
- [x] 2.2 Verifica: risultati identici con/senza delay (zero ricalcoli, zero rete)

## 3. Loghi fornitori

- [x] 3.1 Da `curated/loghi_fornitori_wordpress.md` → mappa `CMP_LOGOS` in JS: alias verso i nomi del dataset (Eni Plenitude↔Plenitude, ecc.), scelta varianti doppie (Plenitude con scritta, Acea quadrata); eyeball test copertura su tutti i fornitori del dataset
- [x] 3.2 Helper render logo (box fisso ~24-28px, `object-fit:contain`, `loading="lazy"`, alt) + monogramma fallback per fornitori fuori lista
- [x] 3.3 Logo in card offerta, header colonne tabella confronto, card riepilogo

## 4. Spacing

- [x] 4.1 Variabili `--cmp-space-*` (8/16/24/32) nel template + audit spacing su tutte le schermate
- [x] 4.2 Results: eliminare gap anomalo tra "← Modifica dati" / heading e benchmark box / lista
- [x] 4.3 `deliverable-intro.html`: ≥32px tra `<p>` intro e blocco CAP (giuntura nel markup headless)

## 5. Compare bar + confronto

- [x] 5.1 Comparebar desktop: da `sticky bottom` a `position:fixed` al viewport (larghezza allineata a `.cmp-root`, z-index alto), visibile da 1+ selezione; pill mobile invariata
- [x] 5.2 Confronto: rimuovere render card impilate mobile + CSS relativo (annulla v2 2.7 mobile); tabella unica per tutti i viewport, colonne class-based `.cmp-cols-2/-3` (via inline style), mobile label ~110px + min ~150px/colonna, scroll orizzontale
- [x] 5.3 Coppia `ppn-cta-block-double` statica incollata sopra `#cmp-compare-wrap`, wrapper sticky-top best-effort

## 6. Riepilogo (variante lead)

- [x] 6.1 Coppia `ppn-cta-block-double` **as-is con `$IT_*$`** (markup esatto di Alessandro 2026-07-16) statica in `#cmp-s-further` dopo `#cmp-further-body`
- [x] 6.2 `renderFurther()` variante lead: rimuovere `tel:` custom, toggle "Oppure fatti richiamare", form lead inline + orphan cleanup JS/CSS; variante switch intatta ("Prosegui con questa offerta" → form conversion-harness)
- [x] 6.3 Grep guard: zero `$` nei blocchi `<script>` di tutte le varianti

## 7. Rigenerazione deliverable

- [x] 7.1 Rebuild varianti + rigenerare `deliverable-intro.html` (headless aggiornato); `deliverable-testo.html` invariato (verificare diff vuoto)
- [x] 7.2 Aggiornare doc progetto (SPEC.md / README landing-risparmio): loghi curati, guard whitelist, CTA placeholder + gate campo intro

## 8. QA + publish

- [x] 8.1 Gate **ppn-design-system** sulle modifiche CSS
- [ ] 8.2 Test locale desktop + 375px, entrambe le varianti: intake→loading→risultati→dettagli→confronto→riepilogo (CTA ppn inerte in locale — atteso). Fatto 2026-07-16: build+guard, `node --check` su JS lead/switch/headless, smoke simboli, test_pipeline. MANCA: click-through in browser (aprire `comparator.html` in locale)
- [ ] 8.3 Pagina test WP — **GATE bloccante**: il campo intro sostituisce `$...$`? Sì → placeholder restano; No → switch a CTA valori risolti (fallback in design § Decisione 1). Annotare esito qui
- [ ] 8.4 Pagina test WP: render CTA + toggle orari opened/closed, wcb con doppia istanza (confronto + riepilogo), comparebar fixed desktop, pill mobile, confronto side-by-side mobile
- [ ] 8.5 Review visiva Alessandro (desktop + mobile): spacing, delay, loghi (varianti Plenitude/Acea ok?), CTA "incollata sopra" (sticky ok?) → publish pagina simulatore; eredita v2 5.5 (offset pill con CTA prodotto reale)
