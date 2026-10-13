# Native Codex patch review

Base: upstream tag `rust-v0.162.1`, commit `092d3acd6bec3e3a14bdc7e7a2810ab628ab759d`.

The patch is opt-in through `DUOCODEX_MANAGED_AUTH_RELOAD=1`. It changes no RPC schema, model endpoint, tool contract, dependency, or external-token authentication method.

## Managed account reload

`codex-rs/app-server/src/request_processors/account_processor/workspace_routing.rs`, `get_account`: reload managed credentials before answering `account/read`. Ordinary upstream `refreshToken` deliberately refuses a different account identity, so merely replacing the auth file cannot switch a live native engine.

Missing/invalid credentials, a non-managed ChatGPT auth type, a missing account ID, or an empty access token produce an RPC error with no token details. A missing/invalid file clears the cached auth through the existing `AuthManager.reload` implementation. The router must stop inference on any reload error, restore the previously validated auth file, and successfully reload before continuing. This is a local RPC acknowledgement, not an upstream token-validity or quota guarantee.

An actual owner-generation change uses the existing cloud config loader, residency synchronization, MCP invalidation, login/account notifications, and plugin/skills cache refresh paths. Native ModelClient owner-generation handling reconnects model transport and resets account-bound response continuation while retaining native thread history. Shell sessions and in-memory harness state remain in the same process.

The router owns serialization: it must hold an exclusive engine/account lock, atomically replace the auth file, and call account/read only when all root and child turns are quiescent. Keep the selected account pinned for active turns, approvals, user input, and background inference. Never enable this environment variable on an app-server exposed to unrelated clients.

## Brand

`codex-rs/tui/src/history_cell/session.rs`: use `DuoCodex` for the header/status title under the same opt-in flag. The default still displays `OpenAI Codex`, preserving unmodified upstream behavior and existing snapshots when the flag is absent.

## Verification

Performed: read-only source tracing of auth reload, owner revisions, account-change notification/config/MCP behavior, and native model client reconnection; `git diff --check` passes. No credentials were read and no model inference was performed. Compilation and executable integration checks remain the responsibility of the native build step.

Required integration checks:

- Flag absent: ordinary account/read and upstream branding are unchanged.
- Valid managed A to B: account/read reports B, account notifications update the UI, and subsequent native turns keep the same thread ID/history while using B.
- Same-owner token rotation: reload succeeds without a spurious account switch notification.
- Missing/malformed/wrong auth source: error, no turn forwarded; restore-and-reload succeeds before further inference.
- Background child activity blocks the router switch; approvals and user-input waiting remain pinned.
- Live shell polling and Node REPL memory survive an idle account change because the backend is not restarted.
- External/workload-owned auth is untouched even if the flag is enabled.
- Atomic credential synchronization does not overwrite a newer account-specific refresh from another process.

The generated `upstream.patch` is the complete upstream delta and can be checked/applied against the pinned tag. This is a maintained personal fork behavior; it is not an upstream supported account-switch API.

Integration completed on2026-10-13: patched source built successfully;26 native/toolbox/setup tests passed, including actual Python/TypeScript servers. Live A-to-B retained the same native thread/backend and shell process. Native TUI connected the14-tool MCP toolbox. Official helper archive download/checksum fallback verified for portable setup.
