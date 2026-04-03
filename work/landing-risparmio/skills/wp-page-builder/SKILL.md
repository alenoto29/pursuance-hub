---
name: wp-page-builder
description: "Generates and modifies codice_testo.html for the Papernest bill check-up landing page (single-file architecture: quiz + content + JS). Activate when Alessandro requests landing page changes, section addition/removal, offer data updates, CSS/layout fixes, or new components. ALWAYS read SPEC.md before operating."
---

# WP Page Builder — Bill Check-up Landing

Generates and modifies the single HTML file (codice_testo) for the bill check-up landing page, respecting WordPress Flavor constraints.

## Intent
- Goal: produce HTML+CSS+JS code that works 100% when pasted into the WordPress Flavor `codice_testo` field
- Optimize for: guaranteed WP functionality > aesthetics > interactivity
- Sacrifice: animations, fancy effects — if JS is needed, always wrap in try/catch
- Success: Alessandro pastes the code into WP, publishes, everything works on the first attempt
- Failure: something doesn't display, doesn't click, or breaks on the published frontend

## Gotchas

### WP / DOM
- **WP autoparagraph**: WordPress adds `<p>` around orphan inline elements. `<input type="radio">` for CSS gates MUST be inside a `<div>`, NEVER as direct children of root.
- **JS crashes**: any JS error stops the ENTIRE script block. Wrap EVERYTHING in `setTimeout(function(){try{...}catch(e){}}, 300)`. Never use JS to generate critical HTML — the static fallback must work.
- **Overly generic classes**: `.box`, `.card`, `.btn` collide with the theme. Required prefixes: `.ckq-` for quiz, `.tk` for content.
- **The ~ selector requires direct siblings**: `#radio:checked ~ .target` works ONLY if radio and target are children of the same parent.
- **No inline handlers**: WP can strip `onclick`, `onchange`. Use ONLY `addEventListener` in the `<script>` block.
- **WP overrides inherited color**: WP can override `color:#fff` inherited from parent. Always add the color explicitly on the element (e.g., `.ckq-wh h3{color:#fff}`).

### Accordion layout
- **flex-wrap on acc-body**: if `.acc-body` has `flex-wrap:wrap` + high `min-width` on columns, flex items wrap when the WP container is narrow (e.g., 600-700px). ALWAYS use `flex-wrap:nowrap` + `min-width:0` on `.rv` and `flex:1;min-width:0` on `.acc-offers`. Mobile breakpoint: `max-width:580px`.
- **Accordion 40/60 layout**: `.rv` = `flex:0 0 38%;min-width:0;overflow:hidden`, `.acc-offers` = `flex:1;min-width:0`. Gap: 12px. Mobile breakpoint: 580px (not 768px — too high for WP).
- **align-items:stretch** on `.acc-body` for height matching between review card and offer cards.

### Sheet data — buildAccordion
- **`<style>` injected by Sheet**: if the Sheet HTML contains `<style>` tags, they get injected into the DOM and override CSS. Always `.replace(/<style[\s\S]*?<\/style>/gi,'')` before `innerHTML`. Same for `<script>`.
- **Oversized cards from Sheet**: `pn-altre-desktop` cards have `max-width:900px` → overflow. After sanitize, find `[class*="desktop"],[class*="pn-"]` and force `max-width:100%;width:100%;box-sizing:border-box`.
- **renderOfferCard() generates .tk-ofc cards**: all CSS classes use `.tk-` prefix to avoid WP theme conflicts. Never use generic `.ofc` classes.
- **Real accordion comments**: comments in `.rv-q` are sourced from real platforms (Reddit, X, YouTube) with source links. Structure: `.rv-cmt` with platform badge (`r/`, `𝕏`, `▶`), quoted text, `.au` with author + link. For long text use `<details class="rv-expand">`. Never add dates to comments.
- **normalizeOffers() must be called in the fetch callback BEFORE buildAccordion/buildQuizOffers**: without normalization, offerte_db data won't have the expected format.
- **offerte_db fallback**: if offerte_db is empty, JS falls back to legacy offer HTML format. Always test both paths.
- **applyTipoFilter() is JS-only**: the CSS radio gate can't filter the accordion because it's outside `.ckq-wb`. The type filter uses `addEventListener` on `ck-tipo` radio change.

### Sheet data — buildQuizOffers
- **Unpredictable Sheet format**: don't normalize the existing Sheet card — extract key data (name, price, badge, URL, logo) and render in a standardized guaranteed format.
- **Rating appearing twice**: the first bold element in the Sheet card might be the rating ("4.3 / 5"). Filter: skip if text matches `/^\d+[.,\/]/` or contains `"/ 5"` or `"★"`.
- **"Stima mensile" always visible**: use `"Stima mensile"` as default priceLabel if nothing else found. Never leave the price section without a label.
- **Logo**: try `fc.querySelector('img[src]')` for real logo. If absent, use supplier name initial with mapped brand color (`_brandBg`). Never render card without logo.
- **advText — filter ratings**: `advEl` can match the rating box. If `advText` contains `"/ 5"` or `"★"` or is > 80 chars, ignore.

