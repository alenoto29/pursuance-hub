## Why
The clipping pilot's localhost page only reviews rendered clips. Alessandro needs one persistent local control room to see campaign clips, daily work, calendar items, messages, approvals and operational errors while away from the Mac.

## What Changes
- Extend the localhost review page into a personal operations dashboard for clips, a persisted daily checklist, calendar entries, agent messages, approvals and errors.
- Keep all data in the existing local SQLite state database and protect mutations with the dashboard's per-session token.
- Add sequential target-duration profiles for 15, 20, 30 and 60 seconds, with deterministic duration fitting and the existing human review gate.
- Add a persistent idle worker that processes only an explicitly queued, allowlisted campaign video job; it runs the four profiles serially and stops at human review.
- Track per-clip views, qualified views, likes and actual payout locally; show the campaign payout estimate separately from reported earnings.
- Keep execution local and bounded. Do not publish, submit to campaigns, call external services, or claim Codex remains active after a chat turn.

## Capabilities
### New Capabilities
- `clipping-ops-desk`: persistent local planning, calendar, communication, approvals and error visibility.
- `clipping-duration-profiles`: selectable target-duration profiles with deterministic bounds.

### Modified Capabilities
- `local-clipping-harness`: expose operational status and profile-aware selection.

## Impact
Changes are limited to `personal/tools/clipping-harness/`, its tests and OpenSpec artifacts. Existing clip/review/export semantics remain intact. The dashboard stays localhost-only; remote use requires a separately configured private network. A LaunchAgent keeps the UI and local media queue available during a logged-in session; it does not make Codex continuously reason or perform general repository work.

## Success Criteria
- The dashboard persists tasks, events and messages across restart, and displays clips, open approvals and errors.
- Invalid form input and stale clip approvals remain rejected.
- Each duration profile constrains rendered preview length within its documented tolerance; human review remains required.
- The dashboard continues to bind only to localhost unless an explicit private hostname is configured.
