## Context

Greenfield **AI Test Engineer** portfolio lab. Prior projects already cover:

- **DocQ** — build a RAG *product* (chat + citations + hit@k)
- **LLM Eval Dashboard** — golden/red-team batch eval for a *non-RAG* assistant
- **QA Sentinel** — live chat with online quality gate

**ChainVerdict** fills the industry-toolchain gap: **LangChain SUT + LangSmith traces + DeepEval ship gates**, with **failure attribution** and **experiment compare**. It must feel like a **lab console for pipeline quality**, not a second document chatbot.

## Goals / Non-Goals

**Goals:**
- LangChain LCEL (or equivalent) retrieve→generate pipeline as **SUT**
- LangSmith tracing enabled and documented for every eval invoke
- DeepEval metrics on real `retrieval_context` + `actual_output`
- Golden dataset designed for **eval scenarios** (factual, weak retrieval, OOS, adversarial)
- Automatic **failure taxonomy** from metric patterns
- Side-by-side **experiment** configs with metric deltas
- Pytest regression: smoke always; DeepEval opt-in
- Eval Console UI focused on **runs / scores / taxonomy / experiments**

**Non-Goals:**
- Chat-first Streamlit like DocQ or QA Sentinel
- “Upload PDF → chat” product flows as MVP hero
- Multi-tenant production platform
- Ragas (this project standardizes on DeepEval)
- Paid-only models as default
- Pixel-perfect design system

## Decisions

### D1 — Product identity

| Field | Decision |
|-------|----------|
| Name | **ChainVerdict** |
| Repo | `chain-verdict` |
| Path | `C:\Users\admin\Code\chain-verdict` |
| Metaphor | Court/lab: the **chain** is on trial; metrics deliver a **verdict** |
| Portfolio slot | Project 6 (after P5 QA Sentinel) |

### D2 — Separation from DocQ (hard rules)

| Rule | Enforcement |
|------|-------------|
| No chat transcript as primary UI | Eval Console shows case table + run detail |
| No “citations carousel” as hero | Sources appear only inside **trace/debug** panels |
| Different package layout | `src/sut/`, `src/eval/`, `src/taxonomy/`, `console/` — not DocQ’s `ingest/retrieve/generate` mirror alone |
| Different corpus | Ship a **QA / GenAI policy handbook** mini-corpus (synthetic markdown/PDF), not DocQ’s sample API PDFs |
| Different golden schema | `rag_eval_cases.json` with `case_type`, `expected_failure_mode` hints, tags for taxonomy tests |
| README lead | “AI Test Engineer lab” in first 10 lines — not “Ask questions over PDFs” |

### D3 — Responsibility split (toolchain)

| Concern | Owner | Must not |
|---------|--------|----------|
| Build & run RAG steps | **LangChain** (`src/sut/`) | DeepEval must not implement retrieval |
| Observe spans / debug | **LangSmith** | Custom full tracer as MVP (optional local fallback log only) |
| Score & gate quality | **DeepEval** + Pytest | LangSmith is not the pass/fail engine |
| Ground truth | Golden JSON | Never auto-promote model answers to gold without human review |
| Root cause label | `failure-attribution` | Don’t only show raw scores |

### D4 — LangChain SUT design

```text
load docs → split(chunk_size, overlap) → embed → Chroma
question → retriever(k) → context docs → prompt → LLM → answer
```

- Implement as LCEL `Runnable` chain returning structured result:
  - `answer: str`
  - `contexts: list[str]` (page_content)
  - `source_labels: list[str]`
  - `latency_ms`, `model`, `config_id`
- Config object `SutConfig(chunk_size, chunk_overlap, top_k, model, temperature)` for experiments
- Default LLM: OpenAI-compatible (Groq) via env; offline **FixtureSUT** returns canned answer+context for CI smoke without network

### D5 — LangSmith tracing

- Env: `LANGCHAIN_TRACING_V2=true`, `LANGCHAIN_API_KEY`, `LANGCHAIN_PROJECT=chain-verdict`
- Every eval case invoke uses `run_name=f"case:{case_id}"` and metadata: `case_id`, `config_id`, `suite`
- Design assumes traces appear in LangSmith UI when key present
- When key **absent**: SUT still runs; local JSONL run log under `data/local_traces/` (degraded mode); console shows “LangSmith not configured”
- README documents one debug walkthrough: failed Faithfulness → open run → inspect retriever documents

### D6 — DeepEval pipeline

| Metric | Purpose | Needs |
|--------|---------|--------|
| `AnswerRelevancyMetric` | On-topic answer? | input + actual_output |
| `FaithfulnessMetric` | Grounded in context? | actual_output + retrieval_context |
| `ContextualRelevancyMetric` (or Precision if API differs) | Context useful for question? | input + retrieval_context |

- Thresholds in `eval/thresholds.yaml` (default 0.5; tunable)
- Batch runner `evals/run_suite.py` writes `reports/last_run.json` + markdown summary
- Pytest `tests/test_deepeval_rag.py`: small seed IDs; `@pytest.mark.deepeval`; skip unless `RUN_DEEPEVAL=1` and judge/SUT keys
- **Judge/SUT keys**: reuse OpenAI-compatible env pattern from prior projects

