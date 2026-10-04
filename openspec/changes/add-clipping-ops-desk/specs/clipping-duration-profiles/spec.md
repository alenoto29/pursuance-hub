## ADDED Requirements

### Requirement: Target-duration profiles
The system SHALL provide sequential 15, 20, 30 and 60 second editorial profiles with explicit, documented tolerances.

#### Scenario: Fit a model-selected moment
- **WHEN** a model returns a transcript-grounded candidate for a selected profile
- **THEN** deterministic fitting uses contiguous segments across the complete transcript to meet the profile bounds or rejects the candidate

#### Scenario: Review fitted preview
- **WHEN** a fitted candidate is rendered
- **THEN** the preview remains pending human review and cannot be exported until its current fingerprint is approved
