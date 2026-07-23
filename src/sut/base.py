"""SUT result types and protocol."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Protocol


@dataclass
class SutResult:
    answer: str
    contexts: list[str]
    source_labels: list[str]
    latency_ms: float
    model: str
    config_id: str
    run_name: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class SUT(Protocol):
    def invoke(
        self,
        question: str,
        *,
        case_id: str | None = None,
        suite: str = "adhoc",
    ) -> SutResult: ...
