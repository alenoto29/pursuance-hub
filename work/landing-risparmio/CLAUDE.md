# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What is this project

High-conversion vertical landing page for papernest.it — "Check-up Bollette" (Bill Check-up). Combines interactive quiz + visual tools + provider comparison. Goal: from "am I paying too much?" to a call with the sales team.

**Read SPEC.md before any operation.** It contains the entire architecture, WP constraints, palette, section structure, quiz data flow, and CSS/JS patterns.

**Design System**: before modifying CSS, read `design-system/DESIGN_SYSTEM_SPEC.md` and activate the skill `personal/skills/ppn-design-system/SKILL.md`. CSS tokens are in `design-system/design_tokens.css`.

## Files

```
codice_intro.html   → ALWAYS EMPTY (H1 is manual in WP, do not touch)
codice_testo.html   → single output: quiz + content + JS + CTA (~1400 lines)
Italy O&R __ Ops offers overview - Energy.csv → partner offer prices from Ops (source of truth)
SPEC.md             → complete spec, always read
it.svg              → Italy SVG map (simplemaps, 20 regions)
design-system/
  DESIGN_SYSTEM_SPEC.md  → complete CAT Design System (extracted from Figma, 94 pages)
  design_tokens.css      → ready-to-use CSS variables (colors, spacing, radius, font, shadow)
tools/
  xml_extractor.py       → ARERA XML parser, generates output_luce.csv / output_gas.csv
  figma_extractor.py     → extracts tokens from a single Figma node (read-only API)
  figma_full_extractor.py → extracts all pages from the Figma file (API, batch)
  figma_process_full.py  → processes local JSON dump into DESIGN_SYSTEM_SPEC.md
google-sheets-setup/
  apps_script.gs    → Apps Script Web App (deploy on Google)
  sheet_structure.md → Sheet setup guide (column structure, monthly update)
skills/
  wp-page-builder/      → skill for modifying codice_testo.html
  italian-proofreader/  → final linguistic gate pre-publish
  landing-validator/    → pre-publish audit on 9 checks (WP compat, JS binding, Sheet, prices, canvas, partner consistency)
  card-offerta/         → generates the 2 HTML cards (electricity + gas) for a provider in the accordion
```

## Modification workflow

1. Read `SPEC.md`
2. Read `codice_testo.html` (or the relevant section)
3. Apply changes with `Edit` (surgical) or `Write` only for complete rewrites
4. Run `italian-proofreader` before publishing

**For any code modification**: activate skill `skills/wp-page-builder/SKILL.md`.
**To add/update offer cards in the accordion**: activate skill `skills/card-offerta/SKILL.md`.
**Before publishing**: activate skill `skills/italian-proofreader/SKILL.md`.

## Data rules (non-negotiable)

| Operation | How |
|-----------|-----|
| Update monthly prices | Edit `PUN_corrente` and `PSV_corrente` in the Google Sheet Config tab |
| Update accordion cards | Partners: 4 static cards in HTML (2 electricity + 2 gas). Data from O&R CSV. JS overwrites only if offerte_db in Sheet is populated. Non-partners: 4 static cards, JS doesn't touch them |
| Update quiz offers | Quiz offers come from the first `desktop-card` of providers with `rec:true` in the Sheet |
| Update partner offers | Edit the Offerte_DB tab in the Google Sheet (CSV import) |
| Add a partner | New row in Fornitori (partner=TRUE) + 4 rows in Offerte_DB + flip data-partner attr in HTML |
| New provider | Add row in Fornitori tab + row in Offerte tab |
| New ARERA XML | Run `tools/xml_extractor.py`, read the CSVs, update Fornitori tab |
| Change endpoint URL | Edit `LANDING_DATA_URL` in `codice_testo.html` (top of the `<script>` block) |
| Pre-publish check | Run `skills/landing-validator/SKILL.md` — audit on 9 problem categories |

## Critical WP constraints (non-negotiable)

| Constraint | Rule |
|------------|------|
| `codice_intro` | Always empty |
| JS | Wrap in `setTimeout(fn, 300) + try/catch`. NO inline handlers (`onclick`/`onchange`) |
| Radio gate | Inside `<div>` wrapper, never direct children of root |
| CSS classes | Mandatory prefixes: `.ckq-` (quiz), `.tk` (content). No generic classes |
| `~` selector | Only works between direct siblings of the same parent |
| Plugins | Zero — cannot install any |

## Publishing workflow

1. Edit with `wp-page-builder` skill
2. Run `landing-validator` skill (pre-publish audit, 9 checks)
3. Run `italian-proofreader` skill
4. Copy to WP

