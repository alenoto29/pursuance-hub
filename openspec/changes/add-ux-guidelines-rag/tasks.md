## 1. Scaffold project

- [x] 1.1 Create `work/seo/ux-guidelines/` with `crawl_distill/`, `graph/`, and `CLAUDE.md` (entry point, note growth.design deferred)
- [x] 1.2 Add `requirements.txt` (`crawl4ai>=0.4`, playwright, `graphifyy`); document venv setup
- [x] 1.3 Draft `component-vocab.md` controlled tag list, seeded from FIGMA (24) + components-library (21) → human approval gate

## 2. Crawl pipeline (incremental)

- [x] 2.1 `00_crawl.py`: seed 3 sites, 1-hop same-domain, per-site cap, `.crawl_cache/` SHA1-by-URL (reuse report-outreach pattern), `--no-cache` flag
- [x] 2.2 Emit `harvest_log.json` (urls_in, fetched, cache_hits, dropped+reasons, skipped-for-bounds)
- [x] 2.3 Verify: 2nd run = ~0 fetches (cache hit) — DONE 2026-06-18: 142 pages cached, re-run fetched=0

## 3. Distill pipeline (content-hash gated)

- [x] 3.1 `01_distill.py`: per-page content hash; re-distill only on hash change; Sonnet distill → rule objects (queue/ingest modes around subagent step)
- [x] 3.2 Enforce rule schema (`id, principle, summary, applies_to, when, action, source_url, related`); reject incomplete; flag unknown `applies_to` tags
- [x] 3.3 `02_corpus.py`: merge distilled rules → `ux-principles.json`; off-vocab tag guard (rephrase enforced in distill-subagent prompt)

## 4. Knowledge graph

- [x] 4.1 `03_graph.py`: render corpus → graphify build `graph/` (fallback to `/graphify` skill if CLI flags differ); `related` rendered as explicit edges

## 5. Wire consume into ppn-design-system

- [x] 5.1 Edit `work/seo/team-kit/skills/ppn-design-system/SKILL.md`: add advisory-surface step (Stage-0 goal → Stage-1 tag recall → Stage-2 Opus goal-match w/ per-rule why-line)
- [x] 5.2 Advisory-only contract: surfaces + rationale, never blocks; corpus-absent → skip gracefully
- [x] 5.3 Worked example in SKILL.md: pricing-table, goal="push mid-tier" → surfaces Anchoring + Hick + Von Restorff with why-lines

## 6. Portability + close

- [x] 6.1 `04_export.py`: copy built `ux-principles.json` + graph into `work/seo/team-kit/skills/ppn-design-system/data/`
- [x] 6.2 Add `.crawl_cache/`/`.distill_cache/`/`.tmp/`/`.venv/` to gitignore (all present); corpus+graph committed once built
- [x] 6.3 v1 acceptance check — DONE 2026-06-18: 7/7 criteria PASS (142 pages, 172 rules 0-incomplete, 30 tags, graph 172n/446e/10c, worked example fires on real corpus, team-kit self-contained, growth.design deferred)
