# Observability for LLM Pipelines

Document ID: DOC-OBS-08

## What to trace

For a RAG chain, capture at least: user question, retrieved document ids/snippets, final prompt version, model name, token usage, latency, and final answer.

## LangSmith role

LangSmith (or equivalent) stores runs and nested spans so an AI Test Engineer can open a failed evaluation case and inspect whether retrieval returned the wrong chunks.

## Correlation with eval metrics

When Faithfulness fails but Contextual Relevancy is high, open the generation span. When Contextual metrics fail, open the retriever span first.

## Local degraded mode

If a tracing backend is unavailable, write structured local logs (JSONL) with the same fields so offline demos still support root-cause stories.
