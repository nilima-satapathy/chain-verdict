# ChainVerdict — step-by-step user journey

Complete path through **every major feature**, from first install to advanced live eval.

**Product identity:** AI Test Engineer **lab** (not a PDF chatbot).  
See also: [NOT_DOCQ.md](./NOT_DOCQ.md) · [INTERVIEW.md](./INTERVIEW.md) · [LANGSMITH_DEBUG.md](./LANGSMITH_DEBUG.md) · [README](../README.md)

---

## Map of the product

```text
YOU (operator)
    │
    ├─► Eval Console (browser)     http://localhost:8506
    ├─► CLI (terminal)             suite / probe / phase-gate / experiments
    └─► Optional cloud             Groq (LLM) · LangSmith (traces) · DeepEval (judge)

                    corpus/ + golden_dataset/
                              │
                              ▼
                    LangChain or Fixture SUT
                              │
              answer + contexts + run_name
                              │
              offline metrics (+ optional DeepEval)
                              │
                         taxonomy
                              │
                    reports/ + Console UI
```

| Area | What it’s for |
|------|----------------|
| **Suite Run** | Main path — run evals, see pass/fail |
| **Case Detail** | Debug one case deeply |
| **Taxonomy** | See *why* cases fail (retrieval vs generation) |
| **Experiments** | A/B two pipeline configs |
| **Setup** | Keys, modes, readiness |
| **Probe** | One-case smoke (secondary) |
| **CLI / CI** | Same gates without the UI |

---

# Journey 0 — Understand the story (2 minutes)

**Goal:** Know what you are *not* building.

1. Open `docs/NOT_DOCQ.md` and `README.md`.
2. Remember the split:

| DocQ | ChainVerdict |
|------|----------------|
| Chat over PDFs | Eval lab for a RAG **pipeline** |
| “Was the answer useful?” | “Can we **ship** this config?” |

3. Interview one-liner:  
   *LangChain under test · LangSmith traces · DeepEval verdicts · failure taxonomy.*

---

# Journey 1 — First-time setup (offline)

**Goal:** Run everything with **no API keys**.

### Step 1.1 — Enter the project

```powershell
cd C:\Users\admin\Code\chain-verdict
python -m venv .venv
.\.venv\Scripts\activate
```

### Step 1.2 — Install (pick what you need)

| Need | Install |
|------|---------|
| Tests + CLI only | `pip install -r requirements-ci.txt` |
| Eval Console UI | `pip install -r requirements-console.txt` |
| Live LangChain + DeepEval | `pip install -r requirements-dev.txt` |

### Step 1.3 — Env

```powershell
copy .env.example .env
```

Keep for offline:

```env
SUT_MODE=fixture
RUN_DEEPEVAL=0
LANGCHAIN_TRACING_V2=false
```

### Step 1.4 — Prove CI path

```powershell
pytest tests/ -q -m "not deepeval"
python scripts/run_phase_gate.py --ship
```

**You should see:** tests pass, ship gate `VERDICT: PASS`.

---

# Journey 2 — Eval Console shell (UI orientation)

**Goal:** Learn layout before running data.

### Step 2.1 — Start the app

```powershell
python -m streamlit run console/app.py --server.port 8506
```

Open: **http://localhost:8506**

### Step 2.2 — Read the hero

- Title **Eval Console** (serif, Claude-like)
- Subtitle: lab, **not** a PDF chatbot
- KPI strip: Cases / Passed / Pass rate / Failed (empty until first suite)

### Step 2.3 — Side panel

| Control | What it does |
|---------|----------------|
| **«** | Collapse panel → icon rail |
| **»** | Expand → full labels + brand + status |
| **▶ Suite Run** | Main eval flow |
| **◎ Case Detail** | One-case deep dive |
| **▦ Taxonomy** | Root-cause chart |
| **⇄ Experiments** | A/B configs |
| **⚙ Setup** | Keys / modes |
| **⌁ Probe** | Single-case debug (secondary) |

Footer (expanded only): current `SUT_MODE`, LangSmith mode, DeepEval flag.

### Step 2.4 — Mental model

You are an **operator**, not a chat user.  
Flow: **configure → run suite → inspect → attribute → compare → decide ship/no-ship**.

---

# Journey 3 — Suite Run (core feature)

**Goal:** Run the golden suite and get a report.

### Step 3.1 — Go to Suite Run

Click **▶ Suite Run** (default home).

### Step 3.2 — Choose options

| Control | Options | Meaning |
|---------|---------|---------|
| **Suite** | `quick` / `full` | quick = 8 seed cases; full = all ~28 |
| **SUT mode** | `fixture` / `live` | fixture = canned offline; live = LangChain + LLM |
| **Enable DeepEval** | off / on | off = free offline metrics; on = LLM-as-judge (needs key + package) |

