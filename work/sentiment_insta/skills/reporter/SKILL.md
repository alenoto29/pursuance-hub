---
name: reporter
description: "Generates pain point summaries, verbatim selections, and creative briefs from analyzed sentiment data. Input: analyzed_comments.csv. Output: 3 files in insights/. Activate after sentiment analysis or when the user says 'generate report', 'creative brief', 'give me insights', 'verbatim'."
---

# Insight Reporter — Creative Briefs for Mutuelle Ads

Aggregates sentiment data and produces three actionable deliverables: pain point summary, verbatim selection, and creative briefs for the ads team.

## Intent

- **Goal:** produce 3 files in `insights/` that a creative team can use directly to create Meta ads, without needing to go back to raw data
- **Optimize for:** actionability — every insight must suggest a concrete creative action
- **Sacrifice:** academic completeness — 5 strong insights are better than 15 generic observations
- **Success:** the creative team reads the briefs and produces ads in <1 hour without additional questions
- **Failure:** generic insights ("sentiment is predominantly negative"), non-representative verbatims, briefs that need reworking

## Gotchas
- **Verbatim cherry-picking**: selecting only the most extreme comments distorts the picture. Verbatims must be representative of the cluster, not outliers.
- **Briefs too abstract**: "leverage the frustration" is not a creative brief. Required: proposed headline, specific angle, target emotion, suggested CTA.
- **Mixed language in reports**: reports in Italian, verbatims in French, ad headlines in French. Don't mix them — separate and clear sections.

## Runtime Rules

1. `analyzed_comments.csv` is the only data source — never invent or interpolate
2. Reports and briefs in **Italian** — verbatims stay in **French**
3. Every claim must have supporting data (volume, %, intensity)
4. Comments in reports are **anonymized** — no usernames
5. Proposed headlines in briefs are in **French** (target ad language)
6. If a topic has < 5 comments, don't include it in top pain points
7. Always sort by frequency × average intensity (not frequency alone)
8. Max 5 creative briefs — force prioritization

## Test Prompt

### Test 1 — Full output
"Generate all reports and briefs."
Verify: `pain_points_summary.md`, `verbatim_selection.csv`, `creative_briefs.md` exist in `insights/`. Each file is complete and consistent with the data.

### Test 2 — Regenerate single brief
"Update the brief for REMBOURSEMENT."
Verify: only the REMBOURSEMENT section in `creative_briefs.md` is updated, the rest stays unchanged.

### Test 3 — Limited data
"Generate report with only 50 analyzed comments."
Verify: report generated with "small sample" warning, top pain points adapted to available volume.

## Input

- **File:** `processed_data/analyzed_comments.csv`
- **Required columns:** `comment_id`, `text_original`, `text_clean`, `post_url`, `source_account`, `sentiment`, `tema`, `sottotema`, `pain_point`, `intensita_emotiva`, `verbatim_notevole`, `usabile_in_ads`
- If file doesn't exist: error "Run sentiment analysis first."
- If columns missing: specific error per column

## Workflow

### Step 1 — Load data and compute metrics

1. Load `analyzed_comments.csv`
2. Compute aggregate metrics:
   - Global sentiment distribution (% and counts)
   - Distribution by topic (% and counts)
   - Average intensity by topic
   - Composite score per topic: `normalized_frequency * 0.6 + normalized_avg_intensity * 0.4`
   - Distribution by account
3. Identify top 10 pain points by composite score (only topics with >= 5 comments)
4. Extract verbatims with `verbatim_notevole: true`
5. Extract comments with `usabile_in_ads: true`

### Step 2 — Pain Points Summary (`insights/pain_points_summary.md`)

Structure:

