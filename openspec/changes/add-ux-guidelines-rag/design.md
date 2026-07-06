## Context

Visual conformance for papernest.it components is already gated by `ppn-design-system` (tokens, spacing, ppn-* blocks). Behavioral UX theory is not captured anywhere machine-readable. crawl4ai with a SHA1 disk cache is already proven in `report-outreach/tools/00c_harvest.py`. `graphify` is available for graph generation. This change adds a third, behavioral pillar and wires it into the existing gate. All forks below were locked in a grill session (2026-06-17).

## Goals / Non-Goals

**Goals:**
- Capture external UX theory from 3 text sites into a curated, incrementally-maintained corpus.
- Surface goal-relevant principles automatically during component work, advisory-only.
- Reuse existing patterns (`.crawl_cache/`, graphify, ppn-design-system gate) — minimal new infra.
- Keep the shared team-kit skill self-contained for the teammate mirror.

**Non-Goals:**
- No vector DB / embeddings / true RAG. Corpus is small; tag + LLM goal-match suffices.
- No blocking on UX theory — it is judgment, not pass/fail.
- growth.design (image-carousel content) NOT crawled in v1 — deferred to manual side-input.
- No merge of UX corpus into design-system docs — separate provenance and cadence.

## Decisions

**D1 — Curated corpus, not RAG.** `ux-principles.json` is the source of truth; tag/keyword recall + LLM goal-match replaces semantic search. Mirrors `internal-linking-database.md` / `ppn-design-system` precedent. Few-hundred-rule corpus does not earn vector infra.

**D2 — Knowledge graph as derived view.** graphify runs on the corpus → graph regenerated, never hand-edited. Graph's only unique value: rule-to-rule `related` traversal for discovery ("touching X, see related Y").

**D3 — Two corpora, one consumer.** UX theory (external, regenerated) stays separate from design-system (internal, hand-authored). The single `ppn-design-system` gate reads both. Separation is at storage, not at point of use.

**D4 — Retrieval is Stage-0 → 1 → 2.** Stage-0: LLM states component goal (the "why"). Stage-1: deterministic tag recall by component type (high recall, $0). Stage-2: Opus reads goal + candidates, selects matches with a why-line each. Stage-0 is what lets goal-specific rules (Anchoring on a "push mid-tier" pricing table) beat dumb type-matching.

**D5 — Advisory auto-surface, bolted onto existing gate.** `ppn-design-system` already auto-fires on every HTML/CSS task — the surfacing step rides that trigger. No new trigger to maintain. Output is suggestions + rationale, never a reject.

**D6 — Incremental everywhere.** Crawl: `.crawl_cache/` SHA1-by-URL (re-run ~0 fetches). Distill: content-hash gate (only changed pages spend tokens, Sonnet). Consume: Opus, only at component-build time.

**D7 — Bounded crawl.** Seed + 1-hop, same-domain, per-site page cap, everything dropped is logged. Bump to 2 hops only if v1 harvest log shows misses.

**D8 — Portability via export step.** Pipeline lives in `work/seo/ux-guidelines/` (heavy, yours). Built corpus + graph are copied into `work/seo/team-kit/skills/ppn-design-system/data/` so the mirrored skill carries its own data.

## Risks / Trade-offs

- **Distill quality varies by site.** lawsofux is clean; uidesign.tips/uxgoodpatterns are list-shaped. Mitigation: harvest log + human review of vocab tags before corpus build.
- **growth.design gap.** Best-known case studies excluded in v1. Accepted: text crawl would yield garbage; manual side-input later.
- **Stage-2 token cost on every component.** Opus goal-match per build. Mitigation: Stage-1 tag recall shrinks the candidate set first; only the filtered set reaches Opus.
- **team-kit path coupling.** If export step is skipped, the mirrored skill references a missing corpus. Mitigation: "corpus absent → skip gracefully" requirement + export is a pipeline task.
- **Controlled vocab drift.** New component types appear over time. Mitigation: distill flags unknown tags for review rather than auto-accepting.
