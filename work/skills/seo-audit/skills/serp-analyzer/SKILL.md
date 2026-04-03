---
name: serp-analyzer
description: "Complete SERP analysis for a query: top 10 results, search intent, SERP features (snippet, PAA, AI Overview), entity patterns. Input: query. Output: .tmp/serp_profile.md. Activate with: analyze SERP, SERP analysis, check SERP, what ranks for X."
---

# SERP Analyzer

Takes a query, scrapes the SERP via MCP, produces a structured profile with intent, features, AI Overview, and entity patterns.

## Intent
- Goal: complete SERP profile revealing Google's intent signals and positioning opportunities
- Optimize for: accuracy of collected data (URL, title, position) and intent interpretation
- Sacrifice: deep semantic analysis of content (that's page-analyzer's job)
- Success: gap-finder identifies winning patterns without re-reading the SERP
- Failure: missing data or misclassified intent → misleading recommendations

## Gotchas
- **Localized SERP**: results change by location and language. Always declare where the snapshot comes from (country/language of the tool used).
- **AI Overview not scrapable**: AIO content is often blocked or JS-rendered. If the fetch fails, document and don't invent.
- **Dynamic PAAs**: PAAs change on every refresh. Capture the first visible ones and declare they are not exhaustive.

## Runtime Rules
1. Use Firecrawl MCP for SERP scraping. Fallback: WebSearch.
2. Classify intent as EXACTLY 1 of 4 categories: Informational, Commercial, Transactional, Navigational. If mixed: primary + secondary.
3. For each top 10 result: URL, title tag, meta description, position, result type.
4. PAA: extract ALL visible questions, not just the first 4.
5. AI Overview: if present, full text + cited sources (URL + anchor). If AIO scraping fails: document, proceed.
6. Entity patterns: recurring entities in titles/descriptions (brands, products, prices, dates).
7. Don't retry the query more than 2 times if WebSearch fails. Flag and proceed with partial data.

## Test Prompt

### Test 1 — Commercial query
Input: "Analyze the SERP for 'offerte luce prezzo fisso 2026'"
Expected output: 10 results with URL/title, intent Commercial (or Commercial-Informational), at least 4 PAA, AI Overview check, entity list with energy brands.

### Test 2 — Branded/navigational query
Input: "SERP analysis for 'selectra offerte luce'"
Expected output: intent Navigational/Branded, flag that results are dominated by a single brand.

### Test 3 — Edge case: nonsense query
Input: "Analyze SERP for 'asdkjhasd'"
Expected output: flags empty/anomalous SERP, doesn't invent data.

## Input
- **query** (required): text string (keyword or search phrase)
- **market**: default "it" (Italy)
- **device**: default "mobile"
- If query missing: STOP, ask.

## Workflow

### Step 1 — SERP Scraping
Firecrawl MCP on the query → raw results.
For each result (top 10) extract:
- Position, URL, Title tag, Meta description
- Result type: organic, featured snippet, video, local pack, PAA, sitelinks

### Step 2 — SERP Features Detection
From the SERP identify:
- Featured snippet: type (paragraph, list, table) + content + source URL
- People Also Ask: all questions (minimum 8 if present)
- AI Overview: present? If yes → Step 2b
- Video carousel, Local pack, Sitelinks, Knowledge panel

### Step 2b — AI Overview Analysis (if present)
Firecrawl/WebFetch to extract:
- Full AI Overview text
- Cited sources: URL + anchor for each citation
- Entities mentioned in AIO
If AIO scraping fails: document "AIO SCRAPING FAILED", proceed.

### Step 3 — Intent Classification
Based on:
- Dominant result types (guides/blogs → info, comparators → commercial, product pages → transactional)
- SERP features (PAA → info signal, shopping → transactional)
- Keyword modifiers (best/compare = commercial, how/what = info, buy/activate = transactional)

### Step 4 — Entity & Pattern Extraction
From top 10 titles/descriptions:
- Most cited brands (frequency)
- Mentioned prices (range)
- Dates/years, recurring keywords (top 5 bigrams)
- Title tag patterns (e.g., "X: the best offers [year]")

### Step 5 — Competitor Domain Analysis
For each domain in the top 10:
- How many positions it occupies
- Page types (hub, category, product, blog)
- Present in the default competitor list (`data/competitors.md`)?

### Step 6 — Validation & Output
Verify: at least 7 results extracted, intent classified, AIO check performed.
Write `.tmp/serp_profile.md` following schema in `data/output-schemas.md` section SERP-PROFILE.

## Output
File: `.tmp/serp_profile.md` — full format in `data/output-schemas.md`

## QA Gates
| Gate | Criterion | Threshold |
|------|----------|--------|
| Results | At least 7 top 10 results with URL + title | >= 7 |
| Intent | Primary intent assigned | Mandatory |
| PAA | At least 4 PAA if present in SERP | >= 4 or "none" |
| AIO check | AI Overview verified (even if not present) | Mandatory |
| Zero invention | No URL, title, or data invented | 100% |

---
v0.1 — This skill needs 3-5 real uses before stabilizing. After each use: what worked, what broke, what was ambiguous. Update only with evidence.
