# SPEC.md — fornitori-vert components contract

Contratto dei 9 componenti HTML/JSON per il template fornitori-vert. Ogni componente è uno stateless fragment con placeholder `{{...}}` sostituiti da `assemble.py`.

## Componenti

| # | File | Sezione WP | Placeholders | Source data |
|---|---|---|---|---|
| 01 | `01_intro.html` | `codice_intro` | `{{H1}}`, `{{INTRO_PARAGRAPHS}}`, `{{ARERA_DATE}}`, `{{ANCHOR_LINKS}}` | seo_frame + master + ARERA snap |
| 02 | `02_toppick_bullets.html` | `codice_intro` | `{{TOPPICK_FISSO.*}}`, `{{TOPPICK_VARIABILE.*}}`, `{{LINK_OFFERTA_FISSO}}`, `{{LINK_OFFERTA_VAR}}` | offerte_extracted (top 1 fisso + top 1 var per Template A; top 1 axis per Template B) |
| 03 | `03_dashboard_accordion.html` | `codice_testo` | `{{DASHBOARD_INTRO}}`, `{{CHIP_FILTERS}}`, `{{OFFER_LIST}}` (rendered server-side) | offerte_extracted (all minus top pick already in intro) |
| 04 | `04_fisso_variabile.html` | `codice_testo` | `{{FORMULA_FISSO}}`, `{{FORMULA_VAR}}`, `{{TABELLA_PROCONTRO}}`, `{{INTERNAL_LINKS}}` | seo_frame + master + ARERA |
| 05 | `05_timeline_cambio.html` | `codice_testo` | `{{TIMELINE_STEPS}}` (6 step array) | static template + master.fornitore_name |
| 06 | `06_vsa.html` | `codice_testo` | `{{VSA_CARDS}}` (3 card) | static template + master.fornitore_name |
| 07 | `07_numero_verde.html` | `codice_testo` | `{{NV_CARDS}}` (6 card) | master.numero_verde_* fields |
| 08 | `08_carousel_commenti.html` | `codice_testo` | `{{COMMENTI_CARDS}}` (5-10 card) | reviews.json (P3 output) |
| 09 | `09_metadata_template.json` | metadata only | `{{H1}}`, `{{TITLE}}`, `{{META_DESC}}`, `{{FAQ}}`, `{{SCHEMA}}`, etc. | seo_frame + schema_inject |

## Template selection (deterministico)

| Axis input | Template | Source filter |
|---|---|---|
| `luce` | A (commodity-axis) | offerte where `commodity == "luce"` |
| `gas` | A (commodity-axis) | offerte where `commodity == "gas"` |
| `prezzo-fisso` | B (tariffa-axis) | offerte where `tipo == "fisso"` |
| `prezzo-variabile` | B (tariffa-axis) | offerte where `tipo == "variabile"` |

Template A intro = top 2 (best fisso + best variabile). Template B intro = top 3 podio. Sezioni H2 #2 differenziate. Sezioni H2 #3-#6 shared.

## Convenzioni placeholder

- `{{KEY}}` = simple string substitution
- `{{KEY.subkey}}` = nested object access
- `{{LIST:template}}` = iteration (loop over array applying template)
- `{{IF axis==luce}}...{{ENDIF}}` = conditional rendering

## Vincoli per ogni componente

1. CSS classes prefixed `.pvf-*` (no collision con `.pvo-*` offerte-vert)
2. No `<style>`/`<script>` blank lines (wpautop trap)
3. Inline style ≤500 char
4. No `<a href="tel:...">`
5. No `onclick`/`onchange` (only `addEventListener` if needed, wrapped `setTimeout(...,300)`)
6. Outbound link only to `master.url_offerte_ufficiale` (fornitore protagonista)
7. Token CSS only from `work/seo/design-system/design_tokens.css`
8. H2 weight 700 (no 800)

## Test fixtures per componente

Fixture in `tests/fixtures/`:
- `mock_offerte_extracted.json` — 5 offerte mockate (3 fisso + 2 variabile, luce)
- `mock_master_a2a.json` — entry A2A
- `mock_master_eni.json` — entry Eni partner=true
- `mock_reviews.json` — 6 commenti
- `mock_seo_frame.json` — heading tree + 7 FAQ + AEO gaps merged
