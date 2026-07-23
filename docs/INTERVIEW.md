# Interview script — ChainVerdict

## 60-second pitch

> ChainVerdict is an **AI Test Engineer lab**, not a chatbot. I put a **LangChain RAG pipeline under test**, trace every invoke with **LangSmith**, and score it with **DeepEval** (relevancy, faithfulness, contextual metrics) plus free offline gates. Failures are labeled **RETRIEVAL vs GENERATION** so I fix the right stage. The UI is an **eval console**—suites, taxonomy, experiments—not “ask your PDFs.” That complements DocQ, which proves I can *build* RAG; this proves I can *ship-gate* it.

## How it differs from DocQ / Eval Dashboard / Sentinel

| Project | Story |
|---------|--------|
| DocQ | Build RAG product |
| LLM Eval Dashboard | Golden/red-team for a chat assistant (custom metrics) |
| QA Sentinel | Online chat quality gate |
| **ChainVerdict** | LangChain + LangSmith + DeepEval **pipeline verdicts** |

## Debug story (memorize)

1. Suite shows `rag-00X` FAIL, taxonomy `GENERATION` or `RETRIEVAL`.  
2. Open LangSmith run `case:rag-00X` (or local JSONL).  
3. If chunks wrong → change `top_k` / chunking (use **Experiments**).  
4. If chunks right → fix prompt / model / temperature.  
5. Re-run quick suite; pass rate and taxonomy counts move.

## Stack keywords for JD

LangChain · LangSmith · DeepEval · Pytest · golden datasets · failure attribution · CI smoke vs opt-in judge · free-tier Groq
