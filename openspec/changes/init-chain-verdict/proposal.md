## Why

Portfolio Projects 1–5 prove API/UI automation, building a **RAG chat product (DocQ)**, batch eval for a testing assistant, and a **live gated chatbot (QA Sentinel)**.

Hiring managers for **AI Test Engineer** roles still ask:

1. *“Have you used **LangChain** and **LangSmith**?”*
2. *“How do you **gate** RAG quality with something like **DeepEval**?”*
3. *“When an answer is wrong, was it **retrieval** or **generation**?”*

Those gaps are not filled by DocQ (product-first, custom pipeline, hit@k only) or by the Eval Dashboard (no LangChain/LangSmith, no RAG faithfulness/context metrics on live retrieval).

**ChainVerdict** is a greenfield **quality lab**, not another document chatbot. The LangChain pipeline is the **system under test (SUT)**. LangSmith is the **debugger**. DeepEval is the **release gate**. The UI is an **eval console** (suites, scores, traces, experiments)—not “ask me about your PDFs.”

### Explicit differentiation (anti–DocQ v2)

| | **DocQ (P3)** | **ChainVerdict (P6)** |
|--|---------------|------------------------|
| Hero surface | Chat Q&A + citations | Eval console: runs, metrics, taxonomy |
| User job | Get answers from docs | Decide if a pipeline is safe to ship |
| Orchestration | Custom Python RAG | **LangChain** LCEL |
| Observability | Logs / local only | **LangSmith** traces (required capability) |
| Metrics | hit@k, keyword-in-context | **DeepEval** relevancy, faithfulness, contextual |
| Outcome | “Helpful answer” | PASS/FAIL gate + **RETRIEVAL vs GENERATION** |
| Corpus story | Sample tech PDFs for demo chat | Fixed **eval corpus** designed for failure cases |

If a reviewer can describe this repo as “DocQ with LangChain,” the proposal has failed.

## What Changes

Greenfield product **ChainVerdict** (`chain-verdict`):

- LangChain RAG **SUT** (ingest → split → embed → retrieve → generate) with swappable params
- **LangSmith** tracing on every SUT invoke (named runs per golden case / experiment)
- **DeepEval** pipeline: Answer Relevancy, Faithfulness, Contextual Relevancy (or Precision)
- Golden **eval cases** with schema for reference answers, expected source hints, tags
- **Failure attribution** engine (metric patterns → root-cause class)
- **Experiment compare** (e.g. chunk_size A vs B, top_k A vs B) with metric deltas
- **Regression gates** via Pytest (`@pytest.mark.deepeval` opt-in; smoke without keys)
- **Eval Console** (Streamlit): run suite, table of scores, taxonomy breakdown, LangSmith project link—not a chat transcript as the primary UX
- OpenSpec SDD artifacts, README, interview script, CI

## Project naming

| Field | Value |
|-------|--------|
| **Display name** | **ChainVerdict** |
| **Repo / path** | `chain-verdict` → `C:\Users\admin\Code\chain-verdict` |
| **GitHub (later)** | `nilima-satapathy/chain-verdict` |
| **Tagline** | *LangChain under test · LangSmith traces · DeepEval verdicts* |
| **Why this name** | “Chain” = LangChain SUT; “Verdict” = ship/no-ship from eval—not “Doc”, “Q&A”, or “Chat” |

### Name alternatives considered

| Name | Why not primary |
|------|-----------------|
| TraceVerdict | Good; less “LangChain” signal |
| ContextCritic | Good; weaker CI/gate metaphor |
| PipelineProbe | Generic |
| rag-quality-lab | Sounds like a tutorial folder; easy to confuse with DocQ |
| DocQ Eval / rag-doc-qa-v2 | **Rejected** — DocQ branding |

## Capabilities

### New Capabilities

- `langchain-sut`: LangChain RAG pipeline as system under test (not a chat product API)
- `langsmith-tracing`: All SUT runs emit LangSmith traces with stable run naming
- `deepeval-pipeline`: DeepEval metrics + batch/Pytest evaluation over golden cases
- `failure-attribution`: Map metric outcomes to RETRIEVAL / GENERATION / MIXED / OK / OUT_OF_SCOPE
- `experiment-compare`: Run two SUT configs and report metric deltas
- `regression-gates`: CI-friendly Pytest gates (opt-in DeepEval; always-on smoke)
- `eval-console`: Operator UI for suites, results, taxonomy, experiment compare (not chat-first)

### Modified Capabilities

- (none — greenfield; no prior `openspec/specs/` source of truth)

## Impact

| Area | Impact |
|------|--------|
| New repo | `chain-verdict` at `C:\Users\admin\Code\chain-verdict` |
| Stack learning | LangChain, LangSmith, DeepEval (JD alignment) |
| Relation to DocQ | Conceptual successor in *quality*, **not** a fork or UI clone |
| Relation to P4 | Complementary: P4 = assistant golden eval; P6 = **RAG pipeline** eval + traces |
| Relation to P5 | Complementary: P5 = online chat gate; P6 = offline/lab release gate for RAG |
| Free tier | Groq (SUT ± judge); LangSmith free dev; DeepEval opt-in token cost |
| Deploy | Optional; localhost + screenshots of LangSmith + DeepEval report enough for MVP |
| Out of scope | Multi-tenant SaaS, DocQ feature parity, chat-as-primary-UX |

## Better ideas (Stretch — not MVP blockers)

1. LangGraph graph (retrieve → grade documents → generate) with per-node LangSmith spans  
2. Promptfoo or additional red-team suite for *retrieval injection* (poisoned chunks)  
3. Phoenix as optional OSS trace backend if LangSmith key unavailable  
4. HTML/Markdown ship report artifact for LinkedIn  
5. Compare Groq vs second free model under same DeepEval suite  

## Non-goals (MVP)

- Consumer **chatbot** UX or “upload any PDF and chat” as the hero feature  
- Replacing or forking DocQ / reusing DocQ `app.py` layout  
- DeepEval on every keystroke or interactive chat turn  
- Full Ragas library (DeepEval only for this project’s eval pipeline)  
- Production multi-user auth, billing, or SLAs  
- Training / fine-tuning models  
- Claiming LangSmith “production ops” beyond personal-project tracing  

## Success criteria (proposal-level)

1. A stranger reading the README cannot reasonably call it “DocQ v2.”  
2. Demo path: run eval suite → DeepEval scores → open LangSmith run for a failed case → state root cause class.  
3. Resume bullets can cite LangChain + LangSmith + DeepEval without stretching truth.  
