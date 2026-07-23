"""Compare two SutConfig profiles on the same case subset."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from src.config.settings import get_settings
from src.config.sut_config import load_sut_config
from src.eval.pipeline import run_suite


def _metric_means(results: list[dict[str, Any]]) -> dict[str, float]:
    buckets: dict[str, list[float]] = {}
    for row in results:
        scores = row.get("scores") or {}
        for name, payload in scores.items():
            if not isinstance(payload, dict):
                continue
            sc = payload.get("score")
            if sc is None:
                continue
            try:
                buckets.setdefault(name, []).append(float(sc))
            except (TypeError, ValueError):
                continue
    return {k: (sum(v) / len(v) if v else 0.0) for k, v in buckets.items()}


def compare_experiments(
    profile_a: Path | str,
    profile_b: Path | str,
    *,
    quick_only: bool = True,
    ids: list[str] | None = None,
    mode: str | None = None,
) -> dict[str, Any]:
    settings = get_settings()
    cfg_a = load_sut_config(profile_a)
    cfg_b = load_sut_config(profile_b)

    report_a = run_suite(
        quick_only=quick_only,
        ids=ids,
        config=cfg_a,
        mode=mode,
        suite=f"exp:{cfg_a.config_id}",
        write_reports=False,
    )
    report_b = run_suite(
        quick_only=quick_only,
        ids=ids,
        config=cfg_b,
        mode=mode,
        suite=f"exp:{cfg_b.config_id}",
        write_reports=False,
    )

    means_a = _metric_means(report_a["results"])
    means_b = _metric_means(report_b["results"])
    all_metrics = sorted(set(means_a) | set(means_b))
    deltas = {
        m: round(means_b.get(m, 0.0) - means_a.get(m, 0.0), 4) for m in all_metrics
    }

    by_id_a = {r["case_id"]: r for r in report_a["results"]}
    by_id_b = {r["case_id"]: r for r in report_b["results"]}
    per_case = []
    for cid in sorted(set(by_id_a) | set(by_id_b)):
        a = by_id_a.get(cid, {})
        b = by_id_b.get(cid, {})
        winner = "tie"
        if a.get("passed") and not b.get("passed"):
            winner = cfg_a.config_id
        elif b.get("passed") and not a.get("passed"):
            winner = cfg_b.config_id
        per_case.append(
            {
                "case_id": cid,
                "a_passed": a.get("passed"),
                "b_passed": b.get("passed"),
                "a_taxonomy": (a.get("taxonomy") or {}).get("label"),
                "b_taxonomy": (b.get("taxonomy") or {}).get("label"),
                "winner": winner,
            }
        )

    out = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "profile_a": cfg_a.to_dict(),
        "profile_b": cfg_b.to_dict(),
        "means_a": means_a,
        "means_b": means_b,
        "deltas_b_minus_a": deltas,
        "pass_rate_a": report_a.get("pass_rate"),
        "pass_rate_b": report_b.get("pass_rate"),
        "per_case": per_case,
        "taxonomy_a": report_a.get("taxonomy_counts"),
        "taxonomy_b": report_b.get("taxonomy_counts"),
    }

    settings.reports_dir.mkdir(parents=True, exist_ok=True)
    path = settings.reports_dir / "experiment_delta.json"
    path.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")

    md_lines = [
        "# Experiment compare",
        "",
        f"A=`{cfg_a.config_id}` vs B=`{cfg_b.config_id}`",
        "",
        f"- Pass rate A: **{report_a.get('pass_rate')}**",
        f"- Pass rate B: **{report_b.get('pass_rate')}**",
        "",
        "## Metric means (B − A)",
        "",
    ]
    for m in all_metrics:
        md_lines.append(
            f"- **{m}**: A={means_a.get(m, 0):.3f} · B={means_b.get(m, 0):.3f} · "
            f"Δ={deltas.get(m, 0):.3f}"
        )
    md_lines.extend(["", "## Per-case winner", ""])
    for row in per_case:
        md_lines.append(
            f"- `{row['case_id']}`: A={row['a_passed']} B={row['b_passed']} → **{row['winner']}**"
        )
    md_path = settings.reports_dir / "experiment_delta.md"
    md_path.write_text("\n".join(md_lines), encoding="utf-8")
    out["report_json"] = str(path)
    out["report_md"] = str(md_path)
    return out
