# Tasks: add-component-inserter-skill

## 1. Skill file

- [x] 1.1 Create `work/seo/components-library/skills/component-inserter/` directory
- [x] 1.2 Write `SKILL.md` — frontmatter (name, description with trigger keywords, model_tier: sonnet), Intent, Gotchas placeholder, Runtime Rules (reuse `build_prompt()` contract: frozen markup, no invented facts, link flagging, [DA COMPILARE], anchor dedup, carried_styles embed), Workflow (resolve display_name → read code.html + meta.json → adapt → emit + checklist), Output contract
- [x] 1.3 Add `references/components-index.md` — generated list of all 21 `display_name → id` mappings (so skill can reference without reading all meta.json files at runtime); script or manual from existing meta.json files

## 2. CLAUDE.md trigger

- [x] 2.1 Create `work/seo/components-library/CLAUDE.md` with keyword trigger section listing all 21 `display_name` values + phrases "mettimi", "inserisci componente", "aggiungi componente" → read `skills/component-inserter/SKILL.md` before responding
- [x] 2.2 Add setup note for colleagues: "clone repo → open in Antigravity → skill auto-active via CLAUDE.md; slash command opt-in for Alessandro: add symlink to `~/.claude/skills/`"

## 3. Validation

- [ ] 3.1 Test Scenario A: provide section brief + request `steps-list-2` → verify output has `<style>` block + byte-identical `<ol>` + reformulated text only from brief + review checklist after `---`
- [ ] 3.2 Test Scenario B: paste a real papernest.it page Content + request component insertion under named H2 → verify whole Content returned with component in correct position, no other content modified
- [ ] 3.3 Test anchor id collision: use a page Content that already has a conflicting id → verify rename in output + reported in checklist
- [ ] 3.4 Test no-match flow: request a non-existent display_name → verify skill lists all components grouped by cluster before producing HTML
- [ ] 3.5 Test ppn component: request `deals-list-1` → verify no `<style>` block in output

## 4. Registration

- [x] 4.1 Add route to `personal/skills/ROUTING.md`: trigger "mettimi componente / inserisci componente / aggiungi componente" → `work/seo/components-library/skills/component-inserter/SKILL.md`, model tier: sonnet
