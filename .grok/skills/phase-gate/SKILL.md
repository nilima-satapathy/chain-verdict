---
name: phase-gate
description: >
  After each ChainVerdict project phase, spawn a verification subagent that runs
  scripts/run_phase_gate.py for that phase and requires VERDICT PASS before
  continuing. Use when a phase/milestone is completed, user says phase done,
  gate phase, verify phase, /phase-gate, or after finishing OpenSpec tasks for
  chain-verdict.
metadata:
  short-description: "Phase test subagent for ChainVerdict"
---

# /phase-gate — ChainVerdict phase verification subagent

## When to use

- Immediately after completing any phase in `phases.yaml` / OpenSpec tasks
- User says: "phase done", "gate this", "verify phase", `/phase-gate`
- Before starting the next phase or claiming ship-ready

## Parent agent steps (mandatory)

1. Identify `PHASE_ID` (e.g. `5-deepeval-pipeline`). If user said "all" or "ship", use `--ship` or `--all-completed`.
2. Spawn subagent with the **Verifier prompt** below (fill placeholders).
3. Wait for result. Look for `VERDICT: PASS` or `VERDICT: FAIL`.
4. On **FAIL**: fix issues cited by the subagent, then re-spawn (max 3 rounds).
5. On **PASS**: tell the user the phase gate passed; only then proceed.

Do **not** skip the subagent and only run tests yourself when a phase ends—the point is an independent check.

## Spawn parameters

```
tool: spawn_subagent
subagent_type: general-purpose
description: [phase-gate] {{PHASE_ID}}
capability_mode: execute
cwd: C:\Users\admin\Code\chain-verdict
background: false
```

If `spawn_subagent` is unavailable, run as a dedicated verification turn using the same prompt and still produce the VERDICT block.

## Verifier prompt (copy into subagent)

```
You are the ChainVerdict PHASE GATE verifier (independent of the implementer).

Working directory: C:\Users\admin\Code\chain-verdict
Phase under test: {{PHASE_ID}}
What the implementer claims they finished:
{{PHASE_SUMMARY}}

Your job:
1. Read phases.yaml for this phase's required files and commands.
2. Run: python scripts/run_phase_gate.py --phase {{PHASE_ID}}
   (If phase is "ship": python scripts/run_phase_gate.py --ship)
3. If the gate script is missing or broken, run the equivalent pytest/commands from phases.yaml yourself.
4. Read reports/phase_gates/latest.json if written.
5. Spot-check that this phase does NOT regress into a DocQ-style chat product (console must remain an eval lab if phase >= 8).
6. Do not install heavy optional stacks unless required; default SUT_MODE=fixture, RUN_DEEPEVAL=0.

Output format:

## Phase
{{PHASE_ID}}

## Commands run
- list each command and pass/fail

## Evidence
- key stdout lines, report path

## Issues
- only real failures (or "None")

## VERDICT
Exactly one of:
VERDICT: PASS
VERDICT: FAIL

If FAIL, list exact fixes needed (file paths + commands).
```

Full template also at: `references/verifier-prompt.md`

## Quick parent-only dry run (optional)

Before spawning, you may sanity-check:

```powershell
cd C:\Users\admin\Code\chain-verdict
python scripts/run_phase_gate.py --list
```

But the **official** phase completion still requires the subagent verdict.

## Phase id cheat sheet

`0-identity` · `1-scaffold` · `2-corpus-golden` · `3-langchain-sut` · `4-langsmith-tracing` · `5-deepeval-pipeline` · `6-failure-attribution` · `7-experiment-compare` · `8-eval-console` · `9-regression-ci` · `10-docs-ship` · `ship`
