## Context
The native bridge reloads global credentials on reads and duplicated MCP tools lack session policy. The audit and runbook are authoritative. Baseline: 22 legacy and 26 native tests pass.

## Goals / Non-Goals
Goals: implement the authorized reliability packages with evidence, preserve native tools and approvals, immutable installation, local shared quota coordination and second-provider design/contract tests. A supported second inference adapter requires additional proven contracts; it is not inferred from protocol discovery.
Non-goals: real account changes, inferred quota resets, paid fallback, replay, cross-engine process migration, hosted coordination, license selection/publication.

## Decisions
Keep provider native engines responsible for execution. Use local persistent leases and an outcome journal; portable checkpoints transfer reviewed context/artifacts only. Unknown quotas remain unknown and require explicit policy. Capability mismatch rejects admission.
Use conservative pinned-owner mode if atomic Rust transition cannot be proven; a fake engine cannot establish same-engine continuity. Reject autonomous/realtime paths until coordinated. Reduce MCP to capabilities that do not duplicate native policy. Immutable staged releases preserve old runtime and state; activation is explicit and locked. Retain the existing Gemini ACP discovery adapter with inference disabled until a pinned release proves policy/no-fallback contracts. A Claude adapter must use its official unmodified native engine and end-user authentication; no subscription OAuth reuse is implemented.

## Risks / Trade-offs
Unavailable upstream atomic transition tests → disable account transitions and retain finding as open.
Provider policy mismatch → refuse execution unless policy can be mapped without widening permissions.
Unexecuted platform CI → disclose unvalidated targets rather than claim clean-machine support.

## Migration Plan
Build candidate separately, run offline tests, export allowlisted files, verify hashes. Owner reviews license/live validation/activation. Activation locks lifecycle and swaps a complete release pointer; rollback restores prior pointer. State is separate and preserved.

## Open Questions
Owner license, live quota-consuming validation, activation and publication.
