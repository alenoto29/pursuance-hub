---
name: content-revamp
description: "Full pipeline: validated SEO brief + existing HTML -> optimized WordPress Gutenberg-ready HTML. Trigger: 'revamp', 'migration', 'optimize page', 'content from brief'"
---

# Content Revamp

## Intent

- **Goal**: Transform a validated SEO brief into WordPress Gutenberg-ready HTML, optimized for ranking
- **Optimize for**: Keyword coverage, readability, UX, Design System CAT conformity
- **Sacrifice**: Production speed (slow and correct is better than fast and needs redoing)
- **Success**: HTML copy-pasted into WP without manual changes, page indexed with target keywords in top 10
- **Failure**: HTML requiring manual rework, missing keywords, headings not matching the brief

## Gotchas

- **Invented headings**: The agent tends to add H2/H3 not in the brief. FORBIDDEN — follow the brief structure to the letter
- **Keyword stuffing**: Repeating the main keyword 15 times doesn't help. Density 1-2%, natural variations
- **Wrong WP blocks**: Forgetting `<!-- wp:paragraph -->` comments renders content as a single block in Gutenberg
- **Generic links**: "Click here" or "learn more" as anchor text = zero SEO value. Descriptive keyword anchors
- **FAQ without schema**: FAQs must have `<details><summary>` markup for schema, not simple H3 + paragraph
- **Design System ignored**: If the output uses off-spec colors or fonts, it needs redoing. Read ppn-design-system FIRST
- **Forgotten meta tags**: Title and meta description are part of the output, not a "nice to have"
- **Translated content**: If the source is in English, don't translate literally. Rewrite in natural Italian for the IT market

## Runtime Rules

1. **Read the complete brief** before writing anything — don't start from the first section
2. **Follow the brief's heading structure** to the letter — don't invent, don't reorder, don't skip
3. **Activate ppn-design-system** as pre-step for any HTML/CSS output
4. **Every H2/H3 must contain** its assigned keyword from the brief (naturally, not forced)
5. **Internal links**: min 3, descriptive anchor text with keywords, contextual to the paragraph
6. **FAQ**: `<details><summary>` format with schema markup, 40-80 word answers
7. **Mandatory meta tags**: title (max 65 chars, main KW front-loaded), meta description (max 145 chars)
8. **Final review**: run italian-proofreader before declaring output complete

## Test Prompt

**Test 1 — Standard revamp**
Input: Brief with main KW "enel numero verde", 4 H2s, 2 H3s, 3 secondary KWs
Expected output: HTML with all brief headings, main KW in H1 and first paragraph, distributed secondary KWs, 3+ internal links, FAQ section, meta tags

**Test 2 — Migration with existing HTML**
Input: Brief + current page HTML from another site
Expected output: Reworked content (not copied), structure from brief (not original page), optimized keywords, WP-ready HTML

**Test 3 — Brief with callout and FAQ**
Input: Brief with `<callout>` and `FAQ` in structure
Expected output: Callout rendered as highlighted block with `.ppn-callout` class, FAQ with `<details><summary>`, no extra headings not in the brief

## Input

**Required:**
- Compiled SEO brief (Brief.xlsx format or equivalent)
  - Main Keyword + volume
  - Secondary KWs (SERP, Explorer, Provider, Competitor)
  - User Intent
  - Validated heading structure (H1, H2, H3, callout, FAQ)
  - PAA (People Also Ask)

**Optional:**
- Current page source HTML (if revamp/migration)
- GSC export (query, CTR, position)
- Ahrefs export (keyword, volume, difficulty)

**Error if missing:** Brief without heading structure = STOP, request completion

## Workflow

### Step 1 — Brief Analysis
1. Read complete brief: main KW, secondary KW, user intent, H1-H3 structure, PAA
2. Identify: page type (revamp vs migration vs new), snippet target, micro-moments
3. Create keyword → heading map (each heading has its assigned keyword)

### Step 2 — Existing Page Analysis (if present)
1. Parse current HTML: heading structure, word count, current keyword density
2. Identify: what to keep (still-valid content), what to remove, what to add
3. Note: DO NOT copy content from original — rewrite following the brief

### Step 3 — Design System Pre-step
1. Read `skills/ppn-design-system/SKILL.md`
2. Read `design-system/design_tokens.css` for CSS tokens
3. Confirm: colors, fonts, spacing, available WP components

### Step 4 — Content Generation
For each brief section (in order):
1. Write content following assigned heading and keyword
2. Integrate secondary KWs naturally (variations, synonyms, related entities)
3. Use correct WP blocks: `<!-- wp:heading -->`, `<!-- wp:paragraph -->`
4. Callout: `<div class="ppn-callout">...</div>`
5. FAQ: `<details><summary>Question?</summary><p>Answer</p></details>`
6. Internal links: distributed in paragraphs, keyword anchors

### Step 5 — SEO Optimization
1. **Title tag**: max 65 chars, main KW in first words
2. **Meta description**: max 145 chars, includes main KW + call-to-action
3. **Keyword density check**: main 1-2%, secondary 0.5-1%
4. **Heading hierarchy**: unique H1, H2 for sections, H3 for subsections — no skips
5. **Internal linking**: min 3, descriptive anchors, relevant papernest.it pages
6. **Semantic entities**: topic-related terms (e.g., for "numero verde" -> "assistenza clienti", "servizio clienti", "contatto telefonico")

### Step 6 — Linguistic Review
1. Run `skills/italian-proofreader/SKILL.md` on output
2. Fix all errors found

### Step 7 — Final QA
1. Verify complete checklist (see QA Gates)
2. Produce final output

## Output

Two HTML files:
- **`codice_intro.html`** — H1 + introductory paragraph (WP intro block)
- **`codice_testo.html`** — Full body: headings, paragraphs, FAQ, callout, CTA, internal links

Suggested meta tags (at the top of output or as comment):
- Title tag
- Meta description

Compiled SEO checklist (inline as HTML comment or separate note)

## QA Gates

| # | Check | Pass/Fail |
|---|-------|-----------|
| 1 | Unique H1 with main keyword | Main KW present in H1 |
| 2 | All brief headings present | No H2/H3 missing or added |
| 3 | Keyword density | Main 1-2%, secondary 0.5-1% |
| 4 | Internal links | Min 3, descriptive anchors |
| 5 | FAQ with schema markup | `<details><summary>` present |
| 6 | Title tag | Max 65 chars, main KW front-loaded |
| 7 | Meta description | Max 145 chars, CTA + main KW |
| 8 | Gutenberg-valid HTML | Correct WP comments, no unsupported tags |
| 9 | Design System CAT | Colors, fonts, spacing from spec |
| 10 | Italian-proofreader run | Zero linguistic errors |
