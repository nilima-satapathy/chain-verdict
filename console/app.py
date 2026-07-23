"""
ChainVerdict Eval Console — lab workbench (NOT a document chatbot).

Primary nav: Suite Run · Case Detail · Taxonomy · Experiments · Setup
Secondary: Single Probe (debug only — not a chat product)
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
from src.eval.experiment import compare_experiments  # noqa: E402
from src.eval.pipeline import run_suite  # noqa: E402
from src.sut.tracing import configure_langsmith  # noqa: E402

st.set_page_config(
    page_title="ChainVerdict · Eval Console",
    page_icon="⚖️",
    layout="wide",
    initial_sidebar_state="expanded",
)

settings = get_settings()
ls_status = configure_langsmith(settings)

# --- Branding / anti-DocQ hero ---
st.title("ChainVerdict · Eval Console")
st.caption(
    "LangChain under test · LangSmith traces · DeepEval verdicts — "
    "**not** a PDF chatbot (see `docs/NOT_DOCQ.md`)."
)

with st.sidebar:
    st.markdown("### Lab navigation")
    st.caption("Operator workbench — not multi-turn document chat.")
    nav = st.radio(
        "Section",
        [
            "Suite Run",
            "Case Detail",
            "Taxonomy",
            "Experiments",
            "Setup",
            "Single Probe (secondary)",
        ],
        index=0,
        label_visibility="collapsed",
    )
    st.divider()
    st.markdown("**Status**")
    st.write(
        f"SUT default: `{settings.sut_mode}`  \n"
        f"LangSmith: `{ls_status.get('mode')}`  \n"
        f"DeepEval env: `{settings.run_deepeval}`"
    )


def _load_report_from_disk() -> dict | None:
    prev = settings.reports_dir / "last_run.json"
    if not prev.exists():
        return None
    try:
        return json.loads(prev.read_text(encoding="utf-8"))
    except Exception:  # noqa: BLE001
        return None


if "last_report" not in st.session_state:
    st.session_state["last_report"] = _load_report_from_disk()


def _report() -> dict | None:
    return st.session_state.get("last_report")


def _kpi_row(report: dict) -> None:
    c1, c2, c3, c4 = st.columns(4)
    total = int(report.get("total") or 0)
    passed = int(report.get("passed") or 0)
    rate = report.get("pass_rate")
    c1.metric("Cases", total)
    c2.metric("Passed", passed)
    c3.metric("Pass rate", f"{float(rate):.0%}" if rate is not None else "—")
    c4.metric("Failed", max(total - passed, 0))


# --- Suite Run (home) ---
if nav == "Suite Run":
    st.header("Suite Run")
    st.markdown(
        "Run the evaluation suite against the SUT, then inspect scores and taxonomy. "
        "This is the **primary** operator action."
    )

    col1, col2, col3 = st.columns(3)
    with col1:
        suite = st.selectbox("Suite", ["quick", "full"], help="quick = 8 seed cases")
    with col2:
        mode = st.selectbox(
            "SUT mode",
            ["fixture", "live"],
            index=0,
            help="fixture = offline CI path; live = LangChain + API key",
        )
    with col3:
        force_de = st.checkbox(
            "Enable DeepEval",
            value=False,
            help="Needs package + API key; costs judge tokens",
        )

    st.info(
        "Quick suite uses cases marked `quick: true`. "
        "Fixture mode is offline and CI-safe."
    )

    run_clicked = st.button("Run evaluation suite", type="primary", use_container_width=False)
    if run_clicked:
        progress = st.progress(0, text="Starting suite…")
        try:
            progress.progress(20, text="Invoking SUT + metrics…")
            report = run_suite(
                quick_only=(suite == "quick"),
                mode=mode,
                suite=suite,
                use_deepeval=True if force_de else False,
                write_reports=True,
            )
            progress.progress(100, text="Done")
            st.session_state["last_report"] = report
            st.success(
                f"Done — **{report['passed']}/{report['total']}** passed "
                f"(rate **{report['pass_rate']}**)"
            )
        except Exception as e:  # noqa: BLE001
            progress.empty()
            st.error(f"Suite failed: {e}")

    report = _report()
    if report:
        st.subheader("Latest run")
        _kpi_row(report)
        tax = report.get("taxonomy_counts") or {}
        if tax:
            st.caption("Taxonomy snapshot: " + ", ".join(f"{k}={v}" for k, v in tax.items()))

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
        st.dataframe(rows, use_container_width=True, hide_index=True)
        st.download_button(
            "Download last_run.json",
            data=json.dumps(report, indent=2),
            file_name="last_run.json",
            mime="application/json",
        )
    else:
        st.warning("No report yet — click **Run evaluation suite** to generate results.")

# --- Case Detail ---
elif nav == "Case Detail":
    st.header("Case Detail")
    report = _report()
    if not report:
        st.warning("Run a suite first (Suite Run).")
    else:
        results = report.get("results") or []
        ids = [r["case_id"] for r in results]
        pick = st.selectbox("Case", ids)
        row = next(r for r in results if r["case_id"] == pick)

        status = "PASS" if row.get("passed") else "FAIL"
        tax_label = (row.get("taxonomy") or {}).get("label", "—")
        m1, m2, m3 = st.columns(3)
        m1.metric("Status", status)
        m2.metric("Taxonomy", tax_label)
        m3.metric("Latency ms", round(float(row.get("latency_ms") or 0), 1))

        st.markdown(f"**Rationale:** {(row.get('taxonomy') or {}).get('rationale', '—')}")
        st.markdown(f"**LangSmith / local run name:** `{row.get('run_name')}`")
        st.caption(
            "Open this run name in LangSmith project `chain-verdict`, "
            "or inspect `data/local_traces/` when tracing is degraded."
        )

        st.markdown("#### Question")
        st.write(row.get("question"))
        st.markdown("#### Answer")
        st.write(row.get("answer"))

        st.markdown("#### Scores")
        st.json(row.get("scores") or {})

        st.markdown("#### Retrieved contexts (preview)")
        contexts = row.get("contexts") or []
        sources = row.get("source_labels") or []
        if not contexts:
            st.info("No contexts recorded for this case.")
        for i, c in enumerate(contexts):
            src = sources[i] if i < len(sources) else ""
            with st.expander(f"Context {i + 1} — {src}", expanded=(i == 0)):
                st.text(c[:4000])

# --- Taxonomy ---
elif nav == "Taxonomy":
    st.header("Taxonomy summary")
    report = _report()
    if not report:
        st.warning("Run a suite first (Suite Run).")
    else:
        counts = report.get("taxonomy_counts") or {}
        if not counts:
            st.info("No taxonomy counts in the latest report.")
        else:
            _kpi_row(report)
            # Streamlit bar_chart expects a DataFrame-like structure
            st.bar_chart({"label": list(counts.keys()), "count": list(counts.values())})
            st.dataframe(
                [{"label": k, "count": v} for k, v in sorted(counts.items())],
                use_container_width=True,
                hide_index=True,
            )
        st.caption(
            "**RETRIEVAL** = weak/wrong context · **GENERATION** = context ok but answer bad · "
            "**MIXED** · **OUT_OF_SCOPE_OK** · **OK**"
        )

# --- Experiments ---
elif nav == "Experiments":
    st.header("Experiment compare")
    st.markdown("Compare two `SutConfig` YAML profiles on the same golden subset (A/B quality deltas).")
    exp_dir = settings.experiments_dir
    files = sorted(exp_dir.glob("*.yaml")) if exp_dir.exists() else []
    names = [f.name for f in files]
    if len(names) < 2:
        st.error("Need at least two YAML profiles in `experiments/`.")
    else:
        c1, c2, c3 = st.columns(3)
        with c1:
            a = st.selectbox("Profile A", names, index=0)
        with c2:
            b = st.selectbox("Profile B", names, index=min(1, len(names) - 1))
        with c3:
            mode = st.selectbox("SUT mode", ["fixture", "live"], key="exp_mode")

        if st.button("Compare profiles", type="primary"):
            with st.spinner("Comparing profiles…"):
                try:
                    out = compare_experiments(
                        exp_dir / a,
                        exp_dir / b,
                        quick_only=True,
                        mode=mode,
                    )
                    st.session_state["last_experiment"] = out
                    st.success("Compare complete — see deltas below.")
                except Exception as e:  # noqa: BLE001
                    st.error(str(e))

        out = st.session_state.get("last_experiment")
        if out:
            m1, m2 = st.columns(2)
            m1.metric("Pass rate A", out.get("pass_rate_a"))
            m2.metric("Pass rate B", out.get("pass_rate_b"))
            st.markdown("**Metric means — deltas (B − A)**")
            st.json(out.get("deltas_b_minus_a") or {})
            st.markdown("**Per-case winner**")
            st.dataframe(out.get("per_case") or [], use_container_width=True, hide_index=True)
        else:
            st.info("No experiment result yet — run a compare.")

# --- Setup ---
elif nav == "Setup":
    st.header("Setup checklist")
    configured = {
        "SUT_MODE": settings.sut_mode,
        "OPENAI_API_KEY set": settings.has_llm_key,
        "OPENAI_BASE_URL": settings.openai_base_url,
        "OPENAI_MODEL": settings.openai_model,
        "LangSmith configured": bool(ls_status.get("langsmith_configured")),
        "LangSmith mode": ls_status.get("mode"),
        "LangSmith project": ls_status.get("project"),
        "RUN_DEEPEVAL env": settings.run_deepeval,
        "corpus_dir": str(settings.corpus_dir),
        "golden_path": str(settings.golden_path),
    }
    st.json(configured)

    if not ls_status.get("langsmith_configured"):
        st.warning(
            "LangSmith not configured — tracing is **degraded/local** "
            "(`data/local_traces/`). Suite runs still work."
        )
    else:
        st.success(f"LangSmith ready — project `{ls_status.get('project')}`.")

    if not settings.has_llm_key:
        st.info("No LLM API key — use **fixture** SUT mode for offline demos.")

    st.markdown(
        """
