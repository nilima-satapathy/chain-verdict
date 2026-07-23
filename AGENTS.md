# ChainVerdict — agent instructions

Portfolio Project 6: **AI Test Engineer lab** (LangChain SUT · LangSmith · DeepEval).  
This is **not** DocQ v2. See `docs/NOT_DOCQ.md`.

## Mandatory: phase verification subagent

See also: [docs/PHASE_GATE.md](docs/PHASE_GATE.md) (issue #4 playbook).

After **every phase** of work is completed (OpenSpec tasks / `phases.yaml` ids), the parent agent **MUST**:

1. Mark the phase tasks done in `openspec/changes/init-chain-verdict/tasks.md` if applicable.
2. **Spawn a verification subagent** (do not only self-run tests in the parent when a phase ends).
3. The subagent runs the phase gate and returns `VERDICT: PASS` or `VERDICT: FAIL`.
4. If **FAIL**, the parent agent fixes issues and re-spawns the subagent (max 3 rounds) before starting the next phase.
5. Do **not** claim the phase complete or move to the next phase without `VERDICT: PASS`.

### How to spawn (Grok)

Use `spawn_subagent` with:

| Field | Value |
|-------|--------|
| `subagent_type` | `general-purpose` |
| `description` | `[phase-gate] <phase-id>` |
| `capability_mode` | `execute` (needs shell for pytest) |
| `cwd` | `C:\Users\admin\Code\chain-verdict` |
| `background` | `false` preferred when waiting on verdict; `true` only if parent continues other work |

**Prompt template:** copy from `.grok/skills/phase-gate/references/verifier-prompt.md` and substitute:

- `{{PHASE_ID}}` — e.g. `3-langchain-sut`, `6-failure-attribution`, or `ship`
- `{{PHASE_SUMMARY}}` — 2–5 bullets of what was just implemented

### Phase ids (`phases.yaml`)

| Id | Meaning |
|----|---------|
| `0-identity` | Naming / README / NOT_DOCQ |
| `1-scaffold` | Layout, config, deps |
| `2-corpus-golden` | Corpus + golden cases |
| `3-langchain-sut` | Fixture + LangChain SUT + probe |
| `4-langsmith-tracing` | Tracing + local JSONL |
| `5-deepeval-pipeline` | Metrics + suite runner |
| `6-failure-attribution` | Taxonomy |
| `7-experiment-compare` | A/B experiments |
| `8-eval-console` | Streamlit lab console |
| `9-regression-ci` | Pytest CI workflow |
| `10-docs-ship` | Interview/docs |
| `ship` | Full offline ship gate |

### Local gate (subagent runs this)

```powershell
cd C:\Users\admin\Code\chain-verdict
python scripts/run_phase_gate.py --phase {{PHASE_ID}}
# or full:
python scripts/run_phase_gate.py --ship
python scripts/run_phase_gate.py --all-completed
```

Reports: `reports/phase_gates/<phase>.json` and `reports/phase_gates/latest.json`.

### Skill

Project skill: `/phase-gate` → `.grok/skills/phase-gate/SKILL.md`

Parent agents may also invoke the skill when the user says “phase done”, “gate this phase”, or after finishing a milestone.

## Test defaults

- Offline CI: `pytest -m "not deepeval"` with `SUT_MODE=fixture`
- Do not require DeepEval/LangSmith keys for phase PASS unless the phase is explicitly live-only
- Never turn the Eval Console into a DocQ-style chat home

## Stack reminders

- LangChain = SUT  
- LangSmith = traces  
- DeepEval = opt-in eval gates  
- Taxonomy = RETRIEVAL vs GENERATION  
