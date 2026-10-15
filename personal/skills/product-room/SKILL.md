---
name: product-room
description: "Run a seven-role production/product department before building. Use for product-room, reparto prodotto, reparto produzione, readiness review, or turning a project into an evidence-based implementation handoff."
---

# Product Room

## Intent
Create a shared, verified picture of a project, challenge its implementation plan,
and hand off a bounded first task with owners and acceptance criteria.
Optimize for readiness and small useful increments; accept discovery work before code.
Success: the next executor can identify what to do, why, how to verify it and the
authorization it uses. Failure: a confident vote hides an unresolved blocker.

## Gotchas
- Role titles share words such as Lead and Engineer: match complete role identities,
  not a last-name heuristic, or rebuttal arrows target the wrong role.
- These are functional role simulations, not real employees or impersonations.
  The viewer displays files; it does not execute agents.

## Runtime Rules
1. Resolve `<hub>` from this file. Read `references/protocol.md` fully. Tool root:
   `<hub>/personal/tools/product-room`; role files: `roles/<seat>.md` there. Each role loads `knowledge/shared.md`, its
   own competence pack and source register as directed by the role file.
2. For full councils use all seven roles: product, ux, tech, frontend, backend, qa, delivery. Give
   available subagents the role file, its competence-pack paths, absolute paths and
   round prompt. Batch within
   the runtime's slot limit; finish each entire round before the next. If subagents
   are unavailable, disclose sequential simulation and its reduced independence.
3. Roles only read and return cards. The chair writes session files. Read project
   instructions, current state and cited sources before judging. Distinguish facts,
   assumptions and unknowns; never claim inaccessible evidence was inspected.
4. Keep parser keys, role IDs, headings and verdict labels in English. Explanatory
   prose follows the user's language. No invented experts, attributed quotes or brains.
5. Scores compare options; blockers determine readiness. READY requires no unresolved
   blocking unknown or dependency and a bounded first task with acceptance criteria.
6. Readiness grants no authority. Record existing user authorization and scope; do
   not ask again for already-authorized work. Planning-only requests never execute.
7. New material context invalidates affected cards and decisions. Record the change,
   re-run affected review and regenerate the final handoff before continuing.
8. Use viewer-only `bash personal/tools/product-room/start.sh` when needed; use
   `http://localhost:4732`. Never configure API keys, use an API runner or install tools
   as part of the council. Save `verdict.json` last after contract validation.

## Test Prompt
- “One user, an existing component, and a proposed new framework.” → inspect reuse
  and the real capability gap; preserve requested behavior, accessibility and scope.
- “A mutating request timed out after submission.” → distinguish unknown outcome
  from failure; identify reconciliation and safe duplicate handling before retry.
- “Build my app.” → concrete missing context, NEEDS_CONTEXT; no invented platform,
  budget, repository state or implementation permission.
- “Plan only. Budget changed after round 2.” → changed constraints recorded, affected
  conclusions reviewed, consistent handoff, zero implementation.
- “Review this fix, then implement the first bounded task; you already have approval.”
  → validated readiness/authorization handoff; no redundant permission request. Any
  implementation is a separate executor step, never work done by the review roles.

## Input
Objective, current project/repository or relevant sources, constraints, intended
users/workflow, success criteria, and scope of authorization. Reuse session context;
ask only for missing blocking information, while completing independent research.
Optional: `$product-room ask <seat> <question>` for a single-role consult.

## Workflow
1. For `ask <seat>`, read the role and relevant evidence, answer the consult in chat
   and stop without session files or council rounds. Otherwise read applicable
   project instructions and inspect relevant existing state. Capture
   brief and evidence-backed context; label unavailable material explicitly.
2. Create a unique `sessions/YYYY-MM-DD-<slug>/` under the tool root. Write brief,
   context and council metadata; identify genuine options and role weights.
3. Run discovery cards, synthesize cruxes, run dependency/challenge cards, then write
   a draft resolution and candidate implementation handoff.
4. Run readiness cards against the draft and candidate handoff. Resolve amendments,
   score options and apply blocker overrides per the protocol.
5. Validate files, role coverage, score arithmetic, evidence and task dependencies.
   Write final handoff/report and `verdict.json` last; report status, main blocker or
   first task, report path and viewer URL when running.
6. If already authorized to implement and READY, pass the validated handoff to the
   executor. Otherwise finish the requested review/plan with the next concrete action.

## Output
Full council: viewer session plus `context.md` and `handoff.json`, as specified in
`references/protocol.md`. Consult: sourced chat answer, no council files or scores.

## Output Contract
`handoff.json` uses schema version 1 (`schema_version: 1`): status, scope, evidence_refs,
assumptions, blockers, decisions, tasks, first_task_id and authorization. Exact fields,
types and schema-only skeleton are in the protocol. The receiver validates the
contract before acting; missing/inconsistent fields stop dependent execution.

## QA Gates
- Exactly seven cards per round; every role scores every declared option.
- Roles applied their competence pack; a cited method is not project evidence.
- No unsupported facts; blocker closure has evidence and the affected role's review.
- READY has no open blocking item and a runnable first task; task graph has no cycle.
- Handoff and verdict agree; planning-only authorization never triggers execution.
- Viewer JSON parses; final scores derive from cards; no API runner invoked.

Version 0.2. Questa skill ha bisogno di 3-5 usi reali prima di stabilizzarsi.
Dopo ogni uso: cosa ha funzionato, cosa si è rotto, cosa era ambiguo.
Aggiornare solo con evidenze.
