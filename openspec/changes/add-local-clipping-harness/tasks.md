## 1. Project and contracts
- [x] 1.1 Add README, example campaign config, ignored runtime directory, implementation notes.
- [x] 1.2 Define transcript/candidate/review schemas and source provenance.
- [x] 1.3 Add doctor command for Ollama, FFmpeg, disk and model availability.

## 2. Transcript-first local selection
- [x] 2.1 Implement bounded chunking with overlap, Ollama structured-output adapter and versioned prompts.
- [x] 2.2 Validate segment IDs, durations, non-finite values, duplicates and instruction-like input.
- [x] 2.3 Add checkpoint/cache keys, bounded retry and resume behavior.

## 3. Evaluation
- [x] 3.1 Add synthetic development and held-out fixtures with explicit expected contracts.
- [x] 3.2 Record latency, tokens when provided, resource measurement method and human review labels.
- [x] 3.3 Compare configurations and export compact advisor report without credentials or source media.
- [x] 3.4 Midpoint checkpoint: summarize decisions, changed data and warnings.

## 4. Media and review
- [x] 4.1 Add authorized-video ingest, chosen local transcription adapter and reusable timestamps.
- [x] 4.2 Add sequential vertical render, caption layout, technical checks and optional authorized second-video layout.
- [x] 4.3 Add localhost preview/review dashboard with pause, approval invalidation and export.
- [x] 4.4 Document private remote access, restart behavior and disk retention.

## 5. Verification and handoff
- [x] 5.1 Test invalid/empty input, malformed model output, interrupted resume, stale approvals and duplicate prevention.
- [x] 5.2 Run real Ollama smoke test; distinguish fixture tests from model quality results.
- [x] 5.3 Record unavailable real-input checks: creator video, campaign brief and Alessandro labels not supplied; no real-quality benchmark claimed.
- [x] 5.4 Prepare throwaway explanation/quiz, validate OpenSpec, and review diff before scoped commit/push.
