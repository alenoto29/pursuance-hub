# report-outreach-output

## ADDED Requirements

### Requirement: Final CSV contract
The final deliverable SHALL be one CSV per report containing exactly these columns: `name, domain, dr, email, email_tier, confirmed, source (dashboard|discovery), score, weights_version, why_picked`. One row per person. Every row SHALL have a non-empty `why_picked`.

#### Scenario: Complete row
- **WHEN** the final CSV is written
- **THEN** every row has name, domain, email, tier, confirmed flag, source, score, and why_picked populated (DR may be empty per the DR fallback chain)

### Requirement: Deterministic why_picked
`why_picked` SHALL be generated from a template filled with the actual score breakdown values (e.g. on-topic article count and recency, authority/DR contribution, outreach history events) — not free-form LLM prose. The same scored input SHALL produce the same `why_picked` text.

#### Scenario: Traceable motivation
- **WHEN** a row has score 87 with breakdown topic_correlation 45, authority 18, recency 12, relationship 12
- **THEN** why_picked cites those exact components and their evidence (e.g. "5 articoli on-topic ultimi 90gg; DR 78; ha risposto a outreach CHAMPIONS")

### Requirement: QA gate before delivery
A deterministic QA gate SHALL validate the final CSV and exit non-zero on failure: ~25 rows (configurable min/max, default 20-30), no duplicate emails, no duplicate persons, tier C count within cap, every patterned email has a verifier result attached, every dashboard row respects the cooldown, source mix deviation logged.

#### Scenario: Gate failure blocks delivery
- **WHEN** the CSV contains a duplicate email or a row violating the cooldown
- **THEN** the QA gate exits non-zero and names the offending rows

### Requirement: Dashboard writeback
After the QA gate passes, new discovery contacts SHALL be pushed to the dashboard via the existing `POST /api/journalists/enrich` endpoint (dedup+skip, idempotent), with `enrichment_source=report-outreach`, so future runs see them as dashboard candidates with history.

#### Scenario: Idempotent writeback
- **WHEN** the writeback runs twice for the same CSV
- **THEN** the second run creates no duplicates (existing emails are skipped)

### Requirement: Send tracking (closed loop)
After the human confirms the list was sent, a one-command script SHALL update `last_contacted` and `contact_count` for every CSV row via the dashboard API, tagging the campaign with the report name. At the start of every run, the skill SHALL check the previous report's CSV: rows whose `last_contacted` was never updated SHALL produce an `unrecorded_sends` warning.

#### Scenario: Sends recorded
- **WHEN** the mark-sent script runs on a delivered CSV
- **THEN** every row's journalist gets `last_contacted` set to the send date and `contact_count` incremented, idempotently

#### Scenario: Forgotten sends surfaced
- **WHEN** a new run starts and the previous CSV's rows show no updated `last_contacted`
- **THEN** the run log contains an `unrecorded_sends` warning listing the affected rows

### Requirement: Two human gates
The workflow SHALL pause exactly twice for human approval: (1) after the Sonnet-generated plan (topic_core + headline_hooks review) and before discovery; (2) on the final CSV before sending. Selection and email resolution SHALL run without interruption between the gates.

#### Scenario: Plan gate
- **WHEN** the plan is generated from the report docx
- **THEN** the workflow stops and waits for explicit approval before any discovery or API spend

### Requirement: Run log
Every run SHALL produce a run log (JSON) capturing: input topic/angle, weights_version, candidate counts per source, exclusions with reasons (cooldown, dedup, no_email, dropped_tier_c), quota deviations, Hunter requests consumed, and unresolved candidates. The log is the audit trail for evals.

#### Scenario: Exclusions visible
- **WHEN** a run completes
- **THEN** the run log lists every excluded candidate with a machine-readable reason
