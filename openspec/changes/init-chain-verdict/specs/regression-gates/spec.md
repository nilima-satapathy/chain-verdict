# regression-gates Specification

## Purpose
Provide automated quality gates suitable for CI and local regression, separating free offline smoke from token-cost DeepEval gates.

## Requirements

### Requirement: Offline smoke always available
The system SHALL include automated tests that validate schema loading, taxonomy, and fixture SUT behavior without external APIs.

#### Scenario: Default pytest
- **WHEN** a developer runs `pytest -m "not deepeval"` with no API keys
- **THEN** smoke tests pass
- **AND** no live LLM or DeepEval judge call is required

### Requirement: DeepEval gate opt-in
DeepEval regression tests SHALL be opt-in and clearly marked.

#### Scenario: Marker
- **WHEN** tests call DeepEval metrics
- **THEN** they are marked with `deepeval`
- **AND** are excluded from the default CI smoke command

### Requirement: CI workflow
The repository SHALL include a GitHub Actions workflow that runs offline smoke on push/PR.

#### Scenario: PR check
- **WHEN** a pull request is opened
- **THEN** CI runs offline smoke tests
- **AND** the workflow does not fail solely because DeepEval secrets are absent

### Requirement: Seed subset for expensive gates
Opt-in DeepEval tests SHALL run a small seed of cases by default, not the full suite, unless explicitly configured.

#### Scenario: Seed size
- **WHEN** `RUN_DEEPEVAL=1` runs Pytest DeepEval tests
- **THEN** only designated quick/seed case ids are required for green
- **AND** full-suite eval remains available via batch runner
