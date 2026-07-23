"""SUT configuration for experiments and live chain."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

import yaml


@dataclass
class SutConfig:
    config_id: str = "default"
    chunk_size: int = 400
    chunk_overlap: int = 50
    top_k: int = 3
    model: str = ""
    temperature: float = 0.0
    collection_name: str = "chain_verdict"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def load_sut_config(path: Path | str | None = None, **overrides: Any) -> SutConfig:
    data: dict[str, Any] = {}
    if path is not None:
        p = Path(path)
        if p.exists():
            loaded = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
            if not isinstance(loaded, dict):
                raise ValueError(f"Invalid SutConfig YAML: {p}")
            data.update(loaded)
    data.update({k: v for k, v in overrides.items() if v is not None})
    known = {f.name for f in SutConfig.__dataclass_fields__.values()}  # type: ignore[attr-defined]
    filtered = {k: v for k, v in data.items() if k in known}
    cfg = SutConfig(**filtered)
    if not cfg.model:
        from src.config.settings import get_settings

        cfg.model = get_settings().openai_model
    return cfg
