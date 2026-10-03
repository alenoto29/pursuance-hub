## Why
Build a measurable local clipping workflow on Alessandro's MacBook Air M4 (16 GB unified memory). Current discussions describe an architecture but there is no reproducible test of selection quality, runtime, correction effort, or RAM. A bounded harness should establish whether local production is useful before investing in volume and publishing integrations.

## What Changes
- Create an isolated project at `personal/tools/clipping-harness/` with a README entry point.
- Accept an explicitly authorized local video and campaign configuration; also accept timestamped transcripts to test selection independently.
- Run sequential transcription, local-model selection, validation, rendering, and human review with persistent checkpoints.
- Compare prompt/model versions on fixed development and held-out cases; record quality, latency, token counts when available, memory observations, and human correction time.
- Provide a localhost review dashboard and advisor export. Document private remote access as a follow-up configuration, not public deployment.
- Start with one Ollama model and bounded context; unload models between heavy phases.
- Export approved media and metadata for manual distribution. Publishing connectors remain a later change after campaign/platform verification.

## Capabilities
### New Capabilities
- `local-clipping-harness`: bounded, resumable local selection/render/review and evaluation.

### Modified Capabilities
None.

## Impact
New isolated personal project and tests. No SEO/growth project modifications, routing edits, account creation, publishing, subscription purchases, or automatic source scraping. Dependencies and model downloads will be checked before installation. Source videos, model artifacts, checkpoints, and review exports are ignored runtime data.

## Review for Alessandro
Proposed first milestone: authorized video or transcript → selected clips → rendered previews → your approval → measured report. One model, one language, one layout; optional licensed second-video layout. No claim of virality or revenue before real campaign validation.
Open inputs: first authorized source, campaign brief, language, and whether the Mac can remain powered on. Selection can be implemented and verified with synthetic fixtures while these are missing.
