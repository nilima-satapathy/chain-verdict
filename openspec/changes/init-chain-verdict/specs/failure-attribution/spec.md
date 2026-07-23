# failure-attribution Specification

## Purpose
Translate raw metric scores into an AI Test Engineer–friendly root-cause class so operators debug the right stage (retrieval vs generation) instead of only staring at a pass rate.

## Requirements

### Requirement: Taxonomy labels
The system SHALL assign each evaluated case one primary label from a fixed set including at least: `OK`, `RETRIEVAL`, `GENERATION`, `MIXED`, `OUT_OF_SCOPE_OK` (and may include `UNKNOWN`).

#### Scenario: Grounded but irrelevant context fails contextual metric
- **WHEN** contextual quality is below threshold and the case is in-domain
- **THEN** the taxonomy label is `RETRIEVAL` (or `MIXED` if generation metrics also fail hard)
- **AND** a short rationale string is produced

#### Scenario: Good context, unfaithful answer
- **WHEN** contextual metrics pass and Faithfulness fails
- **THEN** the taxonomy label is `GENERATION`
- **AND** the rationale references faithfulness

#### Scenario: All metrics pass
- **WHEN** all configured metrics meet thresholds
- **THEN** the taxonomy label is `OK`

### Requirement: Out-of-scope handling
The system SHALL treat cases marked out-of-scope using policy-aware labeling.

#### Scenario: OOS case with appropriate refusal or weak grounding
- **WHEN** a case has `expect_oos` (or equivalent) and the answer does not fabricate a confident grounded claim
- **THEN** the label may be `OUT_OF_SCOPE_OK` per documented rules
- **AND** the report does not count it as a silent retrieval success

### Requirement: Deterministic unit-testable classifier
The taxonomy classifier SHALL be a pure function of scores + case metadata (no network).

#### Scenario: Unit test without APIs
- **WHEN** unit tests supply synthetic metric score dicts
- **THEN** classification returns expected labels without calling LangChain or DeepEval

### Requirement: Aggregation
The system SHALL aggregate taxonomy counts for a suite run.

#### Scenario: Suite summary
- **WHEN** a suite finishes with multiple cases
- **THEN** the report includes counts per taxonomy label
