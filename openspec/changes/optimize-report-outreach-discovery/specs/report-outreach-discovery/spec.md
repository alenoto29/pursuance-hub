# report-outreach-discovery

## ADDED Requirements

### Requirement: Out-of-context page harvesting
Page fetching and content extraction SHALL run as a deterministic Python step (`tools/00c_harvest.py`, using crawl4ai) outside the model's conversation context. Raw page HTML SHALL NOT enter the model token stream. The harvester SHALL take a list of URLs and produce a compact `raw_candidates.json` containing only extracted fields (name, article url, date, title, byline/author page). The model SHALL read only this compact file.

#### Scenario: HTML never enters context
- **WHEN** discovery needs the content of 300 article pages
- **THEN** Python (crawl4ai) downloads and extracts them, writes a compact JSON, and the model reads only that JSON — total model `cache_read` stays flat regardless of page count

#### Scenario: No model fetch path
- **WHEN** any page must be fetched during discovery
- **THEN** the harvester is the only component that fetches it; no `WebFetch` call occurs in the model loop

### Requirement: Structural WebFetch guard on discovery
The discovery subagent SHALL be spawned with a tool allowlist of `[WebSearch, Write]` only. `WebFetch` SHALL NOT be available to the discovery subagent, making in-context HTML accumulation structurally impossible rather than merely discouraged.

#### Scenario: Discovery cannot WebFetch
- **WHEN** the discovery subagent runs
- **THEN** its tool set excludes WebFetch, so it can only collect URLs (WebSearch) and write the URL list (Write)

### Requirement: Hybrid URLs-only discovery
Discovery SHALL use native WebSearch to find article URLs (for recall) but SHALL collect URLs only, never page bodies. It SHALL write `.tmp/urls.json` containing URLs plus minimal metadata (no HTML). Both dashboard-shortlist enrichment and open new-journalist discovery SHALL go through this URLs-only path.

#### Scenario: URLs only, no bodies
- **WHEN** discovery finds candidate articles
- **THEN** it records their URLs in `urls.json` and does not retrieve or store page bodies

### Requirement: Deterministic extraction with disk cache
The harvester SHALL extract evidence deterministically using crawl4ai (CSS/XPath schema where available, BM25 relevance trim) and SHALL cache fetched pages on disk so re-runs do not re-download. The disk cache SHALL consume zero model tokens. Extraction failure on a URL SHALL drop that URL with a logged reason, not invent content.

#### Scenario: Re-run hits disk cache
- **WHEN** the harvester runs twice on the same URL list
- **THEN** the second run serves pages from disk cache, performs no new downloads for cached URLs, and spends zero model tokens

#### Scenario: Unparseable page dropped, not invented
- **WHEN** crawl4ai cannot extract a byline/date from a page
- **THEN** that candidate is dropped or left with empty evidence and the URL is logged — no fabricated author, date, or title

### Requirement: Free-only backends
Discovery and extraction SHALL use only free, no-paid-key backends (native WebSearch, crawl4ai, optional ddgs / Google News RSS / seed RSS / Jina Reader). No paid search API (e.g. Exa, Tavily paid, Serper) SHALL be introduced. No new paid API key SHALL be required to run the skill.

#### Scenario: No paid key required
- **WHEN** a team member runs the skill from a clean checkout
- **THEN** discovery and harvesting work with zero paid API keys configured

### Requirement: Discovery cost ceiling
The discovery + harvest + judge path SHALL cost at most $0.50 per report in model tokens. The eval SHALL record per-stage cost so regressions above the ceiling are caught before deploy.

#### Scenario: Cost ceiling enforced in eval
- **WHEN** an eval run completes
- **THEN** its recorded total model cost is compared against the $0.50/report ceiling and a run exceeding it is flagged for tuning before deploy

### Requirement: Judge step is the only model cost
After harvesting, a judge subagent SHALL set `on_topic` / `in_headline` / authority, dedup, and email hints on the compact candidates, producing `candidates.json` in the existing schema consumed by `01_unified_scoring.py`. The judge model SHALL default to Sonnet, with Haiku evaluated as the cheaper alternative and adopted only if it holds the quality bar.

#### Scenario: Schema unchanged downstream
- **WHEN** the judge writes `candidates.json`
- **THEN** its keys match the existing discovery_brief schema exactly and tools `01`→`08` run unchanged

### Requirement: Quality bar before deploy
Before the optimized discovery replaces the in-context discovery in production, on the eval set each report SHALL meet: QA gate `06` PASS, overlap@25 ≥ 0.8 against the scenario-A golden output, human rating ≥ (scenario-A rating − 0.5), and cost ≤ $0.50/report. Runs below the overlap threshold SHALL be tuned before deploy.

#### Scenario: Below overlap blocks deploy
- **WHEN** a report's harvester output recovers fewer than 80% of the scenario-A golden picks
- **THEN** deploy is blocked and the discovery config (queries, seed RSS, judge prompt) is tuned and re-evaluated
