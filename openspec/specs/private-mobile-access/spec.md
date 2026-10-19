# private-mobile-access Specification

## Purpose
Private authenticated iPhone access to Studio on the owner Mac, honest availability and app budget separate from model cost. Created by archiving change plan-personal-agent-workspace (V1 closed 2026-10-17).
## Requirements

### Requirement: Private authenticated mobile access
The application SHALL provide HTTPS mobile access restricted to the owner through a trusted private route and SHALL prevent direct untrusted identity-header access and cross-origin task submission.

#### Scenario: Unauthorized client
- **WHEN** a client outside the allowed owner identity attempts to access data or submit a task
- **THEN** the service denies access

#### Scenario: Forged identity outside trusted proxy
- **WHEN** a request supplies identity headers without arriving through the configured trusted boundary
- **THEN** the application does not accept those headers as authentication

### Requirement: Home Screen experience and honest availability
The application SHALL support an iPhone Home Screen experience and SHALL distinguish service unavailability from accepted queued work.

#### Scenario: Mac cannot be reached
- **WHEN** the Mac is offline or suspended before request acceptance
- **THEN** the interface states that the task has not been confirmed accepted and does not display fabricated server-side progress

#### Scenario: App reconnects
- **WHEN** the owner reopens the app with connectivity restored
- **THEN** it retrieves authoritative task state and recorded results

### Requirement: App budget and model cost separation
The plan and operating cost record SHALL itemize recurring app expenses against a EUR10 monthly ceiling and SHALL track model expenses separately as excluded by the owner.

#### Scenario: Paid dependency exceeds budget
- **WHEN** a proposed required app service would cause recurring app expenses to exceed EUR10 per month
- **THEN** the proposal identifies the breach and does not silently enable the service

#### Scenario: Unmeasured operating expense
- **WHEN** electricity or backup expense has not been measured
- **THEN** the cost record marks it unknown and does not claim zero total cost


### Requirement: Early feasibility and minimum local protection
The implementation roadmap SHALL verify isolated runtime and private physical-iPhone access feasibility after the prototype and before the major persistent-app build. The prototype MUST NOT require a live AI provider or physical device. Minimum local owner authorization and fixture backup/restore SHALL be implemented before the persistent-chat gate; full remote integration and operational backup remain later increments.

#### Scenario: Feasibility resource unavailable
- **WHEN** a runtime or physical iPhone is unavailable for the corresponding early spike
- **THEN** that spike remains explicitly blocked without claiming success
- **AND** the fixture prototype can still be delivered

#### Scenario: Local persistence gate
- **WHEN** persistent chat is evaluated at task 2.8
- **THEN** executable access-denial and isolated backup/restore paths from 2.7b already exist
- **AND** fixture restore preserves project context and conversation records without dispatching work
