# RAG Debugging Playbook

Document ID: DOC-RAG-DEBUG-04

When a RAG answer is wrong, separate **retrieval failure** from **generation failure** before changing prompts at random.

## Retrieval failure signals

- Expected source document never appears in top-k
- Retrieved chunks are thematically related but miss the fact needed
- top-k is too small or chunking split the answer across boundaries

## Generation failure signals

- Correct chunks are present in context
- Model ignores context, invents facts, or answers a different question
- Temperature is high and outputs vary wildly across runs

## Recommended debug loop

1. Log the question, top-k chunks, and distances/scores.
2. Score faithfulness and contextual metrics.
3. Label the defect RETRIEVAL or GENERATION.
4. Fix chunking/index/k OR prompt/model—not both blindly.

## Tooling

Tracing platforms (for example LangSmith) record spans for retrieve and generate steps so evaluators can inspect intermediate state.
