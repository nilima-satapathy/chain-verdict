# Live path verification (LangChain · LangSmith · DeepEval)

Closes the gap described in issue **#3**: offline CI stays fixture-only; **live** quality is verified manually or via optional GitHub Actions secrets.

## What “live” means

| Piece | Role |
|-------|------|
| **LangChain SUT** | Corpus → chunk → retrieve → LLM answer (`SUT_MODE=live`) |
| **LangSmith** | Named runs `case:rag-00X` when `LANGCHAIN_TRACING_V2=true` + API key |
| **DeepEval** | LLM-as-judge metrics when `RUN_DEEPEVAL=1` + key + package |

Offline CI (`requirements-ci.txt`) never requires these secrets.

---

## Secrets (local `.env`)

Copy `.env.example` → `.env` (gitignored):

```env
OPENAI_API_KEY=...
OPENAI_BASE_URL=https://api.groq.com/openai/v1
OPENAI_MODEL=llama-3.1-8b-instant
SUT_MODE=live

LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=...
LANGCHAIN_PROJECT=chain-verdict

RUN_DEEPEVAL=1
```

Install:

```powershell
pip install -r requirements-dev.txt
```

---

## Manual verification checklist

Run from repo root with keys set:

- [ ] **Probe live**
  ```powershell
  python -m src.sut.probe --case rag-001 --mode live
  ```
  Expect a grounded answer (e.g. HttpClient timeout **30 seconds**) and `run_name: case:rag-001`.

- [ ] **Quick suite live + DeepEval**
  ```powershell
  python evals/run_suite.py --suite quick --mode live --deepeval
  ```
  Expect `reports/last_run.json` with offline + DeepEval metric keys (`answer_relevancy`, `faithfulness`, `contextual_relevancy` when available).

- [ ] **LangSmith** (if key set)
  - Open project `chain-verdict`
  - Find run `case:rag-001` (or other ids)
  - Inspect retrieve / generate spans  
  Guide: [LANGSMITH_DEBUG.md](./LANGSMITH_DEBUG.md)

- [ ] **Console live**
  ```powershell
  python -m streamlit run console/app.py
  ```
  Suite Run → SUT mode **live** → Enable DeepEval → Run

- [ ] **Evidence** (optional portfolio)
  - Save screenshots under `docs/evidence/` (see folder README)
  - Keep secrets out of screenshots

### Reference local result (2026-07-23)

| Check | Result |
|-------|--------|
| Live probe `rag-001` | Pass — timeout answered as 30 seconds |
| Quick suite live + DeepEval | **7/8** passed (pass_rate 0.875) |
| Metrics present | must_include, source_hint, answer_relevancy, faithfulness, contextual_relevancy |
| Retriever | MiniLM/Chroma when available; pure-Python **lexical** fallback if HF embeddings blocked |

Details: [evidence/LIVE_RUN.md](./evidence/LIVE_RUN.md)

---

## Optional CI: `workflow_dispatch`

GitHub Actions workflow: `.github/workflows/ci.yml`

### Always on PR/push

- Job **`smoke`**: fixture only (`requirements-ci.txt`) — no secrets

### Manual (Actions → CI → Run workflow)

| Input | Effect |
|-------|--------|
| `run_deepeval` | Job **deepeval**: Pytest DeepEval seed (`fixture` SUT + judge) |
| `run_live` | Job **live**: LangChain live probe + optional live suite (needs secrets) |

### Repository secrets to configure

| Secret | Required for | Example |
|--------|----------------|---------|
| `OPENAI_API_KEY` | deepeval + live | Groq or OpenAI key |
| `OPENAI_BASE_URL` | optional | `https://api.groq.com/openai/v1` |
| `OPENAI_MODEL` | optional | `llama-3.1-8b-instant` |
| `LANGCHAIN_API_KEY` | live tracing (optional) | LangSmith key |

Default model/base are set in the workflow if secrets are omitted (except the API key).

---

## Windows note

If `sentence-transformers` / `regex` fails under Application Control, live SUT falls back to `src/sut/lexical_retriever.py` so Groq generation still runs.
