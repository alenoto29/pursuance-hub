## 1. Baseline + guardrail

- [ ] 1.1 Record baseline `wc -l CLAUDE.md` (expected 340)
- [ ] 1.2 Grep-capture the invariant set into a before/after checklist: 6 routing pointers (`PROJECTS.md`, `PROJECTS_INACTIVE.md`, `ROUTING.md`, `RULES.md`, `CONTEXT.md`, `vault/decisions/`), 5 gates (5h-limit, ppn-design-system, offer-page-generator, contract-checks pre-commit, exercise-reviewer), triage table, session-start steps

## 2. Compress generic guidelines (safest, zero routing loss)

- [ ] 2.1 Tighten §2 Simplicity First prose — same rules, ~1/3 the lines
- [ ] 2.2 Tighten §3 Surgical Changes prose — same rules, tighter
- [ ] 2.3 Decide open question: compress §2/§3 in place vs delegate to `docs/AGENT-GUIDELINES.md` (default: in place)
- [ ] 2.4 Re-measure `wc -l`; confirm invariant checklist still 100%

## 3. Dedup project + setup detail

- [ ] 3.1 Shrink §Progetti inline table to high-traffic rows + pointer to `work/seo/PROJECTS.md`
- [ ] 3.2 Remove §Setup gotchas already covered by `docs/RULES.md` / local project CLAUDE.md
- [ ] 3.3 Re-measure `wc -l`

## 4. Verify + ship

- [ ] 4.1 Final `wc -l CLAUDE.md` ≤ 260
- [ ] 4.2 Diff-audit: every removed line is compression or delegation (spec req "Compression not deletion")
- [ ] 4.3 Confirm all 6 routing pointers resolve, all 5 gates present, triage + session-start intact (before/after checklist from 1.2)
- [ ] 4.4 `openspec validate trim-claude-md --strict`
- [ ] 4.5 Commit `refactor: trim CLAUDE.md to ~NNN lines (compress guidelines, dedup project/setup pointers)`
