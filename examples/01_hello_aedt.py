"""
最小验证：让 Python 连上 AEDT (Maxwell 2024 R2)

用法:
    python examples\\01_hello_aedt.py --no-launch   # 只测导入和路径，不启动软件（秒级）
    python examples\\01_hello_aedt.py               # 真正启动 AEDT 并读版本号（约 1-3 分钟）

这一步跑通，就说明「Python -> Maxwell」这条线通了。

注意：这是可执行脚本，不是 pytest 测试。
    - 函数名故意用 check_* 而不是 test_*，避免被 pytest 收集；
    - __test__ = False 是第二道保险：就算在 IDE 里右键「Run pytest」或
      `pytest examples\01_hello_aedt.py`，pytest 也会直接跳过本文件。
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

# 告诉 pytest：这个模块不是测试模块，不要收集。
__test__ = False

CFG = Path(os.environ.get("ITEM_CONFIG", r"F:\ITEM\config\paths.json"))


def banner(text: str) -> None:
    print(f"\n{'=' * 60}\n  {text}\n{'=' * 60}")


def load_cfg() -> dict:
    with CFG.open(encoding="utf-8") as f:
        return json.load(f)


def check_import() -> None:
    banner("1. 导入 AEDT 接口")
    import warnings

    warnings.filterwarnings("ignore", category=FutureWarning)
    # pip 包名叫 pyaedt，但 1.10 起模块路径是 ansys.aedt.core
    import ansys.aedt.core as aedt_core

    print(f"  ansys.aedt.core {aedt_core.__version__}")
    print(f"  路径: {aedt_core.__file__}")


def check_paths(cfg: dict) -> str:
    banner("2. 定位 AEDT 安装")
    exe = Path(cfg["ansys"]["aedt_2024r2"]["exe"])
    if not exe.exists():
        raise FileNotFoundError(f"找不到 {exe}")

    env_root = os.environ.get("ANSYSEM_ROOT242")
    print(f"  ANSYSEM_ROOT242 = {env_root or '(未设置)'}")
    print(f"  ansysedt.exe    = {exe}")
    if not env_root:
        print("  [提示] 环境变量未设置，启动 AEDT 前请先执行 . F:\\ITEM\\scripts\\activate.ps1")
    return str(exe)


def check_launch(cfg: dict) -> None:
    banner("3. 启动 AEDT（非图形界面）")
    from ansys.aedt.core import Desktop

    version = cfg["ansys"]["aedt_2024r2"]["version"]  # "2024.2"
    print(f"  正在启动 AEDT {version}，首次启动可能需要 1-3 分钟...")
    # 注意 pyaedt 1.10 的签名：version / new_desktop / non_graphical
    desktop = Desktop(version=version, non_graphical=True, new_desktop=True)
    try:
        print(f"  [成功] AEDT 已连接，版本号: {desktop.aedt_version_id}")
        print(f"  进程 ID: {desktop.aedt_process_id}")
        print("\n  下一步可以试：新建一个 Maxwell 2D 工程，画个圆，跑一次静磁场。")
    finally:
        desktop.release_desktop(close_projects=True, close_on_exit=True)
        print("  AEDT 已关闭")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-launch", action="store_true", help="只测导入和路径，不启动 AEDT")
    args = ap.parse_args()

    cfg = load_cfg()
    check_import()
    check_paths(cfg)

    if args.no_launch:
        banner("完成")
        print("  导入与路径检查通过。去掉 --no-launch 可测试真正启动 AEDT。")
        return 0

    check_launch(cfg)
    banner("完成")
    print("  Python -> Maxwell 链路已打通。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
