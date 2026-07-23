# langchain-sut Specification

## Purpose
Provide a LangChain-based RAG **system under test (SUT)** that can be invoked programmatically for evaluation. This capability builds and runs a pipeline; it does not define a consumer chat product.

## Requirements

### Requirement: LangChain RAG pipeline
The system SHALL implement a LangChain retrieve-then-generate pipeline over a fixed evaluation corpus.

#### Scenario: Successful invoke returns structured result
- **WHEN** a caller invokes the SUT with a question and a valid `SutConfig`
- **THEN** the SUT returns an answer string
- **AND** returns the list of retrieved context strings used for generation
- **AND** returns source labels for retrieved chunks when available
- **AND** returns latency and config identifiers for reporting

### Requirement: Configurable retrieval and chunking
The system SHALL allow chunk size, chunk overlap, and top-k retrieval to be set via `SutConfig` without code changes to the chain wiring.

#### Scenario: Different top-k
- **WHEN** the same question is run with two configs that differ only in `top_k`
- **THEN** both runs complete successfully
- **AND** each result records its own `config_id` for experiment compare

### Requirement: Evaluation corpus isolation
The system SHALL index documents from the project `corpus/` directory (or configured corpus path), not from DocQ project assets by default.

#### Scenario: Index build
- **WHEN** the operator builds or rebuilds the vector index
- **THEN** documents under the ChainVerdict corpus path are loaded and split
- **AND** a Chroma (or equivalent) collection is available to the retriever

### Requirement: Offline fixture SUT
The system SHALL provide a deterministic fixture SUT mode for CI and offline smoke tests that does not require network access.

#### Scenario: Fixture mode
- **WHEN** `SUT_MODE=fixture` (or equivalent) is active
- **THEN** invokes return canned answer and contexts for known case ids
- **AND** no external LLM HTTP call is required

### Requirement: Programmatic probe interface
The system SHALL expose a non-chat entrypoint (CLI or Python API) to run a single case or question through the SUT.

#### Scenario: CLI probe
- **WHEN** the operator runs the probe command with a golden case id
- **THEN** the system prints or returns answer, contexts summary, and latency
- **AND** does not require starting a chat UI
