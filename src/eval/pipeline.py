"""Evaluation pipeline: SUT → offline (+ optional DeepEval) → taxonomy → report."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from src.config.settings import get_settings
from src.config.sut_config import SutConfig
from src.dataset import load_cases
from src.eval.deepeval_metrics import measure_deepeval, should_run_deepeval
from src.eval.offline_metrics import compute_offline_scores
from src.eval.thresholds import load_thresholds, taxonomy_threshold_map
from src.sut.base import SutResult
from src.sut.factory import get_sut
from src.taxonomy.classify import classify_failure


def evaluate_case(
    case: dict[str, Any],
    sut,
    thresholds: dict[str, float],
    *,
    suite: str = "suite",
    use_deepeval: bool | None = None,
) -> dict[str, Any]:
    result: SutResult = sut.invoke(
        case["question"], case_id=case.get("id"), suite=suite
    )
    scores = compute_offline_scores(
        result.answer,
        result.contexts,
        result.source_labels,
        case,
        thresholds,
    )

    run_deepeval = should_run_deepeval() if use_deepeval is None else use_deepeval
    if run_deepeval:
        try:
            de = measure_deepeval(
                case["question"],
                result,
                case.get("reference_answer"),
                thresholds,
            )
            scores.update(de)
        except Exception as e:  # noqa: BLE001
            scores["deepeval_error"] = {
                "score": None,
                "success": False,
                "reason": str(e),
            }

    tax = classify_failure(
        scores,
        case,
        thresholds=taxonomy_threshold_map(thresholds),
    )

    # Case-level pass: offline gates for non-OOS; OOS uses taxonomy
    if case.get("expect_oos"):
        case_pass = tax.label == "OUT_OF_SCOPE_OK"
    else:
        mi = scores.get("must_include", {})
        sh = scores.get("source_hint", {})
        case_pass = bool(mi.get("success", True)) and bool(sh.get("success", True))
        # If DeepEval present, also require those successes when scores exist
        for k in ("answer_relevancy", "faithfulness", "contextual_relevancy"):
            if k in scores and scores[k].get("score") is not None:
                case_pass = case_pass and bool(scores[k].get("success"))

    return {
        "case_id": case.get("id"),
        "question": case.get("question"),
        "case_type": case.get("case_type"),
        "expect_oos": bool(case.get("expect_oos")),
        "answer": result.answer,
        "contexts": result.contexts,
        "source_labels": result.source_labels,
        "latency_ms": result.latency_ms,
        "model": result.model,
        "config_id": result.config_id,
        "run_name": result.run_name,
        "scores": scores,
        "taxonomy": tax.to_dict(),
        "passed": case_pass,
    }


def _aggregate_taxonomy(rows: list[dict[str, Any]]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for r in rows:
        label = (r.get("taxonomy") or {}).get("label", "UNKNOWN")
        counts[label] = counts.get(label, 0) + 1
    return counts


def render_markdown_report(report: dict[str, Any]) -> str:
    lines = [
        f"# ChainVerdict run — {report.get('suite')}",
        "",
        f"- Generated: `{report.get('generated_at')}`",
        f"- Config: `{report.get('config_id')}`",
        f"- SUT mode: `{report.get('sut_mode')}`",
        f"- DeepEval: `{report.get('deepeval_enabled')}`",
        f"- Cases: **{report.get('total')}** · Passed: **{report.get('passed')}** · "
        f"Pass rate: **{report.get('pass_rate')}**",
        "",
        "## Taxonomy",
        "",
    ]
    for k, v in sorted((report.get("taxonomy_counts") or {}).items()):
        lines.append(f"- **{k}**: {v}")
    lines.extend(["", "## Cases", ""])
    for row in report.get("results") or []:
        tax = (row.get("taxonomy") or {}).get("label")
        status = "PASS" if row.get("passed") else "FAIL"
        lines.append(
            f"### {row.get('case_id')} — {status} — `{tax}`"
        )
        lines.append(f"- Q: {row.get('question')}")
        lines.append(f"- Run: `{row.get('run_name')}`")
        lines.append(f"- Taxonomy: {(row.get('taxonomy') or {}).get('rationale')}")
        lines.append("")
    return "\n".join(lines)


def run_suite(
    *,
    quick_only: bool = True,
    ids: list[str] | None = None,
    config: SutConfig | None = None,
    mode: str | None = None,
    suite: str = "quick",
    use_deepeval: bool | None = None,
    write_reports: bool = True,
) -> dict[str, Any]:
    settings = get_settings()
    thresholds = load_thresholds()
    cases = load_cases(quick_only=quick_only, ids=ids)
    if not cases:
        raise ValueError("No cases selected for suite")

    sut = get_sut(config=config, mode=mode)
    results = [
        evaluate_case(
            c,
            sut,
            thresholds,
            suite=suite,
            use_deepeval=use_deepeval,
        )
        for c in cases
    ]
    passed = sum(1 for r in results if r.get("passed"))
    total = len(results)
    report: dict[str, Any] = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "suite": suite,
        "config_id": getattr(sut, "config", config).config_id
        if hasattr(sut, "config")
        else (config.config_id if config else "default"),
        "sut_mode": mode or settings.sut_mode,
        "deepeval_enabled": should_run_deepeval()
        if use_deepeval is None
        else use_deepeval,
        "total": total,
        "passed": passed,
        "pass_rate": round(passed / total, 4) if total else 0.0,
        "taxonomy_counts": _aggregate_taxonomy(results),
        "results": results,
    }

    if write_reports:
        settings.reports_dir.mkdir(parents=True, exist_ok=True)
        json_path = settings.reports_dir / "last_run.json"
        md_path = settings.reports_dir / "last_run.md"
        json_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
        md_path.write_text(render_markdown_report(report), encoding="utf-8")
        report["report_json"] = str(json_path)
        report["report_md"] = str(md_path)

    return report
