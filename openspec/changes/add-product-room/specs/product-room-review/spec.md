## ADDED Requirements

### Requirement: Functional department and preserved viewer experience
Product Room SHALL provide seven functional roles and preserve the original table, cards, live playback, history and PDF experience in an independent local viewer.

#### Scenario: Owner opens Product Room
- **WHEN** the viewer is started and opened on localhost:4732
- **THEN** it presents the product, UX, tech, frontend, backend, QA and delivery roles
- **AND** the original Roast Room remains available separately

### Requirement: Context and readiness before implementation
The skill SHALL distinguish inspected facts, assumptions and unknowns and SHALL prepare a bounded task with owner, dependencies and acceptance before handing off implementation.

#### Scenario: Project context is insufficient
- **WHEN** a blocking fact is missing
- **THEN** the department records the missing evidence and resolution action rather than inventing a completed plan

### Requirement: Scores cannot erase blockers
The viewer MUST NOT display READY when the complete role review or handoff does not establish blocker-free readiness.

#### Scenario: Perfect scores with unresolved blocker
- **WHEN** every option score is high but a role reports a blocker or the handoff is invalid
- **THEN** the final status is not READY and the missing contract information is visible

### Requirement: Readiness and authorization remain separate
The skill SHALL respect actual existing authorization scope. The viewer MUST NOT execute tasks or launch inference.

#### Scenario: Planning-only user request
- **WHEN** a valid handoff has READY status and planning_only authorization
- **THEN** it remains a plan and does not launch implementation

#### Scenario: Browser mutation request
- **WHEN** a client sends a mutation request to the viewer
- **THEN** the server rejects the request without model calls or project changes

### Requirement: Complete and recoverable review playback
The viewer SHALL require complete role cards before advancing and SHALL support resuming event delivery without duplicating observed events.

#### Scenario: Premature final file
- **WHEN** a verdict is present but a selected role card is absent
- **THEN** the review remains incomplete and no final verdict event is emitted

#### Scenario: Reconnecting event stream
- **WHEN** a client reconnects with Last-Event-ID
- **THEN** only later events are replayed

