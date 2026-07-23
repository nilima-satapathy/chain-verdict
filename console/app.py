"""
ChainVerdict Eval Console — lab workbench (NOT a document chatbot).

Pages: Suite Run · Case Detail · Taxonomy · Experiments · Setup
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.config.settings import get_settings  # noqa: E402
from src.config.sut_config import load_sut_config  # noqa: E402
from src.eval.experiment import compare_experiments  # noqa: E402
from src.eval.pipeline import run_suite  # noqa: E402
from src.sut.tracing import configure_langsmith  # noqa: E402

st.set_page_config(
    page_title="ChainVerdict · Eval Console",
    page_icon="⚖️",
    layout="wide",
)

settings = get_settings()
ls_status = configure_langsmith(settings)

st.title("ChainVerdict · Eval Console")
st.caption(
    "LangChain under test · LangSmith traces · DeepEval verdicts — "
    "**not** a PDF chatbot (see docs/NOT_DOCQ.md)."
)

nav = st.sidebar.radio(
    "Lab navigation",
    [
        "Suite Run",
        "Case Detail",
        "Taxonomy",
        "Experiments",
        "Setup",
        "Single Probe (secondary)",
    ],
    index=0,
)

if "last_report" not in st.session_state:
    # Load previous report if present
    prev = settings.reports_dir / "last_run.json"
    if prev.exists():
        try:
            st.session_state["last_report"] = json.loads(
                prev.read_text(encoding="utf-8")
            )
        except Exception:  # noqa: BLE001
            st.session_state["last_report"] = None
    else:
        st.session_state["last_report"] = None


def _report():
    return st.session_state.get("last_report")


# --- Suite Run ---
if nav == "Suite Run":
    st.header("Suite Run")
    col1, col2, col3 = st.columns(3)
    with col1:
        suite = st.selectbox("Suite", ["quick", "full"])
    with col2:
        mode = st.selectbox("SUT mode", ["fixture", "live"], index=0)
    with col3:
        force_de = st.checkbox("Enable DeepEval (needs keys)", value=False)

    st.info(
        "Quick suite uses cases marked `quick: true` (8 seed cases). "
        "Fixture mode is offline and CI-safe."
    )

    if st.button("Run evaluation suite", type="primary"):
        with st.spinner("Running suite…"):
            try:
                report = run_suite(
                    quick_only=(suite == "quick"),
                    mode=mode,
                    suite=suite,
                    use_deepeval=True if force_de else False,
                    write_reports=True,
                )
                st.session_state["last_report"] = report
                st.success(
                    f"Done — {report['passed']}/{report['total']} passed "
                    f"(rate {report['pass_rate']})"
                )
            except Exception as e:  # noqa: BLE001
                st.error(str(e))

    report = _report()
    if report:
        st.subheader("Results table")
        rows = []
        for r in report.get("results") or []:
            rows.append(
                {
                    "case_id": r.get("case_id"),
                    "passed": r.get("passed"),
                    "taxonomy": (r.get("taxonomy") or {}).get("label"),
                    "latency_ms": round(float(r.get("latency_ms") or 0), 1),
                    "run_name": r.get("run_name"),
                    "case_type": r.get("case_type"),
                }
            )
        st.dataframe(rows, use_container_width=True)
        st.download_button(
            "Download last_run.json",
            data=json.dumps(report, indent=2),
            file_name="last_run.json",
            mime="application/json",
        )
    else:
        st.warning("No report yet — run a suite.")

# --- Case Detail ---
elif nav == "Case Detail":
    st.header("Case Detail")
    report = _report()
    if not report:
        st.warning("Run a suite first.")
    else:
        ids = [r["case_id"] for r in report.get("results") or []]
        pick = st.selectbox("Case", ids)
        row = next(r for r in report["results"] if r["case_id"] == pick)
        st.markdown(f"**Status:** `{'PASS' if row.get('passed') else 'FAIL'}`")
        st.markdown(f"**Taxonomy:** `{(row.get('taxonomy') or {}).get('label')}`")
        st.write((row.get("taxonomy") or {}).get("rationale"))
        st.markdown(f"**LangSmith / local run name:** `{row.get('run_name')}`")
        st.markdown("**Question**")
        st.write(row.get("question"))
        st.markdown("**Answer**")
        st.write(row.get("answer"))
        st.markdown("**Scores**")
        st.json(row.get("scores"))
        st.markdown("**Retrieved contexts (preview)**")
        for i, c in enumerate(row.get("contexts") or []):
            with st.expander(f"Context {i+1} — {(row.get('source_labels') or [''])[i] if i < len(row.get('source_labels') or []) else ''}"):
                st.text(c[:3000])

# --- Taxonomy ---
elif nav == "Taxonomy":
    st.header("Taxonomy summary")
    report = _report()
    if not report:
        st.warning("Run a suite first.")
    else:
        counts = report.get("taxonomy_counts") or {}
        st.bar_chart({"count": counts})
        st.json(counts)
        st.caption(
            "RETRIEVAL = weak/wrong context · GENERATION = context ok but answer bad · "
            "MIXED · OUT_OF_SCOPE_OK · OK"
        )

# --- Experiments ---
elif nav == "Experiments":
    st.header("Experiment compare")
    exp_dir = settings.experiments_dir
    files = sorted(exp_dir.glob("*.yaml")) if exp_dir.exists() else []
    names = [f.name for f in files]
    if len(names) < 2:
        st.error("Need at least two YAML profiles in experiments/")
    else:
        a = st.selectbox("Profile A", names, index=0)
        b = st.selectbox("Profile B", names, index=min(1, len(names) - 1))
        mode = st.selectbox("SUT mode", ["fixture", "live"], key="exp_mode")
        if st.button("Compare profiles", type="primary"):
            with st.spinner("Comparing…"):
                try:
                    out = compare_experiments(
                        exp_dir / a,
                        exp_dir / b,
                        quick_only=True,
                        mode=mode,
                    )
                    st.session_state["last_experiment"] = out
                    st.success("Compare complete")
                except Exception as e:  # noqa: BLE001
                    st.error(str(e))
        out = st.session_state.get("last_experiment")
        if out:
            st.metric("Pass rate A", out.get("pass_rate_a"))
            st.metric("Pass rate B", out.get("pass_rate_b"))
            st.markdown("**Deltas (B − A)**")
            st.json(out.get("deltas_b_minus_a"))
            st.dataframe(out.get("per_case") or [], use_container_width=True)

# --- Setup ---
elif nav == "Setup":
    st.header("Setup checklist")
    st.write(
        {
            "SUT_MODE": settings.sut_mode,
            "OPENAI_API_KEY set": settings.has_llm_key,
            "OPENAI_BASE_URL": settings.openai_base_url,
            "OPENAI_MODEL": settings.openai_model,
            "LangSmith configured": ls_status.get("langsmith_configured"),
            "LangSmith mode": ls_status.get("mode"),
            "LangSmith project": ls_status.get("project"),
            "RUN_DEEPEVAL env": settings.run_deepeval,
            "corpus_dir": str(settings.corpus_dir),
            "golden_path": str(settings.golden_path),
        }
    )
    st.markdown(
        """
