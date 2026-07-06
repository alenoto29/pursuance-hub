# Tasks: add-components-library

## 1. Pipeline foundation

- [x] 1.1 Create `work/seo/components-library/` scaffold + `.gitignore` rules (CSV export, full `pages/`; donor whitelist mechanism)
- [x] 1.2 Write `00_split_export.py` (CSV `Content` column → `pages/<slug>.html`, collision-safe, deterministic) and run on `nrj0export-09-06.csv` — 1017 files
- [x] 1.3 Write `01_scan_candidates.py` (ppn-* + raw-HTML pattern scan, ranked report) and run — `candidates_report.md` produced

## 2. Component set (v1 = 14 already extracted ∪ everything in `photo_components/`)

- [x] 2.1 Initial pick of 14 components → `picks.json`, extracted to `components/<id>/`
- [x] 2.2 Write `02_extract_components.py` (code.html + meta.json, style-dependency detection, unresolved-class warnings)
- [ ] 2.3 Classify every screenshot in `photo_components/<page>/`: identify component type + cluster, resolve `<page>` dir → exact donor slug (deterministic; confirm only genuinely ambiguous dirs e.g. `a2a-madre`, `plenitude-offerte`)
- [ ] 2.4 Extend `02_extract_components.py` meta.json with `display_name` (Italian, colleague-facing) + `cluster` fields; backfill the 14 existing components
- [ ] 2.5 Extract each photo_components component to `components/<id>/` (code byte-identical to donor `Content` slice), dedup against the existing 14, copy the cropped screenshot as `components/<id>/photo.png`
- [ ] 2.6 Verify each `components/<id>/` against its donor page (markup byte-identical, styles carried)

## 3. Library (single self-contained HTML, two-pane)

- [ ] 3.1 Define the fixed cluster taxonomy (~9: Accordion, Callout/Box, CTA, Deals, Table, Cards, Nav, Carousel, Help) — grows deliberately
- [ ] 3.2 Write `build_library.py`: two-pane layout (clusters left → variants right), per-variant card = base64-inlined photo + Italian display_name + donor link + code block + "Copia prompt" button; placeholder for missing photos; one self-contained file
- [ ] 3.3 Author the portable copy-prompt template — insertion contract for BOTH scenarios (1: new page → emit; 2: existing page → paste page Content, return whole modified Content), content reformulated, links flagged for manual swap (never invented), numbers → `[DA COMPILARE]`, Gutenberg = byte-identical donor slice, caveman:ultra response style, final self-check. Test verbatim in Claude + one non-Claude LLM
- [ ] 3.4 Build `library.html`, review locally (`python3 -m http.server`) — confirm single-file portability (photos render offline)

## 4. (Deferred) Claude Code insertion skill — optional superset for Alessandro

- [ ] 4.1 Build skill via skill-builder in `work/seo/skills/component-inserter/` (SKILL.md anatomy; caveman:ultra) — only if the portable prompt proves insufficient
- [ ] 4.2 QA gate helpers (style collision + namespacing, duplicate anchors, byte-identity check, well-formedness) as deterministic scripts
- [ ] 4.3 Register route in `personal/skills/ROUTING.md`

## 5. Harness validation

- [ ] 5.1 First-shot test: 3 real pages × 3 components via the portable copy-prompt — scenario 2 (whole-page return), paste into WP preview, verify render + Gutenberg validity
- [ ] 5.2 Same insertions in a second non-Claude LLM — compare adherence to the contract (frozen structure, flagged links, placeholders)
- [ ] 5.3 Failures → Gotcha updates in the copy-prompt template (+ SKILL.md if built), fix, re-test, commit together
