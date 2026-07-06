# Proposal: upgrade-seo-dashboard

## Why

The SEO team dashboard (`work/seo/seo-dashboard/`) shows GSC, Screaming Frog and internal-linking data in isolated tabs: no per-URL cross-referencing, no content data, and it only runs from a cloned repo behind `serve.sh` — teammates cannot open it. A fresh WordPress export of papernest.it (`work/seo/nrj0export-09-06.csv`, 4770 pages) makes a content inventory and per-URL joins possible, and the team needs a portable build they can open without repo or server.

## What Changes

- New **Content tab**: ingest the WP export into a content inventory (word count, headings, internal links, `ppn-*` shortcodes, Gulpease readability) with KPI tiles and a virtualized table.
- New **per-URL joins**: content ⟷ GSC ⟷ Screaming Frog matched on normalized URL, precomputed at ingest time.
- New **page profile**: click any URL anywhere → unified per-page view (content + GSC + SF + linking). Cross-links between tabs.
- Redesigned **Overview**: clickable KPIs that deep-link into pre-filtered tabs, plus automatic alerts (e.g. high-traffic pages with thin content).
- New **global search (cmd+K)**: command palette searching across all datasets.
- **Restyle** with papernest brand (tokens from `work/seo/design-system/`), dark+light, fluid transitions — structure (tabs) preserved.
- New **portable builds**: `build_bundle.py` generates (a) a self-contained zip that works on `file://` (data as `.js` files, iframe tabs copied in) and (b) a single-file HTML that drops iframe-dependent tabs (Knowledge Graph, Transcript).
- Existing SF/GSC data and ingest scripts stay as-is; `serve.sh` remains the dev path.

## Capabilities

### New Capabilities
- `content-inventory`: ingest WP export → content metrics JSON + Content tab UI
- `url-join`: URL normalization + per-URL join index across content/GSC/SF/linking
- `page-profile`: unified per-page drill-down view + cross-tab navigation + cmd+K search
- `overview-alerts`: redesigned Overview with clickable KPIs and automatic alert rules
- `dashboard-restyle`: papernest-brand visual system, dark/light, fluid interactions
- `portable-bundle`: build script producing file://-safe zip and single-file HTML distributions

### Modified Capabilities
<!-- none — no existing specs cover the dashboard -->

## Impact

- `work/seo/seo-dashboard/ingest/` — new `ingest_content.py`, new join/index step; existing ingest scripts untouched
- `work/seo/seo-dashboard/data/` — new `content.json`, `pages-index.json` (join), possibly split files for lazy load
- `work/seo/seo-dashboard/index.html`, `assets/app.js`, `assets/style.css` — page profile, cmd+K, overview, restyle
- New `work/seo/seo-dashboard/build_bundle.py` + `dist/` (gitignored)
- Reads `work/seo/design-system/` tokens (gate: read its CLAUDE.md before HTML/CSS work)
- Reuses Gulpease logic from `page-checker/Script pyton/compute_gulpease.py` (copy, not import — page-checker stays untouched)
- No backend, no new Python deps beyond stdlib + what ingest already uses
