"""CLI: compare two experiment YAML profiles."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.config.settings import get_settings  # noqa: E402
from src.eval.experiment import compare_experiments  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    settings = get_settings()
    p = argparse.ArgumentParser(description="ChainVerdict experiment compare")
    p.add_argument(
        "--a",
        default=str(settings.experiments_dir / "topk_3.yaml"),
        help="Profile A YAML",
    )
    p.add_argument(
        "--b",
        default=str(settings.experiments_dir / "topk_6.yaml"),
        help="Profile B YAML",
    )
    p.add_argument("--suite", choices=["quick", "full"], default="quick")
    p.add_argument("--mode", choices=["fixture", "live"], default=None)
    args = p.parse_args(argv)

    out = compare_experiments(
        args.a,
        args.b,
        quick_only=(args.suite == "quick"),
        mode=args.mode,
    )
    print(
        json.dumps(
            {
                "pass_rate_a": out["pass_rate_a"],
                "pass_rate_b": out["pass_rate_b"],
                "deltas_b_minus_a": out["deltas_b_minus_a"],
                "report_json": out.get("report_json"),
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