**First run:** Suite = **quick**, mode = **fixture**, DeepEval = **off**.

### Step 3.3 — Run

Click **Run evaluation suite**.

**What happens under the hood:**

```text
for each golden case:
  1. SUT.invoke(question) → answer + contexts + run_name (case:rag-00X)
  2. Offline metrics (must_include, source_hint, OOS heuristics)
  3. Optional DeepEval (relevancy, faithfulness, contextual)
  4. Taxonomy label (OK / RETRIEVAL / GENERATION / …)
  5. Case pass/fail
→ write reports/last_run.json + last_run.md
→ update Console KPIs + table
```

### Step 3.4 — Read results

1. **KPI strip** — totals and pass rate.
2. **Taxonomy caption** — e.g. `OK=8`.
3. **Results table** columns:

| Column | Meaning |
|--------|---------|
| `case_id` | Golden id (`rag-001`…) |
| `passed` | Ship-style pass for that case |
| `taxonomy` | Root-cause class |
| `latency_ms` | How long the SUT took |
| `run_name` | Trace id (`case:rag-001`) |
| `case_type` | factual / distractor / oos / … |

4. **Download last_run.json** — portfolio evidence / sharing.

### Step 3.5 — Same thing from CLI (no UI)

```powershell
python evals/run_suite.py --suite quick --mode fixture
```

Exit code `0` if all passed, `1` if any failed.

---

# Journey 4 — Case Detail (debug one failure)

**Goal:** Answer “what happened on this case?”

### Step 4.1 — Open Case Detail

Need a report first (Journey 3).

### Step 4.2 — Pick a case

Dropdown lists all case ids from the last run.

### Step 4.3 — Read the investigation panel

| Element | How to use it |
|---------|----------------|
| **PASS / FAIL chip** | Immediate verdict |
| **Taxonomy chip** | Where to look next |
| **run_name** | Find LangSmith run or local JSONL |
| **Rationale** | Human-readable taxonomy reason |
| **Latency / model / config** | Runtime context |
| **Question** | What we asked |
| **Answer** | What the SUT said |
| **Scores** | Metric breakdown (JSON) |
| **Contexts (expanders)** | What retrieval (or fixture) provided |

### Step 4.4 — Debug decision tree

```text
Taxonomy = RETRIEVAL?
  → Wrong/weak contexts → change chunk_size, top_k, corpus, embeddings

Taxonomy = GENERATION?
  → Contexts look fine → change prompt, model, temperature

Taxonomy = MIXED?
  → Fix retrieval first, then re-check generation

Taxonomy = OUT_OF_SCOPE_OK?
  → Good refusal / unknown behavior for OOS cases

Taxonomy = OK + PASS?
  → No action for ship gate
```

### Step 4.5 — Trace follow-up

- If LangSmith on: project `chain-verdict`, filter `case:rag-00X`.
- If not: `data/local_traces/traces-YYYYMMDD.jsonl`.
- Guide: [LANGSMITH_DEBUG.md](./LANGSMITH_DEBUG.md).

---

# Journey 5 — Taxonomy (portfolio of failures)

**Goal:** See the **shape** of quality, not only pass rate.

### Step 5.1 — Open Taxonomy

After a suite run.

### Step 5.2 — Read the chart + table

Counts per label across the suite.

### Step 5.3 — Why this feature exists

| Pass rate alone | Taxonomy |
|-----------------|----------|
| “80% passed” | “Most fails are RETRIEVAL” |
| No fix target | Clear fix target |

**Interview line:** *I don’t only report accuracy; I attribute failures to retrieval vs generation.*

### Labels (v1 heuristics)

| Label | Typical meaning |
|-------|-----------------|
| `OK` | Metrics meet thresholds |
| `RETRIEVAL` | Context/source quality weak |
| `GENERATION` | Context OK, answer metrics fail |
| `MIXED` | Both sides weak |
| `OUT_OF_SCOPE_OK` | OOS case handled as unknown/refuse |
| `UNKNOWN` | Not enough signal |

---

# Journey 6 — Experiments (A/B configs)

**Goal:** Measure impact of pipeline knobs (AI Test Engineer habit).

### Step 6.1 — Know the profiles

Files in `experiments/`:

- `topk_3.yaml` — `top_k: 3`
- `topk_6.yaml` — `top_k: 6`

(You can add more YAMLs: chunk size, model, etc.)

### Step 6.2 — Open Experiments in Console

1. Profile A / Profile B
2. SUT mode (`fixture` first)
3. **Compare profiles**

