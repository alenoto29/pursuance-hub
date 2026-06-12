# report-outreach-scoring

## ADDED Requirements

### Requirement: Deterministic unified scoring
The scoring script SHALL compute a 0-100 score for every candidate (dashboard and discovery) using only the input files (candidates, dashboard export, plan, weights config) with no LLM calls, no network calls, and no system date — `run_date` MUST come from the plan. The same inputs SHALL always produce the same scores and the same ranking.

#### Scenario: Reproducible run
- **WHEN** the scoring script is executed twice on identical inputs
- **THEN** the output files are byte-identical (scores, ranking, breakdown)

#### Scenario: No hidden inputs
- **WHEN** the scoring script runs
- **THEN** it performs zero network requests and reads `run_date` from the plan file, not the system clock

### Requirement: Versioned weights config
Scoring weights SHALL live in `config/weights.json` with a `weights_version` field. The version used SHALL be recorded in every output (scored.json and final CSV). Default v1 weights: topic_correlation 45, authority 20, recency 15, relationship 12, neutral history block for discovery candidates worth 10.

#### Scenario: Weights traceability
- **WHEN** a final CSV is produced
- **THEN** it records the `weights_version` used so eval results can be tied to a specific weight set

### Requirement: Symmetric evidence for both sources
Dashboard DB fields (`expertise_tags`, `main_topic`, `journalist_topics`) SHALL be used only to pre-filter a dashboard shortlist (~30-40 names). Article evidence (on-topic articles, headline match, dates) SHALL then be collected by the discovery agent for BOTH dashboard shortlist and discovery candidates in the same `candidates.json` format, so that topic_correlation and recency are computed from the same kind of evidence for every candidate.

#### Scenario: Dashboard candidate scored on articles
- **WHEN** a dashboard journalist is in the shortlist
- **THEN** their topic_correlation and recency scores derive from collected article evidence, not from DB tag matching

### Requirement: Authority excludes DR
The authority parameter SHALL be computed only from journalist-level signals (author page, job title/seniority, years of experience, article volume). DR SHALL NOT contribute to the score; it SHALL be used only as deterministic tie-breaker and reported in the CSV.

#### Scenario: DR not in ranking
- **WHEN** two candidates have identical scores
- **THEN** the tie breaks by DR descending, then surname alphabetical — and DR contributes zero points to either score

### Requirement: Candidate buffer
Discovery SHALL target 25-30 candidates and the dashboard shortlist SHALL contain 30-40, so the scored pool (~60) absorbs losses from dedup, cooldown, and email resolution without re-running discovery.

#### Scenario: Pool large enough
- **WHEN** a run completes discovery and shortlisting
- **THEN** the scored pool contains at least 1.5x the target list size, or the run log records a `thin_pool` warning

### Requirement: Outreach-history parameters for dashboard candidates
For candidates sourced from the dashboard, the score SHALL include relationship and fatigue parameters computed from `response_status`, `contact_count`, and `last_contacted`. Candidates with `last_contacted` more recent than the configured cooldown (default 30 days) SHALL be excluded (hard filter), not merely penalized.

#### Scenario: Cooldown exclusion
- **WHEN** a dashboard journalist was last contacted 10 days ago and cooldown is 30 days
- **THEN** the journalist is excluded from the candidate pool and the exclusion is logged with reason `cooldown`

#### Scenario: Positive relationship boost
- **WHEN** a dashboard journalist has `response_status` indicating a past reply
- **THEN** their relationship parameter scores at maximum (default 12 points)

#### Scenario: Unresponsive penalty
- **WHEN** a dashboard journalist has `contact_count >= 3` and no positive `response_status`
- **THEN** their relationship parameter scores 0

### Requirement: Neutral history score for discovery candidates
Discovery candidates (not in dashboard) SHALL receive a fixed neutral value (50% of the history block, default 10 points) in place of relationship/fatigue parameters, so that scores from both sources are comparable on the same 0-100 scale.

#### Scenario: New candidate scoring
- **WHEN** a discovery candidate with no outreach history is scored
- **THEN** their history block contributes exactly the configured neutral value

### Requirement: Soft 50/50 source mix
Selection SHALL target ~25 journalists with approximately 50% from the dashboard and 50% from discovery. The quota SHALL be soft: a swap to restore balance happens only when the score gap is within the configured threshold (default 10 points); otherwise the higher score wins and the imbalance is logged. Ties SHALL break deterministically by DR descending, then surname alphabetical.

#### Scenario: Score beats quota
- **WHEN** the top 25 by score contains 18 dashboard and 7 discovery candidates, and the next discovery candidates trail the marginal dashboard rows by more than the gap threshold
- **THEN** the final list keeps the higher-scored dashboard rows and the run log records the quota deviation

#### Scenario: Swap within threshold
- **WHEN** a source exceeds 60% of the list and an excluded candidate from the other source is within the gap threshold of the marginal included row
- **THEN** the marginal row is swapped out and the swap is recorded in the run log

### Requirement: Pre-scoring deduplication
Candidates appearing in both sources SHALL be deduplicated before scoring, keyed on email (exact) and on normalized full name + domain. The dashboard version SHALL win because it carries outreach history.

#### Scenario: Duplicate across sources
- **WHEN** the same journalist appears in the dashboard export and in discovery candidates
- **THEN** only the dashboard record is scored and the merge is logged
