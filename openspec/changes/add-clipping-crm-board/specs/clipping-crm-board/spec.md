## ADDED Requirements

### Requirement: Live campaign overview
The local operations board SHALL show current campaign state, duration-profile worker state, last progress time, blockers, review count and next human action.

#### Scenario: Running profile
- **WHEN** the local worker is processing one duration profile
- **THEN** the board shows that profile as running and displays only persisted progress from the active run

#### Scenario: Stale or failed worker
- **WHEN** a worker reports an error or its progress heartbeat becomes stale
- **THEN** the board marks the lane as failed or needs-attention and includes the last known detail

### Requirement: Clip lifecycle
The system SHALL track each clip from candidate through review, approval, ready-to-publish, published and payout tracking, with timestamps and campaign/profile identity.

#### Scenario: Human approval gate
- **WHEN** a clip has not passed current human review
- **THEN** it cannot be exported or marked as published

#### Scenario: Published clip metrics
- **WHEN** the user records a post URL, date, platform views, qualified views, likes or actual payout
- **THEN** those values remain associated with that clip and appear in campaign reporting

### Requirement: Campaign activation checklist
The board SHALL track operational setup items without storing credentials or payout secrets.

#### Scenario: Instagram campaign setup
- **WHEN** Instagram is selected as the publishing destination
- **THEN** the board shows account readiness, campaign tag/disclosure requirements and payout setup as explicit checklist items
