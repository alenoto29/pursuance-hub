# component-library-build

## ADDED Requirements

### Requirement: Generate static gallery from components
The system SHALL generate `library.html` (single static file + `photos/`) from `components/`, with one card per component showing: photo, name, ID, donor-page link, expandable code block, and a copy-prompt button. The gallery MUST be fully regenerated on each build (never hand-edited) and MUST work offline except donor links.

#### Scenario: Build run
- **WHEN** `build_library.py` runs with 15 components present
- **THEN** `library.html` contains 15 cards, each card's code matches its `components/<id>/code.html` exactly, and missing photos render a placeholder (build does not fail)

### Requirement: Portable copy-prompt per component
Each card's copy-prompt SHALL be a self-sufficient instruction block working when pasted into Claude, GPT, or Gemini, containing: the insertion contract (structure frozen — markup/styles byte-identical; only text, hrefs, anchor ids may change; ids deduped against target page), the content rule (reformulate target-page content only, no new facts, flag for human review), the caveman:ultra response-style directive, the component code in a fenced block, carried styles if any, and a final self-check instruction.

#### Scenario: Copy-prompt round trip
- **WHEN** a colleague copies the prompt for `accordion-2`, pastes it into any LLM together with a target page's editor HTML and "insert under H2 'Voltura'"
- **THEN** the prompt alone (no other context) suffices for the LLM to return the full modified editor HTML with the accordion's markup/styles unchanged and content reformulated from the target page

### Requirement: Hosted on a stable URL
The gallery SHALL be deployed as a tiny static Fly.io app (separate from papernest-outreach), redeployed on each library rebuild.

#### Scenario: Colleague access
- **WHEN** a colleague opens the Fly URL
- **THEN** the current gallery loads with photos, with no login (unless auth is later required)
