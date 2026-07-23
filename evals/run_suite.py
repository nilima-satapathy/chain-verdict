"""Batch eval runner → reports/last_run.json + .md"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.config.sut_config import load_sut_config  # noqa: E402
from src.eval.pipeline import run_suite  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="ChainVerdict evaluation suite")
    p.add_argument("--suite", choices=["quick", "full"], default="quick")
    p.add_argument("--ids", default=None, help="Comma-separated case ids")
    p.add_argument("--config", default=None, help="SutConfig YAML")
    p.add_argument("--mode", choices=["fixture", "live"], default=None)
    p.add_argument(
        "--deepeval",
        action="store_true",
        help="Force DeepEval on (still needs keys + package)",
    )
    args = p.parse_args(argv)

    ids = [x.strip() for x in args.ids.split(",") if x.strip()] if args.ids else None
    cfg = load_sut_config(args.config) if args.config else None
    use_de = True if args.deepeval else None
    report = run_suite(
        quick_only=(args.suite == "quick" and not ids),
        ids=ids,
        config=cfg,
        mode=args.mode,
        suite=args.suite if not ids else "custom",
        use_deepeval=use_de,
        write_reports=True,
    )
    summary = {
        "suite": report["suite"],
        "passed": report["passed"],
        "total": report["total"],
        "pass_rate": report["pass_rate"],
        "taxonomy_counts": report["taxonomy_counts"],
        "report_json": report.get("report_json"),
    }
    print(json.dumps(summary, indent=2))
    return 0 if report["passed"] == report["total"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