### Install console

```powershell
pip install -r requirements-console.txt
python -m streamlit run console/app.py
```

### Recommended demo path
1. Copy `.env.example` → `.env`
2. Keep `SUT_MODE=fixture` offline
3. Optional: Groq key + `SUT_MODE=live`
4. Optional: LangSmith key + `LANGCHAIN_TRACING_V2=true`
5. Optional: `RUN_DEEPEVAL=1` (judge token cost)
"""
    )

# --- Secondary probe (NOT primary UX) ---
else:
    st.header("Single probe (secondary)")
    st.caption(
        "Debug helper only — primary UX is **suite evaluation**, not free-form chat with PDFs."
    )
    from src.dataset import load_cases
    from src.sut.factory import get_sut

    cases = load_cases()
    labels = {c["id"]: c["question"][:80] for c in cases}
    cid = st.selectbox("Golden case", list(labels.keys()), format_func=lambda i: f"{i}: {labels[i]}")
    mode = st.selectbox("Mode", ["fixture", "live"], key="probe_mode")
    if st.button("Probe case"):
        case = next(c for c in cases if c["id"] == cid)
        try:
            with st.spinner("Invoking SUT…"):
                sut = get_sut(mode=mode)
                res = sut.invoke(case["question"], case_id=cid, suite="console-probe")
            st.markdown("#### Answer")
            st.write(res.answer)
            st.json(
                {
                    "run_name": res.run_name,
                    "sources": res.source_labels,
                    "latency_ms": res.latency_ms,
                    "model": res.model,
                    "config_id": res.config_id,
                }
            )
            if res.contexts:
                with st.expander("Contexts"):
                    for i, c in enumerate(res.contexts):
                        st.text(f"[{i}] {c[:1500]}")
        except Exception as e:  # noqa: BLE001
            st.error(str(e))
