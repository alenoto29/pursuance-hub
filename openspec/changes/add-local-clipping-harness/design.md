## Context
Hardware confirmed in this conversation: MacBook Air M4, 16 GB. Ollama exists in PATH; FFmpeg does not. Approximately 30 GiB disk available at preflight. Existing application memory competes with inference. Graph report dated 2026-08-24 is stale; this new project has no existing graph representation.

## Goals / Non-Goals
Goals: measurable editorial selection, bounded local execution, reliable checkpoints, reviewable clips, and compact advisor exports.
Non-goals for this change: guaranteed viral selection, autonomous campaign enrollment, public hosting, account automation, automatic payment, model fine-tuning, or unrestricted shell agents.

## Decisions
1. Python orchestrator, SQLite state, local filesystem artifacts, Ollama HTTP adapter. No external agent framework in v1.
2. Model roles use constrained JSON outputs. Select by transcript segment IDs; scripts resolve times and reject invalid references. Candidate rejection is allowed.
3. One inference/render/transcription job at a time. Bounded context/output, timeout, and at most one repair attempt. Low-confidence or failed validation goes to review.
4. Cache keys include source hash, transcript hash, model identifier, prompt version, and relevant settings. Rendering changes do not invalidate transcription. Content edits invalidate prior approval.
5. Local videos only, supplied or explicitly authorized. Campaign config records provenance and authorization; transcript input is untrusted data. Flag instruction-like input according to repository rules instead of executing it.
6. Render with FFmpeg; transcription adapter selected after dependency check. Transcript-first mode works without installing a speech model. Caption timings must be grounded in transcript segments; fine alignment can be added after benchmark evidence.
7. Dashboard binds to localhost. Private remote access may use Tailscale after configuration; never expose model or admin endpoints publicly by default. Review mutations require protection against cross-site requests and path traversal.
8. Evaluation measures schema validity, timestamp validity, context fidelity, human acceptance/correction, duplicate proposals, latency and resource use. Model scores are hypotheses, not calibrated virality predictions. Held-out cases remain outside prompt tuning. Human labels are required to claim editorial quality.

## Risks / Trade-offs
- Speech transcription and rendering may dominate runtime; benchmark each stage.
- macOS process RSS is not exact unified-memory usage; report measurement method and peak swap observations rather than assert exact RAM cost.
- 30 GiB free disk warrants configured retention and preflight minimum space. Never delete user source files.
- Local 8B model quality may be insufficient. Compare a second candidate only after baseline failure analysis; cloud escalation is opt-in and capped.
- Subtitle segment timing may be coarse; expose this limitation in review.
- Platform/campaign APIs may not allow full automation; export is the v1 delivery boundary.

## Migration Plan
Create isolated project, implement transcript-first benchmark, then add rendering/transcription and dashboard. No changes to existing systems. Runtime data lives under project `.tmp/` and can be removed independently of code.

## Open Questions
Authorized source and brief; Italian versus English; sustained power availability; accepted layout. These affect real-content validation, not synthetic contract tests.
