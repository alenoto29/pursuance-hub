## Design

Reuse the existing `.tmp/state.sqlite` database for workspace items, with a small standard-library module that owns schema and validation. Render all controls server-side in the current authenticated localhost dashboard; do not introduce JavaScript dependencies or cloud storage. Keep the campaign preview/review/export cards as the clip library.

Create four sequential selection profiles. The model proposes grounded segment ranges; deterministic code fits each range to the profile target using adjacent transcript segments and rejects candidates that cannot meet the tolerance. A rendered version remains unapproved until the human review action is recorded against its immutable fingerprint.

The current LaunchAgent keeps the dashboard alive for the logged-in session. A second login-session LaunchAgent polls the SQLite queue while idle and runs only a fixed Love & Justice episode workflow after the user submits its dashboard queue form. It verifies source hash/authorization, selects each profile sequentially with the installed local model, renders previews and records either a review handoff or an error. It never publishes or submits clips. Errors are persisted in the dashboard inbox and trigger a local macOS notification. A general Codex background runner, phone calls, mobile push and remote access remain out of scope until further setup is approved.
