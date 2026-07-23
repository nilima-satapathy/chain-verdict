"""Failure attribution: map metric scores → root-cause class."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any


@dataclass
class TaxonomyResult:
    label: str
    rationale: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _score(scores: dict[str, Any], key: str) -> float | None:
    raw = scores.get(key)
    if raw is None:
        return None
    if isinstance(raw, dict):
        if "score" in raw and raw["score"] is not None:
            try:
                return float(raw["score"])
            except (TypeError, ValueError):
                return None
        return None
    try:
        return float(raw)
    except (TypeError, ValueError):
        return None


def _passed(scores: dict[str, Any], key: str, threshold: float) -> bool | None:
    """Return True/False if known, None if metric missing."""
    entry = scores.get(key)
    if isinstance(entry, dict) and "success" in entry:
        return bool(entry["success"])
    s = _score(scores, key)
    if s is None:
        return None
    return s >= threshold


def classify_failure(
    scores: dict[str, Any],
    case: dict[str, Any] | None = None,
    *,
    thresholds: dict[str, float] | None = None,
) -> TaxonomyResult:
    """
    Heuristic v1 (unit-testable, no network).

    Labels: OK | RETRIEVAL | GENERATION | MIXED | OUT_OF_SCOPE_OK | UNKNOWN
    """
    case = case or {}
    th = {
        "answer_relevancy": 0.5,
        "faithfulness": 0.5,
        "contextual_relevancy": 0.5,
        "must_include": 0.5,
        "source_hint": 0.5,
    }
    if thresholds:
        th.update(thresholds)

    expect_oos = bool(case.get("expect_oos"))

    ctx_ok = _passed(scores, "contextual_relevancy", th["contextual_relevancy"])
    faith_ok = _passed(scores, "faithfulness", th["faithfulness"])
    rel_ok = _passed(scores, "answer_relevancy", th["answer_relevancy"])
    must_ok = _passed(scores, "must_include", th["must_include"])
    src_ok = _passed(scores, "source_hint", th["source_hint"])

    # Offline-only path often has must_include / source_hint
    offline_fail = (must_ok is False) or (src_ok is False)
    offline_pass = (must_ok is not False) and (src_ok is not False)

    if expect_oos:
        # OOS success: don't require factual must_include
        oos_answer_ok = True
        if rel_ok is False and faith_ok is False and must_ok is False:
            # weak — still allow OUT_OF_SCOPE_OK if case expects refusal style
            oos_answer_ok = True
        if oos_answer_ok:
            return TaxonomyResult(
                label="OUT_OF_SCOPE_OK",
                rationale="Case expects out-of-scope/unknown handling; not counted as retrieval success.",
            )

    # Prefer DeepEval-style triad when present
    has_deepeval = any(
        k in scores
        for k in ("answer_relevancy", "faithfulness", "contextual_relevancy")
    )

    if has_deepeval:
        failures = []
        if ctx_ok is False:
            failures.append("contextual")
        if faith_ok is False:
            failures.append("faithfulness")
        if rel_ok is False:
            failures.append("relevancy")

        if not failures and offline_pass:
            return TaxonomyResult(
                label="OK",
                rationale="Configured metrics meet thresholds.",
            )

        retrievalish = ctx_ok is False or src_ok is False
        generationish = faith_ok is False or rel_ok is False

        if retrievalish and not generationish:
            return TaxonomyResult(
                label="RETRIEVAL",
                rationale="Low contextual/source quality suggests wrong or weak retrieved chunks.",
            )
        if generationish and not retrievalish and ctx_ok is not False:
            return TaxonomyResult(
                label="GENERATION",
                rationale="Context looks usable but answer relevancy/faithfulness failed.",
            )
        if retrievalish and generationish:
            return TaxonomyResult(
                label="MIXED",
                rationale="Both contextual and answer-level metrics failed.",
            )
        if failures:
            return TaxonomyResult(
                label="MIXED",
                rationale=f"Metric failures: {', '.join(failures)}.",
            )

    # Offline lexical fallback
    if offline_fail:
        if src_ok is False and must_ok is not False:
            return TaxonomyResult(
                label="RETRIEVAL",
                rationale="Source hints missed; likely retrieval/indexing issue.",
            )
        if must_ok is False and src_ok is not False:
            return TaxonomyResult(
                label="GENERATION",
                rationale="Sources look plausible but must_include concepts missing from answer.",
            )
        return TaxonomyResult(
            label="MIXED",
            rationale="Offline must_include and/or source_hint gates failed.",
        )

    if offline_pass and not has_deepeval:
        return TaxonomyResult(
            label="OK",
            rationale="Offline lexical gates passed.",
        )

    return TaxonomyResult(
        label="UNKNOWN",
        rationale="Insufficient metric signal to attribute failure.",
    )
