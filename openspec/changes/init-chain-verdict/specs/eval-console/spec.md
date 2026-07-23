# eval-console Specification

## Purpose
Provide an operator-facing **Eval Console** to run suites, inspect scores and taxonomy, and compare experiments. The console is a lab workbench, not a document Q&A chatbot.

## Requirements

### Requirement: Suite run view
The console SHALL allow an operator to run an evaluation suite and view a results table.

#### Scenario: Run quick suite
- **WHEN** the operator starts a quick/seed suite run from the console
- **THEN** the UI shows progress or completion state
- **AND** lists per-case metric outcomes and taxonomy labels

### Requirement: Case detail view
The console SHALL show detail for a selected case including scores, taxonomy, and retrieved context preview.

#### Scenario: Inspect failed case
- **WHEN** the operator opens a failed case
- **THEN** metric scores and reasons (when available) are visible
- **AND** retrieved context snippets are visible for debugging
- **AND** the expected LangSmith run name or local trace pointer is shown

### Requirement: Taxonomy summary
The console SHALL display aggregate counts of taxonomy labels for the latest run.

#### Scenario: Summary after run
- **WHEN** a suite run has completed
- **THEN** the operator can see how many cases were OK vs RETRIEVAL vs GENERATION (and other labels)

### Requirement: Experiment section
The console SHALL expose experiment compare (or deep-link to its report) without requiring a chat interface.

#### Scenario: Compare configs
- **WHEN** the operator selects two experiment profiles and runs compare
- **THEN** the console shows or loads A/B metric summary

### Requirement: Setup checklist
The console SHALL surface whether LangSmith, SUT LLM, and DeepEval flags/keys appear configured.

#### Scenario: Missing LangSmith
- **WHEN** LangSmith key is absent
- **THEN** setup view indicates tracing is degraded/local
- **AND** suite run remains possible

### Requirement: Chat is not the home experience
The primary console navigation SHALL NOT be a multi-turn document chat transcript.

#### Scenario: First screen intent
- **WHEN** an operator opens the default console page
- **THEN** the primary actions are evaluation/lab operations (run suite, view results, taxonomy, experiments, setup)
- **AND** not “type a question to chat with your PDFs” as the sole hero action
