## Context

`work/seo/components-library/` holds 21 components, each a `components/<id>/` dir with `code.html` (donor markup, byte-identical) and `meta.json` (display_name, cluster, carried_styles, donor_url). The library pipeline is deterministic and read-only from the skill's perspective.

Colleagues clone the repo and use it via Antigravity (Claude Code-compatible environment). They are non-technical: they know page topics and H2s, not component IDs or HTML. The insertion must be zero-setup — no installs, no env vars, no extra config after `git clone`.

`build_library.py` already contains `build_prompt()` which encodes the insertion contract (frozen markup, no invented facts, link flagging, [DA COMPILARE] placeholders). The skill reuses this contract verbatim rather than duplicating it.

## Goals / Non-Goals

**Goals:**
- Colleagues can request a component by Italian `display_name` in free text
- Skill triggers automatically from CLAUDE.md keywords — zero extra setup
- Scenario A: component adapted from section brief, returned standalone
- Scenario B: whole modified page Content returned (one WP paste)
- `carried_styles` always embedded; markup byte-identical to `code.html`
- Review checklist after every output

**Non-Goals:**
- Writing the full page draft (skill does one component, not entire page)
- Fetching live URLs as insertion target (HTML provided by caller)
- Validating output against WP Gutenberg schema programmatically
- Slash command setup for colleagues (opt-in, Alessandro only)
- Modifying the library pipeline scripts

## Decisions

### D1 — Skill location: `work/seo/components-library/skills/component-inserter/SKILL.md`

Nested inside the project rather than `work/seo/skills/` because the skill is tightly coupled to `components/` and `meta.json` paths. Colleagues working in this directory get the skill in context automatically. Pattern mirrors how project-specific skills work elsewhere (e.g. `work/seo/new-off-page/outreach-publishers/skills/outreach-planner/`).

_Alternatives_: `work/seo/skills/component-inserter/` (standard work-skills location) — rejected because it decouples the skill from its data, making path references more fragile.

### D2 — Trigger mechanism: CLAUDE.md keywords only (no install)

A local `work/seo/components-library/CLAUDE.md` declares: "when a message contains any `display_name` from the library OR words like 'mettimi', 'inserisci componente', 'aggiungi componente' → invoke `skills/component-inserter/SKILL.md` before responding."

The keyword list is generated from all `meta.json` files at write time (hardcoded in CLAUDE.md, updated when new components are added).

_Alternatives_: Slash command only — requires per-machine install step, breaks "zero setup" requirement.

### D3 — Component matching: exact `display_name` match, fallback to cluster list

Skill first attempts exact case-insensitive match on `display_name` across all `meta.json` files. If no match → lists all components grouped by cluster and asks colleague to pick. No fuzzy matching — avoids silent wrong component selection.

### D4 — `carried_styles` embedding: inline `<style>` block before component HTML

For Scenario A (standalone output): `<style>` block prepended to component HTML.
For Scenario B (whole page): `<style>` block inserted inside the page's existing `<style>` section if present, or prepended to the component. For `type: "ppn"` components (shortcodes): no carried_styles needed — plugin handles them.

### D5 — Text reformulation source: section brief only

Skill reads only the brief content for the target H2 section, not the full page brief. This keeps reformulation tight and prevents cross-contamination of facts from unrelated sections.

### D6 — Review checklist placement: after HTML output

Checklist is emitted as plain text after the HTML block, delimited clearly (e.g. `---`). This keeps the HTML paste-clean (colleague copies only the HTML part) while making the review visible in the same response.

## Risks / Trade-offs

- **Display name drift** → If a component's `display_name` changes in `meta.json`, CLAUDE.md keyword list becomes stale. Mitigation: note in tasks to update CLAUDE.md when components are added/renamed; consider a script that regenerates the keyword list.
- **Large page HTML in Scenario B** → Some papernest.it pages have large Content fields. Passing full HTML in context may hit token limits for very long pages. Mitigation: skill instructs colleague to paste only the Content field (not full page source); acceptable for current page sizes.
- **Colleague uses wrong display_name** → Exact match fails, skill shows component list. Extra round-trip. Mitigation: CLAUDE.md keyword trigger fires on partial matches too, so Claude can suggest the closest display_name before asking.
- **Anchor id collision** → Component carries an `id` that already exists in the target page. Skill must scan the pasted HTML for existing ids before inserting. Mitigation: explicit QA gate in SKILL.md rules.

## Open Questions

_(none — all decisions locked via grill session 2026-06-17)_
