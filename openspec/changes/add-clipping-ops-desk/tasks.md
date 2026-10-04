## 1. Persistent workspace
- [x] 1.1 Add local SQLite items for daily tasks, calendar entries, user messages, agent replies, approvals and errors.
- [x] 1.2 Validate and persist dashboard form actions; escape all displayed content.
- [x] 1.3 Seed a restart-safe daily clipping checklist and render current items.

## 2. Dashboard
- [x] 2.1 Add navigation and sections for roadmap, clip library, calendar and inbox.
- [x] 2.2 Surface open approvals and errors; retain explicit human review before export.
- [x] 2.3 Restart the existing LaunchAgent and verify CRUD persistence over HTTP.
- [x] 2.4 Add a worker LaunchAgent that polls the local queue and starts only allowlisted media jobs.
- [x] 2.5 Add local per-clip performance metrics and a campaign payout estimate.

## 3. Duration profiles
- [x] 3.1 Define 15/20/30/60-second target profiles and a CLI selector.
- [x] 3.2 Fit candidates deterministically to each profile while preserving transcript-backed boundaries.
- [x] 3.3 Verify target fitting and rejection on representative transcript fixtures.
- [ ] 3.4 Process the authorized campaign episode as one sequential four-profile queue job.

## 4. Handoff and operational limits
- [x] 4.1 Record local CLI failures in the dashboard inbox.
- [x] 4.2 Document local worker availability versus continuous Codex execution and phone/mobile-alert limitations.
- [ ] 4.3 Run final checks and inspect the diff after the real campaign worker completes.
