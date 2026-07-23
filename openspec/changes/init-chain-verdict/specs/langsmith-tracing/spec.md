# langsmith-tracing Specification

## Purpose
Observe every SUT invocation with LangSmith (or a documented degraded local trace) so failed DeepEval cases can be root-caused by inspecting retrieval and generation spans.

## Requirements

### Requirement: Env-configured LangSmith project
The system SHALL support LangSmith tracing via standard LangChain environment variables and a default project name of `chain-verdict` (overridable).

#### Scenario: Tracing enabled
- **WHEN** `LANGCHAIN_TRACING_V2` is true and a valid `LANGCHAIN_API_KEY` is set
- **THEN** SUT invokes are exported as LangSmith runs under the configured project

### Requirement: Stable run naming for eval cases
The system SHALL name evaluation runs so a case can be found without guessing.

#### Scenario: Eval case run name
- **WHEN** an evaluation runs golden case `rag-001`
- **THEN** the trace run name includes `rag-001` (e.g. `case:rag-001`)
- **AND** metadata includes at least `case_id` and `config_id` when available

### Requirement: Degraded mode without LangSmith
The system SHALL remain usable for local SUT and offline tests when LangSmith is not configured.

#### Scenario: No API key
- **WHEN** LangSmith API key is missing
- **THEN** the SUT still returns answers for evaluation
- **AND** the system writes a local trace record (e.g. JSONL) or clearly reports tracing disabled
- **AND** the Eval Console setup view indicates LangSmith is not configured

### Requirement: Debug documentation
The system SHALL document how to go from a failed metric to a LangSmith (or local) trace inspection.

#### Scenario: Operator follows debug guide
- **WHEN** Faithfulness fails for a case
- **THEN** documentation instructs the operator to open the named run
- **AND** to inspect retrieved documents versus the generated answer