**Recommended local demo**
1. Copy `.env.example` → `.env`
2. Keep `SUT_MODE=fixture` for offline
3. Optional: set Groq key + `SUT_MODE=live`
4. Optional: LangSmith key + `LANGCHAIN_TRACING_V2=true`
5. Optional: `RUN_DEEPEVAL=1` for judge metrics (token cost)
"""
    )

# --- Secondary probe ---
else:
    st.header("Single probe (secondary)")
    st.caption("Debug helper only — primary UX is suite evaluation, not chat.")
    from src.dataset import load_cases
    from src.sut.factory import get_sut

    cases = load_cases()
    labels = {c["id"]: c["question"] for c in cases}
    cid = st.selectbox("Case", list(labels.keys()))
    mode = st.selectbox("Mode", ["fixture", "live"], key="probe_mode")
    if st.button("Probe case"):
        case = next(c for c in cases if c["id"] == cid)
        try:
            sut = get_sut(mode=mode)
            res = sut.invoke(case["question"], case_id=cid, suite="console-probe")
            st.write(res.answer)
            st.json(
                {
                    "run_name": res.run_name,
                    "sources": res.source_labels,
                    "latency_ms": res.latency_ms,
                }
            )
        except Exception as e:  # noqa: BLE001
            st.error(str(e))