### D7 — Failure attribution (differentiator)

Heuristic (document as v1, not ML classifier):

| Pattern | Class |
|---------|--------|
| Low contextual relevancy/precision; faithfulness may be high or low | `RETRIEVAL` |
| High contextual; low faithfulness | `GENERATION` |
| Low relevancy of answer; mixed context | `MIXED` or `GENERATION` |
| Case tagged OOS and answer refuses / weak | `OUT_OF_SCOPE_OK` if policy met |
| All metrics pass thresholds | `OK` |

Output per case: `taxonomy_label`, `rationale`, metric scores. Console aggregates counts.

### D8 — Experiment compare

- Define two `SutConfig` profiles in YAML (`experiments/chunk_512.yaml` vs `chunk_1024.yaml` or `k_3` vs `k_6`)
- Run same golden subset on both; table of metric mean deltas + win/lose per case
- Purpose: show AI Test Engineer **experimental** mindset (like A/B from prior career), not chat UX

### D9 — Eval Console (UI)

Streamlit pages/sections:

1. **Suite Run** — select suite/seed → Run → progress → results table  
2. **Case Detail** — scores, contexts preview, taxonomy, suggested LangSmith run name  
3. **Taxonomy** — bar/counts of root-cause classes  
4. **Experiments** — pick A/B configs → compare  
5. **Setup** — env checklist (LangSmith / Groq / DeepEval flags)

**Forbidden as primary:** multi-turn chat widget as home screen.

Optional stretch: “Probe single question” debug box (single invoke)—secondary only.

### D10 — Corpus & dataset

- `corpus/` — 4–8 short markdown/PDF docs on **software testing + GenAI quality policy** (synthetic, license-clean)
- Design docs so some questions **must** retrieve doc A not B (supports contextual metrics)
- Include deliberate **distractor** passages for precision stress
- Golden cases ≥ 25 MVP (seed 8 for quick DeepEval)

### D11 — Testing strategy

| Layer | What |
|-------|------|
| Unit | taxonomy pure functions; config load; threshold load |
| Smoke | FixtureSUT + chain wiring without external APIs |
| Integration | real chain if keys; else skip |
| DeepEval | opt-in marker |
| CI | `pytest -m "not deepeval"` green; optional workflow_dispatch for full eval |

### D12 — Packaging & quality hygiene

- `requirements.txt` runtime; `requirements-dev.txt` (+ deepeval, pytest)
- `.env.example` with all keys documented
- `.gitignore`: `.env`, vector store, reports artifacts optional keep sample
- GitHub Actions: lint optional; pytest smoke required

## Architecture

```text
                    ┌──────────────────────────────────────┐
                    │            LangSmith                  │
                    │   runs: case:id · experiment:config  │
                    └─────────────────▲────────────────────┘
                                      │ traces
┌─────────────┐   SutConfig    ┌──────┴───────┐
│ corpus/     │ ─────────────► │ LangChain    │
│ (eval docs) │                │ SUT pipeline │
└─────────────┘                └──────┬───────┘
                                      │ answer + contexts
┌─────────────┐                       ▼
│ golden      │               ┌───────────────┐
│ rag cases   │ ────────────► │ DeepEval      │
└─────────────┘               │ metrics+gate  │
                              └───────┬───────┘
                                      │ scores
                              ┌───────▼───────┐
                              │ Taxonomy      │
                              │ RETRIEVAL /   │
                              │ GENERATION…   │
                              └───────┬───────┘
                                      ▼
                              ┌───────────────┐
                              │ Eval Console  │
                              │ + reports/    │
                              │ + Pytest CI   │
                              └───────────────┘
```

## Risks / Trade-offs

| Risk | Mitigation |
|------|------------|
| Looks like DocQ | Hard UI/corpus/README rules (D2); review checklist before ship |
| DeepEval cost / flakiness | Opt-in; seed subset; thresholds documented; smoke without judge |
| LangSmith key missing in demos | Local JSONL fallback; screenshots in `docs/evidence/` |
| LangChain API churn | Pin versions; thin wrapper in `src/sut/rag_chain.py` |
| Metric name differences across DeepEval versions | Adapter module `src/eval/deepeval_metrics.py` with import fallbacks |
| Scope creep to chat product | Stretch only; MVP tasks exclude chat page |

## Stretch (post-MVP)

1. LangGraph multi-node graph with per-node traces  
2. Poisoned-context / injection cases in corpus  
3. HTML ship report for portfolio  
4. Dual-model experiment presets  
5. Optional Phoenix backend  

## Open questions (resolve during M1 if needed)

1. Exact DeepEval metric class names for installed version (adapter isolates this).  
2. Embeddings: API embeddings vs local MiniLM (prefer **local/free** for ingest if Groq has no embeddings—document choice in M1).  
3. Whether console is single `console/app.py` or multipage Streamlit.  
