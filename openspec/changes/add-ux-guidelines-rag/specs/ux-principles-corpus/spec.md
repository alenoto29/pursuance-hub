## ADDED Requirements

### Requirement: Bounded incremental crawl
The pipeline SHALL crawl the three approved text sources (lawsofux.com, uidesign.tips/ui-tips, uxgoodpatterns.com) within fixed bounds and SHALL NOT re-fetch unchanged pages on subsequent runs.

#### Scenario: First run fetches and caches
- **WHEN** the crawl runs for the first time
- **THEN** each fetched URL is stored in `.crawl_cache/` keyed by SHA1 of the URL
- **AND** a harvest log records urls_in, fetched, cache_hits, and dropped (with reasons)

#### Scenario: Second run serves from cache
- **WHEN** the crawl runs again with no source changes
- **THEN** fetched count is ~0 and cache_hits covers the prior URL set

#### Scenario: Crawl stays bounded
- **WHEN** following links from a seed URL
- **THEN** the crawler follows at most 1 hop, stays same-domain, and stops at the per-site page cap
- **AND** any page skipped for exceeding bounds is recorded in the log

### Requirement: Content-hash-gated distill
The pipeline SHALL distill each crawled page into structured rules using Sonnet, and SHALL re-distill a page only when its content hash changed since the last run.

#### Scenario: Unchanged page skips distill
- **WHEN** a page's content hash matches the cached hash
- **THEN** the cached distilled rules are reused and no model tokens are spent on it

#### Scenario: Changed page re-distills
- **WHEN** a page's content hash differs from the cached hash
- **THEN** the page is re-distilled and the cache (hash + rules) is updated

### Requirement: Curated corpus schema
The pipeline SHALL produce `ux-principles.json` where every rule contains `id`, `principle`, `summary`, `applies_to`, `when`, `action`, `source_url`, and `related`, and `applies_to` values SHALL come from the controlled component vocabulary.

#### Scenario: Rule completeness
- **WHEN** the corpus is built
- **THEN** every rule has all required fields non-empty
- **AND** every `applies_to` tag exists in `component-vocab.md`

#### Scenario: Source attribution preserved
- **WHEN** a rule is distilled from a third-party page
- **THEN** its `source_url` points to the originating page and the `summary`/`action` are rephrased (not verbatim copy)

### Requirement: Controlled component vocabulary
The pipeline SHALL maintain `component-vocab.md`, a fixed kebab-case tag list of component types seeded from existing FIGMA and components-library components and approved by a human before corpus build.

#### Scenario: Vocabulary gates tags
- **WHEN** the distill step assigns an `applies_to` tag not in the vocabulary
- **THEN** the build flags it for human review rather than silently accepting it

### Requirement: Derived knowledge graph
The pipeline SHALL regenerate a knowledge graph from the corpus via graphify, and the graph SHALL be a derived artifact never edited by hand.

#### Scenario: Graph regenerated from corpus
- **WHEN** the corpus changes and the graph step runs
- **THEN** `graph.json` and its html are rebuilt from `ux-principles.json`
- **AND** rule-to-rule `related` links are traversable in the graph

### Requirement: Portable export
The pipeline SHALL copy the built corpus and graph into `work/seo/team-kit/skills/ppn-design-system/data/` so the shared skill is self-contained.

#### Scenario: Export after build
- **WHEN** the corpus and graph are built
- **THEN** the built `ux-principles.json` and graph artifacts are copied into the team-kit skill `data/` directory
