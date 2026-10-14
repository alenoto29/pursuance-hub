# claude-md-contract Specification

## Purpose
TBD - created by archiving change trim-claude-md. Update Purpose after archive.
## Requirements
### Requirement: Routing pointers preserved
The trimmed CLAUDE.md SHALL retain a working pointer to each authoritative index: `work/seo/PROJECTS.md`, `work/seo/PROJECTS_INACTIVE.md`, `personal/skills/ROUTING.md`, `docs/RULES.md`, `CONTEXT.md`, and `vault/decisions/`.

#### Scenario: A pointer would be removed
- **WHEN** the trimmed CLAUDE.md is diffed against the pre-trim baseline
- **THEN** every one of those six pointers still appears and resolves to an existing path

### Requirement: Hard gates preserved
The trimmed CLAUDE.md SHALL retain, with trigger and instruction intact, every hard behavioral gate: the 5-hour limit rule (§0), the `ppn-design-system` HTML/CSS gate, the `offer-page-generator` mandatory pipeline, and the contract-checks pre-commit gate.

#### Scenario: A gate survives the trim
- **WHEN** the trimmed file is reviewed against the gate list
- **THEN** each gate is present with its trigger and its "must do X" instruction — compression of wording is allowed, meaning is unchanged

### Requirement: Task-triage reflex preserved
The trimmed CLAUDE.md §1 SHALL retain the task-triage reflex in full: the 7-axis difficulty→stage table plus the `blindspot pass`, `quiz` and `impl-notes` stage definitions.

#### Scenario: Triage content intact
- **WHEN** the trimmed file is searched
- **THEN** the triage table (all seven axes) and the three new-stage definitions remain present

### Requirement: Session-start protocol preserved
The trimmed CLAUDE.md SHALL retain the "Prima cosa a inizio sessione" protocol steps: memory recall, `PROJECTS_INACTIVE` check, `CONTEXT.md` for ambiguous terms, `ROUTING.md` for skill choice, and contract-check-before-cross-project-pipeline.

#### Scenario: Protocol steps intact
- **WHEN** the trimmed file is reviewed
- **THEN** each session-start step is still present, wording may be tighter

### Requirement: Line budget
The trimmed CLAUDE.md SHALL be meaningfully shorter than the pre-trim baseline (~340 lines), targeting **≤ 260 lines**, while satisfying every preservation requirement above.

#### Scenario: Measure after trim
- **WHEN** `wc -l CLAUDE.md` is run after the trim
- **THEN** the count is ≤ 260 and all preservation requirements above still hold

### Requirement: Compression not deletion
Every line removed by the trim SHALL be either compressed (same instruction, fewer words) or delegated (its content already lives in a file that the trimmed CLAUDE.md still points to). No live instruction SHALL be deleted without a home.

#### Scenario: Auditing a removed line
- **WHEN** a line present in the baseline is absent from the trimmed file
- **THEN** either an equivalent tighter instruction remains in CLAUDE.md, or that content exists in a linked file referenced from CLAUDE.md

