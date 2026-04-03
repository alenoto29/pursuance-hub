# XY Pre-Publication Audit

Pre-publication SEO audit for X-or-Y pages, calibrated on the March 2026 Google Core Update. Analyzes keywords, content quality, Information Gain, E-E-A-T, humanization and produces a publish-ready verdict with actionable fixes.

## Intent

- **Goal**: validate that an X-or-Y page (INTRO + TESTO) is ready for publication on papernest.it, optimized for the March 2026 core update
- **Optimize for**: post-core-update ranking (Information Gain + E-E-A-T + human voice) > execution speed
- **Sacrifice**: academic perfection — the goal is a page that ranks, not a paper
- **Success**: published page entering top 10 within 30 days, no AI-filtered content signal
- **Failure**: page ignored by Google, filtered as AI-content, or penalized for thin content / template pattern

## Gotchas

1. **Template trap**: the 8 X-or-Y pages share the same structure. Google filters content with repetitive patterns and swapped names. Each page MUST have at least 3 unique elements not derivable from the others (specific data, editorial angle, differentiating insight).
2. **Generic pros/cons**: phrases like "good balance of price/convenience" without numbers or sources = zero Information Gain. Each pro/con bullet must have a verifiable fact or specific data point.
3. **Estimated prices**: the offer cards show "Editorial monthly estimate". If prices are not updated to the current month or lack a source (ARERA, supplier website), E-E-A-T penalization.
4. **Reviews from nowhere**: the carousel uses reviews from `reviews.json`. If links are broken or reviews are too old (>12 months), the freshness signal drops.
5. **Unintentional keyword stuffing**: bold text (`<strong>`) can create over-optimization if the target keyword appears too often. Check keyword density < 2.5%.
6. **INTRO disconnected from TESTO**: the INTRO (radar chart + methodology + CTA) and TESTO (editorial content) are two separate blocks in WP. Tone and keywords must be consistent between the two.
7. **Surface-level humanization**: adding "in our experience" without details = worse than not adding it. Humanization must bring first-hand data or specific verifiable observations.
8. **CTA compliance**: the `$IT_*$` placeholders MUST NOT be touched. The CTA info-text must correctly declare the non-partnership with suppliers.

## Runtime Rules

