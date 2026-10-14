## Why

The root `CLAUDE.md` loads on every session — ~340 lines are a recurring token tax on every task, and a long file dilutes signal (both model and human skim past length). Most of the file earns its length as a routing index (pointers to `work/seo/PROJECTS.md`, `personal/skills/ROUTING.md`, `docs/RULES.md`, `CONTEXT.md`, `vault/decisions/`). But ~70 lines of generic agent-guideline prose (§2 Simplicity First, §3 Surgical Changes) plus some inline project/setup detail duplicate what already-linked files say. Trim the padding, keep every routing pointer and hard gate, so the file reads as a tight contract instead of a wall.

Decided 2026-07-05: a hard "keep under 200" is rejected as arbitrary — the metric is "does each line prevent-a-mistake or route-correctly", not line count. 200 would force cutting live routing; ~260 is the realistic floor that keeps every invariant.

## What Changes

- Compress generic guideline prose (§2 Simplicity First, §3 Surgical Changes) — same rules, fewer lines.
- Shrink the §Progetti inline table to the high-traffic rows + a pointer to `work/seo/PROJECTS.md` (removes duplication with the full registry).
- Deduplicate §Setup gotchas already fully covered by `docs/RULES.md` / local project CLAUDE.md.
- Net target: ~340 → **≤ 260 lines**, without dropping any routing pointer, hard gate, or the task-triage reflex just added to §1.
- Every cut is either **compression** (same instruction, tighter) or **delegation** (content already lives in a linked file) — never deletion of a live instruction with no home.

Out of scope (do NOT touch): §0 Limits, §1 Think Before Coding (incl. the task-triage reflex), §Architettura spec-driven, all routing tables. No new content added. No linked-file content changed — only the pointers to them stay.

## Capabilities

### New Capabilities
- `claude-md-contract`: the root CLAUDE.md defined as a guarded agent-routing contract — the invariants (routing pointers, hard gates, task-triage reflex, session-start protocol) that any trim MUST preserve, plus a line-budget target and a compression-not-deletion rule.

### Modified Capabilities
<!-- None — no pre-existing spec governs CLAUDE.md; this change introduces the contract. -->

## Impact

- One file edited: `CLAUDE.md` (root). The `AGENTS.md` symlink follows automatically.
- No code, no pipeline, no linked-file content changes.
- Recurring per-session token cost drops ~20–25%.
- **Risk**: silently dropping a routing pointer or a gate → agents misroute. Mitigated by the spec invariant list + a before/after grep check (tasks §1.2, §4.3).
