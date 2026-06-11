# Design: add-components-library

## Context

papernest.it pages live in WordPress as raw HTML inside custom-HTML blocks (Gutenberg comments nearly absent: 15/1017 pages). Styling is mostly inline `style=""` attributes (776 pages) plus per-page `<style>` blocks (488 pages). A `ppn-*` shortcode ecosystem (accordion, deal, cta, callout…) is theme-rendered and works on any page with zero CSS to carry. The team edits pages by pasting editor-source HTML — never via WP API.

Source of truth for all page code: WP CSV export (`Title, wysiwyg-intro, Content, Permalink`; 4367 rows, 1017 non-empty). Colleagues use mixed LLMs (Claude, GPT, Gemini) and have no repo access.

All design decisions below were locked in a grill-me session (2026-06-11).

## Goals / Non-Goals

**Goals:**
- One browsable URL where any colleague picks a component and gets a copy-paste prompt that works in their LLM of choice, first shot.
- Deterministic pipeline from CSV export → library: re-export → re-run → library current. No hand-edited artifacts.
- Insertion preserves component structure exactly (visual consistency sitewide) and never invents content.

**Non-Goals:**
- Authoring NEW components (that stays under the design-system gate).
- WP API integration / auto-publish — colleague pastes result back manually.
- Automated screenshots (deferred; manual for v1's ~15 components).
- Covering all 1017 pages — only donor pages of chosen components are committed.

## Decisions

1. **Library = generated artifact, exports = source of truth.** `library.html` is built by script from `components/`; `components/` is extracted by script from `pages/`; `pages/` is split from the CSV. Nothing hand-edited → no drift. Alternative rejected: hand-maintained gallery with code copies (drifts immediately).

2. **Code embedded in the hosted gallery (not pointer-only).** Colleagues on GPT/Gemini have no repo access, so each gallery entry carries the full component code + copy-prompt. Drift handled by regeneration, not by indirection. (This reverses an earlier pointer-only idea, deliberately.)

3. **Round-trip on editor-source HTML.** Colleague pastes the page's WP editor HTML; LLM returns modified editor HTML; colleague pastes back. Live rendered HTML is never the modification target (theme wrappers/lazy-load make it non-round-trippable). Live URLs may be *read* for context only.

4. **Style-dependency detection at extraction time.** Extractor collects classes/ids used by the component, resolves them against the donor page's `<style>` blocks, and stores matched rules in `meta.json` (`carried_styles`). Components classified `raw` (inline styles, fully portable) or `ppn` (theme-rendered, zero CSS to carry). This is the first-shot guarantee for the 488 pages using `<style>` blocks.

5. **Insertion contract: structure frozen, content swapped.** Markup + styles byte-identical except: text content, link hrefs, anchor ids (deduped against target page). Content is *reformulated from the target page only* — no new facts (regulated energy domain), output flagged for human review. LLM responses in caveman:ultra style (token economy, instruction embedded in the copy-prompt and the skill).

6. **Hosting: tiny dedicated Fly.io static app.** One `index.html` + `photos/`. Separate from papernest-outreach (different audience, different deploy cadence). Alternative rejected: static route inside outreach backend (couples unrelated deploys).

7. **Two consumption paths, one contract.** (a) Portable copy-prompt in the gallery for any LLM; (b) Claude Code skill in `work/skills/` for Alessandro, same rules plus automated QA gates (style collision, duplicate anchors, HTML validity). The copy-prompt is the canonical contract; the skill is a superset.

8. **Component IDs stable and human-citable.** `<type>-<n>` (e.g. `accordion-2`, `cta-1`), assigned once at extraction, never renumbered — colleagues will refer to them verbally. New components append.

## Risks / Trade-offs

- [Donor page edited in WP after extraction] → library regenerates from a *new* export; IDs keyed to component, not page byte-offsets; extractor re-locates by structural fingerprint, falls back to flagging for manual re-pick.
- [Class collision: target page already defines a class the component carries] → skill QA gate detects and namespaces the carried rules (`.cl-accordion-2 …`); portable prompt instructs the LLM to check and rename.
- [Colleague's LLM ignores "structure frozen" rule] → copy-prompt puts the component code in a fenced block with explicit "do not modify markup/styles" + a final self-check instruction; residual risk accepted (human review gate before publish).
- [CSV is a point-in-time snapshot (09-06)] → acceptable: components change rarely; refresh = drop new CSV in, re-run pipeline.
- [Manual screenshots go stale] → structure is frozen by contract, so photos change only when a component is re-extracted; regenerate photo then.

## Migration Plan

Greenfield — no migration. Deploy = `fly launch` once, `fly deploy` on each library rebuild. Rollback = previous Fly release.

## Open Questions

- Final pick of the ~15 v1 components (Alessandro chooses from scan candidates).
- Fly app name + whether it needs basic auth (internal tool, papernest pages are public anyway → default: no auth).
