# F:\ITEM — 电机仿真自动化工作环境

> 为「机械结构工程师 → 仿真工具链工程师」搭建的本地开发环境。
> 所有工具链装在 F 盘，不污染 C 盘系统目录。

---

## 一、目录结构

```
F:\ITEM\
├── .venv\                    Python 3.11 虚拟环境（已装全部依赖 + uv）
│   └── pip.ini               清华镜像配置（自包含，换终端也生效）
├── tools\
│   └── python\               CPython 3.11.9 本体
├── config\
│   └── paths.json            所有商用软件的路径集中配置
├── scripts\
│   ├── activate.ps1          一键激活环境（含 Ansys 环境变量）
│   └── check_env.py          环境自检
├── examples\
│   └── 01_hello_aedt.py      最小验证：Python 连 AEDT
├── projects\                 你的项目放这里
├── logs\                     pip 安装日志等
└── requirements.txt          依赖清单
```

配套的学习素材在 **`F:\Resources`**（见那边的 README）。

---

## 二、每次开工（3 步）

打开 PowerShell，执行：

```powershell
. F:\ITEM\scripts\activate.ps1
cd F:\ITEM\projects
```

看到「环境已激活」就说明：
- Python 已切到 `F:\ITEM\.venv`
- `ANSYSEM_ROOT242`、`AWP_ROOT252` 等变量已设置
- pip 走清华镜像

第一次用如果报「禁止运行脚本」：

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

---

## 三、自检

```powershell
python scripts\check_env.py
```

会逐项检查：Python 版本、16 个关键依赖、7 个商用软件路径、授权服务、pyaedt 能否定位 AEDT。

想跑项目自带的 pytest 冒烟测试（秒级，不启动 AEDT）：

```powershell
python -m pytest
```

配置在 `pytest.ini`：只收集 `tests\`，不会去碰 `tools\python` 里自带的测试。

---

## 四、验证联动

```powershell
# 秒级：只测导入和路径
python examples\01_hello_aedt.py --no-launch

# 1-3 分钟：真正启动 AEDT 并读版本号
python examples\01_hello_aedt.py
```

第二条跑通，说明「Python → Maxwell」这条线彻底通了。

---

## 五、装了哪些关键包

| 包 | 用途 | 对应软件 |
|---|---|---|
| `pyaedt` | Maxwell / AEDT 自动化 | AEDT 2024 R2 |
| `ansys-mechanical-core` | 结构仿真自动化 | Mechanical 2025 R2 |
| `ansys-mapdl-core` | 求解器级自动化 | MAPDL 2025 R2 |
| `ansys-motorcad-core` | 电机设计/热分析自动化 | Motor-CAD 2025.1 |
| `ansys-optislang-core` | 优化流程编排 | optiSLang 2025 R2 |
| `pywin32` | COM 调用 | SolidWorks 2026 |
| `pandas` `numpy` `scipy` `matplotlib` `openpyxl` | 数据处理与出报告 | — |
| `pymoo` `smt` `scikit-learn` | 多目标优化 / 代理模型 | — |
| `streamlit` | 快速做本地工具界面 | — |
| `pytest` `ruff` `ipython` | 测试 / 代码检查 / 交互调试 | — |

---

## 六、软件版本速查

| 软件 | 版本 | 路径 |
|---|---|---|
| Ansys Electronics Desktop | 2024 R2 | `D:\Program Files\AnsysEM\v242\Win64\ansysedt.exe` |
| ANSYS 全套 | 2025 R2 | `D:\ANSYS Inc\v252` |
| Motor-CAD | 2025.1.1 | `D:\Ansys_Motor-CAD\2025_1_1` |
| SolidWorks | 2026 SP0 | `D:\Program Files\SOLIDWORKS Corp\SOLIDWORKS` |
| 授权服务 | FlexLM | `1055@localhost`（本机，500 席，并发无忧） |

---

## 七、常见问题

**Q: pyaedt 报 `The path ...\v242\ansysedt.exe is not a valid executable`**
`ANSYSEM_ROOT242` 必须指向**含 ansysedt.exe 的 Win64 层**，不是 `v242` 层：
```powershell
$env:ANSYSEM_ROOT242 = 'D:\Program Files\AnsysEM\v242\Win64'
```
`activate.ps1` 里已经是正确值。

**Q: 启动 AEDT 报 `unexpected keyword argument`**
pyaedt 1.10 的参数名改过。正确写法：
```python
from ansys.aedt.core import Desktop
desktop = Desktop(version="2024.2", non_graphical=True, new_desktop=True)
...
desktop.release_desktop(close_projects=True, close_on_exit=True)
```
旧版教程里的 `new_desktop_session` / `aedt_root` 在 1.10 已不适用。

**Q: 跑 pytest 报 `fixture 'cfg' not found`（指向 `examples\01_hello_aedt.py`）**
那个文件是**可执行脚本**，不是测试。里面函数的参数 `cfg` 来自 `main()` 里 `load_cfg()` 的返回值，不是 pytest fixture。
之前函数叫 `test_import / test_paths / test_launch`，pytest 一收集到 `test_*` 就要求提供 `cfg` fixture，所以报错。
现在已改名成 `check_*` 并加了模块级 `__test__ = False`，pytest 会直接跳过它。脚本用法不变：

```powershell
python examples\01_hello_aedt.py --no-launch
```

**Q: 中文输出乱码**
先执行 `. F:\ITEM\scripts\activate.ps1`，里面已设置 `PYTHONUTF8=1` 和控制台 UTF-8。

**Q: 内存不够**
23 GB 同时开 SolidWorks + AEDT + Mechanical 会吃紧。原则：**串行、分阶段、中间落盘**，不要三个同时开。

**Q: pip 装包很慢**
`F:\ITEM\.venv\pip.ini` 已配清华源。若仍需换源，改这个文件即可。

**Q: 想换 Python 版本**
重跑安装器到 `F:\ITEM\tools\python`，再 `python -m venv F:\ITEM\.venv --clear`，然后 `pip install -r requirements.txt`。

---

## 八、下一步

1. `python examples\01_hello_aedt.py` 跑通
2. 打开 `F:\Resources\05_Roadmap\roadmap.md`，找到本周任务
3. 在 `F:\ITEM\projects\` 下建 `week01` 目录，开始写第一行代码

> 记住第一阶段的判断标准：**这个月我少手动点了几百次鼠标。**
