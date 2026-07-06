# Design: add-components-library

## Context

papernest.it pages live in WordPress as raw HTML inside custom-HTML blocks (Gutenberg comments nearly absent: 15/1017 pages). Styling is mostly inline `style=""` attributes (776 pages) plus per-page `<style>` blocks (488 pages). A `ppn-*` shortcode ecosystem (accordion, deal, cta, callout…) is theme-rendered and works on any page with zero CSS to carry. The team edits pages by pasting editor-source HTML — never via WP API.

Source of truth for all page code: WP CSV export (`Title, wysiwyg-intro, Content, Permalink`; 4367 rows, 1017 non-empty). Colleagues use mixed LLMs (Claude, GPT, Gemini) and have no repo access.

Design decisions were locked in a grill-me session (2026-06-11) and **refined in a second grill-me session (2026-06-16)** — see decisions 6, 7, 9, 10 and the updated non-goals/open-questions for what changed.

## Goals / Non-Goals

**Goals:**
- One browsable URL where any colleague picks a component and gets a copy-paste prompt that works in their LLM of choice, first shot.
- Deterministic pipeline from CSV export → library: re-export → re-run → library current. No hand-edited artifacts.
- Insertion preserves component structure exactly (visual consistency sitewide) and never invents content.

**Non-Goals:**
- Authoring NEW components (that stays under the design-system gate).
- WP API integration / auto-publish — colleague pastes result back manually.
- Hosting infra for v1 (local single-file HTML; Fly.io deferred — see decision 6).
- Covering all 1017 pages — only donor pages of chosen components are committed.

## Decisions

1. **Library = generated artifact, exports = source of truth.** `library.html` is built by script from `components/`; `components/` is extracted by script from `pages/`; `pages/` is split from the CSV. Nothing hand-edited → no drift. Alternative rejected: hand-maintained gallery with code copies (drifts immediately).

2. **Code embedded in the hosted gallery (not pointer-only).** Colleagues on GPT/Gemini have no repo access, so each gallery entry carries the full component code + copy-prompt. Drift handled by regeneration, not by indirection. (This reverses an earlier pointer-only idea, deliberately.)

3. **Round-trip on editor-source HTML.** Colleague pastes the page's WP editor HTML; LLM returns modified editor HTML; colleague pastes back. Live rendered HTML is never the modification target (theme wrappers/lazy-load make it non-round-trippable). Live URLs may be *read* for context only.

4. **Style-dependency detection at extraction time.** Extractor collects classes/ids used by the component, resolves them against the donor page's `<style>` blocks, and stores matched rules in `meta.json` (`carried_styles`). Components classified `raw` (inline styles, fully portable) or `ppn` (theme-rendered, zero CSS to carry). This is the first-shot guarantee for the 488 pages using `<style>` blocks.

5. **Insertion contract: structure frozen, content swapped.** Markup + styles **byte-identical to the donor's `Content` slice** — this is what makes the output Gutenberg-correct by construction (the `Content` column is the WP editor source; some pages carry `wp:` block comments, most are raw HTML + `ppn-*` shortcodes — preserve whatever the donor had, verbatim). Only these change: visible text, link hrefs, anchor ids (deduped against target page). Text is *reformulated from the target page only* — no new facts (regulated energy domain). **Links/CTA targets are flagged for manual swap, never invented** (a wrong papernest URL = 404; colleagues in a generic chat lack the internal-link DB). Missing facts/numbers emitted as `[DA COMPILARE]`, never hallucinated. LLM responses in caveman:ultra style. *(2026-06-16: links downgraded from "may be rewritten" to "flagged only".)*

6. **Hosting: local single-file `library.html` for v1.** One self-contained HTML with photos base64-inlined; shared via Slack/drive, opens offline in any browser, zero infra. *(2026-06-16: reversed the original Fly.io static-app decision — the portable-prompt model means colleagues don't need an always-live URL; promote to Fly.io only if "always-latest" becomes a real need.)*

7. **Portable copy-prompt is the primary deliverable; CC skill deferred.** The team uses mixed LLMs with no repo access (decision B), so the canonical surface is a self-contained copy-prompt per component, working pasted into any chat. It covers two scenarios: **(1)** page does not exist → emit component with text reformulated to the target topic; **(2)** page exists → colleague pastes the prompt + the page's full `Content`, and the model returns the **whole modified page `Content`** (one paste back, model owns anchor-collision safety). A Claude Code skill in `work/seo/skills/` for Alessandro is an optional superset (adds automated QA gates) — built only if the prompt proves insufficient. *(2026-06-16: skill demoted from co-primary to deferred-optional; whole-page return for scenario 2 locked.)*

8. **Component IDs stable and human-citable.** `<type>-<n>` (e.g. `accordion-2`, `cta-1`), assigned once at extraction, never renumbered. Colleagues see an Italian `display_name` (in `meta.json`); the `id` stays internal for the pipeline. New components append.

9. **Library UI = two-pane, cluster → variants.** Left pane = a **fixed cluster taxonomy** (~9: Accordion, Callout/Box, CTA, Deals, Table, Cards, Nav, Carousel, Help) that grows only by deliberate addition; right pane = the variant cards of the selected cluster (photo + display_name + donor link + code + "Copia prompt"). `meta.json` gains `cluster` + `display_name`. *(2026-06-16: replaced the original flat-card gallery.)*

10. **v1 set = 14 already extracted ∪ everything in `photo_components/`.** The cropped screenshots in `photo_components/<page>/` are already one-per-component and serve as the v1 photo assets; each `<page>` dir name maps deterministically to a single donor slug, from which the component code is extracted (byte-identical to that page's `Content` slice). Ambiguous tail dirs (`a2a-madre`, `plenitude-offerte`) confirmed with Alessandro at extraction. *(2026-06-16: photos are no longer shot manually later — the by-page screenshots define and illustrate the set.)*

## Risks / Trade-offs

- [Donor page edited in WP after extraction] → library regenerates from a *new* export; IDs keyed to component, not page byte-offsets; extractor re-locates by structural fingerprint, falls back to flagging for manual re-pick.
- [Class collision: target page already defines a class the component carries] → skill QA gate detects and namespaces the carried rules (`.cl-accordion-2 …`); portable prompt instructs the LLM to check and rename.
- [Colleague's LLM ignores "structure frozen" rule] → copy-prompt puts the component code in a fenced block with explicit "do not modify markup/styles" + a final self-check instruction; residual risk accepted (human review gate before publish).
- [CSV is a point-in-time snapshot (09-06)] → acceptable: components change rarely; refresh = drop new CSV in, re-run pipeline.
- [Screenshots in `photo_components/` go stale] → structure is frozen by contract, so a photo changes only when its component is re-extracted; re-crop then.
- [Scenario 2 whole-page return is large for big pages] → `Content` is editor HTML, normally fine; if a page is huge the colleague can fall back to snippet-only placement (accepted edge case).
- [Wrong donor slug for ambiguous `photo_components` dir] → Alessandro confirms the tail cases at extraction; deterministic for the rest.

## Migration Plan

Greenfield — no migration. v1 ships as a local file (no deploy). If promoted to Fly.io later: `fly launch` once, `fly deploy` per rebuild, rollback = previous release.

## Open Questions

- Exact donor slug for `photo_components/a2a-madre` and `plenitude-offerte` (resolve at extraction).
- Whether any photo_components component duplicates one of the existing 14 (dedup at extraction).