### Bar chart fallback
- **Hardcoded `_fbCosts`**: the static fallback uses real annual costs by type (l/g/b), independent of user-declared spending. NEVER use multipliers `annual * 0.88` — the user would always appear more expensive than everyone.

### Canvas / JS
- **Click on label not always reliable on WP**: use DOUBLE trigger for critical actions: `click` on label + `change` on radio. The `runCalc()` function is registered on both.
- **Animated bars with data-w**: `updateBars()` inserts HTML with `width:0` and `data-w="XX%"`, then double `requestAnimationFrame` animates. Transition 1.8s.
- **Pie chart center**: shows only `€` (no number) + `/mese`. Removed "100" because it was misleading.

## Runtime Rules
1. Read `SPEC.md` BEFORE any modification — contains constraints, palette, structure, data flow
2. The output file is ONE only: `codice_testo.html` (quiz + content + JS + CTA)
3. `codice_intro.html` stays EMPTY — don't touch it
4. NEVER use `onclick`, `onchange` or inline handlers
5. Every hidden `<input>` MUST have a `<div>` wrapper
6. Offer cards: "Scopri →" link with URL from `_offerteUrl[sf.nome]` — no hardcoded URL on the wrong supplier
7. Radio `name` must have unique prefixes: `ck-` for quiz, `tk-dn` for donut
8. For `buildAccordion`: ALWAYS sanitize `<style>`/`<script>` before `innerHTML`

## Workflow

### Step 1 — Read SPEC.md
Every time. Don't skip.

### Step 2 — Read codice_testo.html
Read the file in full (in chunks if needed) before proposing changes.

### Step 3 — Identify what changes
- Data change → change only values (prices, names, ratings)
- Layout change → verify that CSS gates and JS don't break
- New section → verify position and that it doesn't interfere with selectors
- Bug fix → identify root cause (autoparagraph? JS crash? CSS specificity? flex-wrap? min-width?)

### Step 4 — Apply changes
Edit tool for surgical modifications, Write only for complete rewrites.

### Step 5 — Pre-delivery validation
Checklist:
- [ ] Accordion: `flex-wrap:nowrap` on `.acc-body`, `min-width:0` on `.rv` and `.acc-offers`
- [ ] `buildAccordion`: `<style>` strips + width constraint on wide cards
- [ ] `buildQuizOffers`: logo present, rating filtered, "Stima mensile" always visible
- [ ] `_fbCosts` hardcoded in fallback (no random multipliers)
- [ ] `.ckq-wh h3` has explicit `color:#fff`
- [ ] Pie chart: center shows `€` without number
- [ ] All radio gates have `<div>` wrapper?
- [ ] CSS classes are prefixed (no generic classes)?
- [ ] JS wrapped in `setTimeout(fn, 300) + try/catch`?
- [ ] `codice_intro.html` is still empty?
- [ ] normalizeOffers() called in fetch callback before buildAccordion
- [ ] `_quizOffersRendered` flag prevents double-render
- [ ] applyTipoFilter() called in runCalc() AND on ck-tipo radio change
- [ ] All new CSS classes use `.tk-ofc` prefix (not generic `.ofc`)
- [ ] `data-partner="true/false"` present on all accordion `<details>`

## Output
- Modified `codice_testo.html`, ready for copy-paste into the Flavor field
- If requested: indicate what to specifically test on the published frontend

## QA Gates
- [ ] Valid HTML (opened/closed tags, correct attributes)
- [ ] Zero inline handlers
- [ ] Accordion: side-by-side layout (rv left, acc-offers right) at ≥580px
- [ ] Quiz result cards: logo + offer name without duplicate rating + price + "Stima mensile" + button
- [ ] Accordion cards: 2 `.tk-ofc` per provider, side by side with review card
- [ ] Bar chart: costs from `_fbCosts`, not from `annual * X` multipliers
- [ ] Canvas pie: center shows only `€` + `/mese`
- [ ] All Sheet `<style>` sanitized before `innerHTML` in buildAccordion
- [ ] Radio `tk-dn-X` change calls `drawPie3dFull(idx)`
- [ ] Bars: triggered ONLY from `runCalc()`, no live listeners on spending/supplier
- [ ] Linguistic gate: `italian-proofreader` executed before publish

---

v1.0 (2026-03-27) — Offerte_DB: new Sheet tab, renderOfferCard() template-based, normalizeOffers() + legacy fallback. applyTipoFilter() JS-only for ck-tipo. Legal disclaimer .ckq-disc. _quizOffersRendered anti-double-render. All cards use .tk-ofc prefix. data-partner/data-tipo attributes.
