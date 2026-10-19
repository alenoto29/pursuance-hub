# personal-agent-workspace Specification

## Purpose
Personal Slack-like workspace with eight versioned role workers, DMs, groups, Product Room council, secretary recap and scoped memory/context (Studio). Created by archiving change plan-personal-agent-workspace (V1 closed 2026-10-17).
## Requirements

### Requirement: Persistent role identity and explicit context
The workspace SHALL preserve agent identity, responsibility, context references and permissions separately from the runtime executing a run.

#### Scenario: Returning to a role
- **WHEN** the owner reopens an existing role conversation
- **THEN** the same role and conversation history are available without requiring the owner to restate the profile
- **AND** each new run records which context version it used

### Requirement: Slack-like conversations with distinct tasks
The workspace SHALL provide role DMs and project channels and SHALL distinguish discussion messages from accepted tasks.

#### Scenario: Discussing without launching work
- **WHEN** the owner sends an ordinary discussion message
- **THEN** the workspace does not silently create an effectful task

#### Scenario: Assigning an explicit task
- **WHEN** the owner submits a task from a conversation
- **THEN** the workspace shows its objective, responsible role and persistent task reference

### Requirement: Verifiable outcomes and declared simulation
The workspace MUST distinguish simulated work from real execution and MUST associate completed task outcomes with a recorded run and retrievable result or evidence.

#### Scenario: Demonstration adapter
- **WHEN** a simulated adapter generates progress
- **THEN** the interface labels the task as simulated and does not claim real tool execution

#### Scenario: Valid no-match result
- **WHEN** a genuine research task finds no matching items
- **THEN** the task can complete with an honest no-match result and a description of the checks performed

### Requirement: Bounded project collaboration
Each group task SHALL have one delivery owner and explicit limits on handoffs and consumption.

#### Scenario: Team cannot finish
- **WHEN** a handoff limit is reached without a verified deliverable
- **THEN** the task stops with its unresolved state visible rather than continuing an unbounded agent conversation


### Requirement: Eight initial workers with versioned instructions
The workspace SHALL provide the seven Product Room experts and a secretary as eight stable AI worker identities with individual profiles, scope, competence references, introductions and versioned shared and role-specific instructions.

#### Scenario: Every colleague is individually reachable
- **WHEN** the owner opens each of the eight profiles and DMs
- **THEN** each identity has its own responsibility and conversation history
- **AND** a real reply records the role instructions and relevant competence sections actually loaded

#### Scenario: Required competence file is missing
- **WHEN** a required profile or competence input cannot be loaded
- **THEN** the service reports the missing input and does not silently impersonate the role with a name-only prompt

### Requirement: Explicit group reply routing and private context boundaries
The workspace SHALL support owner-selected groups and SHALL build authorized context separately for each reply. Selected mentions route replies only to selected group members; otherwise the designated coordinator replies. Generated or quoted mentions MUST NOT trigger recursive calls.

#### Scenario: Private discussion followed by group discussion
- **WHEN** the owner opens a group after a private DM
- **THEN** the group does not receive the private history
- **AND** sharing requires a preview of the selected content and destination

#### Scenario: Multiple selected recipients
- **WHEN** the owner selects multiple worker recipients in a group
- **THEN** each selected worker has a separately attributable reply outcome
- **AND** failure of one recipient does not replay recipients already completed

### Requirement: Complete bounded Product Room council
The workspace SHALL distinguish an explicit complete Product Room council from ordinary group chat and SHALL collect all seven experts in each of discovery, challenge and readiness before recording a complete verdict.

#### Scenario: Missing role or blocking finding
- **WHEN** a required role card is missing or an unresolved blocker remains
- **THEN** the council remains incomplete or non-ready as applicable
- **AND** no averaged score overrides the blocker

### Requirement: Secretary uses authorized evidence
The secretary SHALL provide on-demand scan, wrap and review from authorized app records, with source references and proposed next steps. It MUST NOT infer working hours from git activity or read all private DMs by default.

