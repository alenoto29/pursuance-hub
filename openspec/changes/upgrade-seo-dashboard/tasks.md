# Tasks: upgrade-seo-dashboard

## 1. Fase dati — content ingest + join

- [x] 1.1 Create `ingest/lib_urls.py` with `normalize(url)` + unit-style asserts in `__main__` (scheme/host strip, lowercase, trailing slash, query/fragment) → verify: `python3 ingest/lib_urls.py` passes
- [x] 1.2 Create `ingest/ingest_content.py`: parse WP CSV (stdlib csv + html.parser), strip `[ppn-*]` shortcodes before counting, compute word count / headings / internal+external links / shortcode list / Gulpease (formula copied from `page-checker/Script pyton/compute_gulpease.py`), write `data/content.json` (metrics only, no bodies) → verify: 4770 records, summary printed, `parse_ok:false` count near zero
- [x] 1.3 Spot-check 10 known pages: word count and Gulpease vs page-checker outputs → verify: values plausible (±10%)
- [x] 1.4 Add join step (in `ingest_content.py` or `ingest/build_index.py`): read content + GSC + SF + internal-linking JSON, emit `data/pages-index.json` with per-dataset key metrics; print match-rate per dataset, exit 1 if any < 50% → verify: run prints rates ≥ 50%, exit 0
- [x] 1.5 Add alert computation → `data/overview.json` (thin+traffic, non-200 with impressions, orphans, no ppn-cta; thresholds in CONFIG dict) → verify: four lists with counts + URL arrays
- [x] 1.6 Update `data/manifest.json` + README tab table with the new source and ingest commands

## 2. Fase UX — Content tab, page profile, overview, cmd+K

- [x] 2.1 Content tab in `index.html`/`app.js`: lazy fetch `content.json`, KPI tiles (tot, thin <300, no ppn-cta, avg Gulpease), virtualized sortable table with live search → verify: tab loads via serve.sh, search filters full dataset
- [x] 2.2 Page profile route `#page?u=<url>`: four sections (content, GSC, SF, linking) with explicit "no data" states, lookups from `pages-index.json` + per-dataset detail fetch → verify: fully-covered page and content-only page both render
- [x] 2.3 Make every URL cell in every table a link to its page profile → verify: click-through from GSC, SF, Content, linking tables
- [x] 2.4 Overview redesign: cross-dataset KPI tiles (deep-link with hash params) + alert cards expanding to URL lists → verify: alert click → URL list → profile; KPI click → pre-filtered tab
- [x] 2.5 cmd+K palette: substring search over `pages-index.json` URLs/titles + tab names, keyboard nav, Enter→profile/tab, Esc closes → verify: "octopus" finds pages, results <100ms

## 3. Fase restyle — brand papernest

- [x] 3.1 Read `work/seo/design-system/CLAUDE.md` (gate) + `design_tokens.css`; map tokens into `assets/style.css` custom properties
- [x] 3.2 Restyle all components (tabs, tiles, tables, chips, alerts, palette, profile) on papernest palette + Avenir fallback; use frontend-design skill for the pass → verify: no hardcoded colors left, visual check on every tab
- [x] 3.3 Dark + light themes: `prefers-color-scheme` default, manual toggle persisted in `localStorage` → verify: override survives reload
- [x] 3.4 Fluid transitions: tab fade/slide ≤200ms, skeleton loaders, row height as CSS variable read by JS → verify: 1000+ row table still scrolls smooth, no layout jump

## 4. Fase bundle — distribuzione

- [x] 4.1 Add file:// shim to data loader: `window.__DATA[path]` fallback when `location.protocol === 'file:'` → verify: dev via serve.sh unchanged
- [x] 4.2 Create `build_bundle.py` (stdlib): copy index+assets, convert `data/**/*.json` → `.js` assigning `window.__DATA`, copy iframe targets with relative paths, emit `dist/seo-dashboard/` + zip; gitignore `dist/` → verify: unzip elsewhere, double-click index.html, all tabs work offline (Chrome + Safari)
- [x] 4.3 Add `--single-file` mode: inline all JSON in script blocks, replace KG/Transcript tabs with notice tile, print size + warn >15MB → verify: single HTML opens from Desktop, all non-iframe tabs work
- [x] 4.4 Update README: build commands, distribution workflow, data refresh steps
