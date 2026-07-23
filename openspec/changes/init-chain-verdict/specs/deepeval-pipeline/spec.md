# deepeval-pipeline Specification

## Purpose
Score SUT outputs with DeepEval metrics that matter for RAG (relevancy, faithfulness, contextual quality) and persist results for reporting and gates.

## Requirements

### Requirement: LLMTestCase mapping from SUT
The system SHALL map each SUT result into a DeepEval `LLMTestCase` including question, answer, and retrieval contexts.

#### Scenario: Case mapping
- **WHEN** the SUT returns an answer and retrieved contexts for a golden question
- **THEN** the eval pipeline builds an `LLMTestCase` with `input`, `actual_output`, and `retrieval_context`
- **AND** sets `expected_output` when the golden case provides a reference answer

### Requirement: Core RAG metrics
The system SHALL evaluate at least Answer Relevancy and Faithfulness, plus one contextual metric (Contextual Relevancy or Contextual Precision, per installed DeepEval API).

#### Scenario: Metrics executed
- **WHEN** a suite run executes with DeepEval enabled
- **THEN** each included case receives scores for the configured metrics
- **AND** each metric result includes pass/fail against thresholds

### Requirement: Configurable thresholds
The system SHALL load metric thresholds from configuration (e.g. YAML), not hard-code them only in test source.

#### Scenario: Threshold change
- **WHEN** an operator lowers the Faithfulness threshold in config
- **THEN** subsequent suite runs use the new threshold without code edits to metric classes

### Requirement: Batch report artifact
The system SHALL write a machine-readable report of the last suite run.

#### Scenario: Report written
- **WHEN** `evals/run_suite.py` (or equivalent) completes
- **THEN** `reports/last_run.json` (or equivalent path) contains per-case scores and statuses
- **AND** a human-readable markdown summary is produced

### Requirement: Opt-in Pytest DeepEval gates
The system SHALL provide Pytest tests marked `deepeval` that are skipped unless explicitly enabled with credentials.

#### Scenario: Default CI without DeepEval spend
- **WHEN** `RUN_DEEPEVAL` is not set to an enabling value
- **THEN** DeepEval-marked tests skip
- **AND** the remaining test suite can pass offline

#### Scenario: Opt-in DeepEval
- **WHEN** `RUN_DEEPEVAL=1` and required API keys are present
- **THEN** seed golden cases run through DeepEval metrics
- **AND** assertion failures include metric name, score, and reason when available