1. ALWAYS read the files in the page folder (`exports/` for GSC/Ahrefs, HTML for INTRO and TESTO) BEFORE any analysis
2. Every finding must have severity (`CRITICAL` / `WARNING` / `INFO`) + suggested fix with concrete text
3. The final score is a weighted average: Keyword (20%) + Content Quality (25%) + Information Gain (25%) + E-E-A-T (15%) + Humanization (15%)
4. The verdict is binary: `READY` (score >= 80/100) or `NOT READY` (< 80) — with list of blocking fixes
5. CRITICAL fixes are blocking: if there is even 1, the verdict is `NOT READY` regardless of the score
6. DO NOT rewrite content during the audit — the audit produces only the report. Rewriting is a separate step
7. Validate review links (don't open them, but check that URLs are well-formed and the source matches the badge)
8. If GSC/Ahrefs exports are not in the `exports/` folder, ask Alessandro to upload them and STOP

## Available Sub-skills

This skill can invoke:
- **ppn-design-system** (`personal/skills/ppn-design-system/SKILL.md`) — to validate HTML/CSS compliance with CAT Design System
- **italian-proofreader** (`work/landing-risparmio/skills/italian-proofreader/`) — for Italian quality check (if it exists)
- **seo-audit/page-analyzer** (`work/skills/seo-audit/page-analyzer/SKILL.md`) — for technical on-page analysis

## Input

For each page to audit, in the page folder (e.g., `work/x or Y/enel-o-edison/`):

| File | Required | Description |
|------|----------|-------------|
| `*_INTRO.html` or INTRO section in RTF | Yes | INTRO block with radar, methodology, CTA |
| `*_TESTO.html` | Yes | TESTO block with editorial content + carousel |
| `exports/gsc_queries.csv` | Yes | GSC export: query, click, impressions, CTR, position |
| `exports/ahrefs_keywords.csv` | Yes | Ahrefs export: keyword, volume, KD, CPC, SERP features |
| `exports/ahrefs_organic.csv` | No | Page organic traffic (if already indexed) |
| `exports/ahrefs_content_gap.csv` | No | Competitor keywords the page doesn't cover |

### How to export data

**GSC** (Google Search Console):
1. Go to Performance > Search Results
2. Filter by page: exact URL of the X-or-Y page
3. Period: last 3 months (or since creation if more recent)
4. Export as CSV → rename to `gsc_queries.csv`

**Ahrefs**:
1. Site Explorer > enter the page URL
2. Organic Keywords > Export CSV → rename to `ahrefs_keywords.csv`
3. (Optional) Content Gap > enter 3-5 competitor URLs > Export → `ahrefs_content_gap.csv`

## Workflow

### Step 1 — Keyword Mapping

1. Read `exports/gsc_queries.csv` and `exports/ahrefs_keywords.csv`
2. Identify:
   - **Primary keyword**: the query with the most volume/impressions (e.g., "enel o edison")
   - **Secondary keywords**: top 10 by volume (e.g., "enel o edison opinioni", "meglio enel o edison")
   - **Long-tail opportunities**: keywords with high impressions but CTR < 3% (title/snippet optimization opportunity)
   - **Content gap**: competitor keywords not covered (if `ahrefs_content_gap.csv` available)
3. Map each keyword to a specific page section (H2/H3)
4. Flag important keywords with no coverage in the current content

**Step output**: keyword → section → status table (covered / partial / missing)

### Step 2 — Content Quality Audit

Analyze INTRO + TESTO against these criteria:

**Structure**:
- [ ] Correct heading hierarchy (H2 > H3, no skips)
- [ ] Every H2 has substantial content (not just a table or a component)
- [ ] Implicit table of contents: titles allow understanding the content without reading the body

**Specificity**:
- [ ] Offer prices updated (verify date and source)
- [ ] Pros/cons with verifiable facts (not generic opinions)
- [ ] Concrete numbers: €/kWh, €/Smc, fixed costs, contract duration
- [ ] Relevant and working internal links

**Completeness relative to search intent**:
- [ ] The page answers the main question ("is X or Y better?") within the first 200 words
- [ ] Coverage of all expected aspects: offers, prices, customer service, reviews, how to choose
- [ ] Presence of a "verdict" or decision framework (not just data side by side)

### Step 3 — Information Gain Audit (Core Update 2026)

This is the most important post-core-update check. For each main section:

1. **Search in SERP** (via web search) the top 3-5 pages for the primary keyword
2. **Identify what competitors offer** for the same query
3. **Evaluate** what our page adds that is unique:
   - Proprietary data (radar chart with original scoring)? → OK
   - Real reviews with verifiable links? → OK
   - Decision framework specific to user scenario? → Verify
   - Original ARERA/Portale Offerte data? → Verify
   - Specific metrics not found elsewhere? → Verify
4. **Flag** sections at risk of zero Information Gain (content that rewrites competitors without adding anything)

**X-or-Y specific criteria**:
- The radar chart is Information Gain if the scoring method is documented and not replicable → CHECK methodology accordion
- Reviews are Information Gain if curated from diverse sources (YouTube, Reddit, Facebook) and not present on competitors → CHECK source diversity
- The expert card is Information Gain if the expert's name is real and linked to a verifiable profile → CHECK author box

### Step 4 — E-E-A-T Audit

**Experience**:
- [ ] The expert card has a real name, photo, title, link to author page
- [ ] The link to the author page (`/redazione/nome-cognome/`) works
- [ ] There is at least one specific first-hand observation (not a generic "in our experience")
- [ ] The methodology is documented and transparent (accordion open)

**Expertise**:
- [ ] The author has credentials relevant to energy/finance
- [ ] Cited data has sources (ARERA, Altroconsumo, Trustpilot)
- [ ] Legal disclaimers are present and correct

**Authority**:
- [ ] Internal links to in-depth papernest.it guides
- [ ] Citation of institutional sources (Portale Offerte ARERA, AGCM)
- [ ] No unsupported claims in YMYL areas (prices, savings, value)

**Trust**:
- [ ] CTA compliance: non-partnership declaration present
- [ ] Prices with "editorial estimate" note (not presented as official)
- [ ] Last update date visible (`$IT_today_date$` in template)
- [ ] Links to original review sources working

### Step 5 — Humanization Audit

Verify that the content does not present typical AI-generated content patterns:

**AI red flags**:
- [ ] Overly symmetrical sentences between the two suppliers (same structure, different words)
- [ ] Excessive hedging ("could", "generally", "tends to" repeated)
- [ ] Generic transitions ("let's now move to", "let's therefore look at", "it's important to note that")
- [ ] Lists with bullets all of the same length and structure
- [ ] Absence of editorial opinion (everything neutral, never taking a stance)

**Positive human signals** (verify they are present):
- [ ] At least 1 sentence with a clear editorial opinion (e.g., "in this case Enel has a clear advantage")
- [ ] Natural variation in paragraph length
- [ ] Specific time references ("as of April 2026", "after the latest ARERA update")
- [ ] Appropriate Italian colloquial connectives (not "furthermore" and "therefore" repeated)
- [ ] At least 1 detail that only someone with industry experience would know

**If humanization is insufficient** (score < 70 on this dimension):
- Produce a list of specific interventions with suggested text
- Flag sentences to rewrite with the reason
- Suggest points where first-hand editorial observations should be inserted

### Step 6 — Technical Micro-Audit

Quick HTML checks (not a full technical audit):
- [ ] Heading hierarchy: one main H2, H3 for subsections
- [ ] Alt text on images/SVG (aria-label on radar charts)
- [ ] No inline CSS/JS that breaks on WP (verify `setTimeout` wrap)
- [ ] All `$IT_*$` placeholders intact
- [ ] Responsive: `@768px` media queries present for all components
- [ ] `rel="noopener noreferrer"` on all external links

## Output

### Audit Report (markdown file)

```
# Pre-Publication Audit: [Page Name]
Date: YYYY-MM-DD
Target URL: papernest.it/luce-gas/compara/[slug]/

## Verdict: READY / NOT READY
Score: XX/100
- Keyword: XX/100
- Content Quality: XX/100
- Information Gain: XX/100
- E-E-A-T: XX/100
- Humanization: XX/100

## Blocking Fixes (CRITICAL)
1. [Description] → [Suggested fix with concrete text]

## Recommended Improvements (WARNING)
1. [Description] → [Suggested fix]

## Notes (INFO)
1. [Observation]

## Keyword Coverage
| Keyword | Volume | Section | Status |
|---------|--------|---------|--------|
| ... | ... | ... | ... |

## Information Gain Assessment
[What the page adds vs competitors, what's missing]

## Humanization Interventions
[List of sentences to rewrite with reason and suggested text, if needed]
```

Save the report as `AUDIT_REPORT.md` in the page folder.

## QA Gates

- [ ] GSC and Ahrefs exports read and analyzed (not skipped)
- [ ] Every finding has severity + concrete fix (not generic)
- [ ] Information Gain evaluated against real competitors (not hypothetical)
- [ ] Humanization check performed on INTRO and TESTO separately
- [ ] Score calculated with correct weights (not by eye)
- [ ] Verdict consistent: CRITICAL present → NOT READY, regardless of score
- [ ] No `$IT_*$` placeholder modified or removed
- [ ] Report saved as `AUDIT_REPORT.md` in the page folder
