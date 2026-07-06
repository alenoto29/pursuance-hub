## Why

Colleagues need to insert reusable components (from `work/seo/components-library/`) into papernest.it pages without knowing HTML or component internals — either during page creation (from a brief) or into existing pages. No standardized, safe mechanism exists today: text gets invented, styles get dropped, and markup drifts from the donor.

## What Changes

- New skill at `work/seo/components-library/skills/component-inserter/SKILL.md`
- New CLAUDE.md at `work/seo/components-library/CLAUDE.md` with keyword triggers (zero setup for cloned repo)
- Colleagues can request any component by `display_name` in natural Italian; skill resolves to the correct `components/<id>/`
- Two insertion scenarios enforced by skill:
  - **Scenario A** — page does not exist yet: component adapted from section brief, returned standalone
  - **Scenario B** — page exists: whole modified `Content` HTML returned (one paste into WP)
- `carried_styles` from `meta.json` always embedded in output; markup byte-identical to donor `code.html`
- Review checklist appended after every HTML output (what was written, source facts, renames)
- Slash command `/component-inserter` available as opt-in for Alessandro only (no extra setup required for colleagues)

## Capabilities

### New Capabilities

- `component-insertion`: Full insertion contract — match display_name → read code.html + meta.json → adapt text from brief section → embed carried_styles → return HTML + review checklist. Handles anchor id deduplication, link flagging, and [DA COMPILARE] placeholders for missing numbers.

### Modified Capabilities

_(none — no existing spec-level requirements change)_

## Impact

- **New files**: `work/seo/components-library/skills/component-inserter/SKILL.md`, `work/seo/components-library/CLAUDE.md`
- **Read-only dependencies**: `work/seo/components-library/components/<id>/code.html`, `meta.json` (all 21 components)
- **Reuses**: insertion rules already in `work/seo/components-library/scripts/build_library.py::build_prompt()`
- **No code changes** to existing scripts or library pipeline
- **Root CLAUDE.md**: no change needed — trigger lives in project-local CLAUDE.md
