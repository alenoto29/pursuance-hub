## ADDED Requirements

### Requirement: Goal-aware two-stage retrieval
The `ppn-design-system` gate SHALL surface UX principles using a goal-aware pipeline: Stage-0 establishes the component's goal, Stage-1 recalls candidates by deterministic component-type tag match, and Stage-2 (Opus) selects rules whose `when` fits the stated goal.

#### Scenario: Goal stated before matching
- **WHEN** a component build triggers the gate
- **THEN** the gate first states the component's goal (inferred from the task, or asks one line if unclear) before retrieving rules

#### Scenario: Deterministic tag recall
- **WHEN** the component type is known
- **THEN** Stage-1 filters the corpus to rules whose `applies_to` includes that component type

#### Scenario: Intent match beyond type
- **WHEN** the stated goal implies a principle not captured by the type tag alone (e.g. goal "push users to mid-tier plan" on a pricing-table)
- **THEN** Stage-2 additionally surfaces goal-relevant rules such as Anchoring and Von Restorff

### Requirement: Advisory, non-blocking output
The gate SHALL surface matched principles as advisory suggestions with a per-rule rationale tied to the goal, and SHALL NOT block or reject output based on UX-theory judgment.

#### Scenario: Surface with rationale
- **WHEN** rules are matched for a component
- **THEN** each surfaced rule includes a why-line connecting it to the stated goal
- **AND** related rules from the graph are offered alongside

#### Scenario: No false reject
- **WHEN** UX principles are surfaced
- **THEN** the build proceeds without requiring conformance; the human applies judgment

#### Scenario: Corpus absent
- **WHEN** the corpus file is missing
- **THEN** the gate skips the advisory step gracefully and continues the existing visual-conformance check
