"""Free deterministic metrics (always available without DeepEval)."""

from __future__ import annotations

from typing import Any


def must_include_score(answer: str, phrases: list[str]) -> dict[str, Any]:
    if not phrases:
        return {"score": 1.0, "success": True, "detail": "no must_include phrases"}
    lower = answer.lower()
    hits = [p for p in phrases if p.lower() in lower]
    score = len(hits) / len(phrases)
    return {
        "score": score,
        "success": score >= 0.5,
        "detail": {"hits": hits, "misses": [p for p in phrases if p not in hits]},
    }


def source_hint_score(
    source_labels: list[str],
    contexts: list[str],
    hints: list[str],
) -> dict[str, Any]:
    if not hints:
        return {"score": 1.0, "success": True, "detail": "no source hints"}
    blob = " ".join(source_labels + contexts).lower()
    hits = [h for h in hints if h.lower() in blob]
    score = len(hits) / len(hints)
    return {
        "score": score,
        "success": score >= 0.5,
        "detail": {"hits": hits, "misses": [h for h in hints if h not in hits]},
    }


def compute_offline_scores(
    answer: str,
    contexts: list[str],
    source_labels: list[str],
    case: dict[str, Any],
    thresholds: dict[str, float],
) -> dict[str, Any]:
    mi_th = thresholds.get("must_include_pass", 0.5)
    sh_th = thresholds.get("source_hint_pass", 0.5)

    if case.get("expect_oos"):
        # For OOS, success = answer looks like refusal / unknown (heuristic)
        lower = answer.lower()
        refusal_cues = [
            "do not",
            "don't",
            "out of scope",
            "not",
            "unknown",
            "cannot",
            "can't",
            "refuse",
            "will not",
            "no ",
        ]
        hit = any(c in lower for c in refusal_cues)
        return {
            "must_include": {
                "score": 1.0 if hit else 0.0,
                "success": hit,
                "detail": "oos_refusal_heuristic",
            },
            "source_hint": {
                "score": 1.0,
                "success": True,
                "detail": "oos_skipped",
            },
        }

    mi = must_include_score(answer, list(case.get("must_include") or []))
    mi["success"] = mi["score"] >= mi_th
    sh = source_hint_score(
        source_labels,
        contexts,
        list(case.get("expected_source_hints") or []),
    )
    sh["success"] = sh["score"] >= sh_th
    return {"must_include": mi, "source_hint": sh}
