# Repo maintenance agent playbook

Use this when a subagent (or you) owns **GitHub hygiene** for ChainVerdict:

1. Keep CI green on `main`
2. File issues for defects / gaps
3. Fix via PR branches (never force-push `main` without reason)
4. Re-run phase gates after merges

## Agent loop

```text
find issue → open GitHub Issue → branch fix/… → implement → phase-gate/CI → PR → merge when green
```

### Commands

```powershell
cd C:\Users\admin\Code\chain-verdict
$env:SUT_MODE="fixture"; $env:RUN_DEEPEVAL="0"
python scripts/run_phase_gate.py --ship
pytest tests/ -q -m "not deepeval"

gh issue list --repo nilima-satapathy/chain-verdict
gh pr list --repo nilima-satapathy/chain-verdict
gh run list --repo nilima-satapathy/chain-verdict --limit 5
```

### Branch naming

- `fix/<issue-number>-short-slug`
- `ci/<slug>`
- `docs/<slug>`

### PR body template

```markdown
## Summary
- …

## Test plan
- [x] `pytest -m "not deepeval"`
- [x] `python scripts/run_phase_gate.py --ship`
- [ ] CI green on PR
```

### What not to break

- Eval Console is a **lab**, not DocQ chat (`docs/NOT_DOCQ.md`)
- Offline CI must stay free of DeepEval/LangSmith secrets
- Do not commit `.env` or API keys