### Step 6.3 — Read compare output

| Output | Meaning |
|--------|---------|
| Pass rate A / B | Which config wins overall |
| Deltas (B − A) | Metric mean changes |
| Per-case winner | Which config passed each case |

### Step 6.4 — CLI equivalent

```powershell
python evals/compare_experiments.py --mode fixture
```

Writes `reports/experiment_delta.json` (+ markdown).

### Step 6.5 — How you’d use this live

1. Run A/B with `mode=live` and real keys.
2. If `top_k=6` raises contextual scores but hurts faithfulness, record that tradeoff.
3. Pick a default `SutConfig` for “ship.”

---

# Journey 7 — Setup (readiness checklist)

**Goal:** Know what is configured before a live demo.

### Step 7.1 — Open Setup

JSON checklist includes:

- SUT mode
- API key present?
- Base URL / model
- LangSmith on/mode/project
- DeepEval flag
- UI theme note

### Step 7.2 — Interpret warnings

| Message | Meaning | Action |
|---------|---------|--------|
| LangSmith not configured | Degraded local traces | OK for offline; set key for live demo |
| No LLM API key | Live SUT won’t work | Stay on fixture or add Groq key |
| DeepEval env true | Judge may spend tokens | Only when you intend to |

### Step 7.3 — Install reminder on page

Console install path documented in Setup (same as README).

---

# Journey 8 — Probe (secondary single-case)

**Goal:** Fast check one golden case without full suite.

### Step 8.1 — Open Probe

Last nav item on purpose (not home).

### Step 8.2 — Select case + mode → Probe case

Returns answer + `run_name` + sources + latency.

### Step 8.3 — CLI equivalent

```powershell
python -m src.sut.probe --case rag-001 --mode fixture
# live:
python -m src.sut.probe --case rag-001 --mode live
```

**Not for:** free-form “ask anything about my PDFs” product chat.

---

# Journey 9 — Understand the data behind evals

**Goal:** Know *what* you’re evaluating.

### Step 9.1 — Corpus (`corpus/`)

8 handbook docs (strategy, API, GenAI eval, RAG debug, guardrails, CI, timeouts/SLO, observability).  
**Not** DocQ’s sample PDFs.

### Step 9.2 — Golden set (`golden_dataset/rag_eval_cases.json`)

| Field | Role |
|-------|------|
| `id` | Stable case id |
| `question` | Prompt to SUT |
| `reference_answer` | Ideal answer (when known) |
| `must_include` | Offline concept gates |
| `case_type` | factual / distractor / oos / … |
| `expected_source_hints` | Retrieval oracle hints |
| `expect_oos` | Out-of-scope behavior |
| `quick` | In seed suite |

~28 cases; 8 with `quick: true`.

### Step 9.3 — Thresholds (`eval/thresholds.yaml`)

Pass bars for DeepEval + offline metrics (tunable without code).

---

# Journey 10 — Fixture vs Live SUT

### Fixture (`SUT_MODE=fixture`)

| | |
|--|--|
| Uses | Golden references + synthetic contexts |
| Needs | No API |
| Good for | CI, demos, learning UI |
| Limitation | Doesn’t prove real retrieval quality |

### Live (`SUT_MODE=live`)

| | |
|--|--|
| Uses | LangChain: load corpus → chunk → embed → Chroma → retrieve → LLM |
| Needs | `OPENAI_API_KEY` (+ base URL for Groq) |
| Good for | Real RAG behavior |
| First run | May download MiniLM embeddings |

```env
SUT_MODE=live
OPENAI_API_KEY=gsk_...
OPENAI_BASE_URL=https://api.groq.com/openai/v1
OPENAI_MODEL=llama-3.1-8b-instant
```

```powershell
python evals/run_suite.py --suite quick --mode live
```

---

# Journey 11 — LangSmith tracing

**Goal:** Debug with spans, not only final answer.

### Step 11.1 — Enable

```env
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=lsv2_...
LANGCHAIN_PROJECT=chain-verdict
```

### Step 11.2 — Run a live case/suite

Each eval should name runs like `case:rag-001`.

### Step 11.3 — In LangSmith UI

1. Open project **chain-verdict**
2. Find run by name
3. Inspect retriever docs vs generation

### Step 11.4 — Degraded mode (no key)

Every invoke still writes **local JSONL** under `data/local_traces/`.  
Setup shows LangSmith mode = local/degraded.

---

# Journey 12 — DeepEval (LLM-as-judge)

**Goal:** Semantic metrics on top of offline gates.

### Step 12.1 — Enable

```env
RUN_DEEPEVAL=1
# + API key for judge
```

