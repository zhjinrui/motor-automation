"""
打开 AEDT 工程（带讲解版，给阶段 1 用）

用法
----
1) 列出素材库里所有可用工程
     python examples\\02_open_project.py --list

2) 用图形界面打开一个工程（你能看到模型）
     python examples\\02_open_project.py "F:\\ITEM\\projects\\01_electric_machines\\Interior Permanent Magnet.aedt"

3) 无界面打开，只打印工程信息（快，适合写脚本时验证）
     python examples\\02_open_project.py "F:\\ITEM\\projects\\01_electric_machines\\Interior Permanent Magnet.aedt" --headless

4) 打开后不关闭，直接进入交互（调试用）
     python examples\\02_open_project.py "xxx.aedt" --keep-open
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import warnings
from pathlib import Path

warnings.filterwarnings("ignore", category=FutureWarning)

CFG = Path(os.environ.get("ITEM_CONFIG", r"F:\ITEM\config\paths.json"))
RESOURCES = Path(r"F:\Resources")

# AEDT 工程常见的伴生文件后缀，复制/清理时要一起处理
AEDT_SIDECARS = (".aedtresults", ".aedt.lock", ".aedt.auto", ".aedt.ematrix", ".aedt.db")


def load_cfg() -> dict:
    with CFG.open(encoding="utf-8") as f:
        return json.load(f)


def cmd_list() -> int:
    print(f"\n素材库 {RESOURCES} 下的 AEDT 工程：\n")
    files = sorted(RESOURCES.rglob("*.aedt"))
    if not files:
        print("  （没找到，检查 F:\\Resources 是否存在）")
        return 1
    last_dir = None
    for f in files:
        rel_dir = f.parent.relative_to(RESOURCES)
        if rel_dir != last_dir:
            print(f"  [{rel_dir}]")
            last_dir = rel_dir
        print(f"    - {f.name}  ({f.stat().st_size / 1048576:.1f} MB)")
    print(f"\n共 {len(files)} 个工程。\n")
    return 0


def describe(desktop, project) -> None:
    """打印工程里的设计和求解设置。"""
    # 注意 pyaedt 1.10：active_project / design_list 都是【方法】，不是属性
    print(f"  工程名   : {desktop.active_project_name}")
    print(f"  工程目录 : {getattr(project, 'project_path', '?')}")

    try:
        designs = desktop.design_list()
    except Exception as exc:  # noqa: BLE001
        designs = None
        print(f"  [警告] 读取设计列表失败：{exc}")

    print(f"  设计数量 : {len(designs) if designs else 0}")
    for i, dname in enumerate(designs or [], 1):
        print(f"    {i}. {dname}")



def open_project(aedt_file: Path, headless: bool, keep_open: bool) -> int:
    if not aedt_file.exists():
        print(f"[错误] 文件不存在：{aedt_file}")
        return 2

    from ansys.aedt.core import Desktop

    cfg = load_cfg()
    version = cfg["ansys"]["aedt_2024r2"]["version"]
    mode = "无界面" if headless else "图形界面"
    print(f"\n启动 AEDT {version}（{mode}）...")
    print("首次启动约 15 秒，加载 10 MB 级工程再等几十秒属于正常。\n")

    desktop = Desktop(version=version, non_graphical=headless, new_desktop=True)
    try:
        print(f"打开：{aedt_file.name}")
        project = desktop.load_project(str(aedt_file))
        print(f"load_project() -> {'成功' if project else '失败'}\n")

        if not project:
            print("[警告] load_project 没有返回工程对象，工程可能没打开。")
        else:
            describe(desktop, project)

        # 结果目录：AEDT 会在工程旁边自动建 xxx.aedtresults
        results_dir = aedt_file.with_name(aedt_file.stem + ".aedtresults")
        print(f"  结果目录 : {results_dir}  (存在={results_dir.exists()})")

        if keep_open and not headless:
            print("\n工程保持打开。按回车释放并关闭 AEDT...")
            input()
    finally:
        desktop.release_desktop(close_projects=True, close_on_exit=True)
        print("AEDT 已关闭。\n")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="打开 AEDT 工程")
    ap.add_argument("project", nargs="?", help="要打开的 .aedt 文件路径")
    ap.add_argument("--list", action="store_true", help="列出素材库里所有工程")
    ap.add_argument("--headless", action="store_true", help="无界面运行")
    ap.add_argument("--keep-open", action="store_true", help="打开后不自动关闭")
    args = ap.parse_args()

    if args.list:
        return cmd_list()
    if not args.project:
        ap.print_help()
        return 1
    return open_project(Path(args.project), args.headless, args.keep_open)


if __name__ == "__main__":
    sys.exit(main())
