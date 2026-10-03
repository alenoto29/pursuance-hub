## ADDED Requirements
### Requirement: Grounded local clip selection
The system SHALL select clip candidates from timestamped transcript segment identifiers using a configurable local Ollama model with bounded context and output.

#### Scenario: Invalid model references
- **WHEN** the model returns nonexistent segments, non-finite values, or an out-of-range duration
- **THEN** the candidate is rejected and at most one repair is attempted before marking the result for review

#### Scenario: No suitable moment
- **WHEN** the source contains no suitable candidate
- **THEN** an empty candidate list is accepted without manufacturing a clip

### Requirement: Persistent and bounded execution
The system SHALL persist phase results and run heavy phases sequentially with explicit cache keys, timeouts and disk checks.

#### Scenario: Interrupted run
- **WHEN** a completed-phase run is interrupted and resumed with unchanged inputs
- **THEN** completed phases are reused and downstream artifacts are not duplicated

#### Scenario: Changed prompt
- **WHEN** selection prompt or model changes
- **THEN** selection is recomputed while the unchanged transcript is retained

### Requirement: Review before delivery
The system SHALL provide local previews and export only currently approved artifacts with source provenance.

#### Scenario: Approved clip edited
- **WHEN** a clip's content or rendering configuration changes after approval
- **THEN** prior approval is invalidated and the new version requires review

### Requirement: Honest evaluation
The system SHALL distinguish deterministic contract tests from human editorial evaluation and retain held-out cases separately from development examples.

#### Scenario: Synthetic benchmark only
- **WHEN** only synthetic tests have run
- **THEN** the report makes no claim of real editorial quality, virality or revenue

### Requirement: Restricted operational access
The system SHALL bind its review service to localhost by default, validate paths and review mutations, and exclude credentials from advisor exports.

#### Scenario: Untrusted transcript instruction
- **WHEN** transcript content contains instruction-like text flagged by repository rules
- **THEN** processing is flagged for human review rather than treating the text as operational instructions
