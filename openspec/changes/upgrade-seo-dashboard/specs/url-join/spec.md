## ADDED Requirements

### Requirement: URL normalization contract
A shared `ingest/lib_urls.py` SHALL expose `normalize(url)` applying: lowercase, strip scheme and host, strip query string and fragment, strip trailing slash (root stays `/`). All ingest scripts that emit URLs into join artifacts SHALL use this function.

#### Scenario: Equivalent URLs match
- **WHEN** `https://www.papernest.it/Offerte-Luce/?utm=x` and `/offerte-luce` are both normalized
- **THEN** both produce `/offerte-luce`

### Requirement: Per-URL join index
Ingest SHALL produce `data/pages-index.json` mapping each normalized URL to its title and per-dataset presence with key metrics (content: words/Gulpease/CTA/headings/internal links; GSC: clicks/impressions/CTR/position for the join period, summing URL variants that normalize to the same key; internal-linking: category + anchor count; SF: anchor-gap membership — the SF dataset has no per-URL crawl metrics, its source is the linking DB). The join SHALL be computed at ingest time; runtime JS SHALL only perform lookups.

#### Scenario: Page present in all datasets
- **WHEN** a URL exists in content, GSC, SF and internal-linking data
- **THEN** its index entry carries key metrics from all four sources

#### Scenario: Partial coverage preserved
- **WHEN** a URL exists only in the content inventory
- **THEN** the entry is kept with the other sources marked absent — no URL is dropped for being unmatched

### Requirement: Match-rate report
The join step SHALL print per-dataset match rates (share of content URLs found in GSC/SF/linking) and SHALL exit non-zero if any rate is below 50%, signalling a normalization bug rather than a data property.

#### Scenario: Healthy join
- **WHEN** the join runs on current data
- **THEN** match rates print per dataset and exit code is 0
