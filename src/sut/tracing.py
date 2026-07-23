"""LangSmith env wiring + local JSONL degraded traces."""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from typing import Any

from src.config.settings import Settings, get_settings


def configure_langsmith(settings: Settings | None = None) -> dict[str, Any]:
    """Apply LangSmith env vars. Returns status dict for setup UI."""
    s = settings or get_settings()
    status = {
        "langsmith_configured": False,
        "project": s.langsmith_project,
        "mode": "disabled",
    }
    if s.has_langsmith:
        os.environ["LANGCHAIN_TRACING_V2"] = "true"
        os.environ["LANGCHAIN_API_KEY"] = s.langsmith_api_key
        os.environ["LANGCHAIN_PROJECT"] = s.langsmith_project
        os.environ.setdefault(
            "LANGCHAIN_ENDPOINT", "https://api.smith.langchain.com"
        )
        status["langsmith_configured"] = True
        status["mode"] = "langsmith"
    else:
        # Avoid accidental partial tracing noise
        os.environ.setdefault("LANGCHAIN_TRACING_V2", "false")
        status["mode"] = "local_jsonl"
    return status


def write_local_trace(
    payload: dict[str, Any],
    settings: Settings | None = None,
) -> str:
    s = settings or get_settings()
    s.local_traces_dir.mkdir(parents=True, exist_ok=True)
    day = datetime.now(timezone.utc).strftime("%Y%m%d")
    path = s.local_traces_dir / f"traces-{day}.jsonl"
    record = {
        "ts": datetime.now(timezone.utc).isoformat(),
        **payload,
    }
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")
    return str(path)


def run_name_for_case(case_id: str | None) -> str:
    if case_id:
        return f"case:{case_id}"
    return "case:adhoc"
