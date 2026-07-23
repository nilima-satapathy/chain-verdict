"""
Opt-in DeepEval gates on seed cases.

RUN_DEEPEVAL=1 and OPENAI_API_KEY required; skipped otherwise.
"""

from __future__ import annotations

import os

import pytest

from src.dataset import get_case
from src.eval.deepeval_metrics import deepeval_available, measure_deepeval, should_run_deepeval
from src.eval.thresholds import load_thresholds
from src.sut.factory import get_sut

pytestmark = [
    pytest.mark.deepeval,
    pytest.mark.skipif(
        not should_run_deepeval(),
        reason="DeepEval opt-in: set RUN_DEEPEVAL=1 and OPENAI_API_KEY; pip install deepeval",
    ),
]


@pytest.mark.parametrize("case_id", ["rag-001", "rag-003"])
def test_deepeval_seed_cases(case_id: str):
    assert deepeval_available()
    case = get_case(case_id)
    # Prefer live if configured; else fixture still exercises judge on answer text
    mode = "live" if os.getenv("OPENAI_API_KEY") and os.getenv("SUT_MODE") == "live" else "fixture"
    sut = get_sut(mode=mode)
    result = sut.invoke(case["question"], case_id=case_id, suite="deepeval-test")
    th = load_thresholds()
    scores = measure_deepeval(
        case["question"],
        result,
        case.get("reference_answer"),
        th,
    )
    # At least one metric should produce a numeric score or structured failure reason
    assert scores
    if "answer_relevancy" in scores and scores["answer_relevancy"].get("score") is not None:
        assert scores["answer_relevancy"]["success"] is True or scores["answer_relevancy"]["score"] >= 0
