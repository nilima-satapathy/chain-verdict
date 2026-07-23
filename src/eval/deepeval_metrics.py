"""DeepEval adapter — optional LLM-as-judge metrics."""

from __future__ import annotations

import os
from typing import Any

from src.sut.base import SutResult


def deepeval_available() -> bool:
    try:
        import deepeval  # noqa: F401

        return True
    except ImportError:
        return False


def should_run_deepeval() -> bool:
    flag = os.getenv("RUN_DEEPEVAL", "").strip().lower() in ("1", "true", "yes")
    key = (os.getenv("OPENAI_API_KEY") or os.getenv("XAI_API_KEY") or "").strip()
    return flag and bool(key) and deepeval_available()


def _configure_deepeval_openai_compat() -> None:
    """Point DeepEval's OpenAI client at Groq/OpenAI-compatible base URL when set."""
    base = (os.getenv("OPENAI_BASE_URL") or "").strip()
    key = (os.getenv("OPENAI_API_KEY") or "").strip()
    model = (os.getenv("OPENAI_MODEL") or os.getenv("DEEPEVAL_MODEL") or "").strip()
    if key:
        os.environ.setdefault("OPENAI_API_KEY", key)
    # Some DeepEval versions honor OPENAI_API_BASE
    if base:
        os.environ["OPENAI_API_BASE"] = base
        os.environ.setdefault("OPENAI_BASE_URL", base)
    if model:
        os.environ.setdefault("DEEPEVAL_MODEL", model)


def measure_deepeval(
    question: str,
    sut: SutResult,
    reference_answer: str | None,
    thresholds: dict[str, float],
) -> dict[str, Any]:
    """
    Run Answer Relevancy, Faithfulness, Contextual Relevancy when possible.
    Returns metric name -> {score, success, reason}.
    """
    _configure_deepeval_openai_compat()
    from deepeval.test_case import LLMTestCase

    test_case = LLMTestCase(
        input=question,
        actual_output=sut.answer,
        retrieval_context=sut.contexts or [""],
        expected_output=reference_answer or None,
    )
    results: dict[str, Any] = {}

    # Import metrics with fallbacks across DeepEval versions
    metrics: list[tuple[str, Any]] = []
    try:
        from deepeval.metrics import AnswerRelevancyMetric

        metrics.append(
            (
                "answer_relevancy",
                AnswerRelevancyMetric(
                    threshold=thresholds.get("answer_relevancy", 0.5)
                ),
            )
        )
    except Exception as e:  # noqa: BLE001
        results["answer_relevancy"] = {
            "score": None,
            "success": False,
            "reason": f"import/init failed: {e}",
        }

    try:
        from deepeval.metrics import FaithfulnessMetric

        metrics.append(
            (
                "faithfulness",
                FaithfulnessMetric(threshold=thresholds.get("faithfulness", 0.5)),
            )
        )
    except Exception as e:  # noqa: BLE001
        results["faithfulness"] = {
            "score": None,
            "success": False,
            "reason": f"import/init failed: {e}",
        }

    contextual = None
    for name in (
        "ContextualRelevancyMetric",
        "ContextualRelevanceMetric",
        "ContextualPrecisionMetric",
    ):
        try:
            mod = __import__("deepeval.metrics", fromlist=[name])
            cls = getattr(mod, name, None)
            if cls is not None:
                contextual = cls(
                    threshold=thresholds.get("contextual_relevancy", 0.5)
                )
                break
        except Exception:  # noqa: BLE001
            continue
    if contextual is not None:
        metrics.append(("contextual_relevancy", contextual))
    else:
        results["contextual_relevancy"] = {
            "score": None,
            "success": False,
            "reason": "No contextual metric class found in installed DeepEval",
        }

    for key, metric in metrics:
        try:
            metric.measure(test_case)
            results[key] = {
                "score": getattr(metric, "score", None),
                "success": bool(getattr(metric, "success", False)),
                "reason": getattr(metric, "reason", None),
            }
        except Exception as e:  # noqa: BLE001
            results[key] = {
                "score": None,
                "success": False,
                "reason": f"measure failed: {e}",
            }
    return results
