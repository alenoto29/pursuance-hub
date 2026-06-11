# Tasks: add-components-library

## 1. Pipeline foundation

- [ ] 1.1 Create `work/components-library/` scaffold + `.gitignore` rules (CSV export, full `pages/`; donor whitelist mechanism)
- [ ] 1.2 Write `00_split_export.py` (CSV → `pages/<slug>.html` + `pages/_index.json`, collision-safe, deterministic) and run on `nrj0export-09-06.csv` — verify 1017 files
- [ ] 1.3 Write `01_scan_candidates.py` (ppn-* + raw-HTML pattern scan, ranked report) and run — produce candidate report for Alessandro

## 2. Component set (gate: Alessandro picks ~15)

- [ ] 2.1 Alessandro picks v1 components from candidate report (id, name, donor page)
- [ ] 2.2 Write `02_extract_components.py` (code.html + meta.json, style-dependency detection, unresolved-class warnings, STALE re-location logic)
- [ ] 2.3 Run extraction on the picked set — verify each `components/<id>/` against donor page manually
- [ ] 2.4 Alessandro shoots 15 screenshots → `components/<id>/photo.png`

## 3. Gallery

- [ ] 3.1 Write `build_library.py` (cards: photo/name/ID/donor link/code/copy-prompt; placeholder for missing photos)
- [ ] 3.2 Author the portable copy-prompt template (insertion contract, content rule, caveman:ultra directive, self-check) — test verbatim in Claude + one non-Claude LLM
- [ ] 3.3 Build `library.html`, review locally (`python3 -m http.server`)
- [ ] 3.4 Create Fly.io static app, deploy, share URL with team

## 4. Insertion skill

- [ ] 4.1 Build skill via skill-builder in `work/skills/component-inserter/` (SKILL.md: Intent → Gotchas → Runtime Rules → Test Prompt → Input → Workflow → Output → QA Gates; caveman:ultra)
- [ ] 4.2 Implement QA gate helpers (style collision + namespacing, duplicate anchors, byte-identity check, well-formedness) as deterministic scripts in `scripts/`
- [ ] 4.3 Register route in `personal/skills/ROUTING.md`

## 5. Harness validation

- [ ] 5.1 First-shot test: 3 real pages × 3 components via the Claude skill — paste into WP (staging/preview), verify render
- [ ] 5.2 Same 3 insertions via the portable copy-prompt in a non-Claude LLM — compare adherence to contract
- [ ] 5.3 Failures → Gotcha updates in SKILL.md + copy-prompt template, fix, re-test, commit together
