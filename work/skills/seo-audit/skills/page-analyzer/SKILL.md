---
name: page-analyzer
description: "Structural and SEO analysis of a single web page. Scraping via Firecrawl, H-tags, content, entities, schema, links, CWV via PageSpeed API. Input: URL. Output: .tmp/page_profile_{label}.md. Called N times by orchestrator. Activate with: analyze page, page analysis, check URL."
---

# Page Analyzer

Takes a URL, scrapes it via MCP, extracts complete structure (H-tags, entities, schema, links, CWV). One skill, N pages.

## Intent
- Goal: complete profile of a landing page revealing structure, strengths, and weaknesses
- Optimize for: data extraction completeness (no relevant element missing)
- Sacrifice: strategic interpretation (that's gap-finder's job)
- Success: gap-finder has all data for cross-referencing without re-reading the page
- Failure: gap-finder has to request re-analysis for missing data

## Gotchas
- **Firecrawl returns partial HTML**: pages with lazy loading or infinite scroll have truncated content. Verify that word count is realistic (>200 words for a landing page).
- **CWV API with no results**: PageSpeed Insights can return empty data for new pages or those with low traffic. Report "CWV not available" instead of inventing metrics.
- **H1 in template, not in content**: some CMSs put the H1 in the template (brand name). Distinguish between the page's semantic H1 and the layout H1.

## Runtime Rules
1. Firecrawl MCP for scraping. If it fails (403, timeout): WebFetch as fallback. If that also fails: write page_profile with status SCRAPE_FAILED, STOP.
2. CWV: WebFetch on PageSpeed Insights API (`https://www.googleapis.com/pagespeedonline/v5/runPagespeed?url={URL}&strategy=mobile`). Extract LCP, INP, CLS. Free, no key.
3. H-tags: extract ALL headings H1-H6, exact text, hierarchy. Flag: multiple H1s, level skips (H2→H4), missing H1, heading >70 chars.
4. Schema markup: look for all `<script type="application/ld+json">`, classify @type. Also OG tags and Twitter Card.
5. Word count: words in body text, excluding nav/footer/sidebar. Use Firecrawl markdown output for cleaning.
6. Links: internal (same domain) vs external. Total + unique counts. Top 5 anchor texts.
7. Energy vertical entities: supplier brands, prices (€/kWh, €/Smc, €/year), dates, locations. Patterns from `04_content_analyzer.py`.
8. Page behind paywall/login/infinite scroll: flag the limitation, proceed with available data.

## Test Prompt

### Test 1 — Competitor page
Input: "Analyze https://selectra.net/energia/confronto/offerte-luce"
Expected output: H-tag tree, word count, schema markup, CWV scores, internal/external links, energy entities.

### Test 2 — Own page
Input: "Analyze https://www.papernest.it/luce-gas/fornitori-energia-elettrica/eni-plenitude/offerte/fixa-time/"
Expected output: same criteria as Test 1. No different treatment.

### Test 3 — Edge case: nonexistent URL
Input: "Analyze https://example.com/pagina-inesistente"
Expected output: page profile with status SCRAPE_FAILED, documented error, no invented content.

## Input
- **url** (required): full page URL
- **label** (optional): label for output file (default: domain extracted from URL)
- **skip_cwv** (optional): true/false (default false)
- If URL missing: STOP, ask.
- If malformed URL: STOP, indicate expected format.

## Workflow

### Step 1 — Page Scraping
Firecrawl(url) → HTML content + markdown.
If error: WebFetch(url). If error: write profile with status SCRAPE_FAILED, STOP.

### Step 2 — H-tag Architecture
From HTML extract every heading H1-H6: level, exact text, order.
Build hierarchical tree. Flag anomalies:
- Multiple H1s, level skips, missing H1, heading >70 chars

### Step 3 — Content Analysis
From markdown/clean text:
- Word count (excluding boilerplate)
- Count: paragraphs, bullet lists, tables, images, video embeds
- First 200 chars of body text (editorial angle)

### Step 4 — Entity Extraction
From body text identify:
- Energy brands (Italian suppliers)
- Mentioned products/offers
- Prices with currency and units (€/kWh, €/Smc, €/year)
- Dates and time periods
- Geographic locations

### Step 5 — Schema Markup
From HTML look for:
- `<script type="application/ld+json">` → parse, extract @type
- Open Graph tags (og:title, og:description, og:type)
- Twitter Card tags
Classify: which types present, which missing for this page type.

### Step 6 — Link Analysis
- Internal links: unique count + top 5 anchor texts
- External links: unique count + top 5 domains
- CTAs: buttons, links with CTA classes, form actions

### Step 7 — Core Web Vitals
WebFetch on PageSpeed Insights API (if skip_cwv != true).
From JSON extract:
- LCP: ms value + rating (GOOD <2500, NEEDS_IMPROVEMENT <4000, POOR)
- INP: ms value + rating (GOOD <200, NEEDS_IMPROVEMENT <500, POOR)
- CLS: value + rating (GOOD <0.1, NEEDS_IMPROVEMENT <0.25, POOR)
- Performance score (0-100)
If API doesn't respond: "CWV NOT AVAILABLE", proceed.

### Step 8 — Meta Tags
- Title tag (text + character length)
- Meta description (text + character length)
- Canonical URL, Robots meta, Hreflang

### Step 9 — Validation & Output
Verify: scrape OK, H-tags extracted, word count present, CWV attempted.
Write `.tmp/page_profile_{label}.md` following schema in `data/output-schemas.md` section PAGE-PROFILE.

## Output
File: `.tmp/page_profile_{label}.md` — full format in `data/output-schemas.md`

## QA Gates
| Gate | Criterion | Threshold |
|------|----------|--------|
| Scrape | Page scraped with non-empty content | Mandatory (or documented FAILED) |
| H-tags | At least H1 + H2 extracted | Mandatory |
| Word count | Numeric value present | Mandatory |
| CWV | PageSpeed API called | Mandatory (or documented error) |
| Zero invention | No heading, price, or data invented | 100% |

---
v0.1 — This skill needs 3-5 real uses before stabilizing. After each use: what worked, what broke, what was ambiguous. Update only with evidence.
