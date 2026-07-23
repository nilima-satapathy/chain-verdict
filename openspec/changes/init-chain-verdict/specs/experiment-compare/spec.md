# experiment-compare Specification

## Purpose
Compare two SUT configurations on the same golden subset to measure quality impact of retrieval/generation parameters (AI Test Engineer experimentation).

## Requirements

### Requirement: Declarative experiment profiles
The system SHALL load experiment profiles from configuration files that specify `SutConfig` parameters.

#### Scenario: Load two profiles
- **WHEN** the operator selects profiles A and B from `experiments/`
- **THEN** both profiles parse into valid `SutConfig` objects

### Requirement: Paired evaluation
The system SHALL run the same case ids against both profiles and collect DeepEval (or fixture) metrics for each.

#### Scenario: Compare top_k variants
- **WHEN** profile A and profile B differ only in `top_k`
- **AND** a compare run is executed on the quick seed set
- **THEN** the system produces per-case scores for A and B
- **AND** computes per-metric mean deltas (B − A or documented direction)

### Requirement: Compare artifact
The system SHALL write an experiment comparison report.

#### Scenario: Delta report
- **WHEN** an experiment compare completes
- **THEN** `reports/experiment_delta.json` (or equivalent) exists
- **AND** a markdown table summarizes metric means for A vs B

### Requirement: Not a chat A/B UI
Experiment compare SHALL be exposed as a lab operation (CLI and/or Eval Console section), not as end-user dual chatbots.

#### Scenario: Operator path
- **WHEN** a user wants to compare configs
- **THEN** they run compare from console/CLI
- **AND** they are not required to hold two parallel chat sessions
