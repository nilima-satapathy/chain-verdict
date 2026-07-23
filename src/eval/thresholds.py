from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from src.config.settings import get_settings


def load_thresholds(path: Path | None = None) -> dict[str, float]:
    settings = get_settings()
    p = path or settings.thresholds_path
    if not p.exists():
        return {
            "answer_relevancy": 0.5,
            "faithfulness": 0.5,
            "contextual_relevancy": 0.5,
            "must_include_pass": 0.5,
            "source_hint_pass": 0.5,
        }
    raw = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
    out: dict[str, float] = {}
    for k, v in raw.items():
        try:
            out[str(k)] = float(v)
        except (TypeError, ValueError):
            continue
    return out


def taxonomy_threshold_map(th: dict[str, float]) -> dict[str, float]:
    return {
        "answer_relevancy": th.get("answer_relevancy", 0.5),
        "faithfulness": th.get("faithfulness", 0.5),
        "contextual_relevancy": th.get("contextual_relevancy", 0.5),
        "must_include": th.get("must_include_pass", 0.5),
        "source_hint": th.get("source_hint_pass", 0.5),
    }
