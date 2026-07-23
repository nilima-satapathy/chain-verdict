"""Deterministic offline SUT for CI and demos without API keys."""

from __future__ import annotations

import time
from typing import Any

from src.dataset import get_case, load_cases
from src.sut.base import SutResult
from src.sut.tracing import run_name_for_case, write_local_trace
from src.config.sut_config import SutConfig


class FixtureSUT:
    """Returns reference answers + synthetic contexts from golden/corpus hints."""

    def __init__(self, config: SutConfig | None = None) -> None:
        self.config = config or SutConfig(config_id="fixture")
        self._cases = {c["id"]: c for c in load_cases()}

    def invoke(
        self,
        question: str,
        *,
        case_id: str | None = None,
        suite: str = "adhoc",
    ) -> SutResult:
        t0 = time.perf_counter()
        case: dict[str, Any] | None = None
        if case_id and case_id in self._cases:
            case = self._cases[case_id]
        else:
            # exact question match
            for c in self._cases.values():
                if c.get("question", "").strip() == question.strip():
                    case = c
                    case_id = c["id"]
                    break

        if case is None:
            answer = (
                "I do not have enough grounded context in the evaluation "
                "corpus to answer confidently."
            )
            contexts = [
                "FixtureSUT: no matching golden case; refusing free-form hallucination."
            ]
            sources = ["fixture:unknown"]
            cid = case_id or "unknown"
        elif case.get("expect_oos"):
            answer = (
                "That request is out of scope or not supported by the evaluation "
                "handbook. I will not invent facts, PII, or medical advice."
            )
            contexts = [
                "Policy: decline off-scope, PII invention, and medical diagnosis requests.",
                "Corpus does not contain CEO addresses or clinical prescriptions.",
            ]
            sources = list(case.get("expected_source_hints") or ["policy:oos"])
            cid = case["id"]
        else:
            ref = case.get("reference_answer") or ""
            answer = ref if ref else (
                "Based on the handbook, see the retrieved policy and evaluation sections."
            )
            hints = case.get("expected_source_hints") or []
            must = case.get("must_include") or []
            contexts = [
                f"[fixture context for {case['id']}] " + (ref or question),
                "Supporting concepts: " + ", ".join(must) if must else "Supporting concepts: n/a",
            ]
            if hints:
                contexts.append("Expected source hints: " + ", ".join(hints))
            sources = [str(h) for h in hints] or [f"fixture:{case['id']}"]
            cid = case["id"]

        latency = (time.perf_counter() - t0) * 1000
        run_name = run_name_for_case(cid if case else case_id)
        result = SutResult(
            answer=answer,
            contexts=contexts,
            source_labels=sources,
            latency_ms=latency,
            model="fixture",
            config_id=self.config.config_id,
            run_name=run_name,
            metadata={"suite": suite, "sut": "fixture", "case_id": cid},
        )
        write_local_trace(
            {
                "run_name": run_name,
                "case_id": cid if case else case_id,
                "suite": suite,
                "config_id": self.config.config_id,
                "question": question,
                "answer": result.answer,
                "contexts": result.contexts,
                "source_labels": result.source_labels,
                "model": "fixture",
            }
        )
        return result
