# Design

## Context

Root `CLAUDE.md` = 340 lines, loaded every session. Explored 2026-07-05. Verdict: "keep under 200" rejected — arbitrary; the file is index-dense (routes to PROJECTS.md, ROUTING.md, RULES.md, CONTEXT.md, vault/decisions), not padded. But ~70 lines of generic guideline prose (§2, §3) + some §Progetti / §Setup detail duplicate already-linked files. Those are the real bloat.

## Goals / Non-Goals

**Goals**: cut recurring per-session token cost; tighten signal; preserve 100% of routing pointers and hard gates.
**Non-Goals**: hit an exact number; rewrite routing logic; touch any linked file's content; add new content.

## Decisions

- **Order = safest-first**, stop when an invariant is at risk:
  1. §2 Simplicity First + §3 Surgical Changes — pure prose compression, zero routing loss.
  2. Re-measure. If not enough, §Progetti table → high-traffic rows + pointer to `work/seo/PROJECTS.md`.
  3. Re-measure. If still not enough, drop §Setup gotchas already covered by `docs/RULES.md` / local CLAUDE.md.
- **Guardrail = the spec invariant list**, checked by grep before and after (6 routing pointers, 5 gates, triage table, session-start steps).
- **Target ≤ 260, not 200** — 200 would force cutting live routing; 260 is the floor that keeps every invariant.
- **Untouched**: §0 Limits, §1 Think Before Coding (incl. task-triage reflex), §Architettura spec-driven, every routing table.

## Risks / Mitigations

- Silent pointer drop → agent misroutes. → grep the 6 pointers before/after (tasks §1.2, §4.3).
- Over-compression makes a gate ambiguous. → "meaning unchanged" rule in spec + human review before commit.

## Open Questions

- §2/§3 generic guidelines: **compress in place** vs **delegate** to a new linked `docs/AGENT-GUIDELINES.md`? Delegation cuts more lines but adds a file to maintain. Decide at apply time (task §2.3); default to in-place compression unless it doesn't reach budget.
