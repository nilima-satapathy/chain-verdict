"""CLI: probe a single golden case through the SUT (not a chat server)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

# Ensure repo root on path
ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.config.sut_config import load_sut_config  # noqa: E402
from src.dataset import get_case  # noqa: E402
from src.sut.factory import get_sut  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="ChainVerdict SUT probe (single case)")
    parser.add_argument("--case", required=True, help="Golden case id, e.g. rag-001")
    parser.add_argument("--config", default=None, help="Optional SutConfig YAML")
    parser.add_argument("--mode", choices=["fixture", "live"], default=None)
    args = parser.parse_args(argv)

    case = get_case(args.case)
    cfg = load_sut_config(args.config) if args.config else None
    sut = get_sut(config=cfg, mode=args.mode)
    result = sut.invoke(case["question"], case_id=case["id"], suite="probe")
    print(
        json.dumps(
            {
                "case_id": case["id"],
                "question": case["question"],
                "answer": result.answer,
                "source_labels": result.source_labels,
                "contexts_preview": [c[:200] for c in result.contexts],
                "latency_ms": result.latency_ms,
                "model": result.model,
                "config_id": result.config_id,
                "run_name": result.run_name,
            },
            indent=2,
            ensure_ascii=False,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
