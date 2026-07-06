## Context

papernest SEO has no weekly competitive rank history for google.it. GSC only reports papernest's own averaged position for queries it already ranks for — no full page-1 picture, no clean weekly diff. The user floated three DIY approaches (A: Claude WebSearch; B: crawl4ai self-scrape; C: Firecrawl API). A grill-me session resolved the design: a proper cheap SERP API beats all three on accuracy + token cost + maintenance.

Constraints: ~100 keywords/week, IT market only, multi-laptop git sync, minimal cost, no babysitting, follow repo conventions (immutable dated snapshots like `pun-forecast`, gitignored `*.env` keys, self-contained HTML dashboards).

## Goals / Non-Goals

**Goals:**
- Accurate weekly google.it organic rank for papernest.it per keyword, with full top-20 competitive context.
- Immutable, committed, diffable history — trend derivable at any later date.
- One-command run (`/ranking-report`) + a self-contained HTML history dashboard.
- Near-zero token cost and near-zero money cost.

**Non-Goals:**
- Cloud-cron hands-off scheduling (manual trigger now; revisit later).
- Treating Selectra / other papernest-owned brands as "us" (they are competitors in the list for now).
- Capturing the Google AI Overview box (organic results only).
- Per-keyword geo (IT hardcoded).
- A backend/server — dashboard is static HTML reading local JSON.

## Decisions

**D1 — Serper.dev over WebSearch / crawl4ai / Firecrawl.**
Serper returns real google.it organic results as clean JSON for ~$0.30/1k credits (2500 free first), `gl=it&hl=it`. 1 credit per SERP page; with pagination (D2) ≈ 2–10 credits/kw. 100 kw/week, papernest mostly off page 1 ≈ ~500 credits/run ≈ ~2k/mo ≈ ~$0.60/mo.
- *WebSearch (A)*: Claude's blended results ≠ google.it ranking → wrong positions. Rejected for rank tracking.
- *crawl4ai (B)*: scraping Google HTML directly draws captcha/blocks; needs proxies + babysitting. Rejected.
- *Firecrawl (C)*: works but pricier and aimed at page crawling, not SERP. Serper is the cheaper, purpose-built choice.

**D2 — Top-20 capture, papernest true rank to 100 (via pagination).**
Store the top-20 organic results per keyword (shows who flanks papernest). `papernest_rank` = true position even when off page 1 so we track the climb, `null` only if >100. `on_page_1` derived (`rank ≤ 10`).
- *Correction (impl):* Serper returns only ~10 organic per call (1 credit/page) and resets `position` to 1–10 per page — `num=100` does NOT return 100 in one credit, contrary to the original assumption. So `run.py` paginates: always fetches ≥2 pages (to fill top-20), then keeps fetching up to 10 pages (rank 100) only until papernest is found, computing absolute rank `= (page-1)*10 + position`. Keywords where papernest ranks high cost few credits; deep/missing ones cost up to 10. Real cost ≈ 2–10 credits/kw.

**D3 — Immutable dated snapshots, trend derived at read-time.**
`data/runs/YYYY-MM-DD.json`, one file per run, never edited after commit (pun-forecast pattern). History = git + files. No separate mutable trend file — the dashboard derives trends/movers client-side by loading all snapshots. Avoids dual-source-of-truth drift.

**D4 — papernest.it match rule.**
Any subdomain/path of `papernest.it` counts as papernest; store the exact matched URL (so we see which page ranks). Domain extracted from result URL host. Selectra/others stay as plain competitors.

**D5 — Idempotent same-day re-run.**
Re-running on the same date overwrites `data/runs/<today>.json`. Last run of the day wins. Safe retries.

**D6 — `/ranking-report` skill wraps `run.py`.**
The skill is a thin spec that invokes the deterministic Python (read `keywords.txt` → Serper calls → write snapshot → regenerate dashboard). Logic lives in Python (testable), the skill orchestrates + reports. Key from gitignored `serper.env`.

**D7 — Self-contained HTML dashboard via frontend-design.**
Single HTML file loads `data/runs/*.json` client-side (fetch over a local server, or inlined fallback for `file://` if needed later). Internal tool → no ppn-design-system gate. 5 panels: rank-trend (landing), movers (landing), coverage KPI tiles, SERP snapshot drill-down, competitor frequency.

## Risks / Trade-offs

- **Serper free credits run out (2500) → silent cost.** → Cost is ~$0.55/mo, negligible; document it in CLAUDE.md and surface remaining-credit/HTTP-402 in `run.py` output.
- **Serper down / rate-limited mid-run → partial snapshot.** → `run.py` retries per keyword, records per-keyword `error` field; a partial day's file is still valid (missing kw simply absent). Re-run overwrites (D5).
- **google.it ranking varies by geo/personalization even via API.** → Accept Serper's default IT datacenter result as the canonical "tracked" rank; consistent week-over-week is what matters more than absolute truth.
- **keywords.txt grows unbounded → cost/time creep.** → Linear and cheap; `run.py` logs kw count + estimated cost before firing.
- **Dashboard slows as snapshots accumulate.** → JSON per run is small (100 kw × 20 results); years of weekly runs stay well within client-side limits. Revisit only if it bites.

## Migration Plan

Net-new project, nothing to migrate. Rollback = delete `work/seo/serp-ranking/` + the ROUTING.md entry. Snapshots are additive and immutable; no destructive operations.

## Open Questions

- None blocking. Deferred items (cloud cron, Selectra-as-us, AI Overview flag) are explicitly out of scope and tracked in the proposal.
