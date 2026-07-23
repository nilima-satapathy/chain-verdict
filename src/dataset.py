"""Load and filter ChainVerdict golden RAG eval cases."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from src.config.settings import get_settings


def load_dataset(path: Path | None = None) -> dict[str, Any]:
    settings = get_settings()
    p = path or settings.golden_path
    data = json.loads(p.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or "cases" not in data:
        raise ValueError(f"Invalid golden dataset: {p}")
    cases = data["cases"]
    if not isinstance(cases, list) or len(cases) < 1:
        raise ValueError("golden dataset must contain a non-empty cases list")
    ids = [c.get("id") for c in cases]
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate case ids in golden dataset")
    return data


def load_cases(
    *,
    quick_only: bool = False,
    ids: list[str] | None = None,
    path: Path | None = None,
) -> list[dict[str, Any]]:
    data = load_dataset(path)
    cases: list[dict[str, Any]] = list(data["cases"])
    if ids:
        want = set(ids)
        cases = [c for c in cases if c.get("id") in want]
    if quick_only:
        cases = [c for c in cases if c.get("quick") is True]
    return cases


def get_case(case_id: str, path: Path | None = None) -> dict[str, Any]:
    for c in load_cases(path=path):
        if c.get("id") == case_id:
            return c
    raise KeyError(f"Unknown case id: {case_id}")
