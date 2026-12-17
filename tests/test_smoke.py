"""项目级冒烟测试：秒级完成，不启动 AEDT、不打开任何 GUI。

运行：在 F:\\ITEM 下执行  .\\.venv\\Scripts\\python -m pytest
"""
from __future__ import annotations

from pathlib import Path

import pytest


def test_config_has_aedt_entry(cfg: dict) -> None:
    entry = cfg["ansys"]["aedt_2024r2"]
    assert entry["version"], "paths.json 里缺 aedt_2024r2.version"
    assert entry["exe"].lower().endswith("ansysedt.exe")


def test_aedt_executable_exists(cfg: dict) -> None:
    exe = Path(cfg["ansys"]["aedt_2024r2"]["exe"])
    if not exe.exists():
        pytest.skip(f"本机未安装 AEDT: {exe}")
    assert exe.is_file()


def test_pyaedt_importable() -> None:
    aedt = pytest.importorskip("ansys.aedt.core", reason="未安装 pyaedt")
    assert getattr(aedt, "__version__", ""), "ansys.aedt.core 没有版本号"
