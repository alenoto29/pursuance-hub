# Design

## Native fork
Pin tag `rust-v0.162.1`, peeled commit `092d3acd6bec3e3a14bdc7e7a2810ab628ab759d`. Add an opt-in managed-auth reload to account/read, gated by `DUOCODEX_MANAGED_AUTH_RELOAD`. The fork's backend reloads its own dedicated auth.json, validates ChatGPT identity, applies account notification/cache plumbing and retains the same live engine and thread. Native ModelClient owner tracking invalidates account-bound inference connection state. Do not use the external ChatGPT token API marked internal-only in this release.

## Router
Native TUI uses WebSocket over a permission-restricted Unix socket; native backend uses newline JSON-RPC on stdio. The proxy forwards the native protocol and approval requests bidirectionally. Its private request IDs cannot collide with frontend IDs.

Before a root inference request, read both real quota snapshots and use existing conservative selection. Track all active threads, including child turns and waiting approvals. Pin the current account while any thread remains active; never change identities mid-turn. At a safe switch, save refreshed current managed credentials back only if compatible and newer, atomically install selected managed credentials into the dedicated native-home, invoke the opt-in account/read reload, verify the returned identity, and only then forward the original user request. A failed switch prevents submission and attempts rollback; failure to restore stops the router. No automatic replay.

One native harness process per local runtime holds a lock. A/B credentials, native sessions, task board and status/preferences stay outside Git. No credential contents enter proxy logs. The prior CLI remains available as `--legacy` for its existing textual journals.

## Toolbox
An MCP stdio process is configured for the selected workspace. Structured file writes and notebook edits enforce resolved workspace boundaries, including symlinks. Shell and agents stay native to preserve their permissions and orchestration. LSP uses actual installed language servers; tasks and account-selection preferences use whitelisted local runtime files. Existing provider-dependent plugins are not silently imported. Shared local skill files are exposed without copying credentials.

## Validation
Exercise native TUI handshake, real root turns on A and B with the same native thread ID, prior tool evidence and live shell continuity. Test routing with background child activity and failures. Test toolbox boundaries and data persistence. Native build verifies the patched Rust source; local subprocess tests verify proxy framing/routing without inference.
