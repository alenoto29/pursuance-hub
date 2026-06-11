# Proposal: add-components-library

## Why

The SEO team rebuilds the same page components (accordions, CTA buttons, tables, callouts) by hand for every papernest.it page, with no shared catalog and no reliable way to move a component from one page to another. Component code is buried inside 1000+ WP pages; copying it across pages breaks (missing `<style>` deps, anchor collisions) and every colleague reinvents the wheel. A browsable library + an insertion workflow that works first-shot in any LLM (Claude/GPT/Gemini) removes that friction for the whole team.

## What Changes

- New project `work/components-library/` with a deterministic pipeline:
  - `00_split_export.py` — splits the WP CSV export (`work/nrj0export-09-06.csv`, 1017 non-empty pages) into per-page editor-source HTML files (`pages/<slug>.html`). CSV + full split gitignored; only donor pages committed.
  - `01_scan_candidates.py` — scans pages for reusable component candidates (raw-HTML blocks with inline styles + `ppn-*` shortcode patterns) and reports frequency, so Alessandro picks the v1 set (~15).
  - `02_extract_components.py` — extracts each chosen component to `components/<id>/` (`code.html` + `meta.json`) with **style-dependency detection**: classes used by the component are resolved against `<style>` blocks in the donor page and carried along.
  - `build_library.py` — generates the static gallery `library.html` from `components/`: photo + name + donor-page link + code + portable copy-prompt per component. Library is a generated artifact, never hand-edited.
- Manual screenshots (one per component, `components/<id>/photo.png`) for v1; automation deferred.
- Hosted gallery on Fly.io (tiny static app) so colleagues browse via one URL.
- Portable copy-prompt embedded per component: instructions (structure frozen, content reformulated from target page only, no invented facts, caveman:ultra response style) + component code + style deps. Works pasted into Claude, GPT, or Gemini.
- New Claude Code skill (insertion workflow for Alessandro) that takes "component X into page Y under heading Z", performs the insertion, and runs QA gates: style-collision check, duplicate anchor IDs, valid HTML round-trip.

## Capabilities

### New Capabilities
- `export-split`: split WP CSV export into per-page editor-source HTML files, deterministically and re-runnably (new export → re-split).
- `component-extraction`: extract a named component from a donor page into a self-contained unit (code + metadata + carried style dependencies).
- `component-library-build`: generate the browsable static gallery (photo, name, source link, code, copy-prompt) from extracted components.
- `component-insertion`: insert a library component into a target page's editor HTML — structure frozen, content swapped, QA-gated — via portable prompt (any LLM) and Claude Code skill.

### Modified Capabilities

(none — no existing specs affected)

## Impact

- New directory `work/components-library/` (scripts, `pages/` partial, `components/`, `library.html`).
- `.gitignore` additions: CSV export + full `pages/` split (donor pages whitelisted).
- New Fly.io app (static hosting) — separate from papernest-outreach.
- New skill in `work/skills/` (shared work skill) + ROUTING.md entry.
- No changes to existing projects; reuses nothing destructively. Design-system gate (`work/design-system/CLAUDE.md`) still applies to any NEW component authored later — this change only catalogs existing ones.
