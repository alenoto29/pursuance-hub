## Context

User requested a copy of Roast Room with a product/production department that understands the project before beginning. The local original runs on4731. This room runs separately on4732 and keeps its table, playback, discussion arcs, saved sessions and PDF exporter.

## Goals / Non-Goals

Goals: context before implementation; actual functional role responsibility; evidence-backed blockers; bounded first task; consistent UI and handoff. Reuse current authorization without asking again.

Non-goals: executing from the browser, impersonating experts, replacing the original room, building the personal Slack app or configuring its operational agents now.

## Decisions

- Self-contained local MIT adaptation: no dependency on an ignored upstream checkout at runtime.
- Seven functional roles: product, ux, tech, frontend, backend, qa, delivery.
- Viewer-only GET server and local files. No Anthropic module, env-key reader or inference endpoint.
- Role agents read-only; chair writes three complete rounds and final handoff. Separate evaluator tested consult mode.
- Weighted option preference remains visible; READY is checked independently against role readiness and a valid handoff.
- READY with planning_only remains a valid plan, never execution permission.
- Node built-in tests; synthetic test fixtures are marked TEST ONLY and not shipped as real sessions.
- New SVG portraits use the same animation states. Fonts, licenses and PDF library served locally.
- Session files remain machine-local and gitignored. Skill, code, roles and docs can sync through the repo.

## Risks / Trade-offs

- Parser formerly confused Engineer roles: complete identity matching with regression test.
- Original viewer permitted partial rounds to advance: now requires complete cards and readiness round.
- A high score can hide a blocker: structural handoff validation plus explicit role readiness check prevents READY.
- Structural evidence references can still be wrong: roles must inspect evidence; the validator cannot prove truth.
- Completed sessions are snapshots in the running viewer: use a new session or restart after revised context.
- This is not a persistent autonomous employee service: the chat invokes the skill and the viewer plays the files.

## Migration Plan

No migration. Run setup to register the repo-local skill and start the new viewer. Original room remains unchanged. Stop the new process to return to using the original room; preserve session files.

## Validation

Node tests cover role identities, malformed input, dependency graph, blockers, planning-only authorization, incomplete rounds, API restrictions, private-file paths and SSE resume. Skill validation and contract checks pass. Desktop Chrome verification covers table, guide, session history, replay, readiness sheet and PDF export with synthetic fixtures. Physical iPhone execution is outside this change.

