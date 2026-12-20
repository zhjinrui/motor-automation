"""
F:\ITEM 环境自检脚本
运行:  python scripts\\check_env.py
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import warnings
from pathlib import Path

# Ansys 在 Python 3.11 上会反复提示升级解释器（SPEC 0000），对本环境无实际影响
warnings.filterwarnings("ignore", category=FutureWarning)

OK = "[ OK ]"
NG = "[FAIL]"
WARN = "[WARN]"

results: list[tuple[str, str, str]] = []


def check(label: str, fn) -> None:
    try:
        detail = fn()
        results.append((OK, label, str(detail)))
    except Exception as exc:  # noqa: BLE001
        results.append((NG, label, f"{type(exc).__name__}: {exc}"))


def load_cfg() -> dict:
    cfg_path = Path(os.environ.get("ITEM_CONFIG", r"F:\ITEM\config\paths.json"))
    with cfg_path.open(encoding="utf-8") as f:
        return json.load(f)


cfg = load_cfg()


# ---------------- 1. Python 本体 ----------------
def _python() -> str:
    return f"{sys.version.split()[0]} @ {sys.executable}"


def _venv() -> str:
    if "ITEM" not in sys.prefix.upper():
        raise RuntimeError(f"当前不在 F:\\ITEM 虚拟环境内 (sys.prefix={sys.prefix})")
    return sys.prefix


check("Python 解释器", _python)
check("虚拟环境位置", _venv)


# ---------------- 2. 关键依赖 ----------------
PKGS = [
    # 注意: pip 包名是 pyaedt，但 1.10 起模块路径已迁到 ansys.aedt.core，
    # 不再提供顶层 import pyaedt。
    "ansys.aedt.core",
    "ansys.mechanical.core",
    "ansys.mapdl.core",
    "ansys.motorcad.core",
    "ansys.optislang.core",
    "win32com.client",
    "numpy",
    "pandas",
    "scipy",
    "matplotlib",
    "openpyxl",
    "yaml",
    "pymoo",
    "smt",
    "sklearn",
    "streamlit",
    "pytest",
]


def _make_pkg_check(mod: str):
    def _inner() -> str:
        m = __import__(mod, fromlist=["__version__"])
        return getattr(m, "__version__", "imported")

    return _inner


for pkg in PKGS:
    check(f"依赖 {pkg}", _make_pkg_check(pkg))


# ---------------- 3. 商用软件路径 ----------------
def _exists(path: str):
    def _inner() -> str:
        p = Path(path)
        if not p.exists():
            raise FileNotFoundError(path)
        size = p.stat().st_size / 1024 / 1024
        return f"{p.name} ({size:.1f} MB)" if p.is_file() else str(p)

    return _inner


check("AEDT 2024R2 (Maxwell)", _exists(cfg["ansys"]["aedt_2024r2"]["exe"]))
check("ANSYS Workbench 2025R2", _exists(cfg["ansys"]["ansys_2025r2"]["workbench"]))
check("ANSYS Mechanical 2025R2", _exists(cfg["ansys"]["ansys_2025r2"]["mechanical"]))
check("ANSYS MAPDL 2025R2", _exists(cfg["ansys"]["ansys_2025r2"]["mapdl"]))
check("optiSLang 2025R2", _exists(cfg["ansys"]["ansys_2025r2"]["optislang"]))
check(f"Motor-CAD {cfg['motorcad']['version']}", _exists(cfg["motorcad"]["exe"]))
check("SolidWorks 2026", _exists(cfg["solidworks"]["exe"]))
check("SolidWorks COM 类型库", _exists(cfg["solidworks"]["typelib"]))
check("学习素材目录", _exists(cfg["resources"]))


# ---------------- 4. 许可证服务 ----------------
def _license() -> str:
    lmutil = shutil.which("lmutil")
    if not lmutil:
        return "lmutil 不在 PATH，跳过连通性测试（先运行 activate.ps1 可启用）"
    out = subprocess.run(  # noqa: S603
        [lmutil, "lmstat", "-c", cfg["ansys"]["license_server"]],
        capture_output=True,
        text=True,
        timeout=30,
    )
    if "UP" in out.stdout:
        return f"{cfg['ansys']['license_server']} UP"
    raise RuntimeError("授权服务未响应")


check("Ansys 授权服务", _license)


# ---------------- 5. pyaedt 能否定位 AEDT ----------------
def _pyaedt_find_aedt() -> str:
    from ansys.aedt.core import Desktop  # noqa: F401

    env = os.environ.get("ANSYSEM_ROOT242", "")
    if not env:
        raise RuntimeError("环境变量 ANSYSEM_ROOT242 未设置，请先运行 activate.ps1")
    # ANSYSEM_ROOT242 应指向含 ansysedt.exe 的 Win64 层
    exe = Path(env) / "ansysedt.exe"
    if not exe.exists():
        exe = Path(env) / "Win64" / "ansysedt.exe"
    if not exe.exists():
        raise FileNotFoundError(f"在 {env} 下找不到 ansysedt.exe")
    return f"可导入，AEDT 定位到 {exe}"


check("pyaedt -> AEDT 联动", _pyaedt_find_aedt)


# ---------------- 输出 ----------------
def main() -> int:
    width = max(len(label) for _, label, _ in results)
    print()
    print("=" * (width + 60))
    print("  F:\\ITEM 环境自检")
    print("=" * (width + 60))
    failed = 0
    for flag, label, detail in results:
        if flag == NG:
            failed += 1
        print(f"  {flag}  {label:<{width}}  {detail}")
    print("=" * (width + 60))
    total = len(results)
    print(f"  通过 {total - failed}/{total}")
    if failed:
        print("  有失败项，按上面提示处理；多数是路径或环境变量未生效。")
    else:
        print("  全部通过。下一步：python examples\\01_hello_aedt.py")
    print()
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
