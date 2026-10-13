# Design

Python standard library only. Each account owns a long-lived `codex app-server --stdio` child. A reader thread queues JSON-RPC messages; the terminal handles approvals and progress synchronously. No API-key fallback.

Routing uses the smallest remaining percentage across the selected bucket's windows. Switch only when the alternative improves that value by more than 10 percentage points, or the current account is ineligible. For equal headroom, favor the earlier longest-window reset. This is a transparent heuristic, not a promise of optimal usage or a forecast of task cost. Read server-provided durations; never assume primary means five hours.

State belongs to the resolved project directory. One process per project acquires an advisory lock. Persist a pending-turn marker before submission; after a crash, reconcile completed items through `thread/read` before permitting another request. Never automatically retry interrupted work.

Cross-account handoff creates a new thread with a structured historical journal in the first user message. Existing threads are resumed only on the same account. No credential swapping, shared SQLite databases, opaque reasoning transfer or pretend native session migration.

Runtime files live in `~/.local/share/duocodex`, permissions 0700/0600. Existing global configuration and credentials are untouched. The prototype uses workspace-write and on-request approvals.
