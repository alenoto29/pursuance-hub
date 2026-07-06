## ADDED Requirements

### Requirement: Component resolution by display_name
The skill SHALL resolve a component request to a specific `components/<id>/` directory by matching the Italian `display_name` from `meta.json` case-insensitively. If no exact match is found, the skill SHALL list all available components grouped by cluster and ask the colleague to pick one before proceeding.

#### Scenario: Exact match found
- **WHEN** the colleague writes "mettimi Lista passaggi stilizzata con numeri sotto H2 'Come funziona'"
- **THEN** the skill matches `display_name: "Lista passaggi stilizzata con numeri"` → `steps-list-2`, reads `code.html` and `meta.json`, and proceeds to insertion without further questions

#### Scenario: No exact match
- **WHEN** the colleague writes a component name that does not match any `display_name`
- **THEN** the skill emits a grouped list of all 21 components (by cluster) and asks the colleague to confirm the intended component before producing any HTML

### Requirement: Insertion contract — markup byte-identical to donor
The skill SHALL output component markup byte-identical to `components/<id>/code.html` with only these three classes of changes permitted: (1) visible text content reformulated exclusively from the target section brief or existing page content, (2) anchor `id` attributes deduplicated against ids already present in the target page, (3) link `href` attributes flagged with `<!-- SWAP LINK -->` comment when donor href is kept, or replaced only if the colleague explicitly provided the new URL. Any required number the colleague did not supply MUST be emitted as `[DA COMPILARE]`, never fabricated.

#### Scenario: Text reformulation from section brief
- **WHEN** Scenario A is triggered with a section brief containing "Attivazione luce A2A: richiede 3 step: contatto, verifica contatore, attivazione"
- **THEN** the skill rewrites step titles and descriptions using only those facts, without inventing details not present in the brief

#### Scenario: Link preservation
- **WHEN** `code.html` contains `<a href="/offerte-luce/">Confronta offerte</a>`
- **THEN** the output contains the same href with `<!-- SWAP LINK -->` appended, not a rewritten URL

#### Scenario: Missing number placeholder
- **WHEN** the component expects a number (e.g. days, price) and the brief does not provide it
- **THEN** the output contains `[DA COMPILARE]` in that position, never a fabricated value

### Requirement: carried_styles always embedded in output
The skill SHALL read `carried_styles` from `meta.json` and embed them as an inline `<style>` block in the output. For `type: "ppn"` components, `carried_styles` is empty and no style block is emitted.

#### Scenario: raw component with carried_styles
- **WHEN** the colleague requests `steps-list-2` (which has 5 CSS rules in `carried_styles`)
- **THEN** the output includes a `<style>` block with those exact rules before the `<ol>` markup

#### Scenario: ppn component (shortcode)
- **WHEN** the colleague requests `deals-list-1` (type: ppn, carried_styles: [])
- **THEN** no `<style>` block is emitted; only the shortcode markup

### Requirement: Scenario A — standalone output for new pages
When the target page does not exist yet, the skill SHALL return the adapted component HTML (with embedded styles) suitable for pasting into a page brief or draft. The colleague provides the section brief (H2 topic + info) in the same request.

#### Scenario: Component from brief
- **WHEN** colleague provides section brief and requests a component with no existing page HTML
- **THEN** skill returns: (1) `<style>` block if needed, (2) component HTML with text from brief, (3) `---` delimiter, (4) review checklist

### Requirement: Scenario B — whole-page return for existing pages
When the colleague pastes an existing page's Content HTML, the skill SHALL return the **entire modified Content** with the component inserted immediately after the specified heading section, so the colleague can paste the output directly back into WP as a single operation.

#### Scenario: Insert after heading
- **WHEN** colleague pastes full Content HTML and says "inserisci sotto H2 'Come funziona'"
- **THEN** skill returns the whole Content with component placed after the closing block of that H2 section, preserving all other content unchanged

#### Scenario: Anchor id collision
- **WHEN** the component carries `id="faq"` and the pasted Content already contains `id="faq"`
- **THEN** the inserted component's id is renamed to `id="faq-2"` and any internal `href="#faq"` within the component updated accordingly; the rename is reported in the review checklist

### Requirement: Review checklist after every output
Every skill response SHALL end with a review checklist (after a `---` delimiter, separate from the HTML) listing: which component was inserted, what visible text was written and which source facts it derives from, any anchor id renames performed, and any links flagged for manual swap. The HTML block above the delimiter MUST be paste-clean (no review content inside it).

#### Scenario: Output structure
- **WHEN** any insertion completes
- **THEN** response structure is: [HTML output] → `---` → `## Review` → checklist bullets

### Requirement: Automatic trigger via CLAUDE.md keywords
The skill MUST be invoked before any response when the colleague's message contains any component `display_name` from the library OR any of the trigger phrases: "mettimi", "inserisci componente", "aggiungi componente", "inserisci [nome componente]". This enforcement lives in `work/seo/components-library/CLAUDE.md` so that a cloned repo requires zero additional setup.

#### Scenario: Keyword trigger fires
- **WHEN** a colleague working in the cloned repo writes "mettimi Tabella comparativa stilizzata sotto H2 'Confronto tariffe'"
- **THEN** Claude reads `skills/component-inserter/SKILL.md` before producing any response, and the full insertion contract applies

#### Scenario: No trigger — unrelated message
- **WHEN** a colleague asks a question unrelated to component insertion (e.g. "cos'è il GSE?")
- **THEN** the skill is NOT invoked; Claude responds normally
