"""Environment and path settings for ChainVerdict."""

from __future__ import annotations

import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[2]


@dataclass(frozen=True)
class Settings:
    root: Path
    corpus_dir: Path
    golden_path: Path
    thresholds_path: Path
    experiments_dir: Path
    reports_dir: Path
    chroma_dir: Path
    local_traces_dir: Path
    sut_mode: str  # fixture | live
    openai_api_key: str
    openai_base_url: str
    openai_model: str
    langsmith_tracing: bool
    langsmith_api_key: str
    langsmith_project: str
    run_deepeval: bool

    @property
    def has_llm_key(self) -> bool:
        return bool(self.openai_api_key.strip())

    @property
    def has_langsmith(self) -> bool:
        return bool(self.langsmith_api_key.strip()) and self.langsmith_tracing


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    load_dotenv(ROOT / ".env", override=False)
    sut_mode = os.getenv("SUT_MODE", "fixture").strip().lower()
    if sut_mode not in ("fixture", "live"):
        sut_mode = "fixture"
    tracing_raw = os.getenv("LANGCHAIN_TRACING_V2", "false").strip().lower()
    run_de = os.getenv("RUN_DEEPEVAL", "0").strip().lower() in ("1", "true", "yes")
    return Settings(
        root=ROOT,
        corpus_dir=ROOT / "corpus",
        golden_path=ROOT / "golden_dataset" / "rag_eval_cases.json",
        thresholds_path=ROOT / "eval" / "thresholds.yaml",
        experiments_dir=ROOT / "experiments",
        reports_dir=ROOT / "reports",
        chroma_dir=ROOT / "data" / "chroma",
        local_traces_dir=ROOT / "data" / "local_traces",
        sut_mode=sut_mode,
        openai_api_key=os.getenv("OPENAI_API_KEY", "").strip(),
        openai_base_url=os.getenv(
            "OPENAI_BASE_URL", "https://api.groq.com/openai/v1"
        ).strip(),
        openai_model=os.getenv("OPENAI_MODEL", "llama-3.1-8b-instant").strip(),
        langsmith_tracing=tracing_raw in ("1", "true", "yes"),
        langsmith_api_key=os.getenv("LANGCHAIN_API_KEY", "").strip(),
        langsmith_project=os.getenv("LANGCHAIN_PROJECT", "chain-verdict").strip(),
        run_deepeval=run_de,
    )
