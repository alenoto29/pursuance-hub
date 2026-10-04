## ADDED Requirements

### Requirement: Persisted personal workspace
The system SHALL persist user tasks, calendar entries, user-to-agent messages, agent messages, approval requests and error notices in local state.

#### Scenario: Add task or calendar entry
- **WHEN** the user submits a valid task or dated event in the dashboard
- **THEN** it is stored locally and remains visible after dashboard restart

#### Scenario: Send a message
- **WHEN** the user submits a note to the agent inbox
- **THEN** the note is stored locally and shown with later agent replies

#### Scenario: Complete a task
- **WHEN** the user marks a roadmap item complete
- **THEN** its status is persisted and the item remains visible as complete

### Requirement: Approval and error visibility
The system SHALL visibly distinguish pending approval requests and failed local jobs from ordinary messages.

#### Scenario: Pending approval
- **WHEN** an agent records an approval request
- **THEN** the dashboard presents explicit approve and reject actions and preserves the decision

#### Scenario: Local job failure
- **WHEN** a CLI task fails with a handled operational error
- **THEN** the error and its explanation are persisted in the inbox

### Requirement: Local-only control surface
The system SHALL keep the dashboard bound to localhost unless a configured private hostname is explicitly allowed.

#### Scenario: Reject unconfigured host
- **WHEN** a request arrives with a host not on the configured allowlist
- **THEN** the dashboard rejects it without serving workspace or source media

### Requirement: Per-clip performance data
The system SHALL persist user-entered views, qualified views, likes and actual payout by run and clip, and keep the campaign estimate distinct from payout actually received.

#### Scenario: Save verified performance
- **WHEN** the user enters non-negative platform metrics for a known clip
- **THEN** the dashboard persists those values locally and includes them in the advisor report

#### Scenario: Show payout estimate
- **WHEN** a campaign has configured payout rate and cap and qualified views are present
- **THEN** the dashboard shows an estimate separately from the actual payout field
