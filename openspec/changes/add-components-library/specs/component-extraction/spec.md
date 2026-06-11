# component-extraction

## ADDED Requirements

### Requirement: Candidate scan
The system SHALL scan all split pages and report reusable component candidates — `ppn-*` shortcode usages and recurring raw-HTML blocks (styled `<div>`/`<table>`/button groups) — with frequency counts and example donor pages, so a human picks the v1 set.

#### Scenario: Scan run
- **WHEN** `01_scan_candidates.py` runs over `pages/`
- **THEN** it emits a ranked candidate report (type, occurrence count, 3 example slugs) covering at least the known `ppn-*` families (accordion, deal, cta, callout, highlight) and raw-HTML patterns

### Requirement: Extract component as self-contained unit
The system SHALL extract each chosen component from its donor page into `components/<id>/` containing `code.html` (the component's editor-source markup, verbatim) and `meta.json` (`id`, `name`, `type: raw|ppn`, `donor_slug`, `donor_url`, `selector_hint`, `carried_styles`, `classes_used`). Component IDs follow `<type>-<n>`, assigned once, never renumbered.

#### Scenario: Raw component with style dependency
- **WHEN** a chosen component uses class `x` and the donor page has a `<style>` block defining `.x`
- **THEN** `meta.json.carried_styles` contains the matched CSS rules and `code.html` contains the markup unchanged

#### Scenario: ppn component
- **WHEN** a chosen component is a `ppn-*` shortcode block
- **THEN** `type` is `ppn` and `carried_styles` is empty (theme-rendered)

#### Scenario: Unresolved class
- **WHEN** a component uses a class not defined in the donor page's `<style>` blocks nor inline
- **THEN** extraction records it under `meta.json.unresolved_classes` and prints a warning (theme-level class, assumed global)

### Requirement: Re-extraction against a new export
The system SHALL support re-running extraction on a newer export: each component is re-located in its donor page by structural fingerprint; if not found, the component is flagged for manual re-pick instead of silently keeping stale code.

#### Scenario: Donor page changed
- **WHEN** re-extraction cannot locate `accordion-2` in its donor page
- **THEN** the run completes for other components and lists `accordion-2` as STALE in its summary, leaving the previous `code.html` untouched
