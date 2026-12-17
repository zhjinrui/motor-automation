"""解析 .aedt（AnsoftProject 纯文本），按设计输出求解/运动/电路设置。

用法：
    python scripts\\parse_aedt.py <工程.aedt>
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

MODEL_BLOCKS = ("Maxwell2DModel", "Maxwell3DModel", "MaxCirModel", "RMxprtModel", "IcepakModel")

DESIGNS = [
    "1_RMxprtDesign",
    "2_Maxwell_2D_Transient",
    "3_Maxwell_2D_OpenCircuitBackEmf",
    "4_Maxwell_2D_CoggingTorque",
    "5_Maxwell_3D_Transient",
    "MaxCir1",
    "MaxCir2",
]

KEYS = {
    "StopTime": "停止时间",
    "TimeStep": "时间步长",
    "MinimumTimeStep": "最小时间步",
    "SaveFieldsType": "保存场",
    "NumberSolveSteps": "求解步数",
    "RangeStart": "区间起点",
    "RangeEnd": "区间终点",
    "IsHalfPeriodicTransient": "半周期",
    "MotionType": "运动类型",
    "'Move Type'": "运动方式",
    "Axis": "旋转轴",
    "InitPos": "初始位置",
    "'Is Positive'": "正方向",
    "NonPeriodic": "非周期",
    "SolutionType": "求解类型",
}


def parse_blocks(text: str):
    stack: list[tuple[str, int]] = []
    blocks: list[tuple[str, int, int, int]] = []
    for m in re.finditer(r"\$(begin|end) '([^']+)'", text):
        kind, name = m.group(1), m.group(2)
        if kind == "begin":
            stack.append((name, m.start()))
            continue
        for i in range(len(stack) - 1, -1, -1):
            if stack[i][0] == name:
                _, start = stack[i]
                del stack[i:]
                blocks.append((name, start, m.end(), i))
                break
    return blocks


def grab(block: str, key: str):
    """按词边界精确匹配键名，避免 TimeStep 命中 MinimumTimeStep。"""
    pattern = r"\b" + re.escape(key) + r"\s*=\s*'?([^'\r\n]*)'?"
    m = re.search(pattern, block)
    return m.group(1).strip() if m else None


def main() -> None:
    path = Path(sys.argv[1] if len(sys.argv) > 1 else r"F:\ITEM\projects\_inspect\Interior Permanent Magnet.aedt")
    text = path.read_bytes().decode("latin-1")
    blocks = parse_blocks(text)
    models = [b for b in blocks if b[3] == 1 and b[0] in MODEL_BLOCKS]

    print(f"文件: {path.name}   模型块: {len(models)}\n")

    for name, start, end, _d in sorted(models, key=lambda b: b[1]):
        body = text[start:end]
        hits = [d for d in DESIGNS if d in body]
        design = hits[0] if hits else "<未识别>"
        print("=" * 74)
        print(f"设计: {design}    容器: {name}")
        for key, label in KEYS.items():
            value = grab(body, key)
            if value is not None:
                print(f"    {label:<8} = {value}")
        circuits = list(dict.fromkeys(re.findall(r"ExternalCircuitFile\[\d+:\s*'([^']*)'", body)))
        if circuits:
            cleaned = [c.strip("* \\") for c in circuits]
            print(f"    {'外电路':<8} = {cleaned}")
        terminals = len(re.findall(r"\$begin 'Ph[ABC](?:Re)?_\d+'", body))
        if terminals:
            print(f"    {'线圈终端':<8} = {terminals} 个")
        print()


if __name__ == "__main__":
    main()
