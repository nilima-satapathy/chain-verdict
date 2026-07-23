# Phase-gate subagent playbook

Issue **#4** — agents must run a verification subagent after every implementation phase.

## Status

| Item | Status |
|------|--------|
| `phases.yaml` phase definitions | Done |
| `scripts/run_phase_gate.py` | Done |
| `reports/phase_gates/` gitignored | Done (see root `.gitignore`) |
| `AGENTS.md` mandatory spawn rules | Done |
| Project skill `.grok/skills/phase-gate/` | Done |

## Rule (summary)

After completing a phase (`0-identity` … `10-docs-ship` or `ship`):

1. Spawn a **verification subagent** (not only parent self-check).
2. Subagent runs `python scripts/run_phase_gate.py --phase <id>`.
3. Require `VERDICT: PASS` before the next phase.
4. On `FAIL`, fix and re-run (max 3 rounds).

Full spawn template: [AGENTS.md](../AGENTS.md) and `.grok/skills/phase-gate/SKILL.md`.

## Commands

```powershell
python scripts/run_phase_gate.py --list
python scripts/run_phase_gate.py --phase 8-eval-console
python scripts/run_phase_gate.py --ship
python scripts/run_phase_gate.py --all-completed
```

## Ongoing work

Any new feature work on this repo should continue to use `/phase-gate` or the AGENTS.md spawn flow at phase boundaries.
