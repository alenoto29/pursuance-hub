# Provider contracts and current limits

Verified against official documentation on 2026-10-13. No real authentication, account inspection or quota-consuming test was performed. Native engines own their credentials; DuoCodex never implements subscription OAuth or redirects included usage to an API key.

## Codex

The [official app-server contract](https://developers.openai.com/codex/app-server) supports native authentication, thread/turn RPC, approval requests and rate-limit reads. This project pins rust-v0.162.1, commit `092d3acd6bec3e3a14bdc7e7a2810ab628ab759d`; source method classification and quota fixtures match that pin, rather than assuming rolling documentation exactly matches it.

The native bridge runs pinned-owner mode. Ordinary account/read is read-only with respect to account owner. Automatic same-engine cross-owner switching is disabled (R7 OPEN). A new separately selected session is needed to use another profile. Shell/REPL process migration has not been demonstrated and is not promised. Goals/realtime and unsafe direct CLI execution paths are rejected until coordinated.

The coordinator's Codex adapter creates one native engine per run with an explicitly selected home, owner and model; validates the authoritative quota owner, positive ordinary permission and required windows; and preserves native command/file approvals. It pins the OpenAI provider, refuses custom endpoint configuration, and verifies effective sandbox/network, approvals/reviewer, workspace and writable roots before submitting a turn. Sparse quota notifications cannot clear a known denial or uncertain update. Approval requests must match the active thread and turn. No credential file inspection is needed to identify the quota owner. Missing owner or ordinary permission fails closed. The adapter supports native read-only/workspace-write with restricted network and on-request/never approvals; the CLI initially exposes read-only/never. Completion must be observed from structured turn events before releasing a lease. Closing an engine ends its live process state: coordinator checkpoints preserve reviewed context and artifact hashes only.

## Gemini CLI: official ACP integration, inference blocked

[Gemini ACP](https://geminicli.com/docs/cli/acp-mode/) is an officially documented JSON-RPC stdio integration. The [ACP v1 specification](https://agentclientprotocol.com/protocol/initialization) defines initialize, session/new, session/prompt, session/cancel and client permission responses. This project implements a bounded real ACP transport and initialize/capability discovery. It advertises no client filesystem/terminal authority, validates protocol v1, forwards only session-bound one-time permission choices and supports cancellation transport. Probe diagnostics expose only allowlisted capability booleans and known authentication method IDs. Offline framed subprocess fixtures exercise this integration; they are not proof of actual provider policy alignment.

[Authentication](https://geminicli.com/docs/get-started/authentication/) supports Google sign-in and subscriptions through the native CLI. [Configuration](https://geminicli.com/docs/reference/configuration/) documents GEMINI_CLI_HOME for separate state and system-settings overrides. Login must happen separately in an explicitly selected isolated CLI home. No authenticate/login RPC is automatically invoked by the adapter. Quota is explicitly unknown because no authoritative quota API is established by this ACP contract.

**Concrete blockers to enabling inference:**
1. A pinned official Gemini release plus verified artifact provenance must be selected and tested. The rolling source examined at `29315e53d0c2e9b78f301f3c24db235b0f3fa597` contains model fallback and proactive downgrade paths in [policyHelpers.ts](https://github.com/google-gemini/gemini-cli/blob/29315e53d0c2e9b78f301f3c24db235b0f3fa597/packages/core/src/availability/policyHelpers.ts). Passing --model is insufficient to prove the requested no-silent-model-fallback contract for all paths. A tested supported single-model configuration is required; a post-hoc output check cannot prevent an already billed fallback.
2. [Native Gemini sandboxing](https://geminicli.com/docs/cli/sandbox/) and approvals must be mapped to the precise session policy, including protected roots, reads/writes, network, plugins, project settings and escalation. ACP permissions alone are not OS confinement. The default workspace sandbox does not establish parity with Codex protected-root behavior. Until an enforcement test demonstrates equivalence, GeminiAdapter.validate_policy refuses inference, unconditionally; there is no unsafe opt-out.

These blockers are integration/contract work, not a request for credentials or a reason to run live inference. Authentication decisions and quota-consuming validation remain owner decisions after the contract is implemented. The second provider is integrated for protocol discovery but is **not an enabled second inference provider**. Package6 therefore remains partial.

## Claude: native login path, adapter deferred

The [current plan help page](https://support.claude.com/en/articles/15036540-use-the-claude-agent-sdk-with-your-claude-plan) states that SDK, `claude -p` and third-party app usage can still use subscription limits, and separately describes monthly API credits. The [integration and credential rules](https://code.claude.com/docs/en/legal-and-compliance) permit users to authenticate the unmodified Claude Code engine themselves, while forbidding third parties from collecting/intermediating Claude account credentials or offering their own Claude login. These sources do not establish a safe DuoCodex policy, quota-owner and no-paid-fallback implementation. A future adapter must use the official unchanged engine and its native authentication, prove those contracts, and obtain no tokens from users. No Claude adapter or OAuth reuse is implemented. API billing is a separate owner decision, never an automatic fallback.

## Local coordinator

From the standalone project root:

```sh
python3 -m unittest discover -s harness/tests -v
python3 -m harness --state-dir /private/tmp/duocodex-demo-state demo --workspace /private/tmp
python3 -m harness --state-dir /private/tmp/duocodex-demo-state status
```

The demo is synthetic and needs no provider login. For an unknown-outcome scenario choose a fresh state directory and `--scenario outcome-unknown`; the run holds its lease and never replays. `Coordinator.reconcile` requires explicit evidence and a known completed/cancelled outcome. `recover` must only be invoked after independently verifying no native engines remain; it is never called automatically during another session.

Leases are exclusive per local provider/quota-owner. Two workspaces sharing an owner queue/refuse overlapping admission; different owners can run separately. This is deliberately conservative. Leases are not cross-laptop guarantees. Remote account usage can invalidate a local allowed snapshot; the next authoritative denial prevents new admission. Generation changes require a new reviewed session so unavailable plugins/tools cannot be silently reused.

`Policy` and exact provider/account/model/workspace are bound to each session. Checkpoint handoff requires a known completed run, explicit review, unchanged artifact hashes and matching policy/workspace; process continuity is always false. Checkpoint summaries are user-curated and bounded, never a silently truncated complete conversation. No queue automatically resubmits effectful work; queue is a user-visible wait choice, not an automatic worker yet.
