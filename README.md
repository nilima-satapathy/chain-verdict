# ChainVerdict

**LangChain under test · LangSmith traces · DeepEval verdicts**

Portfolio Project 6 — **AI Test Engineer / GenAI Quality**  
Owner: [Nilima Satapathy](https://github.com/nilima-satapathy)

> **Not a document chatbot.** This is a **quality lab** for LangChain RAG pipelines.  
> See [docs/NOT_DOCQ.md](docs/NOT_DOCQ.md).

| | |
|--|--|
| **SUT** | LangChain retrieve→generate (or offline **FixtureSUT**) |
| **Traces** | LangSmith (or local JSONL degraded mode) |
| **Gates** | Offline lexical metrics + optional **DeepEval** |
| **Taxonomy** | `OK` · `RETRIEVAL` · `GENERATION` · `MIXED` · `OUT_OF_SCOPE_OK` |
| **UI** | Streamlit **Eval Console** (suites / taxonomy / experiments) |

---

## Why not DocQ v2?

| DocQ (P3) | ChainVerdict (P6) |
|-----------|-------------------|
| Chat over PDFs | Eval console for pipeline quality |
| Custom RAG | **LangChain** SUT |
| hit@k | **DeepEval** + offline gates + **failure taxonomy** |
| Local debug | **LangSmith** named runs `case:rag-00X` |

DocQ proves you can **build** RAG. ChainVerdict proves you can **test, trace, and gate** it.

---

## Architecture

```text
corpus/ ──► LangChain SUT ──► answer + contexts
                 │                  │
                 ▼                  ▼
            LangSmith            DeepEval + offline metrics
            (traces)             (verdicts)
                                    │
                                    ▼
                            Failure taxonomy
                                    │
                    Eval Console · reports/ · Pytest CI
```

---

## Quick start (offline — no API keys)

```powershell
cd C:\Users\admin\Code\chain-verdict
python -m venv .venv
.\.venv\Scripts\activate
pip install python-dotenv pyyaml pytest
# Full stack (live LangChain + console):
# pip install -r requirements.txt
# pip install -r requirements-dev.txt   # + DeepEval

copy .env.example .env
# keep SUT_MODE=fixture

pytest tests/ -q -m "not deepeval"
python evals/run_suite.py --suite quick --mode fixture
python -m src.sut.probe --case rag-001 --mode fixture
```

### Eval Console (lab UI — not a chatbot)

```powershell
pip install -r requirements-console.txt
python -m streamlit run console/app.py
```

Open **http://localhost:8501** — home is **Suite Run** (eval lab), not free-form PDF chat.

| Nav | Purpose |
|-----|---------|
| Suite Run | Run quick/full suite, KPI + results table |
| Case Detail | Scores, taxonomy, contexts, LangSmith run name |
| Taxonomy | Root-cause counts chart |
| Experiments | A/B config compare |
| Setup | Keys / LangSmith degraded mode |
| Single Probe | Secondary debug only |

### Live LangChain + optional LangSmith / DeepEval

```env
SUT_MODE=live
OPENAI_API_KEY=gsk_...
OPENAI_BASE_URL=https://api.groq.com/openai/v1
OPENAI_MODEL=llama-3.1-8b-instant

LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=lsv2_...
LANGCHAIN_PROJECT=chain-verdict

RUN_DEEPEVAL=1
```

```powershell
pip install -r requirements-dev.txt
python evals/run_suite.py --suite quick --mode live --deepeval
pytest tests/test_deepeval_rag.py -v
```

First live run downloads a small local embedding model (`all-MiniLM-L6-v2`).

---

## Commands

| Command | Purpose |
|---------|---------|
| `pytest -m "not deepeval"` | Offline CI smoke |
| `python evals/run_suite.py --suite quick` | Batch eval → `reports/last_run.*` |
| `python evals/compare_experiments.py` | top_k 3 vs 6 delta report |
| `python -m src.sut.probe --case rag-001` | Single-case SUT probe |
| `streamlit run console/app.py` | Eval Console |
| `python scripts/run_phase_gate.py --phase 3-langchain-sut` | Phase verification gate |
| `python scripts/run_phase_gate.py --ship` | Full offline ship gate |
| `python scripts/run_phase_gate.py --all-completed` | All phase gates + ship |

### Phase-gate subagent (required after each phase)

Agents **must** spawn a verification subagent after finishing a phase (see `AGENTS.md` and `.grok/skills/phase-gate/`).

```powershell
python scripts/run_phase_gate.py --list
python scripts/run_phase_gate.py --phase 6-failure-attribution
```

Reports: `reports/phase_gates/<phase>.json`

---

## Repository layout

```text
chain-verdict/
├── console/app.py           # Eval Console (lab UI)
├── corpus/                  # QA / GenAI handbook (not DocQ PDFs)
├── golden_dataset/          # rag_eval_cases.json (28 cases, 8 quick)
├── eval/thresholds.yaml
├── evals/run_suite.py
├── experiments/             # topk_3 vs topk_6
├── src/sut/                 # FixtureSUT + LangChainSUT + tracing
├── src/eval/                # offline + DeepEval + pipeline
├── src/taxonomy/            # failure attribution
├── tests/
├── openspec/                # SDD plan
└── docs/                    # NOT_DOCQ, LANGSMITH_DEBUG, INTERVIEW
```

---

## OpenSpec

- Change: [`openspec/changes/init-chain-verdict/`](openspec/changes/init-chain-verdict/)
- Capabilities: `langchain-sut`, `langsmith-tracing`, `deepeval-pipeline`, `failure-attribution`, `experiment-compare`, `regression-gates`, `eval-console`

---

## Interview one-liner

> “I built ChainVerdict to put a LangChain RAG pipeline on trial—DeepEval for verdicts, LangSmith for root cause, and a taxonomy that separates retrieval bugs from generation bugs.”

More: [docs/USER_JOURNEY.md](docs/USER_JOURNEY.md) · [docs/LIVE_PATH.md](docs/LIVE_PATH.md) · [docs/PHASE_GATE.md](docs/PHASE_GATE.md) · [docs/INTERVIEW.md](docs/INTERVIEW.md) · [docs/LANGSMITH_DEBUG.md](docs/LANGSMITH_DEBUG.md)

---

## License

Portfolio project — personal / interview demos.
