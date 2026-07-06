## Why

When the SEO team touches papernest.it components, it enforces *visual* conformance (tokens, spacing, ppn-* blocks) via the `ppn-design-system` gate — but nothing surfaces *behavioral* UX theory (Hick's Law, Fitts's Law, Gestalt, anchoring, choice overload). That knowledge lives scattered across third-party sites and in the designer's head. We want it captured once, kept fresh incrementally, and surfaced automatically — tied to the actual goal of each component — every time we build one.

## What Changes

- **New crawl+distill pipeline** (`work/seo/ux-guidelines/`): crawls 3 text UX sites (lawsofux.com, uidesign.tips/ui-tips, uxgoodpatterns.com), 1-hop bounded, same-domain, capped + logged, with URL-hash disk cache (`.crawl_cache/`) so re-runs re-fetch ~nothing. Content-hash-gated re-distill: only changed pages cost tokens. Distill = Sonnet.
- **New curated corpus** `ux-principles.json` (source of truth): atomic rules, each with `id, principle, summary, applies_to, when, action, source_url, related`.
- **New controlled vocabulary** `component-vocab.md`: fixed `applies_to` tag list, seeded from existing FIGMA (24) + components-library (21) components, human-approved.
- **New derived graph**: `graphify` run on the corpus → `graph.json` + html, regenerated from corpus (never hand-edited). Gives rule-to-rule `related` traversal.
- **Modified `ppn-design-system` skill**: add an advisory-surface step. On every component build it runs Stage-0 (LLM states the component's *goal*) → Stage-1 (deterministic tag recall by component type) → Stage-2 (Opus goal-match: select rules whose `when` fits the goal, each with a why-line). Advisory only — surfaces, never blocks (UX theory is judgment, not pass/fail).
- **Portability**: built corpus + graph copied into `work/seo/team-kit/skills/ppn-design-system/data/` so the shared/mirrored skill is self-contained for the teammate.
- **Deferred**: growth.design (image-carousel content, not crawlable as text) = manual side-input later, noted in CLAUDE.md. NOT in v1.

## Capabilities

### New Capabilities
- `ux-principles-corpus`: crawl + distill + incremental-cache pipeline producing the curated `ux-principles.json` rule corpus and its derived knowledge graph.
- `ux-advisory-surfacing`: goal-aware, 2-stage retrieval that the `ppn-design-system` gate uses to surface relevant UX principles (with per-rule rationale) during component work.

### Modified Capabilities
<!-- ppn-design-system is a skill (work/seo/team-kit/skills/), not an OpenSpec-tracked capability spec under openspec/specs/. Its edit is captured as a task, not a delta spec. No existing OpenSpec capability changes. -->

## Impact

- **New project dir**: `work/seo/ux-guidelines/` (pipeline, corpus, vocab, graph, CLAUDE.md).
- **Edited skill**: `work/seo/team-kit/skills/ppn-design-system/SKILL.md` (+ new `data/` holding built corpus+graph).
- **Dependencies**: `crawl4ai>=0.4` + playwright (already used in report-outreach), `graphifyy`. Reuses the proven `.crawl_cache/` SHA1 pattern from `report-outreach/tools/00c_harvest.py`.
- **Model spend**: Sonnet for distill (content-hash gated), Opus for consume-side goal-matching. Crawl/cache = $0 model cost.
- **Team mirror**: team-kit copy propagates to teresa-monaco/papernest-seo-toolkit on next sync.
