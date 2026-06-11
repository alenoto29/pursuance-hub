## ADDED Requirements

### Requirement: Content ingest from WP export
`ingest/ingest_content.py` SHALL parse the WordPress export CSV (`Title, wysiwyg-intro, Content, Permalink`) and write `data/content.json` with one record per page containing: normalized URL, title, word count, heading count by level, internal link count, external link count, list of `ppn-*` shortcodes used, and Gulpease readability score. Page bodies SHALL NOT be written to output (metrics only).

#### Scenario: Full export ingested
- **WHEN** `python3 ingest/ingest_content.py work/nrj0export-09-06.csv` runs against the 4770-row export
- **THEN** `data/content.json` contains 4770 records with all metric fields populated and the script prints a summary (pages, parse failures)

#### Scenario: Shortcodes excluded from word count
- **WHEN** a page body contains `[ppn-deal ...]` or other shortcode markup
- **THEN** shortcode tags are stripped before word counting and the shortcode name appears in the page's shortcode list

#### Scenario: Malformed row
- **WHEN** a row has empty Content or unparseable HTML
- **THEN** the record is kept with metrics set to 0/empty, flagged `parse_ok: false`, and counted in the summary — the script SHALL NOT crash

### Requirement: Content tab UI
The dashboard SHALL render a Content tab with KPI tiles (total pages, thin pages < 300 words, pages without `ppn-cta`, average Gulpease) and a virtualized, searchable, sortable table of the inventory, following the existing tab pattern (lazy fetch, hash routing).

#### Scenario: Tab opens lazily
- **WHEN** the user clicks the Content tab for the first time
- **THEN** `data/content.json` is fetched, KPI tiles and the virtualized table render, and subsequent visits use the cached data

#### Scenario: Search filters full dataset
- **WHEN** the user types in the Content search box
- **THEN** the table filters across all 4770 records (not only rendered rows) on URL and title
