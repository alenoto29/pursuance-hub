# Proposal: add-components-library

## Why

The SEO team rebuilds the same page components (accordions, CTA buttons, tables, callouts) by hand for every papernest.it page, with no shared catalog and no reliable way to move a component from one page to another. Component code is buried inside 1000+ WP pages; copying it across pages breaks (missing `<style>` deps, anchor collisions) and every colleague reinvents the wheel. A browsable library + an insertion workflow that works first-shot in any LLM (Claude/GPT/Gemini) removes that friction for the whole team.

## What Changes

> **Refined in a second grill-me session (2026-06-16).** Five decisions changed from the original draft — see the "vs original draft" notes below.

- New project `work/seo/components-library/` with a deterministic pipeline:
  - `00_split_export.py` — splits the WP CSV export (`work/seo/nrj0export-09-06.csv`, 1017 non-empty pages) into per-page editor-source HTML files (`pages/<slug>.html`). The `Content` column is the editor source and the single source of truth for Gutenberg format. CSV + full split gitignored; only donor pages committed.
  - `01_scan_candidates.py` — scans pages for reusable component candidates (raw-HTML blocks with inline styles + `ppn-*` shortcode patterns) and reports frequency.
  - `02_extract_components.py` — extracts each chosen component to `components/<id>/` (`code.html` + `meta.json`) with **style-dependency detection** (classes resolved against the donor page's `<style>` blocks and carried along) and now also records `display_name` (Italian, colleague-facing) and `cluster` in `meta.json`.
  - `build_library.py` — generates **one self-contained `library.html`** from `components/`: **two-pane layout — clusters on the left, component variants of the selected cluster on the right**. Each variant card shows photo + Italian `display_name` + donor-page link + code + a "Copia prompt" button. Photos inlined as base64 so the file is a single portable artifact. Generated, never hand-edited.
- **v1 component set = the 14 already extracted ∪ every component shown in `photo_components/`.** The cropped screenshots in `photo_components/<page>/` are the v1 photo assets (already one-per-component); each dir name maps deterministically to a single donor page slug, from which the component code is extracted. (vs original draft: photos were to be shot manually later, and the set was scan-driven only.)
- **Portable copy-prompt is the primary, team-facing deliverable** (decision B): a self-contained instruction block per component working pasted into any LLM (Claude/GPT/Gemini), zero setup. It encodes the insertion contract for two scenarios:
  - *Scenario 1 — page does not exist:* emit the component, visible text reformulated to the colleague's target topic.
  - *Scenario 2 — page exists:* colleague pastes the prompt **plus the page's full current `Content` HTML**; the model returns the **whole modified page `Content`** (one paste back), owning anchor-collision safety.
  - Rules baked in: structure/markup frozen and **byte-identical to the donor slice** (Gutenberg-correct by construction); visible text reformulated from target context only; **links/CTA targets flagged for manual swap, never invented**; missing facts/numbers emitted as `[DA COMPILARE]`, never hallucinated.
- **Hosting: local self-contained `library.html`** shared via Slack/drive (vs original draft: Fly.io static app). Fly.io deferred until an always-latest URL is a real need.
- A Claude Code insertion skill for Alessandro is **optional / deferred** — the portable prompt is canonical; the skill, if built, is a superset adding automated QA gates.

## Capabilities

### New Capabilities
- `export-split`: split WP CSV export into per-page editor-source HTML files, deterministically and re-runnably (new export → re-split).
- `component-extraction`: extract a named component from a donor page into a self-contained unit (code + metadata incl. `display_name` + `cluster` + carried style dependencies).
- `component-library-build`: generate the single-file two-pane gallery (clusters → variants; photo, display_name, source link, code, copy-prompt; photos base64-inlined) from extracted components.
- `component-insertion`: insert a library component into a target page's editor HTML — structure frozen, content reformulated, links flagged, numbers placeholdered — via the portable prompt for either scenario (new page / existing page → whole-page return).

### Modified Capabilities

(none — no existing specs affected)

## Impact

- New directory `work/seo/components-library/` (scripts, `pages/` partial, `components/`, `photo_components/`, `library.html`).
- `.gitignore` additions: CSV export + full `pages/` split (donor pages whitelisted).
- No hosting infra for v1 (local file). Fly.io deferred.
- Optional new skill in `work/seo/skills/` (deferred) + ROUTING.md entry if built.
- No changes to existing projects; reuses nothing destructively. Design-system gate (`work/seo/design-system/CLAUDE.md`) still applies to any NEW component authored later — this change only catalogs existing ones.