#### Scenario: Implicit decision in a recap
- **WHEN** the secretary detects a possible decision not explicitly confirmed
- **THEN** it presents it as a proposal rather than saving it as a confirmed shared decision

#### Scenario: No visible activity
- **WHEN** the secretary has no authorized records for the requested period
- **THEN** it states that limitation instead of inventing progress

### Requirement: Correctable scoped memory
The workspace SHALL distinguish proposed and confirmed memory, retain provenance and scope, and apply corrections and deletion to future context construction and regenerated summaries under documented retention.

#### Scenario: A saved fact is corrected or removed
- **WHEN** the owner corrects or removes a memory entry
- **THEN** future context manifests and regenerated summaries use the active authorized version or exclude the removed fact
- **AND** any backup retention limitation is disclosed

### Requirement: Owner-managed project context
The workspace SHALL let the owner create a project, paste and update a brief as immutable revisions, and explicitly choose conversations authorized to use that context. The prototype SHALL demonstrate this workflow with fixtures; persistent implementation SHALL precede real runtime integration.

#### Scenario: Update and revoke project context
- **WHEN** the owner updates a brief and removes a conversation from its grants
- **THEN** subsequent authorized requests use the active revision and record it in their manifest
- **AND** the removed conversation receives no project brief in subsequent requests
- **AND** existing runs retain their recorded revision visibly and can be stopped through supported controls
- **AND** granting project context does not grant other DM history

### Requirement: Council owner questions and selective revision
The council SHALL persist owner questions, enter waiting_for_input, and resume from a stored owner answer. Material requirement changes SHALL preserve a revision trail and invalidate affected cards and dependent syntheses, handoffs and verdicts before new readiness is recorded.

#### Scenario: Owner answers after reopening
- **WHEN** the owner reopens a council awaiting input and answers its current question
- **THEN** question, role, round and revision remain identifiable and the necessary contribution resumes
- **AND** duplicate submission does not replay completed valid contributions

#### Scenario: Requirements change during council
- **WHEN** a requirement changes after cards have been produced
- **THEN** the session records the change, affected cards, dependencies and invalidation reasons
- **AND** unaffected cards remain usable while affected cards and derived results remain stale until reviewed
- **AND** a response to a superseded question cannot silently resume the old revision
- **AND** stale evidence cannot support READY

### Requirement: Explicit initial context limit
Before summarized context is implemented, the workspace MUST reject requests exceeding its configured assembled-context cap before dispatch, explain the limit, and offer reduced input or a new conversation. It MUST NOT silently truncate or claim automatic summaries exist.

#### Scenario: Oversized context before summary support
- **WHEN** assembling an authorized request exceeds the cap
- **THEN** no provider call starts and the owner sees a recoverable context-limit state

### Requirement: Distinct worker competence evaluation
Real worker integration SHALL be checked against the eight distinct cases in workers/evaluation-cases.md, including expected signals, unacceptable behavior and the actual instruction manifest.

#### Scenario: Role identity without specialist reasoning
- **WHEN** a response names the correct role but fails its specific case
- **THEN** that case fails and does not count as verified role competence

### Requirement: Open group discussion and explicit all-member consultation
The workspace SHALL allow ordinary messages addressed to the whole group without selecting a worker. In Product Room the product worker, Head of Product with the Ponytail persona, SHALL provide the fallback reply. Explicit all-member consultation SHALL request one reply per current member without starting a council.

#### Scenario: Owner speaks to the group without a named recipient
- **WHEN** the owner sends a normal Product Room message without selected recipients
- **THEN** the message is shown as addressed to the group and the product worker replies as Head of Product with the Ponytail persona

#### Scenario: Owner asks every group member
- **WHEN** the owner explicitly selects all-member consultation
- **THEN** each current member replies once and no worker outside the group is included
- **AND** an ordinary consultation does not start the council protocol
