"""pytest 全局配置：提供 cfg fixture（读 config/paths.json）。"""
from __future__ import annotations

import json
import os
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
CFG_PATH = Path(os.environ.get("ITEM_CONFIG", str(ROOT / "config" / "paths.json")))


@pytest.fixture(scope="session")
def cfg() -> dict:
    """读 F:\\ITEM\\config\\paths.json，所有软件路径都从这里取。"""
    if not CFG_PATH.exists():
        pytest.skip(f"缺少配置文件 {CFG_PATH}")
    return json.loads(CFG_PATH.read_text(encoding="utf-8"))
