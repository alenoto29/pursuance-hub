# component-insertion

## ADDED Requirements

### Requirement: Insertion contract
Inserting a component into a target page SHALL preserve the component's markup and styles byte-identical, changing only: text content (reformulated exclusively from the target page's existing content — no invented facts), link hrefs, and anchor ids (deduplicated against ids already present in the target page). The input and output are the target page's editor-source HTML (full page, round-trippable into the WP editor). Live URLs MAY be read for context but MUST NOT be the modification target.

#### Scenario: Insert under a heading
- **WHEN** the request is "insert accordion-2 under H2 'Voltura'" with the target page's editor HTML provided
- **THEN** the output is the full editor HTML with the component placed immediately after that H2 section's existing content, structure unchanged, accordion content rewritten only from facts already on the page

#### Scenario: Anchor id collision
- **WHEN** the component carries `id="faq"` and the target page already contains `id="faq"`
- **THEN** the inserted component's id is renamed (e.g. `faq-2`) and any internal references to it updated

### Requirement: Claude Code skill with QA gates
A skill in `work/skills/` SHALL implement the insertion contract for Claude Code use, taking `<component-id>, <target page HTML>, <position>`, reading `components/<id>/`, and refusing to output until QA gates pass: (1) style collision — carried styles vs target page classes, namespacing on conflict; (2) duplicate anchor ids; (3) component markup in output is byte-identical to `code.html` modulo allowed changes; (4) output HTML is well-formed. The skill SHALL respond in caveman:ultra style and be registered in `personal/skills/ROUTING.md`.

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
