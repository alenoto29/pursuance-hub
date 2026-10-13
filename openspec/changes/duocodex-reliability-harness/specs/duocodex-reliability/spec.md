## ADDED Requirements

### Requirement: Truthful admission and control
The harness SHALL retain owner, authoritative denial, sparse windows and freshness. It MUST serialize admission and allow interrupt and approval control during probes. Unknown quota MUST remain unknown; no automatic billing or model fallback is permitted.
#### Scenario: Sparse denial
- **WHEN** a healthy primary update omits an exhausted secondary and known denial
- **THEN** admission remains denied.
#### Scenario: Slow probe
- **WHEN** a start is probing quota and an interrupt arrives
- **THEN** control is forwarded and the cancelled start is never submitted.

### Requirement: Ownership and policy
Owner changes MUST be atomic at the engine boundary or disabled. Every adapter MUST respect session policy and native approvals. Potentially effectful interrupted runs MUST become outcome-unknown without replay.
#### Scenario: Unknown acceptance
- **WHEN** transport disconnects after submitting a request
- **THEN** the run requires reconciliation and cannot be retried automatically.

### Requirement: Isolated bounded tools
MCP tools MUST NOT bypass native mutations, search or network policy. Tasks MUST be namespaced by canonical workspace. Protocol and input processing MUST be bounded.
#### Scenario: Independent workspaces
- **WHEN** two workspaces create tasks
- **THEN** neither sees or changes the other's board implicitly.

### Requirement: Transactional distribution
Releases MUST contain source/resources/dependencies/binaries and verified provenance as one immutable unit. Failed staging MUST preserve the active unit. Export MUST exclude personal state and secrets.
#### Scenario: Failed helper verification
- **WHEN** staging detects a helper hash mismatch
- **THEN** the previous release remains usable.

### Requirement: Local multi-provider coordinator
The coordinator SHALL use per-session native engines and shared local quota leases with explicit provider/account/model choices, policy checks, checkpoint handoff and capability generations.
#### Scenario: Concurrent projects
- **WHEN** two projects request the same capacity
- **THEN** leases are coherent and task/approval state stays isolated.
#### Scenario: Cross-provider checkpoint
- **WHEN** a run reaches a safe checkpoint and the user explicitly selects another provider
- **THEN** reviewed context/artifacts can transfer and live shell/process state is declared unsupported.
