# CLAUDE.md — audit

SEO audit of papernest.it energy comparator pages. Two independent sub-projects.

## audit podi/

8 SEO briefs for WordPress page revamps (6kW electricity offers, gas PLACET, dual, customer service, etc.).

- `briefs/INDEX.md` — entry point, status of each brief
- `briefs/brief_01..08_*.md` — one brief per page with: score, SERP position, priority fixes, heading analysis, internal links
- `html podi/` — ARERA data (XML/CSV) + extracted page HTML + processed output
- `report_seo_dashboard.html` — visual SEO dashboard

**Status**: briefs complete (2026-03-23), waiting for offer data + expert picks from Alessandro.

## migliori gas/

Audit + revamp of the "migliori offerte gas" page. Pipeline: audit → HTML extraction → skill chain.

- `audit_20260323_migliori-offerte-gas.md` (in output/) — detailed report (position ~9-15, CTR 0.31%, 1392 words vs 4500+ competitor)
- `competitor_seo_analysis.md` — competitor analysis
- SEO data: `Pages.csv`, `Queries.csv`, `Keyword Stats*.csv` (GSC/Ahrefs exports)
- `output/` — WP-ready HTML output (codice_intro.html, codice_testo.html, tabella_gas_filtrabile.html)

### Skill chain (3 sequential skills)

1. **wp-page-modifier** (`skills/wp-page-modifier/SKILL.md`) — produces WP-safe HTML for paste-and-go. Preserves `$IT_*$`, `$italy_*$` placeholders
2. **ppn-ux-reviewer** (`skills/ppn-ux-reviewer/SKILL.md`) — validates mobile-first UX (65%+ traffic is mobile)
3. **ppn-fe-validator** (`skills/ppn-fe-validator/SKILL.md`) — validates technical correctness (ppn-* components, placeholders, media queries)

## Rules

- HTML output always split into 2 blocks: INTRO + TESTO (separate WP fields)
- `$IT_*$` / `$italy_*$` placeholders are dynamic CMS variables — **never modify them**
- Gas: unit = Smc (not kWh), index = PSV (not PUN)
- CAT Design System mandatory for any HTML modification → `work/design-system/CLAUDE.md`
