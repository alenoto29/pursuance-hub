---
name: seo-audit
description: "SEO audit orchestrator for energy landing pages. Single entry point: 'audit of X'. 3 input modes (query, URL, CSV). Coordinates serp-analyzer, page-analyzer, data-analyzer, gap-finder. Output: audit report with gaps and prioritized actions. Activate with: SEO audit, SEO analysis, SEO check, compare competitors."
---

# SEO Audit

Single entry point for SEO audits. Classifies input, orchestrates sub-skills, produces the final audit.

## Intent
- Goal: actionable SEO audit in <15 minutes of agent work, starting from any input type
- Optimize for: analysis completeness (no blind spots) and recommendation actionability
- Sacrifice: depth on individual technical aspects (this is a landing page audit, not a full-site audit)
- Success: gap-finder output is directly usable by a content agent or Alessandro without reworking
- Failure: Alessandro has to do additional manual analysis to fill gaps

## Gotchas
- **Sub-skill silently fails**: page-analyzer can return an empty file without explicit error. ALWAYS validate that every `.tmp/` has content before passing to gap-finder.
- **Stale default competitors**: `data/competitors.md` may contain obsolete URLs. If a competitor returns 404/redirect, log and proceed with the others.
- **SERP volatility**: the SERP for the same query changes between sessions. If the audit is for historical comparison, declare the snapshot date/time.
- **Mode C too shallow**: with CSV only, qualitative page context is missing. Always suggest adding at least 1 URL (Combo Mode).

## Runtime Rules
1. Classify input into mode (Query / URL / Data CSV / Combo) BEFORE activating sub-skills.
2. Ambiguous input → ask for clarification, don't guess.
3. Each sub-skill writes to `.tmp/` with fixed naming. Don't run gap-finder until all inputs are processed.
4. Sub-skill fails → flag and proceed with partial data. Never invent.
5. Human-in-the-loop: show execution plan BEFORE launching (query, competitors, N pages).
6. Competitors: read `data/competitors.md`. If user specifies others: use those.
7. Parallelize: page-analyzer can be called in parallel for independent URLs.
8. Final Reflection Gate: verify gap-finder output before delivering.

## Test Prompt

### Test 1 — Mode A (Query)
Input: "Audit of 'migliori offerte luce prezzo fisso 2026'"
Expected: serp-analyzer + page-analyzer on top competitors + gap-finder. Output with SERP profile + at least 3 page profiles.

### Test 2 — Mode B (URL)
Input: "Audit of https://www.papernest.it/luce-gas/fornitori-energia-elettrica/eni-plenitude/offerte/fixa-time/"
Expected: page-analyzer(own) → extract keywords → serp-analyzer → page-analyzer(competitors) → gap-finder. Doesn't ask for query.

### Test 3 — Edge case: empty input
Input: "Audit"
Expected: asks for clarification on what to audit, doesn't proceed with assumptions.

## Input
Required (at least 1):
- **A.** Query/keyword (free text)
- **B.** URL (own or competitor)
- **C.** CSV files in `data/gsc/` and/or `data/ahrefs/`

Optional:
- Specific competitors (override defaults)
- Focus area: "content only", "technical only", "full" (default: full)

If no input: STOP, ask.

## Workflow

### Step 1 — Input Classification
Analyze user input:
- Contains URL? → Mode B
- Contains keyword/query? → Mode A
- References GSC/Ahrefs/CSV files? → Mode C
- Multiple types? → Combo (e.g., URL + GSC = Mode B + C)
- Nothing recognizable? → STOP, ask

### Step 2 — Execution Plan (Human-in-the-Loop)
Show the user:
- Detected mode
- Sub-skills that will be executed
- Queries/URLs/files that will be analyzed
- Competitors to compare (default or custom)
- Estimate: "Analyzing N pages, 1 SERP, X data sources"
**Wait for confirmation before proceeding.**

### Step 3 — Execute Sub-Skills

**Mode A (Query):**
1. `serp-analyzer(query)` → `.tmp/serp_profile.md`
2. Extract top competitor URLs from SERP
3. `page-analyzer(URL)` x N in parallel → `.tmp/page_profile_{domain}.md`
4. If user has own URL: `page-analyzer(own_url)` → `.tmp/page_profile_own.md`
5. If CSVs available: `data-analyzer()` → `.tmp/data_report.md`

**Mode B (URL):**
1. `page-analyzer(own_URL)` → `.tmp/page_profile_own.md`
2. Extract main keyword from title/H1
3. `serp-analyzer(keyword)` → `.tmp/serp_profile.md`
4. `page-analyzer(competitor_URLs)` x N → `.tmp/page_profile_{domain}.md`
5. If CSVs available: `data-analyzer()` → `.tmp/data_report.md`

**Mode C (Data CSV):**
1. `data-analyzer()` → `.tmp/data_report.md`
2. Extract top opportunity query from report
3. `serp-analyzer(top_query)` → `.tmp/serp_profile.md`
4. `page-analyzer(own + competitor)` x N → `.tmp/page_profile_*.md`

### Step 4 — Validation Gate
Verify all expected `.tmp/` files exist and are not empty.
If missing: flag which sub-skills failed and why.
If all present: proceed.

### Step 5 — Gap Finder
`gap-finder(all .tmp/)` → `output/audit_YYYYMMDD_{slug}.md`

### Step 6 — Reflection Gate
Re-read final output and verify:
- All template sections present
- Every action has WHAT/WHERE/WHY/PRIORITY
- No invented data
- Structural brief complete
If check fails: flag what's missing, correct.

### Step 7 — Delivery
Show final report to user.
If high-quality output: suggest "Want me to save to vault?"

## Output
- Final file: `output/audit_YYYYMMDD_{slug}.md` (produced by gap-finder)
- Intermediate files in `.tmp/` (reusable for re-running gap-finder with different parameters)

## Sub-Skill Reference
| Skill | Input | Output | When |
|-------|-------|--------|--------|
| `serp-analyzer` | keyword query | `.tmp/serp_profile.md` | Always (Mode A direct, Mode B/C after query extraction) |
| `page-analyzer` | single URL | `.tmp/page_profile_{label}.md` | Always, N times (own + competitors) |
| `data-analyzer` | CSV in data/ | `.tmp/data_report.md` | Only if CSVs available |
| `gap-finder` | all .tmp/ | `output/audit_YYYYMMDD_{slug}.md` | Always, last step |

## QA Gates
| Gate | Criterion | Threshold |
|------|----------|--------|
| Input validated | Mode classified correctly | 100% |
| Sub-skills | All activated sub-skills produced output | >= 80% |
| Page coverage | At least 3 competitors analyzed | >= 3 |
| Gap-finder input | At least serp_profile + 2 page_profiles | Mandatory |
| Reflection | Final report passes Step 6 check | Mandatory |

---
v0.1 — This skill needs 3-5 real uses before stabilizing. After each use: what worked, what broke, what was ambiguous. Update only with evidence.
