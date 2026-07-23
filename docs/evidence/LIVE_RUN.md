# Live run evidence (text)

**Date:** 2026-07-23  
**Environment:** Local Windows, project `.venv`, Groq OpenAI-compatible API  
**Config:** `SUT_MODE=live`, `RUN_DEEPEVAL=1`

## Probe

```text
python -m src.sut.probe --case rag-001 --mode live
```

| Field | Value |
|-------|--------|
| case_id | rag-001 |
| answer (summary) | Default HttpClient timeout is **30 seconds** |
| model | llama-3.1-8b-instant |
| run_name | case:rag-001 |
| sources | included `07_timeouts_and_slo.md` |

## Quick suite + DeepEval

```text
python evals/run_suite.py --suite quick --mode live --deepeval
```

| Metric | Value |
|--------|--------|
| passed / total | **7 / 8** |
| pass_rate | **0.875** |
| failed case | rag-008 |
| DeepEval metrics on cases | answer_relevancy, faithfulness, contextual_relevancy |

Artifact (local, gitignored): `reports/last_run.json`

## Screenshots

Add optional PNGs here (do not capture secrets):

- `langsmith-case-rag-001.png`
- `console-suite-live.png`