## Technical status (2026-04-01 — version v1.4)

| Component | Status |
|---|---|
| Accordion layout | `.rv` closed with `</div>` before `.acc-offers` (siblings, not nested). `flex-wrap:nowrap` + `min-width:0`. Mobile < 580px |
| Accordion summary | Provider name + chevron only. Star rating removed |
| Accordion rv | `.rv-rt{display:none}` — rating and review count hidden |
| Partners (3) | Engie, Iren, Magis. Illumia removed (not yet live). Logo: `<img class="alo-logo">`. 4 static cards each (2 electricity + 2 gas, 1 fixed + 1 variable). Badge `.tk-partner-badge` BELOW cards: "[name] is a papernest partner" |
| Non-partners (6) | A2A, Acea, Edison, Enel, Eni, Sorgenia. 4 static cards each. Badge `.tk-np-badge` BELOW cards: "[name] is not a papernest partner" |
| Partner card names | Engie: Ok Punto Fisso + Vedo Chiaro Smile. Iren: Quick Web Luce/Gas Top + 10x3 Verde Variabile. Magis: Scudo Casa Smeraldo Luce + Mia Smeraldo Gas |
| Non-partner cards | A2A (Start/Easy), Acea (Fix/Sprint Web), Edison (Web/Dynamic), Enel (Fix Web/Flex Web), Eni (Fixa Time Smart/Trend Casa), Sorgenia (Smart/Sunlight) |
| Offerte_DB | Sheet tab — 1 row per offer. Partner offers updated from O&R CSV |
| buildQuizOffers | Template-based from offerte_db. Top 3 partners by monthly estimate. Fallback: Iren/Sorgenia/Edison (no Illumia) |
| buildAccordion | Template-based from offerte_db via renderOfferCard(). Cards for partners + re-appends `.tk-partner-badge` after innerHTML. Fallback to legacy HTML injection |
| applyTipoFilter | JS filtering accordion cards by data-tipo attribute. Listener on ck-tipo radio change |
| Bar chart fallback | `_fbPartnerCosts` hardcoded for Iren/Engie/Magis (no Illumia). Partners-only + calcEstimate() |
| CTA wording | "offer tailored to your profile" (legal compliance — NEVER "best offer") |
| papernest Methodology | `.ckq-disc <details>` OUTSIDE the quiz box. 10 points: formula, consumption, additional costs note (exact % coming from Andrea), ARERA/GME/Snam sources, review disclaimer, business model, ranking transparency |
| Pie chart | Canvas center empty (no €/month text) |
| Quiz header | `.ckq-wh h3{color:#fff}` explicit |
| CSS quiz offers | `display:flex` only when radio checked (no separate normalize rule → avoids 3x duplication) |
| Accordion comments | Real comments from Reddit/X/YouTube with source link. Platform badge: `r/` (#ff4500), `𝕏` (#000), `▶` (#ff0000). Magis: placeholder comments (no URL provided) |

## Sections in codice_testo.html (order)

1. Quiz "Energy Check-up" (5 steps, CSS radio gate)
2. Bar chart — annual cost comparison (Canvas, animated post-quiz)
3. papernest Methodology (`.ckq-disc <details>` — OUTSIDE the quiz box, 10 transparency/legal points)
4. Callout — why prices vary
5. Provider accordion (7 providers: 3 partners + 4 non-partners. Layout rv 38% + acc-offers flex:1, flex-wrap:nowrap, mobile breakpoint 580px)
6. Callout — free provider switch
7. Italy SVG map — prices by macro-area (5 areas, highlight via JS)
8. 3D Pie — bill composition (Canvas API, no libraries)
9. Final CTA `<ppn-cta-block-double>`

## Critical IDs/names (do not rename)

| ID/name | Where | Used by |
|---------|-------|---------|
| `ck-tipo` (name) | Radio step 1 | CSS toggle offer set |
| `ck-spesa` | Spending input | JS price calculation + bars |
| `ck-forn` | Provider select | JS highlight "You" bar |
| `ck-reg` | Region select | JS highlight map |
| `ck-gr` | Results radio | Double trigger `runCalc()` |
| `tk-dn-1..5` | Donut radio | CSS gate + `drawPie3dFull()` |
| `tk-pie3d` | Canvas | 3D pie chart |
| `data-partner` | Attr on `<details>` accordion | JS `applyTipoFilter()` + CSS filtering |
| `data-tipo` | Attr on `.tk-ofc` cards | JS `applyTipoFilter()` — filters electricity/gas/fixed/variable |
