## ADDED Requirements

### Requirement: Page profile route
The dashboard SHALL provide a hash route `#page?u=<normalized-url>` rendering a unified per-page view with four sections: content metrics, GSC performance (clicks, impressions, top queries for the page), Screaming Frog crawl data, and internal linking (inlinks/outlinks). Sections whose dataset lacks the URL SHALL render an explicit "no data" state.

#### Scenario: Profile of fully-covered page
- **WHEN** the user navigates to `#page?u=/offerte-luce`
- **THEN** all four sections render with that page's data and the page title appears as heading

#### Scenario: Profile of content-only page
- **WHEN** the URL exists only in the content inventory
- **THEN** the content section renders and GSC/SF/linking sections show "no data" without errors

### Requirement: Every URL is a drill-down link
Every URL cell in every table (Content, GSC pages, Screaming Frog, internal linking) SHALL link to that URL's page profile.

#### Scenario: Click-through from GSC table
- **WHEN** the user clicks a URL row in the GSC pages table
- **THEN** the app navigates to `#page?u=<that-url>` and the profile renders

### Requirement: Global command palette
Pressing `cmd+K` (or `ctrl+K`) SHALL open a palette searching page URLs/titles from `pages-index.json` plus tab names; substring match, keyboard navigable; Enter opens the page profile or tab; Esc closes.

#### Scenario: Find page by title fragment
- **WHEN** the user opens the palette and types "octopus"
- **THEN** matching pages list within 100ms and Enter navigates to the selected page profile
