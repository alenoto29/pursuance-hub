---
name: gap-finder
description: "Cross-references output from serp-analyzer, page-analyzer, data-analyzer. Produces final audit: content gaps, entity gaps, structural gaps, winning patterns, keyword opportunities, prioritized actions, structural brief. Activate with: find gaps, gap analysis, produce final audit."
---

# Gap Finder

Cross-references all data collected by other sub-skills and produces THE final deliverable: audit report with gaps, patterns, and actionable brief.

## Intent
- Goal: actionable audit report — WHAT's missing, WHAT to improve, in what ORDER
- Optimize for: actionability (every recommendation says what/where/why) and prioritization
- Sacrifice: encyclopedic completeness (10 precise actions are better than 50 generic ones)
- Success: Alessandro or a content agent uses the report directly without asking for clarification
- Failure: vague recommendations like "improve content" without detail

## Gotchas
- **False gaps**: a topic present in 2 competitors but not in the own page might not be relevant (different competitors, different intent). Verify that the gap is actually a shortcoming, not a choice.
- **Circular recommendations**: "add more content" is not a recommendation — it's a tautology. Every action must specify WHAT to add, WHERE, and WHY it would improve ranking.
- **Insufficient data confused with real gaps**: if a page_profile is missing because scraping failed, don't confuse missing data with SEO gaps.

## Runtime Rules
1. Read ALL available `.tmp/` files before starting. Don't start if at least 1 serp_profile OR at least 1 page_profile is missing.
2. Comparison always: own_page vs competitors. If no explicit "own page": benchmark = competitor median.
3. Content gaps: topics/headings present in 2+ competitors but absent from own page.
4. Entity gaps: entities in 2+ competitors but absent. Highest priority if also in AI Overview.
5. Every recommendation has PRIORITY: P0 (critical, immediately), P1 (important, this week), P2 (nice-to-have).
6. The structural brief must be specific enough for a content agent (exact H-tags, entities, word count).
7. Suggested FAQs: from PAA (serp_profile) + informational keywords with triggers "what/how/when/why/which/how much".
8. Insufficient data for a section → write "INSUFFICIENT DATA: {reason}" instead of speculating.

## Test Prompt

### Test 1 — Complete data
Input: serp_profile + 4 page_profiles (1 own + 3 competitor) + data_report
Expected output: at least 5 content gaps, at least 3 entity gaps, structural brief with suggested H2s, actions with P0/P1/P2.

### Test 2 — Partial data
Input: only serp_profile + page_profile_papernest (no competitors, no data report)
Expected output: useful report based on SERP data, non-analyzable sections flagged, no invented data.

### Test 3 — Edge case: minimal gaps
Input: own page very similar to competitors
Expected output: flags "minimal gaps", shifts focus to CWV, schema, AIO optimization, long-tail keywords.

## Input
Required (at least 1 of each):
- `.tmp/serp_profile.md` (from serp-analyzer)
- `.tmp/page_profile_*.md` (at least 1, from page-analyzer)

Optional:
- `.tmp/data_report.md` (from data-analyzer)
- `.tmp/page_profile_own.md` (if present = page to improve)

If no files: STOP, indicate required inputs.

## Workflow

### Step 1 — Input Loading
Read all `.tmp/` files. Inventory: N page profiles, SERP: yes/no, data report: yes/no.
Identify which page profile is "own" (if label contains "own" or "papernest").
If both serp_profile AND page_profiles are missing: STOP.

### Step 2 — Benchmark Construction
If own page present:
- own = page_profile with own/papernest label
- competitors = all other page_profiles
If no own page: benchmark = competitor metric medians.
Calculate aggregate competitor metrics: average word count, average N H2s, unique entities (union), schema types, average CWVs.

### Step 3 — Content Gap Analysis
Compare own vs competitors on:
- Topic coverage: competitor headings not covered by own
- Word count: if own < competitor average x 0.7 → significant gap
- Content elements: tables, lists, FAQs, videos present in competitors but not in own
- Content depth: sections with H3 in competitors but not in own

### Step 4 — Entity Gap Analysis
a) Union of entities from all competitor page_profiles
b) Intersection with AI Overview entities (from serp_profile)
c) Difference with own page entities
d) Sort by frequency across competitors
e) Separately flag: "entities in AI Overview absent from your page" → highest priority

### Step 5 — Structural Gap Analysis
a) Schema markup: types used by competitors but not by own
b) H-tags: own anomalies vs clean competitor structure
c) CWV: own vs competitors. POOR where competitors have GOOD → critical gap
d) Link profile: internal/external ratio, anchor diversity
e) Meta tags: title/description length, keyword in title

### Step 6 — Winning Patterns
From serp_profile:
a) Top 3 title tag patterns
b) Top 3 content structure patterns
c) Content cited in AI Overview (tables, FAQs, definitions)
d) PAA → FAQs to integrate

### Step 7 — Keyword Opportunities (if data_report)
a) Top 5 quick wins → link to specific content gaps
b) Low CTR → suggest meta rewrite based on winning patterns
c) Ahrefs content gap → keywords where competitors rank and we don't
d) Cannibalization → suggest consolidation or differentiation

### Step 8 — Prioritized Actions
For each gap, formulate an action:
- **WHAT**: precise description (e.g., "Add H2 'Fixed price offer comparison' with comparative table")
- **WHERE**: page section
- **WHY**: supporting data (e.g., "3/5 competitors have this section")
- **IMPACT**: high/medium/low with reasoning
- **PRIORITY**: P0/P1/P2
Sort by priority, then impact.

### Step 9 — Structural Brief
Implementable synthesis:
- Suggested H-tag architecture (H1 + H2 + main H3s)
- Entity list to integrate (with usage context)
- Target word count (competitor benchmark + 20%)
- Schema markup to add
- Priority CWV fixes
- Suggested FAQs (from uncovered PAA)
- Internal linking suggestions (links to/from the page)

### Step 10 — Validation & Output
Verify: all .tmp/ used, at least 3 content gaps, every action has WHAT/WHERE/WHY/PRIORITY.
Write `output/audit_YYYYMMDD_{slug}.md` following schema in `data/output-schemas.md` section AUDIT-REPORT.

## Output
File: `output/audit_YYYYMMDD_{slug}.md` — full format in `data/output-schemas.md`

## QA Gates
| Gate | Criterion | Threshold |
|------|----------|--------|
| Input coverage | All available .tmp/ read and used | 100% |
| Content gaps | At least 3 specific (if sufficient data) | >= 3 |
| Actions | Every action has WHAT + WHERE + WHY + PRIORITY | 100% |
| Brief | H-tags + entity list + word count target present | Mandatory |
| Zero speculation | Every claim supported by .tmp/ data | 100% |
| Data coverage | Section 9 documents what was analyzed and what wasn't | Mandatory |

---
v0.1 — This skill needs 3-5 real uses before stabilizing. After each use: what worked, what broke, what was ambiguous. Update only with evidence.
