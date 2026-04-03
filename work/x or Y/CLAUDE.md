# CLAUDE.md — x or Y

Energy supplier comparisons (e.g. "Enel or Edison?") with WP-ready HTML output. 8 active pages.

## Workflow

Source RTF → text conversion → HTML generation (INTRO + TEXT) with review carousel → pre-publication audit → WP paste-in.

## Per-page structure

Each comparison has its own folder (e.g. `enel-o-edison/`):
```
WP_METADATA.md          → H1, title tag, meta desc, focus keyword
{COMPARISON}.rtf        → source content
{COMPARISON}_INTRO.html → radar chart + methodology + CTA
{COMPARISON}_TESTO.html → main content + carousel
FINAL_INTRO.html        → approved version
FINAL_TESTO.html        → approved version
AUDIT_REPORT.md         → pre-pub verdict (READY >= 80/100 or NOT READY)
exports/                → Ahrefs/GSC CSV + competitive analysis
```

## Skills

1. **xy-review-carousel** (`skills/xy-review-carousel/SKILL.md`) — generates TEXT for all 8 pages automatically
   - Script: `scripts/generate_all.py` (1 run = 8 files)
   - Data: `data/reviews.json` (10 suppliers × 4-5 real reviews from YouTube/Reddit/Facebook/X)
   - Output: `output/{SUPPLIER_A}-O-{SUPPLIER_B}_TESTO.html`

2. **xy-prepub-audit** (`skills/xy-prepub-audit/SKILL.md`) — pre-publication SEO audit calibrated for March 2026 core update
   - 5 dimensions: Keyword (20%), Content Quality (25%), Information Gain (25%), E-E-A-T (15%), Humanization (15%)
   - Threshold: >= 80/100 for READY, CRITICAL finding = NOT READY regardless of score

## Active pages

enel-o-edison, enel-o-hera, enel-o-estra, acea-o-enel, enel-o-iren, enel-o-dolomiti, a2a-o-hera, eni-o-sorgenia

## Rules

- **Template trap**: 8 pages share structure → Google filters repetitive patterns. Each page MUST have >= 3 unique elements
- Reviews from `reviews.json` — **never invent reviews**
- Placeholder `$IT_*$` preserved (CMS variables)
- Deal links: `/luce-gas/fornitori-energia-elettrica/{slug}/offerte/`
- No inline JS handlers — wrap in `setTimeout` + `try/catch`
- CAT Design System mandatory → `work/design-system/CLAUDE.md`
