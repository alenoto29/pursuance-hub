# native-harness Specification

## Purpose
TBD - created by archiving change upgrade-duocodex-native. Update Purpose after archive.
## Requirements
### Requirement: Real native terminal harness
The personal harness SHALL use a pinned, locally built copy of open-source Codex CLI with its native TUI, tools, approvals and conversation storage.

#### Scenario: Native interactive startup
- **WHEN** the user launches DuoCodex
- **THEN** the full native TUI connects to the dedicated persistent harness

### Requirement: Account switching without engine restart
The router SHALL select from the two existing ChatGPT accounts based on verified quotas and SHALL switch managed authentication only when no thread is executing or waiting for an approval.

#### Scenario: Safe A-to-B root turn
- **WHEN** B is selected for the next root turn and the engine is idle
- **THEN** the same thread and live tool resources remain available under the new account

#### Scenario: Child outlives parent
- **WHEN** a background child is active after its parent's turn completes
- **THEN** the router retains the current account and never switches that child mid-turn

#### Scenario: Auth reload fails
- **WHEN** selected credentials cannot be validated
- **THEN** the user's inference request is not forwarded or automatically retried

### Requirement: Native protocol preservation
The proxy SHALL preserve frontend requests, tool notifications, approvals and native thread identifiers across the WebSocket-to-stdio bridge.

#### Scenario: Native command approval
- **WHEN** a native tool asks for approval
- **THEN** the TUI receives the original request and the decision reaches the native harness

### Requirement: Additional local capabilities
The harness SHALL expose local persistent tasks, notebook edits, HTTP fetch and actual LSP queries through MCP while retaining native shell, web search, images, plans, skills and subagents.

#### Scenario: Workspace-scoped edit
- **WHEN** an MCP file edit targets a path escaping the workspace through a symlink
- **THEN** the edit is rejected without changing the target

#### Scenario: Language-server definition
- **WHEN** the user asks for a symbol definition in a supported language
- **THEN** a real language server supplies the result rather than an LLM guess

