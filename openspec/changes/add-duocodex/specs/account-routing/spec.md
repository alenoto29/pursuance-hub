## ADDED Requirements

### Requirement: Separate subscription credentials
The client SHALL use two distinct local Codex homes with ChatGPT authentication and SHALL NOT store credentials in the repository.

#### Scenario: Login per account
- **WHEN** the user runs login for A or B
- **THEN** only that account's dedicated home receives credentials

### Requirement: Route using verified quotas
The client SHALL fetch current quota data before each turn, consider every returned window in the selected bucket, and exclude exhausted or unknown accounts.

#### Scenario: Weekly exhaustion despite short-window capacity
- **WHEN** A has weekly usage at 100 percent and B has remaining capacity in both windows
- **THEN** the client chooses B

#### Scenario: No eligible account
- **WHEN** both accounts are exhausted or have unavailable quota data
- **THEN** no turn is submitted and the client displays quota/reset status

### Requirement: Retain conversation evidence across switches
The client SHALL persist user messages and completed tool/assistant items locally and send the journal as historical context when starting a thread on another account.

#### Scenario: Account switch after completed work
- **WHEN** the next request is routed to another account
- **THEN** previous instructions, assistant responses and tool results are included without silent truncation

### Requirement: Never automatically replay side effects
The client SHALL retain failed/interrupted turns and SHALL NOT automatically resubmit a turn on a second account.

#### Scenario: Limit reached after a command
- **WHEN** a turn fails after executing a command
- **THEN** the journal records the failure and the user decides what to do next

### Requirement: Compact terminal feedback
The client SHALL show one compact quota line near the prompt, reserve detailed account/reset tables for explicit status requests or unavailable-account errors, and show actual tool activity.

#### Scenario: Normal conversation
- **WHEN** the user sends a message with an eligible account
- **THEN** quota tables and account emails are not printed during the turn

#### Scenario: Shell tool execution
- **WHEN** Codex executes a shell command
- **THEN** the terminal shows the command, returned output and completion outcome
