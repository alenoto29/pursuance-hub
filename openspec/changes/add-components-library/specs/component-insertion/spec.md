# component-insertion

## ADDED Requirements

### Requirement: Insertion contract
Inserting a component into a target page SHALL preserve the component's markup and styles **byte-identical to the donor's `Content` slice** (which makes the output Gutenberg-correct by construction), changing only: visible text content (reformulated exclusively from the target page's existing content — no invented facts), and anchor ids (deduplicated against ids already present in the target page). Link/CTA hrefs MUST NOT be invented or silently rewritten — donor hrefs are kept and **flagged for manual swap**. Any required number the colleague did not supply MUST be emitted as a `[DA COMPILARE]` placeholder, never fabricated. Live URLs MAY be read for context but MUST NOT be the modification target.

#### Scenario: Scenario 1 — page does not exist yet
- **WHEN** the colleague asks for a component with no existing page provided
- **THEN** the output is the component's markup/styles unchanged, visible text reformulated to the colleague's stated topic, hrefs flagged and missing numbers placeholdered

#### Scenario: Scenario 2 — page exists, insert under a heading
- **WHEN** the colleague pastes the target page's full `Content` HTML and says "inserisci accordion-2 sotto l'H2 'Voltura'"
- **THEN** the output is the **whole modified page `Content`** (one paste back into WP) with the component placed immediately after that H2 section, structure byte-identical, content rewritten only from facts already on the page

#### Scenario: Anchor id collision
- **WHEN** the component carries `id="faq"` and the target page already contains `id="faq"`
- **THEN** the inserted component's id is renamed (e.g. `faq-2`) and any internal references to it updated

### Requirement: (Deferred) Claude Code skill with QA gates
A skill in `work/seo/skills/` MAY implement the insertion contract for Claude Code use (Alessandro only), taking `<component-id>, <target page Content>, <position>`, reading `components/<id>/`, and refusing to output until QA gates pass: (1) style collision — carried styles vs target page classes, namespacing on conflict; (2) duplicate anchor ids; (3) component markup in output is byte-identical to `code.html` modulo allowed changes; (4) output HTML is well-formed. The skill SHALL respond in caveman:ultra style and be registered in `personal/skills/ROUTING.md`. This is a deferred superset of the portable copy-prompt (the canonical surface) — built only if the prompt proves insufficient.

#### Scenario: Style collision detected
- **WHEN** carried style `.box { … }` conflicts with an existing `.box` rule in the target page
- **THEN** the skill namespaces the carried rules and the component's class attributes (e.g. `.cl-accordion-2-box`) and reports the rename

#### Scenario: QA gate failure
- **WHEN** any gate fails and cannot be auto-fixed
- **THEN** the skill reports the failure explicitly instead of emitting broken HTML

### Requirement: Human review gate before publish
Every insertion output SHALL end with a review flag listing: what content was written, which facts it derives from on the target page, and any renames performed — for colleague approval before pasting into WP.

#### Scenario: Output footer
- **WHEN** an insertion completes
- **THEN** the response includes a short review checklist separate from the HTML payload (so the HTML itself stays paste-clean)
