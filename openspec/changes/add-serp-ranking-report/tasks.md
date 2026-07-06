## 1. Project scaffold

- [x] 1.1 Create `work/seo/serp-ranking/` with `data/runs/` directory
- [x] 1.2 Add `keywords.txt` with a few seed keywords (one per line, `#` comments allowed)
- [x] 1.3 Add `serper.env.example` (placeholder key) and confirm `serper.env` is gitignored by the existing `*.env` rule
- [x] 1.4 Write `work/seo/serp-ranking/CLAUDE.md` (entry point: what it is, how to run, Serper key setup, cost note, deferred items)

## 2. Serper client + rank logic

- [x] 2.1 Implement Serper.dev call in `run.py`: per-keyword query with `gl=it, hl=it`, key loaded from `serper.env` (fail fast with clear message if missing — before any API call)
- [x] 2.2 Parse organic results → top-20 list of `{pos, domain, url, title}` (extract host as domain)
- [x] 2.3 papernest detection: match any `papernest.it` subdomain/path, record true rank to 100, derive `on_page_1`, store exact matched URL; `null` when >100; Selectra/others stay as competitors
- [x] 2.4 Per-keyword retry + `error` field on persistent failure (HTTP 402/429/5xx); continue remaining keywords
- [x] 2.5 Pre-run summary: print keyword count + estimated Serper cost

## 3. Snapshot persistence

- [x] 3.1 Write `data/runs/<today>.json` with full schema (`date`, per-keyword `keyword`/`results`/`papernest_rank`/`on_page_1`)
- [x] 3.2 Same-day idempotency: overwrite existing dated file, last run wins
- [x] 3.3 Exit non-zero with clear message when `keywords.txt` is empty/missing (no snapshot written)

## 4. Dashboard (frontend-design)

- [x] 4.1 Build self-contained `dashboard.html` via `/frontend-design:frontend-design`, loading all `data/runs/*.json` client-side
- [x] 4.2 Rank-trend panel (landing): papernest position per keyword over run dates, off-page-1 / not-found visually distinct
- [x] 4.3 Movers panel (landing): biggest gainers/losers vs previous run; graceful "no prior data" on single run
- [x] 4.4 Coverage KPI tiles: # on page-1, avg position, # not-found (latest run)
- [x] 4.5 SERP snapshot drill-down: click keyword → latest top-20, highlight papernest.it
- [x] 4.6 Competitor frequency panel: domains ranked by # of tracked keywords they appear in
- [x] 4.7 `run.py` regenerates / refreshes the dashboard data after writing the snapshot

## 5. Skill + routing

- [x] 5.1 Create `/ranking-report` skill wrapping `run.py` (read keywords → Serper → snapshot → dashboard → report result)
- [x] 5.2 Register the skill in `personal/skills/ROUTING.md` with trigger keyword + path + model tier
- [x] 5.3 Add the project row to the root `CLAUDE.md` projects table

## 6. Verify

- [x] 6.1 Dry run on a small `keywords.txt` (3–5 kw) → confirm snapshot schema + papernest detection on a kw papernest is known to rank for
- [x] 6.2 Confirm same-day re-run overwrites (no duplicate file)
- [x] 6.3 Open dashboard, confirm all 5 panels render with ≥2 snapshots (fake a second date if needed for the movers/trend check)
- [x] 6.4 Confirm `serper.env` is not staged by git