```powershell
pip install -r requirements-dev.txt
# Console: check "Enable DeepEval"
# or CLI:
python evals/run_suite.py --suite quick --mode fixture --deepeval
pytest tests/test_deepeval_rag.py -v
```

### Step 12.2 — Metrics (when available)

| Metric | Question |
|--------|----------|
| Answer relevancy | On-topic? |
| Faithfulness | Grounded in context? |
| Contextual relevancy/precision | Useful retrieval? |

### Step 12.3 — Cost discipline

- Default CI: **DeepEval off**
- Opt-in only
- Seed cases in Pytest, not full 28 on every PR

---

# Journey 13 — Phase gates & maintenance

**Goal:** Quality process as you build.

### Step 13.1 — List phases

```powershell
python scripts/run_phase_gate.py --list
```

### Step 13.2 — Gate one phase

```powershell
python scripts/run_phase_gate.py --phase 8-eval-console
```

### Step 13.3 — Full ship

```powershell
python scripts/run_phase_gate.py --ship
```

Reports: `reports/phase_gates/<phase>.json`.

### Step 13.4 — Agent rule

`AGENTS.md` + `.grok/skills/phase-gate`: after each implementation phase, spawn a **verification subagent** and require `VERDICT: PASS`.

### Step 13.5 — GitHub

Repo: https://github.com/nilima-satapathy/chain-verdict  
CI: offline smoke on PR/main (`requirements-ci.txt`).  
Playbook: [REPO_MAINTENANCE.md](./REPO_MAINTENANCE.md).

---

# Journey 14 — End-to-end “demo day” path (recommended)

Use this for interviews / LinkedIn.

| Step | Action | Feature shown |
|------|--------|----------------|
| 1 | Start Console offline | UI shell, panel collapse |
| 2 | Suite Run quick + fixture | Golden eval, KPIs, table |
| 3 | Case Detail on one case | Scores, contexts, run_name |
| 4 | Taxonomy tab | Failure attribution |
| 5 | Experiments A/B | Config science |
| 6 | Setup tab | Readiness / free-tier honesty |
| 7 | *(optional)* Live + LangSmith | Real RAG + traces |
| 8 | *(optional)* DeepEval on | LLM-as-judge |
| 9 | Show `reports/last_run.json` | Artifact evidence |
| 10 | One-liner from [INTERVIEW.md](./INTERVIEW.md) | Narrative |

**Time:** ~5–8 minutes offline; +3–5 minutes if live.

---

# Journey 15 — Feature checklist (everything)

Use this as a “have I touched it?” list.

### Console

- [ ] Collapse / expand side panel
- [ ] Navigate all 6 pages
- [ ] Suite Run quick + full
- [ ] Fixture vs live (if keyed)
- [ ] DeepEval checkbox (if keyed)
- [ ] Results table + download JSON
- [ ] Case Detail chips, scores, contexts
- [ ] Taxonomy chart
- [ ] Experiment compare
- [ ] Setup checklist warnings
- [ ] Probe one case

### CLI / engine

- [ ] `evals/run_suite.py`
- [ ] `evals/compare_experiments.py`
- [ ] `python -m src.sut.probe`
- [ ] FixtureSUT
- [ ] LangChain SUT (live)
- [ ] Local traces JSONL
- [ ] LangSmith (optional)
- [ ] Offline metrics
- [ ] DeepEval adapter (optional)
- [ ] Taxonomy classifier
- [ ] `phases.yaml` / `run_phase_gate.py`
- [ ] Pytest smoke + optional deepeval tests
- [ ] GitHub Actions CI

### Data / docs

- [ ] Browse `corpus/`
- [ ] Read a few golden cases
- [ ] `eval/thresholds.yaml`
- [ ] `docs/NOT_DOCQ.md`, `INTERVIEW.md`, `LANGSMITH_DEBUG.md`

---

# One diagram — happy path

```text
Setup (fixture)
    → open Console
    → Suite Run (quick)
    → green KPIs
    → Case Detail (any rag-00X)
    → Taxonomy (all OK on fixture)
    → Experiments (topk 3 vs 6)
    → (later) live + LangSmith + DeepEval
    → ship story for interviews
```

---

# Quick reference

| What | Where |
|------|--------|
| Console | http://localhost:8506 |
| Ship gate | `python scripts/run_phase_gate.py --ship` |
| Quick suite | `python evals/run_suite.py --suite quick --mode fixture` |
| Probe | `python -m src.sut.probe --case rag-001 --mode fixture` |
| Repo | https://github.com/nilima-satapathy/chain-verdict |
| Project root | `C:\Users\admin\Code\chain-verdict` |

---

*Document version: 1.0 · ChainVerdict portfolio project · AI Test Engineer lab*
