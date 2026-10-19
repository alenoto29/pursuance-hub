# durable-agent-tasks Specification

## Purpose
Durable acceptance, truthful run state, no replay of uncertain outcomes and recoverable local data for the personal agent workspace (Studio). Created by archiving change plan-personal-agent-workspace (V1 closed 2026-10-17).
## Requirements

### Requirement: Durable acceptance and duplicate protection
The service SHALL persist each accepted task and its request key before execution and SHALL reuse the accepted task on duplicate delivery.

#### Scenario: Mobile request retransmission
- **WHEN** the same request key is submitted after a network timeout
- **THEN** the service returns the existing task and does not start a second execution

#### Scenario: Empty request
- **WHEN** a task has no usable objective
- **THEN** the service rejects it without launching a run

### Requirement: Execution independent of phone lifecycle
The service SHALL manage accepted task execution on the Mac independently of whether the mobile interface remains open.

#### Scenario: Owner closes the app
- **WHEN** the owner closes the iPhone app after a task was accepted and the Mac remains available
- **THEN** the task can continue and its recorded state is retrievable on reopening

### Requirement: Truthful state and uncertain-outcome recovery
The service SHALL distinguish queued, running, awaiting approval, completed, failed, confirmed cancelled and uncertain-outcome states. It MUST NOT automatically replay an action whose outcome is unknown.

#### Scenario: Restart after action submission
- **WHEN** the service restarts with an action submitted but no confirmed outcome
- **THEN** it reconciles with the runtime or marks the run as requiring reconciliation
- **AND** it does not claim completion or automatically repeat the action

#### Scenario: Cancellation requested
- **WHEN** cancellation is requested but the runtime has not confirmed termination
- **THEN** the interface shows the pending request without reporting confirmed cancellation

### Requirement: Explicit runtime capability boundary
The application SHALL use a runtime adapter with declared supported operations and SHALL preserve the runtime's permission and approval boundaries.

#### Scenario: Unsupported autonomous execution
- **WHEN** the selected runtime does not support the requested execution mode
- **THEN** the task reports the capability limitation rather than bypassing the runtime contract

#### Scenario: Action awaits approval
- **WHEN** a run requires an owner decision
- **THEN** the task pauses with an action-specific approval request and does not treat the original chat message as blanket permission

### Requirement: Recoverable local data
The application SHALL support coherent backup, tested restoration and export of persistent workspace data before regular use.

#### Scenario: Restore after local data loss
- **WHEN** the owner restores a verified backup into an isolated instance
- **THEN** conversations, tasks and artifact references are recoverable with their recorded states


### Requirement: Request identity preserves intent
The service SHALL bind a request key to its accepted payload and per-recipient outcomes.

#### Scenario: Request key reused with different intent
- **WHEN** the same request key is submitted with a different payload
- **THEN** the service returns a conflict rather than executing new work or silently returning an unrelated result

#### Scenario: Data before regular use
- **WHEN** personal data is about to be introduced
- **THEN** fixture backup restoration and basic access checks have already been demonstrated
- **AND** full remote access and restoration gates remain required before regular operation

### Requirement: Owner abandonment of a legacy text-only unknown result
The service SHALL allow the authenticated owner to abandon a locally stopped, legacy text-only failed/provider_error result whose original event classification lost the remote outcome. It SHALL retain the original run, events and council as history, record the explicit owner decision and original evidence fingerprint, and allow unrelated new work without replaying or resuming the archived council. It MUST NOT claim remote cancellation, success, terminal failure, zero cost or reconciliation.

#### Scenario: Owner abandons a legacy result
- **WHEN** the owner explicitly accepts loss of a locally stopped legacy text-only result and authorizes a new test
- **THEN** the service appends an authenticated archival decision, preserves the unknown remote outcome and original records, freezes the old council against answers/revisions/dispatch and permits unrelated new work

#### Scenario: Unknown work outside this narrow exception
- **WHEN** a run is active, not a verified legacy classification case, has tools or missing local-stop evidence, or its evidence differs from the archived fingerprint
- **THEN** the service refuses archival release and keeps unknown work blocking dispatch

#### Scenario: Exact owner-stopped text-only run abandonment
- **WHEN** the owner separately acknowledges the unknown result and confirms the exact ID of a text-only run with persisted cancel_requested, local_stop_remote_unknown and stopped-process evidence
- **THEN** an append-only receipt bound to that run and its evidence may allow new unrelated work without reconciling or replaying the old run
- **AND** all running, cancel_requested and needs_reconciliation checks remain enforced; another run, missing receipt or changed fingerprint remains blocking
