# Design: upgrade-seo-dashboard

## Context

Current dashboard: vanilla JS SPA (`index.html` 68 lines, `assets/app.js` 318 lines, `assets/style.css` 135 lines), zero deps, hash routing (`#gsc?p=28d&d=pages`), lazy `fetch()` per tab, virtualized tables, gzip dev server (`serve.py`). Data pre-digested by `ingest/*.py` into `data/*.json` + split `data/gsc/<period>_<dim>.json`. Two tabs are iframes to other repo artifacts (Knowledge Graph, Transcript).

New input: `work/seo/nrj0export-09-06.csv` — WP export, 4770 rows, columns `Title, wysiwyg-intro, Content, Permalink` (Content = raw HTML body).

Constraints:
- No backend, no JS frameworks, no new heavy deps (keep vanilla pattern).
- Papernest brand: tokens from `work/seo/design-system/design_tokens.css` (gate: read `work/seo/design-system/CLAUDE.md` before HTML/CSS work).
- Portable builds must work on `file://`, where `fetch()` of local JSON is blocked by CORS.

## Goals / Non-Goals

**Goals:**
- Content inventory with derived metrics + readability, joined per-URL with GSC/SF/linking.
- One-click drill-down from any URL to a unified page profile.
- Overview as the entry point: clickable KPIs, automatic alerts.
- cmd+K palette over all datasets.
- Papernest-brand restyle (dark + light), fluid transitions.
- Two distributables: full zip (file://-safe) and single-file HTML.

**Non-Goals:**
- No refresh of SF/GSC data (existing JSON from 2026-06-08 stays; ingest scripts untouched).
- No hosting/deploy, no auth.
- No rewrite of existing ingest scripts or the pyvis/transcript iframes.
- No live fetching from papernest.it.

## Decisions

1. **Join at ingest time, not runtime.** New `ingest_content.py` parses the WP CSV (stdlib `csv` + `html.parser`; no bs4 requirement since repo guarantees aren't needed — but bs4 is available globally if parsing proves brittle) and writes `data/content.json` (per-page metrics) + `data/pages-index.json` (normalized URL → presence/key metrics in each dataset). Runtime JS only looks up, never joins. Rationale: 4770 × joins in browser is wasted work per page-load; ingest runs once.

2. **URL normalization contract.** `normalize(url)` = lowercase, strip scheme+host (keep path), strip trailing slash, strip query/fragment. Applied identically to Permalink, GSC page URLs, SF URLs, internal-linking URLs. Single Python function shared by ingest scripts (small `ingest/lib_urls.py`). Unmatched URLs are kept with partial data (profile shows "no GSC data"), never dropped.

3. **Gulpease in ingest, copied not imported.** Copy the formula from `page-checker/Script pyton/compute_gulpease.py` into `ingest_content.py` (path has a space and page-checker is self-contained by policy — importing across would couple two projects).

4. **Page profile = route, not modal.** New hash route `#page?u=<normalized-url>` rendering a full view (content metrics, GSC clicks/impressions/queries for that page, SF crawl data, inlinks/outlinks). Every URL cell in every table becomes a link to it. Rationale: URL-addressable → shareable, consistent with existing `#gsc?p=...` pattern.

5. **cmd+K palette over the prebuilt index.** Palette searches `pages-index.json` (URLs + titles) plus tab names. Fuzzy = simple substring scoring in vanilla JS (no fuse.js). Enter → page profile or tab. Index is ~4770 entries; linear scan is fine.

6. **Overview alerts precomputed in ingest.** Alert rules run in Python and land in `data/overview.json` (e.g. high GSC clicks + word count < 300; status ≠ 200 with traffic; pages with 0 inlinks; pages without `ppn-cta`). Overview JS just renders, each alert deep-links to a pre-filtered table or profile. Thresholds live in one `CONFIG` dict at top of the ingest script.

7. **Restyle via design tokens, same DOM.** Import/copy `design_tokens.css` variables into `style.css`, restyle components (tabs, KPI tiles, tables, chips) on papernest palette + Avenir-with-fallback. Dark/light via `prefers-color-scheme` + manual toggle persisted in `localStorage`. Transitions: CSS-only (tab fade/slide, skeleton loaders). No layout rewrite — keep the tab structure.

8. **Bundles: data as `.js`, builder copies iframes.**
   - `build_bundle.py` (stdlib only) produces `dist/seo-dashboard/` + zip: copies `index.html`/assets, converts every `data/*.json` to `data/*.js` wrapping `window.__DATA[<path>]=...`, injects a `file://` shim so the existing `getJSON()` falls back to `window.__DATA` when `location.protocol === 'file:'`; copies iframe targets (graph html, transcript dashboard) into the bundle with relative paths.
   - Same script with `--single-file` emits one HTML with all JSON inlined in `<script>` blocks, Knowledge Graph + Transcript tabs dropped (a notice tile replaces them).
   - Rationale: one shim keeps a single codebase for dev (fetch) and bundle (preloaded globals); `<script src>` works on `file://` while `fetch()` does not.

   Alternative considered: single codepath with everything inline always — rejected, kills lazy loading in the dev version (GSC alone is 1.4MB raw).

## Risks / Trade-offs

- [WP export HTML is messy (shortcodes, nested markup) → wrong word counts] → parse with tolerant parser, strip shortcode tags `[ppn-*...]` before counting; spot-check 10 known pages against page-checker outputs.
- [URL mismatch between GSC (full https URLs) and Permalink] → normalization contract (Decision 2) + ingest prints match-rate report; <80% match on any dataset = investigate before shipping.
- [Single-file HTML too big (30MB export → multi-MB inline)] → content.json carries metrics only, never page bodies; expected total inline payload ≈ 3–5MB. If above ~15MB, drop 16mo GSC blocks from the single-file build (keep 28d/3mo).
- [file:// iframe quirks across browsers] → bundle iframes use relative paths inside the zip dir; tested on Chrome + Safari; single-file build avoids the issue entirely.
- [Restyle breaks virtualized table row-height assumptions] → row height stays a CSS variable read by JS; restyle changes the variable, not the mechanism.
- [Scope creep across 4 phases] → phases are independently shippable: data → UX → restyle → bundle; each phase ends with a working dashboard.

## Migration Plan

No migration: additive. Existing tabs/data untouched until restyle phase, which only swaps CSS + small DOM tweaks. Rollback = git revert; `dist/` is gitignored build output.

## Open Questions

- Gulpease on intro+body or body only? Default: body only (matches page-checker behavior).
- Alert thresholds (word count, clicks) — start with defaults in CONFIG, tune with Alessandro after first render.
