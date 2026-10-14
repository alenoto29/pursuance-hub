## 1. Baseline + guardrail

- [x] 1.1 Record baseline `wc -l CLAUDE.md` (expected 340)
- [x] 1.2 Grep-capture the invariant set into a before/after checklist: 6 routing pointers (`PROJECTS.md`, `PROJECTS_INACTIVE.md`, `ROUTING.md`, `RULES.md`, `CONTEXT.md`, `vault/decisions/`), 5 gates (5h-limit, ppn-design-system, offer-page-generator, contract-checks pre-commit, exercise-reviewer), triage table, session-start steps

## 2. Compress generic guidelines (safest, zero routing loss)

- [x] 2.1 Tighten §2 Simplicity First prose — same rules, ~1/3 the lines
- [x] 2.2 Tighten §3 Surgical Changes prose — same rules, tighter
- [x] 2.3 Decide open question: compress §2/§3 in place vs delegate to `docs/AGENT-GUIDELINES.md` (default: in place)
- [x] 2.4 Re-measure `wc -l`; confirm invariant checklist still 100%

## 3. Dedup project + setup detail

- [x] 3.1 Shrink §Progetti inline table to high-traffic rows + pointer to `work/seo/PROJECTS.md`
- [x] 3.2 Remove §Setup gotchas already covered by `docs/RULES.md` / local project CLAUDE.md
- [x] 3.3 Re-measure `wc -l`

## 4. Verify + ship

- [x] 4.1 Final `wc -l CLAUDE.md` ≤ 260
- [x] 4.2 Diff-audit: every removed line is compression or delegation (spec req "Compression not deletion")
- [x] 4.3 Confirm all 6 routing pointers resolve, all 5 gates present, triage + session-start intact (before/after checklist from 1.2)
- [x] 4.4 `openspec validate trim-claude-md --strict`
- [x] 4.5 Commit `refactor: trim CLAUDE.md to ~250 lines (compress guidelines, dedup project/setup pointers)`

## Deviations (apply 2026-10-14)

- Baseline 339 lines (not 340). Gate `exercise-reviewer` already absent pre-trim (dropped in `ad09a800` with `study/`) — invariant N/A, not removed by this change.
- §2.3: compressed in place (no `docs/AGENT-GUIDELINES.md`).
- §4 Goal-Driven Execution also compressed in place (needed to reach budget; not in out-of-scope list).
- Beyond §Setup, delegated detail to files that already hold it: outreach backend commands → `outreach-publishers/CLAUDE.md`, Jarvis → `jarvis/SETUP.md`, PR/a2a detail → `work/seo/PROJECTS.md`.
- Added 2 root-map lines (`portfolio/`, `personal/tools/duocodex`) — approved by Alessandro after /init review; breaks "no new content" but fits budget (final 250).
