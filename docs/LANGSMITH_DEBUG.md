# LangSmith debug walkthrough

## Goal

Go from a **failed DeepEval / suite metric** → the right **root cause** (retrieval vs generation).

## Prerequisites

```env
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=lsv2_...
LANGCHAIN_PROJECT=chain-verdict
SUT_MODE=live
OPENAI_API_KEY=...
```

If LangSmith is not configured, open `data/local_traces/traces-YYYYMMDD.jsonl` instead.

## Steps

1. Run a suite and open **Case Detail** in the Eval Console (or `reports/last_run.json`).
2. Note `run_name` — format `case:rag-00X`.
3. In LangSmith → project **chain-verdict** → filter by run name.
4. Inspect spans:
   - **Retriever / similarity search** → documents returned  
   - **LLM / chat** → final generation  
5. Map to taxonomy:

| Observation | Likely label |
|-------------|--------------|
| Wrong/missing chunks in retriever span | `RETRIEVAL` |
| Good chunks, bad answer | `GENERATION` |
| Both weak | `MIXED` |

6. Fix only the failing stage (chunk size / `top_k` / index **or** prompt / model).

## Interview line

> “DeepEval told me Faithfulness failed; LangSmith showed the retriever still returned the right SLO doc—so I treated it as a generation issue, not a vector-index bug.”
