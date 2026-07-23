"""SUT factory: fixture (default) or live LangChain."""

from __future__ import annotations

from src.config.settings import get_settings
from src.config.sut_config import SutConfig
from src.sut.fixture_sut import FixtureSUT


def get_sut(config: SutConfig | None = None, mode: str | None = None):
    settings = get_settings()
    m = (mode or settings.sut_mode).lower()
    if m == "live":
        from src.sut.langchain_sut import LangChainSUT

        cfg = config or SutConfig(
            config_id="live_default",
            model=settings.openai_model,
        )
        if not cfg.model:
            cfg.model = settings.openai_model
        return LangChainSUT(config=cfg, settings=settings)
    return FixtureSUT(config=config or SutConfig(config_id="fixture"))
