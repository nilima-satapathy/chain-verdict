## Phase gates (mandatory)

After **each** numbered section below is completed, spawn the **phase-gate verification subagent** (see `AGENTS.md` and `.grok/skills/phase-gate/`) and require `VERDICT: PASS` before the next section.

| Section | Phase id for `run_phase_gate.py` |
|---------|----------------------------------|
| 0 | `0-identity` |
| 1 | `1-scaffold` |
| 2 | `2-corpus-golden` |
| 3 | `3-langchain-sut` |
| 4 | `4-langsmith-tracing` |
| 5 | `5-deepeval-pipeline` |
| 6 | `6-failure-attribution` |
| 7 | `7-experiment-compare` |
| 8 | `8-eval-console` |
| 9 | `9-regression-ci` |
| 10 | `10-docs-ship` |
| Ship | `ship` or `--all-completed` |

```powershell
python scripts/run_phase_gate.py --phase <id>
```

---

## 0. Identity lock (before code)

- [x] 0.1 Confirm name **ChainVerdict** / repo `chain-verdict` (reject DocQ/rag-doc naming)
- [x] 0.2 Write root `README.md` skeleton: tagline, anti-DocQ comparison table, architecture
- [x] 0.3 Add `docs/NOT_DOCQ.md` (positioning checklist for PRs)
- [x] 0.4 Add `openspec/config.yaml` + this change folder (done when OpenSpec lands)

## 1. Scaffold

- [x] 1.1 Create package layout: `src/sut/`, `src/eval/`, `src/taxonomy/`, `src/config/`, `console/`, `corpus/`, `golden_dataset/`, `experiments/`, `evals/`, `tests/`, `reports/`
- [x] 1.2 `requirements.txt` + `requirements-dev.txt` (langchain, langsmith, chromadb, deepeval optional-dev, pytest, streamlit)
- [x] 1.3 `.env.example` (Groq/OpenAI-compatible, LangSmith, `RUN_DEEPEVAL`, project name)
- [x] 1.4 `.gitignore`, `pytest.ini` with `deepeval` marker
- [x] 1.5 `src/config/settings.py` loading env + paths

## 2. Corpus & golden dataset (eval-first, not chat-first)

- [x] 2.1 Author synthetic **QA / GenAI quality** corpus (4–8 docs) under `corpus/` — **not** DocQ sample PDFs
- [x] 2.2 Define `golden_dataset/schema.json` + `rag_eval_cases.json` (≥25 cases; seed 8 marked `quick`)
- [x] 2.3 Case fields: id, question, reference_answer, case_type, tags, expected_source_hints, expect_oos
- [x] 2.4 Include mix: factual, distractor-heavy, out-of-scope, weak-evidence

## 3. LangChain SUT

- [x] 3.1 `SutConfig` dataclass / YAML loader (chunk_size, overlap, top_k, model, temperature)
- [x] 3.2 Ingest + split + Chroma index build from `corpus/`
- [x] 3.3 LCEL retrieve→generate chain returning answer + contexts + sources + latency
- [x] 3.4 `FixtureSUT` for offline deterministic answers/contexts (CI)
- [x] 3.5 CLI: `python -m src.sut.probe --case rag-001` (single case invoke, not chat server)

## 4. LangSmith tracing

- [x] 4.1 Wire env-based tracing; default project `chain-verdict`
- [x] 4.2 Named runs `case:{id}` + metadata (config_id, suite)
- [x] 4.3 Degraded mode: `data/local_traces/*.jsonl` when no LangSmith key
- [x] 4.4 `docs/LANGSMITH_DEBUG.md` — walkthrough: fail → find run → inspect retriever I/O
- [ ] 4.5 Manual verify: one live trace visible in LangSmith UI (checklist item — needs user key)

## 5. DeepEval pipeline

- [x] 5.1 Adapter `src/eval/deepeval_metrics.py` (Answer Relevancy, Faithfulness, Contextual*)
- [x] 5.2 `eval/thresholds.yaml`
- [x] 5.3 Map SUT result → `LLMTestCase` (input, actual_output, retrieval_context, expected_output)
- [x] 5.4 Batch runner `evals/run_suite.py` → `reports/last_run.json` + `.md`
- [x] 5.5 Pytest `tests/test_deepeval_rag.py` seed cases; skip without `RUN_DEEPEVAL=1` + keys
- [x] 5.6 Document free-tier cost / judge model in README

## 6. Failure attribution

- [x] 6.1 Implement `classify_failure(scores, case) -> label + rationale`
- [x] 6.2 Unit tests for taxonomy heuristics (no network)
- [x] 6.3 Attach taxonomy to each case in `last_run.json`
- [x] 6.4 Aggregate counts in report markdown

## 7. Experiment compare

- [x] 7.1 Two experiment YAML profiles (e.g. `top_k=3` vs `top_k=6` OR chunk 512 vs 1024)
- [x] 7.2 Runner compares same case subset; writes `reports/experiment_delta.json`
- [x] 7.3 Markdown table: per-metric mean A/B + per-case winner

## 8. Eval Console (not chat app)

- [x] 8.1 Streamlit **Suite Run** page (table of case results)
- [x] 8.2 **Case Detail** (scores, context preview, taxonomy, run name for LangSmith)
- [x] 8.3 **Taxonomy** summary view
- [x] 8.4 **Experiments** compare view
- [x] 8.5 **Setup** checklist (keys present?)
- [x] 8.6 Explicitly **no** chat-home layout; optional secondary “single probe” only if time

## 9. Regression gates & CI

- [x] 9.1 Always-on tests: taxonomy, schema load, FixtureSUT smoke
- [x] 9.2 `pytest -m "not deepeval"` green offline
- [x] 9.3 GitHub Actions workflow for smoke
- [x] 9.4 Optional `workflow_dispatch` full DeepEval job (secrets)

## 10. Docs & portfolio ship

- [x] 10.1 README: architecture diagram (text/svg), quickstart, interview script
- [x] 10.2 `docs/INTERVIEW.md` — 60s pitch + DeepEval-vs-LangSmith debug story
- [x] 10.3 `docs/evidence/` — placeholder for LangSmith screenshot + report snippet
- [x] 10.4 Career plan note: `04-projects/project-06-chain-verdict/SPEC.md`
- [ ] 10.5 OpenSpec: validate change; after implementation archive into `openspec/specs/` (optional later)

## 11. Stretch (post-MVP)

- [ ] 11.1 LangGraph node-level graph
- [ ] 11.2 Retrieval-poison / injection corpus cases
- [ ] 11.3 HTML ship report
- [ ] 11.4 Second model experiment preset