```markdown
# Pain Points — Mutuelle France | Sentiment Analysis

## Executive Summary
[Max 5 lines: the big picture. How many comments, how many negative, the 3 dominant pain points, the most significant trend]

## Methodology
- Comments analyzed: N
- Instagram posts analyzed: N
- Accounts monitored: [list]
- Sentiment distribution: positive X%, negative Y%, neutral Z%, mixed W%

## Top 10 Pain Points

### 1. [TOPIC] — [Descriptive title]
- **Volume:** X comments (Y% of total negative/mixed)
- **Average intensity:** Z/5
- **Score:** W
- **Recurring subtopics:** [list]
- **Representative verbatims:**
  > "[French quote]"
  > "[French quote]"
- **Insight:** [what this means for the business]

[... repeat for top 10]

## Trends by Account
[Table: account | dominant topic | prevailing sentiment | comments analyzed]

## Weak Signals
[Emerging topics with low volume but high intensity — potential future trends]
```

### Step 3 — Verbatim Selection (`insights/verbatim_selection.csv`)

1. Filter comments with `verbatim_notevole: true`
2. If > 100: take the top 100 by intensity
3. If < 50: lower the threshold and include comments with intensity >= 3

CSV schema:

| Column | Description |
|---------|-------------|
| `text_original` | Original French text |
| `tema` | Coded topic |
| `sottotema` | Specific description |
| `sentiment` | Sentiment classification |
| `intensita_emotiva` | 1-5 |
| `pain_point` | Description in Italian |
| `post_url` | Original post URL |
| `platform` | Instagram |
| `source_account` | Post account |
| `usabile_in_ads` | true/false |

Sorted by `intensita_emotiva` descending, then by `tema`.

### Step 4 — Creative Briefs (`insights/creative_briefs.md`)

For the top 5 pain points (by composite score), generate a creative brief:

```markdown
# Creative Briefs — Meta Ads Mutuelle

> Generated from sentiment analysis on N comments from X Meta posts.
> Every brief is based on real data from French consumers.

---

## Pain Point 1: [TOPIC — title]

**Volume:** X comments (Y% of total negative)
**Average intensity:** Z/5
**Platform:** Instagram

**Key insight:** [What users really want — the frustration beneath the frustration]

**Suggested creative angle:** [How to leverage this pain point empathetically, not aggressively]

**Example ad headline (FR):**
1. "[Headline 1]"
2. "[Headline 2]"
3. "[Headline 3]"

**Reference verbatims:**
> "[French quote 1]"
> "[French quote 2]"
> "[French quote 3]"

**Recommended ad format:** [e.g., Video testimonial, Before/after carousel, Static with verbatim, Interactive story]

**Suggested targeting:** [e.g., 25-45 years, urban, active mutuelle search]

---

[... repeat for top 5]
```

### Step 5 — Final validation

- [ ] `pain_points_summary.md`: every pain point has supporting data, no generic phrases
- [ ] `verbatim_selection.csv`: 50-100 rows, all fields populated, UTF-8 encoding
- [ ] `creative_briefs.md`: 5 complete briefs, French headlines, specific insights
- [ ] No username exposed in any file
- [ ] Number consistency across all 3 files (same counts, same %)

## Output

| File | Format | Description |
|------|---------|-------------|
| `insights/pain_points_summary.md` | Markdown | Executive summary + top 10 pain points with data |
| `insights/verbatim_selection.csv` | CSV UTF-8 | 50-100 selected verbatims, sorted by intensity |
| `insights/creative_briefs.md` | Markdown | 5 creative briefs for Meta ads with FR headlines |

## Failure Modes

| Scenario | Behavior |
|----------|--------------|
| `analyzed_comments.csv` not found | Error: "Run sentiment analysis first" — stop |
| < 50 analyzed comments | Warning "small sample", generate anyway with note |
| No negative/mixed comments | Warning: "No pain points identified", generate report with positive/neutral data only |
| Missing columns | Specific error, stop |
| Topic with < 5 comments | Excluded from top pain points, mentioned in "Weak Signals" |
| `insights/` doesn't exist | Create automatically |

## QA Gates

- Every pain point has: volume, intensity, at least 1 verbatim
- Percentages sum to ~100% (±1% rounding tolerance)
- Verbatims in CSV correspond to real comments in `analyzed_comments.csv`
- Headlines in briefs are grammatically correct French
- No username in any output
