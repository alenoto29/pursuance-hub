## Why

We have no weekly, historical view of where papernest.it ranks on google.it for our target keywords, nor of who else sits on page 1. GSC gives only papernest's own averaged position for keywords it already ranks for — not the full competitive SERP, and not a clean weekly snapshot we can diff over time. We need a cheap, accurate, repeatable rank tracker that keeps an immutable history.

## What Changes

- New project `work/seo/serp-ranking/` with a deterministic `run.py` that, for each keyword in `keywords.txt`, queries the real google.it SERP via the Serper.dev API (`gl=it, hl=it` hardcoded) and captures the top-20 organic results plus papernest.it's true rank (up to position 100).
- New slash command **`/ranking-report`** (a skill wrapping `run.py`): read keywords → call Serper per keyword → write an immutable dated snapshot `data/runs/<today>.json` → regenerate the dashboard. Manual trigger; same-day re-run overwrites that day's file (idempotent).
- New self-contained HTML history dashboard (built via `frontend-design`) loading all `data/runs/*.json` client-side: rank-trend, movers, coverage KPIs, per-keyword SERP snapshot, competitor frequency.
- Rejects the originally-floated DIY approaches: strategy A (Claude WebSearch — not faithful to google.it ranking) and strategy B (crawl4ai self-scrape — Google blocks/captcha, fragile). A proper cheap SERP API wins on accuracy, token cost, and maintenance.
- Serper API key stored in gitignored `work/seo/serp-ranking/serper.env` (matches existing `openrouter.env`/`hunter.env` pattern).

Out of scope (deferred, do NOT build now): cloud-cron hands-off scheduling; treating Selectra/other owned brands as "us"; capturing the Google AI Overview box (organic results only).

## Capabilities

### New Capabilities
- `serp-rank-tracking`: Weekly capture of google.it organic SERP per keyword — top-20 results, papernest.it true rank, immutable dated snapshots, keyword-list input, IT-hardcoded geo, idempotent re-run.
- `serp-rank-dashboard`: Self-contained HTML dashboard rendering rank history from the snapshots — rank trend, movers, coverage KPIs, SERP drill-down, competitor frequency.

### Modified Capabilities
<!-- None — net-new tooling, no existing spec requirements change. -->

## Impact

- New directory `work/seo/serp-ranking/` (`run.py`, `keywords.txt`, `serper.env` [gitignored], `data/runs/*.json`, `dashboard.html`).
- New skill backing `/ranking-report` (routed in `personal/skills/ROUTING.md`).
- New external dependency: Serper.dev account + API key (~$0.55/mo at 100 kw/week; 2500 free credits first). Python deps: `requests` (already common in repo).
- `.gitignore`: add `serper.env` (covered by existing `*.env` rule — verify).
- No impact on existing pipelines, papernest.it public pages, or the design-system gate (internal tool).
