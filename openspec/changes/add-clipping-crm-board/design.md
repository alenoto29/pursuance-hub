# Design

Keep the existing standard-library local server and SQLite store. Extend the worker to report profile-level lifecycle events and chunk progress through SQLite; do not infer progress by scanning directories or poll the model output. The local page polls a small read-only JSON endpoint every few seconds and updates the status cards. Forms continue to use the existing CSRF token.

The board starts with one campaign, but each profile/run/clip is stored with campaign identity so later campaigns can be added without redesigning the core records. Store clip workflow state and publishing/performance fields separately from immutable model selection artifacts and human review fingerprints. Keep review approval as a required export prerequisite. Publishing remains manual; record the resulting post URL and observed analytics by hand.

The four profile lanes are logical workers, not concurrent processes. The 8B local model, Whisper and FFmpeg continue to run sequentially on this 16 GB Mac. The dashboard should say when work has not advanced or has no recent heartbeat, rather than displaying fabricated percentage progress.

Add a compact activation checklist for current campaign setup: public publishing account and handle, campaign rights/format/tag rules, disclosure check, payout method, two-factor authentication, and Tailscale on both devices. Do not collect passwords or payout credentials in the dashboard.
