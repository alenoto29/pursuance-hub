---
name: data-analyzer
description: "Analyzes GSC and Ahrefs exports (CSV) for quick wins, low CTR, cannibalization, content gap, trends. Input: CSV in data/gsc/ and/or data/ahrefs/. Output: .tmp/data_report.md. Activate with: analyze GSC, analyze keywords, quick wins, check cannibalization, content gap."
---

# Data Analyzer

Takes CSV exports (GSC and/or Ahrefs), analyzes them, and merges if both available. Produces an opportunity report sorted by impact.

## Intent
- Goal: transform raw CSV data into actionable opportunities sorted by impact
- Optimize for: rapid identification of highest ROI actions (quick wins)
- Sacrifice: deep historical analysis (we work with single exports, not time series)
- Success: the top 5 opportunities are directly implementable (specific query + action)
- Failure: generic opportunities like "improve content" without precise guidance

## Gotchas
- **GSC date range not declared**: the GSC export doesn't include the date range — always ask the user or infer from filename. Without it, data is useless for comparisons.
- **Cannibalization false positives**: two pages ranking for the same query isn't always cannibalization — they may target different intents. Verify the pages before flagging.
- **CPC as value proxy**: high CPC doesn't always = valuable keyword for organic content. Useful for prioritizing, not for deciding.

## Runtime Rules
1. Supports 3 CSV sources (at least 1 required):
   - `data/gsc/Queries.csv` — columns: Query, Clicks, Impressions, CTR, Position
   - `data/gsc/Pages.csv` — columns: Page, Clicks, Impressions, CTR, Position
   - `data/ahrefs/keywords.csv` — columns: Keyword, Volume, KD, CPC, Position
   - `data/ahrefs/content_gap.csv` — columns: Keyword, Volume, KD + competitor positions
2. If columns missing: STOP, indicate expected format with example.
3. If both sources (GSC + Ahrefs): merge by keyword — unify, combine GSC metrics (clicks/impressions) + Ahrefs (volume/KD/CPC).
4. GSC quick wins: position 5-15 AND impressions > dataset median.
5. Low CTR: compare against expected curve (pos 1: >25%, pos 2: >15%, pos 3: >10%, pos 4-5: >5%, pos 6-10: >2%). Anomaly = actual CTR < expected x 0.5.
6. Don't make assumptions without benchmarks. Use specified thresholds.

## Test Prompt

### Test 1 — GSC only
Input: "Analyze the GSC export in data/gsc/Queries.csv"
Expected output: top 10 quick wins, at least 3 low CTR anomalies, cannibalization section (if Pages.csv present).

### Test 2 — GSC + Ahrefs
Input: "Analyze GSC and Ahrefs together"
Expected output: report with GSC sections + Ahrefs content gap. Keywords merged where present in both.

### Test 3 — Edge case: empty CSV
Input: "Analyze GSC" but file has only header
Expected output: "Empty CSV or no useful data", no analysis on nonexistent data.

## Input
Required (at least 1):
- `data/gsc/Queries.csv`
- `data/ahrefs/keywords.csv`

Optional:
- `data/gsc/Pages.csv` (for cannibalization)
- `data/ahrefs/content_gap.csv` (for keyword gap)
- Focus filter: position range or custom impressions threshold

If no file found: STOP, instruct on where to put files and expected column format.

## Workflow

### Step 1 — CSV Discovery & Validation
Search for files in `data/gsc/` and `data/ahrefs/`.
For each file found: verify columns, count rows.
If no file: STOP with specific message.
If columns missing: STOP with expected format.

### Step 2 — Dataset Overview
For GSC: total clicks, total impressions, weighted average CTR, average position.
For Ahrefs: total keywords, total volume, average KD.
Position distribution: how many queries in pos 1-3, 4-10, 11-20, 21-50, 50+.

### Step 3 — Keyword Merge (if both sources)
For each keyword present in both:
- Unify record: GSC metrics (clicks, impressions, CTR, GSC pos) + Ahrefs (volume, KD, CPC, Ahrefs pos)
Keywords only in GSC or only in Ahrefs: keep separate with source flag.

### Step 4 — Quick Wins (from GSC)
Filter: pos 5-15, impressions > median.
For each quick win: query, position, impressions, current clicks, current CTR, expected CTR, potential clicks if +3 positions, click delta.
Sort by impressions DESC.

### Step 5 — Low CTR Anomalies
For each query: actual CTR vs expected for position.
Filter: actual CTR < expected x 0.5. Sort by impressions DESC.

### Step 6 — Cannibalization (if Pages.csv)
Cross-reference Queries with Pages. Identify queries with 2+ different URLs.
Severity: HIGH (both pos 1-20 with distributed clicks), MEDIUM (one dominates), LOW (marginal).

### Step 7 — Content Gap (if Ahrefs content_gap.csv)
Keywords where competitors rank and we don't (or we're pos 50+).
Sort by: volume DESC, then KD ASC (easy opportunities first).

### Step 8 — Top Opportunities
Synthesize the 5 best cross-source opportunities.
For each: keyword, reasoning, suggested action, estimated impact.

### Step 9 — Validation & Output
Verify: at least 3 quick wins (if dataset >50 rows), CTR curve applied.
Write `.tmp/data_report.md` following schema in `data/output-schemas.md` section DATA-REPORT.

## Output
File: `.tmp/data_report.md` — full format in `data/output-schemas.md`

## QA Gates
| Gate | Criterion | Threshold |
|------|----------|--------|
| CSV parsed | Files read and columns validated | Mandatory |
| Quick wins | At least 3 identified (if dataset >50 rows) | >= 3 |
| CTR benchmark | CTR curve applied correctly | Mandatory |
| Zero invention | All data from CSV, estimates declared | 100% |
| Top opportunity | Top 5 opportunities with reasoning | Mandatory |

---
v0.1 — This skill needs 3-5 real uses before stabilizing. After each use: what worked, what broke, what was ambiguous. Update only with evidence.
