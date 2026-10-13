# One terminal for two Codex accounts

## Why
Alessandro owns two ChatGPT subscriptions and wants to write in one terminal while choosing the account using its actual short-window and weekly availability.

## What Changes
- Add a standalone Python terminal client under `personal/tools/duocodex` using the installed Codex app-server JSON-RPC protocol.
- Keep two separately authenticated Codex homes outside Git; show live quota windows and resets.
- Select an eligible account before each turn. Keep the current account when availability is similar; stop when neither is eligible or limits are unknown.
- Persist a local conversation journal. At an account switch, start a new thread and hand over the journal explicitly as historical context.
- Preserve failed/interrupted work and require a new user instruction instead of retrying side effects automatically.

## Impact
No modifications to existing account credentials, global Codex settings, SEO pipelines or paid-daily work. This is a prototype client, not the native Codex TUI. Cross-account handoff is textual and has additional context cost; it does not migrate internal model state.
