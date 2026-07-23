"""
ChainVerdict Eval Console — production UI.

- Fixed top brand bar (always visible; closes #6)
- Collapsible left nav rail
- Claude-style warm black + orange, serif + Inter
- Clean hero copy without anti-product disclaimers (closes #7)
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

# ---------------------------------------------------------------------------
# Design tokens
# ---------------------------------------------------------------------------
BG = "#141210"
SURFACE = "#1c1917"
SURFACE_2 = "#292524"
BORDER = "#3f3a36"
TEXT = "#f5f0e8"
MUTED = "#a8a29e"
ORANGE = "#ea580c"
ORANGE_SOFT = "rgba(234, 88, 12, 0.14)"
ORANGE_HOVER = "#f97316"

NAV_ITEMS = [
    ("suite", "Suite Run", "▶"),
    ("case", "Case Detail", "◎"),
    ("tax", "Taxonomy", "▦"),
    ("exp", "Experiments", "⇄"),
    ("setup", "Setup", "⚙"),
    ("probe", "Probe", "⌁"),
]

st.set_page_config(
    page_title="ChainVerdict · Eval Console",
    page_icon="⚖️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ---------------------------------------------------------------------------
# Session defaults
# ---------------------------------------------------------------------------
if "panel_open" not in st.session_state:
    st.session_state.panel_open = True
if "nav_page" not in st.session_state:
    st.session_state.nav_page = "suite"
if "skip_disk_report" not in st.session_state:
    st.session_state.skip_disk_report = False

settings = get_settings()
ls_status = configure_langsmith(settings)
open_ = bool(st.session_state.panel_open)

# ---------------------------------------------------------------------------
# CSS
# ---------------------------------------------------------------------------
st.markdown(
    f"""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Source+Serif+4:opsz,wght@8..60,500;8..60,600;8..60,700&family=Inter:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500&display=swap');

    :root {{
        --cv-bg: {BG};
        --cv-surface: {SURFACE};
        --cv-surface-2: {SURFACE_2};
        --cv-border: {BORDER};
        --cv-text: {TEXT};
        --cv-muted: {MUTED};
        --cv-orange: {ORANGE};
        --cv-orange-soft: {ORANGE_SOFT};
    }}

    html, body, [class*="css"], .stApp, .stMarkdown, label {{
        font-family: 'Inter', ui-sans-serif, system-ui, sans-serif !important;
        -webkit-font-smoothing: antialiased;
    }}

    .stApp {{ background: var(--cv-bg); color: var(--cv-text); }}
    #MainMenu, footer, header {{ visibility: hidden; height: 0; }}
    .block-container {{
        padding: 0.75rem 1.5rem 2.5rem 1.5rem !important;
        max-width: 1440px;
    }}

    h1, h2, h3, .cv-serif {{
        font-family: 'Source Serif 4', Georgia, serif !important;
        font-weight: 600 !important;
        letter-spacing: -0.02em;
        color: var(--cv-text) !important;
        line-height: 1.25 !important;
    }}

    p, .stMarkdown p, .stCaption, label {{
        line-height: 1.65 !important;
        font-size: 0.95rem;
    }}

    code, pre, .cv-mono {{
        font-family: 'IBM Plex Mono', ui-monospace, monospace !important;
        font-size: 0.84rem !important;
    }}

    /* ===== Fixed top brand bar (#6) — always visible ===== */
    .cv-topbar {{
        position: sticky;
        top: 0;
        z-index: 100;
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 1rem;
        flex-wrap: wrap;
        background: linear-gradient(180deg, {SURFACE} 0%, {BG} 100%);
        border: 1px solid var(--cv-border);
        border-radius: 16px;
        padding: 0.85rem 1.25rem;
        margin-bottom: 1rem;
        box-shadow: 0 8px 24px rgba(0,0,0,0.28);
    }}
    .cv-topbar-left {{
        display: flex;
        align-items: center;
        gap: 0.85rem;
        min-width: 0;
    }}
    .cv-logo-mark {{
        width: 2.5rem;
        height: 2.5rem;
        border-radius: 10px;
        background: var(--cv-orange);
        color: #1c1917;
        font-family: 'Source Serif 4', Georgia, serif !important;
        font-weight: 700;
        font-size: 1.15rem;
        display: flex;
        align-items: center;
        justify-content: center;
        flex-shrink: 0;
    }}
    .cv-logo-text {{
        font-family: 'Source Serif 4', Georgia, serif !important;
        font-size: clamp(1.55rem, 2.6vw, 2.05rem) !important;
        font-weight: 700 !important;
        letter-spacing: -0.03em;
        color: var(--cv-text);
        line-height: 1.1;
        margin: 0;
        white-space: nowrap;
    }}
    .cv-logo-text em {{
        font-style: normal;
        color: var(--cv-orange);
    }}
    .cv-logo-sub {{
        font-family: 'Inter', sans-serif !important;
        font-size: 0.78rem;
        font-weight: 500;
        letter-spacing: 0.06em;
        text-transform: uppercase;
        color: var(--cv-muted);
        margin: 0.15rem 0 0 0;
    }}
    .cv-topbar-meta {{
        display: flex;
        align-items: center;
        gap: 0.5rem;
        flex-wrap: wrap;
    }}
    .cv-pill {{
        font-size: 0.72rem;
        font-weight: 600;
        color: var(--cv-muted);
        background: var(--cv-surface-2);
        border: 1px solid var(--cv-border);
        border-radius: 999px;
        padding: 0.28rem 0.65rem;
        font-family: 'IBM Plex Mono', monospace !important;
    }}
    .cv-pill strong {{ color: var(--cv-orange); font-weight: 600; }}

    /* Page title in main (not brand) */
    .cv-page-title {{
        font-family: 'Source Serif 4', Georgia, serif !important;
        font-size: 1.45rem !important;
        font-weight: 600 !important;
        margin: 0 0 0.25rem 0 !important;
        color: var(--cv-text) !important;
    }}
    .cv-page-lead {{
        color: var(--cv-muted);
        margin: 0 0 1rem 0;
        max-width: 40rem;
        font-size: 0.95rem;
        line-height: 1.65;
    }}

    .cv-nav-label {{
        font-size: 0.7rem;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        color: var(--cv-muted);
        margin: 0.35rem 0.35rem 0.45rem;
        display: {('block' if open_ else 'none')};
    }}

    .cv-kpi-row {{
        display: grid;
        grid-template-columns: repeat(4, minmax(0, 1fr));
        gap: 0.75rem;
        margin: 0 0 1.2rem 0;
    }}
    @media (max-width: 900px) {{
        .cv-kpi-row {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
    }}
    .cv-kpi {{
        background: var(--cv-surface);
        border: 1px solid var(--cv-border);
        border-radius: 14px;
        padding: 1rem 1.1rem;
    }}
    .cv-kpi .label {{
        font-size: 0.7rem;
        text-transform: uppercase;
        letter-spacing: 0.07em;
        color: var(--cv-muted);
        margin: 0 0 0.4rem 0;
        font-weight: 500;
    }}
    .cv-kpi .value {{
        font-family: 'Source Serif 4', Georgia, serif !important;
        font-size: 1.85rem;
        font-weight: 600;
        margin: 0;
        color: var(--cv-text);
        letter-spacing: -0.03em;
        font-variant-numeric: tabular-nums;
    }}
    .cv-kpi .value.accent {{ color: var(--cv-orange); }}

    .cv-card {{
        background: var(--cv-surface);
        border: 1px solid var(--cv-border);
        border-radius: 16px;
        padding: 1.15rem 1.25rem;
        margin-bottom: 1rem;
    }}
    .cv-muted {{ color: var(--cv-muted); font-size: 0.92rem; line-height: 1.65; }}
    .cv-note {{
        background: var(--cv-orange-soft);
        border: 1px solid rgba(234, 88, 12, 0.28);
        border-radius: 12px;
        padding: 0.85rem 1rem;
        color: var(--cv-text);
        font-size: 0.92rem;
        line-height: 1.6;
        margin: 0.5rem 0 1rem 0;
    }}

    .cv-chip {{
        display: inline-block;
        font-family: 'IBM Plex Mono', monospace !important;
        font-size: 0.72rem;
        font-weight: 500;
        padding: 0.22rem 0.55rem;
        border-radius: 999px;
        margin-right: 0.35rem;
    }}
    .cv-chip-pass {{
        background: var(--cv-orange-soft);
        color: var(--cv-orange);
        border: 1px solid rgba(234, 88, 12, 0.35);
    }}
    .cv-chip-fail {{
        background: rgba(127, 29, 29, 0.35);
        color: #fecaca;
        border: 1px solid #7f1d1d;
    }}
    .cv-chip-tax {{
        background: var(--cv-surface-2);
        color: var(--cv-text);
        border: 1px solid var(--cv-border);
    }}

    .cv-status {{
        font-size: 0.78rem;
        color: var(--cv-muted);
        line-height: 1.5;
        padding-top: 0.65rem;
        margin-top: 0.5rem;
        border-top: 1px solid var(--cv-border);
        display: {('block' if open_ else 'none')};
    }}

    .stButton > button {{
        border-radius: 10px !important;
        font-weight: 550 !important;
        font-family: 'Inter', sans-serif !important;
    }}
    .stButton > button[kind="primary"] {{
        background: var(--cv-orange) !important;
        color: #1c1917 !important;
        border: none !important;
    }}
    .stButton > button[kind="primary"]:hover {{
        background: {ORANGE_HOVER} !important;
        color: #1c1917 !important;
    }}
    .stButton > button[kind="secondary"] {{
        background: var(--cv-surface-2) !important;
        color: var(--cv-text) !important;
        border: 1px solid var(--cv-border) !important;
    }}

    /* Nav column buttons */
    div[data-testid="column"] .stButton > button {{
        width: 100%;
        text-align: left !important;
        justify-content: flex-start !important;
        background: transparent !important;
        color: var(--cv-muted) !important;
        border: 1px solid transparent !important;
        box-shadow: none !important;
        font-weight: 500 !important;
        padding: 0.55rem 0.65rem !important;
    }}
    div[data-testid="column"] .stButton > button:hover {{
        background: var(--cv-surface-2) !important;
        color: var(--cv-text) !important;
        border-color: var(--cv-border) !important;
    }}

    .cv-reset-wrap button {{
        border: 1px solid var(--cv-orange) !important;
        color: var(--cv-orange) !important;
        background: transparent !important;
        font-weight: 600 !important;
        width: 100% !important;
        justify-content: center !important;
        text-align: center !important;
    }}
    .cv-reset-wrap button:hover {{
        background: var(--cv-orange-soft) !important;
        color: var(--cv-text) !important;
    }}

    div[data-testid="stDataFrame"] {{
        border: 1px solid var(--cv-border);
        border-radius: 12px;
        overflow: hidden;
    }}
    .stSelectbox label, .stCheckbox label {{
        color: var(--cv-muted) !important;
        font-size: 0.82rem !important;
        font-weight: 500 !important;
    }}
    [data-testid="stMetricValue"] {{
        font-family: 'Source Serif 4', Georgia, serif !important;
    }}
    [data-testid="stExpander"] {{
        background: var(--cv-surface);
        border: 1px solid var(--cv-border);
        border-radius: 12px;
    }}
</style>
""",
    unsafe_allow_html=True,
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
    if st.session_state.get("skip_disk_report"):
        st.session_state["last_report"] = None
    else:
        st.session_state["last_report"] = _load_report_from_disk()


def _report() -> dict | None:
    return st.session_state.get("last_report")


def reset_to_default() -> None:
    """Clear console session to first-visit defaults."""
    for key in list(st.session_state.keys()):
        del st.session_state[key]
    st.session_state.panel_open = True
    st.session_state.nav_page = "suite"
    st.session_state.last_report = None
    st.session_state.last_experiment = None
    st.session_state.skip_disk_report = True
    st.session_state._reset_flash = True


def _set_nav(page: str) -> None:
    st.session_state.nav_page = page


def _toggle_panel() -> None:
    st.session_state.panel_open = not st.session_state.panel_open


def _kpi_html(report: dict | None) -> str:
    if not report:
        cells = [
            ("Cases", "—", False),
            ("Passed", "—", False),
            ("Pass rate", "—", True),
            ("Failed", "—", False),
        ]
    else:
        total = int(report.get("total") or 0)
        passed = int(report.get("passed") or 0)
        rate = report.get("pass_rate")
        rate_s = f"{float(rate):.0%}" if rate is not None else "—"
        cells = [
            ("Cases", str(total), False),
            ("Passed", str(passed), False),
            ("Pass rate", rate_s, True),
            ("Failed", str(max(total - passed, 0)), False),
        ]
    parts = ['<div class="cv-kpi-row">']
    for label, value, accent in cells:
        cls = "value accent" if accent else "value"
        parts.append(
            f'<div class="cv-kpi"><p class="label">{label}</p>'
            f'<p class="{cls}">{value}</p></div>'
        )
    parts.append("</div>")
    return "".join(parts)


def _df(rows: list) -> None:
    """Render dataframe with Streamlit version-safe width API."""
    try:
        st.dataframe(rows, width="stretch", hide_index=True)
    except TypeError:
        st.dataframe(rows, use_container_width=True, hide_index=True)


# ---------------------------------------------------------------------------
# #6 Fixed top brand bar — independent of sidebar collapse
# ---------------------------------------------------------------------------
ls_mode = ls_status.get("mode") or "off"
st.markdown(
    f"""
    <div class="cv-topbar">
      <div class="cv-topbar-left">
        <div class="cv-logo-mark">CV</div>
        <div>
          <p class="cv-logo-text">Chain<em>Verdict</em></p>
          <p class="cv-logo-sub">Eval Console</p>
        </div>
      </div>
      <div class="cv-topbar-meta">
        <span class="cv-pill">SUT <strong>{settings.sut_mode}</strong></span>
        <span class="cv-pill">LangSmith <strong>{ls_mode}</strong></span>
        <span class="cv-pill">DeepEval <strong>{settings.run_deepeval}</strong></span>
      </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Body: collapsible nav + main
# ---------------------------------------------------------------------------
left_ratio, right_ratio = (0.95, 3.35) if open_ else (0.42, 4.0)
left, main = st.columns([left_ratio, right_ratio], gap="medium")

with left:
    # Collapse control only in rail (brand lives in top bar)
    toggle_label = "« Collapse" if open_ else "» Expand"
    st.button(
        toggle_label if open_ else "»",
        key="toggle_panel",
        help="Expand or collapse navigation",
        on_click=_toggle_panel,
        use_container_width=True,
    )
    if open_:
        st.markdown(
            '<div class="cv-nav-label">Navigate</div>',
            unsafe_allow_html=True,
        )

    for key, label, icon in NAV_ITEMS:
        shown = f"{icon}  {label}" if open_ else icon
        is_active = st.session_state.nav_page == key
        st.button(
            shown,
            key=f"nav_{key}",
            help=label if not open_ else None,
            on_click=_set_nav,
            args=(key,),
            type="primary" if is_active else "secondary",
            use_container_width=True,
        )

    st.markdown('<div class="cv-reset-wrap">', unsafe_allow_html=True)
    st.button(
        "↺  Reset" if open_ else "↺",
        key="reset_console_sidebar",
        help="Clear results and return to default empty console",
        on_click=reset_to_default,
        use_container_width=True,
    )
    st.markdown("</div>", unsafe_allow_html=True)

with main:
    page = st.session_state.nav_page

    if st.session_state.pop("_reset_flash", None):
        st.toast("Console reset to default", icon="↺")

    # Page header (issue #7: clean lead copy only)
    titles = {
        "suite": (
            "Suite Run",
            "Run a golden suite against the SUT, then inspect scores and taxonomy.",
        ),
        "case": (
            "Case Detail",
            "Investigate a single case: scores, contexts, and trace run name.",
        ),
        "tax": (
            "Taxonomy",
            "Attribute failures to retrieval, generation, or mixed root causes.",
        ),
        "exp": (
            "Experiments",
            "Compare two SutConfig profiles on the same golden subset.",
        ),
        "setup": (
            "Setup",
            "Check keys, modes, and environment readiness for live runs.",
        ),
        "probe": (
            "Single probe",
            "Secondary debug helper for one golden case (not free-form chat).",
        ),
    }
    title, lead = titles.get(page, ("Eval Console", ""))
    head_l, head_r = st.columns([5, 1.15])
    with head_l:
        st.markdown(f'<p class="cv-page-title">{title}</p>', unsafe_allow_html=True)
        st.markdown(f'<p class="cv-page-lead">{lead}</p>', unsafe_allow_html=True)
    with head_r:
        st.markdown('<div class="cv-reset-wrap">', unsafe_allow_html=True)
        st.button(
            "↺ Reset",
            key="reset_console_main",
            help="Clear KPIs, results, experiments — back to default",
            on_click=reset_to_default,
            use_container_width=True,
        )
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown(_kpi_html(_report()), unsafe_allow_html=True)

    # ----- Suite Run -----
    if page == "suite":
        st.markdown(
            '<div class="cv-note">Quick suite uses 8 seed cases. '
            "Fixture mode is offline-safe; live uses LangChain + your API key.</div>",
            unsafe_allow_html=True,
        )
        c1, c2, c3 = st.columns(3)
        with c1:
            suite = st.selectbox("Suite", ["quick", "full"])
        with c2:
            # Prefer live if env says so
            modes = ["fixture", "live"]
            default_i = 1 if settings.sut_mode == "live" else 0
            mode = st.selectbox("SUT mode", modes, index=default_i)
        with c3:
            force_de = st.checkbox(
                "Enable DeepEval",
                value=bool(settings.run_deepeval),
            )

        if st.button("Run evaluation suite", type="primary", key="run_suite"):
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
                    st.session_state["skip_disk_report"] = False
                    st.success(
                        f"Done — {report['passed']}/{report['total']} passed "
                        f"(rate {report['pass_rate']})"
                    )
                except Exception as e:  # noqa: BLE001
                    st.error(f"Suite failed: {e}")

        report = _report()
        if report:
            tax = report.get("taxonomy_counts") or {}
            if tax:
                st.caption(" · ".join(f"{k}={v}" for k, v in sorted(tax.items())))
            rows = [
                {
                    "case_id": r.get("case_id"),
                    "passed": r.get("passed"),
                    "taxonomy": (r.get("taxonomy") or {}).get("label"),
                    "latency_ms": round(float(r.get("latency_ms") or 0), 1),
                    "run_name": r.get("run_name"),
                    "case_type": r.get("case_type"),
                }
                for r in (report.get("results") or [])
            ]
            _df(rows)
            st.download_button(
                "Download last_run.json",
                data=json.dumps(report, indent=2),
                file_name="last_run.json",
                mime="application/json",
            )
        else:
            st.info("No report yet — run a suite to populate results.")

    # ----- Case Detail -----
    elif page == "case":
        report = _report()
        if not report:
            st.info("Run a suite first (Suite Run).")
        else:
            results = report.get("results") or []
            ids = [r["case_id"] for r in results]
            pick = st.selectbox("Case", ids, key="case_pick")
            row = next(r for r in results if r["case_id"] == pick)
            status = "PASS" if row.get("passed") else "FAIL"
            tax_label = (row.get("taxonomy") or {}).get("label", "—")
            chip = "cv-chip cv-chip-pass" if row.get("passed") else "cv-chip cv-chip-fail"
            st.markdown(
                f'<span class="{chip}">{status}</span>'
                f'<span class="cv-chip cv-chip-tax">{tax_label}</span>'
                f'<span class="cv-mono" style="color:var(--cv-orange)">'
                f'{row.get("run_name")}</span>',
                unsafe_allow_html=True,
            )
            st.caption((row.get("taxonomy") or {}).get("rationale", ""))

            m1, m2, m3 = st.columns(3)
            m1.metric("Latency ms", round(float(row.get("latency_ms") or 0), 1))
            m2.metric("Model", row.get("model") or "—")
            m3.metric("Config", row.get("config_id") or "—")

            st.markdown("#### Question")
            st.write(row.get("question"))
            st.markdown("#### Answer")
            st.write(row.get("answer"))
            st.markdown("#### Scores")
            st.json(row.get("scores") or {})
            st.markdown("#### Retrieved contexts")
            contexts = row.get("contexts") or []
            sources = row.get("source_labels") or []
            if not contexts:
                st.caption("No contexts recorded.")
            for i, c in enumerate(contexts):
                src = sources[i] if i < len(sources) else ""
                with st.expander(f"Context {i + 1} — {src}", expanded=(i == 0)):
                    st.text(c[:4000])

    # ----- Taxonomy -----
    elif page == "tax":
        st.markdown(
            '<div class="cv-note"><strong>RETRIEVAL</strong> = weak context · '
            "<strong>GENERATION</strong> = context ok, answer bad · "
            "MIXED · OUT_OF_SCOPE_OK · OK</div>",
            unsafe_allow_html=True,
        )
        report = _report()
        if not report:
            st.info("Run a suite first.")
        else:
            counts = report.get("taxonomy_counts") or {}
            if counts:
                st.bar_chart(
                    {"label": list(counts.keys()), "count": list(counts.values())},
                    x="label",
                    y="count",
                    color=ORANGE,
                )
                _df([{"label": k, "count": v} for k, v in sorted(counts.items())])
            else:
                st.caption("No taxonomy counts.")

    # ----- Experiments -----
    elif page == "exp":
        exp_dir = settings.experiments_dir
        files = sorted(exp_dir.glob("*.yaml")) if exp_dir.exists() else []
        names = [f.name for f in files]
        if len(names) < 2:
            st.error("Need at least two YAML profiles in experiments/.")
        else:
            c1, c2, c3 = st.columns(3)
            with c1:
                a = st.selectbox("Profile A", names, index=0, key="exp_a")
            with c2:
                b = st.selectbox(
                    "Profile B", names, index=min(1, len(names) - 1), key="exp_b"
                )
            with c3:
                exp_mode = st.selectbox("SUT mode", ["fixture", "live"], key="exp_mode")

            if st.button("Compare profiles", type="primary", key="exp_run"):
                with st.spinner("Comparing…"):
                    try:
                        out = compare_experiments(
                            exp_dir / a,
                            exp_dir / b,
                            quick_only=True,
                            mode=exp_mode,
                        )
                        st.session_state["last_experiment"] = out
                        st.success("Compare complete")
                    except Exception as e:  # noqa: BLE001
                        st.error(str(e))

            out = st.session_state.get("last_experiment")
            if out:
                m1, m2 = st.columns(2)
                m1.metric("Pass rate A", out.get("pass_rate_a"))
                m2.metric("Pass rate B", out.get("pass_rate_b"))
                st.markdown("**Deltas (B − A)**")
                st.json(out.get("deltas_b_minus_a") or {})
                _df(out.get("per_case") or [])
            else:
                st.caption("No experiment result yet.")

    # ----- Setup -----
    elif page == "setup":
        st.json(
            {
                "SUT_MODE": settings.sut_mode,
                "OPENAI_API_KEY set": settings.has_llm_key,
                "OPENAI_BASE_URL": settings.openai_base_url,
                "OPENAI_MODEL": settings.openai_model,
                "LangSmith configured": bool(ls_status.get("langsmith_configured")),
                "LangSmith mode": ls_status.get("mode"),
                "LangSmith project": ls_status.get("project"),
                "RUN_DEEPEVAL env": settings.run_deepeval,
            }
        )
        if not ls_status.get("langsmith_configured"):
            st.warning(
                "LangSmith not configured — local traces in `data/local_traces/`. "
                "Suites still run."
            )
        else:
            st.success(f"LangSmith ready — project `{ls_status.get('project')}`.")
        if not settings.has_llm_key:
            st.info("No LLM API key — use fixture mode or add OPENAI_API_KEY to `.env`.")
        st.markdown(
            """
```powershell
pip install -r requirements-console.txt
python -m streamlit run console/app.py
```
"""
        )

    # ----- Probe -----
    else:
        st.markdown(
            '<div class="cv-note">Secondary debug only — for golden cases, not open-ended chat.</div>',
            unsafe_allow_html=True,
        )
        from src.dataset import load_cases
        from src.sut.factory import get_sut

        cases = load_cases()
        labels = {c["id"]: c["question"][:80] for c in cases}
        cid = st.selectbox(
            "Golden case",
            list(labels.keys()),
            format_func=lambda i: f"{i}: {labels[i]}",
            key="probe_case",
        )
        probe_mode = st.selectbox("Mode", ["fixture", "live"], key="probe_mode")
        if st.button("Probe case", type="primary", key="probe_btn"):
            case = next(c for c in cases if c["id"] == cid)
            try:
                with st.spinner("Invoking SUT…"):
                    sut = get_sut(mode=probe_mode)
                    res = sut.invoke(
                        case["question"], case_id=cid, suite="console-probe"
                    )
                st.write(res.answer)
                st.json(
                    {
                        "run_name": res.run_name,
                        "sources": res.source_labels,
                        "latency_ms": res.latency_ms,
                        "model": res.model,
                    }
                )
            except Exception as e:  # noqa: BLE001
                st.error(str(e))
