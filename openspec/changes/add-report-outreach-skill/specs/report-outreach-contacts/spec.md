# report-outreach-contacts

## ADDED Requirements

### Requirement: Hunter.io email resolution chain (domain-search-first)
For selected candidates without a known email, the contact resolver SHALL group them by domain and call Hunter.io in this order: (1) one `domain-search` per domain — direct email hits for the person are used first, otherwise the domain pattern is extracted to compose a patterned email; (2) `email-finder` (first name + last name + domain) only for candidates not resolved by domain-search; (3) `email-verifier` on every composed or low-confidence email. Emails SHALL never be invented outside this chain. The Hunter API key SHALL be read from `hunter.env` (gitignored) and never logged.

#### Scenario: Domain grouping saves quota
- **WHEN** three selected candidates share the same domain
- **THEN** a single domain-search call serves all three before any email-finder call is made

#### Scenario: Finder hit verified
- **WHEN** email-finder returns an email with score >= 80 and verifier status `valid`
- **THEN** the email is recorded with tier A-equivalent and source `hunter-finder`

#### Scenario: Pattern fallback
- **WHEN** email-finder returns no result but domain-search returns pattern `{first}.{last}` for the domain
- **THEN** the patterned email is composed, passed to email-verifier, and recorded as tier B with `confirmed=false` and source `hunter-pattern`

#### Scenario: Invalid patterned email
- **WHEN** the verifier returns status `invalid` for a patterned email
- **THEN** the email is NOT written to the final CSV as a contact and the candidate is flagged `no_email`

### Requirement: Cascading replacement on email failure
When a selected candidate ends up `no_email`, the resolver SHALL replace them with the next-ranked candidate from the same source, repeating until the list is full or the Hunter budget is exhausted. Replacement order SHALL be deterministic (score ranking) and every replacement SHALL be recorded in the run log with its reason.

#### Scenario: Replacement preserves list size
- **WHEN** 2 of the 25 selected candidates cannot be resolved to an email
- **THEN** candidates ranked 26th and 27th (same source) take their places and the run log records both swaps

### Requirement: Hunter budget gate and cache
The resolver SHALL only call Hunter for candidates already selected by scoring (never the full candidate pool), SHALL cache raw responses in `.tmp/hunter_cache.json` keyed on (normalized name, domain) so re-runs are idempotent and free, and SHALL stop with a clear report when the configured per-run request budget (default 50) is exhausted.

#### Scenario: Budget exhausted
- **WHEN** the per-run Hunter budget is reached with candidates still unresolved
- **THEN** the resolver stops calling the API, lists the unresolved candidates, and exits with a distinct non-zero status

#### Scenario: Re-run uses cache
- **WHEN** the resolver runs again for a (name, domain) pair already in the cache
- **THEN** no API call is made and the cached result is used

### Requirement: DR resolution via free Ahrefs endpoint with auto-growing cache
DR for each final domain SHALL be resolved in order: (1) local `dr_lookup.json`; (2) on miss, the free public Ahrefs endpoint `GET https://api.ahrefs.com/v3/public/domain-rating-free?target=<domain>&output=json` (no API key, throttled to 1 request/second); (3) on failure, left empty. Every successful API result SHALL be written back into `dr_lookup.json` so the cache grows with each run. DR SHALL never be estimated or invented, and SHALL be used only as tie-breaker.

#### Scenario: Snapshot hit
- **WHEN** the domain exists in `dr_lookup.json`
- **THEN** that DR is used without any API call

#### Scenario: API miss persisted
- **WHEN** a domain is missing from the snapshot and the free endpoint returns a DR
- **THEN** the DR is used and appended to `dr_lookup.json`

#### Scenario: No DR available
- **WHEN** the domain is missing from the snapshot and the endpoint fails
- **THEN** the DR cell is left empty and the row is still valid

### Requirement: Email tier consistency
Email tiers SHALL follow the existing semantics in `skills/journalist-finder/references/email_tiers.md` (A=scraped/confirmed, B=patterned/derived, C=low confidence), and every row SHALL carry an explicit `confirmed` boolean. The number of tier C rows per run SHALL be capped (default 3) to protect sender domain reputation.

#### Scenario: Tier C cap
- **WHEN** more than the configured cap of tier C contacts would enter the final list
- **THEN** only the top-scored ones up to the cap are kept and the rest are flagged `dropped_tier_c`
