# component-library-build

## ADDED Requirements

### Requirement: Generate a single self-contained two-pane library file
The system SHALL generate one self-contained `library.html` from `components/`, with photos base64-inlined so the single file is fully portable (opens offline in any browser; only donor links require network). The layout MUST be two-pane: a left pane listing the fixed cluster taxonomy, and a right pane showing the variant cards of the selected cluster. Each variant card MUST show: photo, Italian `display_name`, internal id, donor-page link, expandable code block, and a "Copia prompt" button. The library MUST be fully regenerated on each build (never hand-edited).

#### Scenario: Build run
- **WHEN** `build_library.py` runs with the v1 components present
- **THEN** `library.html` is a single file with every photo inlined, components grouped under their `cluster` in the left pane, each card's code matching its `components/<id>/code.html` exactly, and missing photos rendering a placeholder (build does not fail)

#### Scenario: Cluster navigation
- **WHEN** a colleague selects a cluster (e.g. "Accordion") in the left pane
- **THEN** the right pane shows only that cluster's variant cards, each labelled by its Italian `display_name`

### Requirement: Portable copy-prompt per component
Each card's copy-prompt SHALL be a self-sufficient instruction block working when pasted into Claude, GPT, or Gemini, containing: the insertion contract for both scenarios (structure/markup byte-identical to the donor slice — Gutenberg-correct by construction; only visible text, hrefs, anchor ids may change; ids deduped against target page), the content rule (reformulate target-page content only, no new facts; **links/CTA targets flagged for manual swap, never invented**; missing numbers emitted as `[DA COMPILARE]`), the caveman:ultra response-style directive, the component code in a fenced block, carried styles if any, and a final self-check instruction.

#### Scenario: Copy-prompt round trip (existing page)
- **WHEN** a colleague copies the prompt for `accordion-2`, pastes it into any LLM together with the target page's full `Content` HTML and "inserisci sotto l'H2 'Voltura'"
- **THEN** the prompt alone (no other context) suffices for the LLM to return the **whole modified page `Content`** with the accordion's markup/styles unchanged, content reformulated from the target page, and any href/number left flagged or placeholdered

### Requirement: Local distribution for v1 (no hosting infra)
The library SHALL ship as a local single file for v1 — shared via Slack/drive, no deploy. Hosting on Fly.io is deferred; if later promoted, the same generated file is served statically.

#### Scenario: Colleague access
- **WHEN** a colleague opens the `library.html` file sent to them
- **THEN** the full library loads with all photos rendering offline, no infra or login required
