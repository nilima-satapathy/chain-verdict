"""Force offline fixture SUT for default tests."""

from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

os.environ["SUT_MODE"] = "fixture"
os.environ.setdefault("RUN_DEEPEVAL", "0")
os.environ.setdefault("LANGCHAIN_TRACING_V2", "false")

# Clear settings cache if already imported
try:
    from src.config.settings import get_settings

    get_settings.cache_clear()
except Exception:  # noqa: BLE001
    pass
