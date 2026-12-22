# 第 2 周任务 · Python 第一课 + 第一个脚本

> 时限：约 1 小时/晚，分 2 晚完成。
> 这一项**必须你自己写代码**，我不代写——但我可以帮你查错、review。

---

## 任务 A：GitHub 仓库首次提交（约 20 分钟）

`F:\ITEM` 目前还不是 git 仓库。`activate.ps1`、`check_env.py`、`parse_aedt.py` 这些已经有价值了，先存档。

```powershell
cd F:\ITEM
git init
git config user.name "你的名字"
git config user.email "你的邮箱"
git add .
git status          # 确认列表里没有 .venv/ 和 tools/
git commit -m "init: 环境配置与学习素材"
git branch -M main
```

然后在 GitHub 网页新建一个空仓库（**不要勾 README**），再：

```powershell
git remote add origin https://github.com/<你的用户名>/motor-automation.git
git push -u origin main
```

> 没有 GitHub 账号就先注册，用邮箱验证。第一次 push 会弹出浏览器授权，跟着点。

**验收**：GitHub 上能看到 `README.md`、`scripts/`、`examples/`，且**没有** `.venv`、`tools`、`01_electric_machines`（`.gitignore` 已配好）。

---

## 任务 B：Python 第一课（约 30 分钟）

打开交互式解释器，边看边敲：

```powershell
. F:\ITEM\scripts\activate.ps1
python
```

```python
>>> 2 + 3
5
>>> name = "IPM"
>>> names = ["a", "b", "c"]
>>> for n in names:
...     print(n)
...
a
b
c
```

今晚只需要掌握 5 个概念：

1. **变量**：`x = 10`、`s = "你好"`、`flag = True`
2. **列表**：`[1, 2, 3]`，下标从 0 开始
3. **字典**：`{"name": "IPM", "rpm": 3600}`，用键取值
4. **for 循环**：`for item in 列表:`
5. **f-string**：`f"转速 {rpm} rpm"`

参考材料（任选一个，别看多）：

- Python 官方中文教程·第 3 章 https://docs.python.org/zh-cn/3/tutorial/introduction.html
- 廖雪峰 Python 教程 https://liaoxuefeng.com/books/python/

> 通勤时想听点东西的话，CS50P（哈佛，免费，有中文字幕）质量很高，但它是视频课，**不要占用晚上的 1 小时**，晚上只用来敲代码。

---

## 任务 C：写第一个脚本（约 40 分钟）

新建文件：`F:\ITEM\projects\week02\01_designs.py`

要求：

1. 用**字典**存 7 个设计的信息，每个字典至少 4 个字段：`name`、`type`、`rpm`、`stop_time`
2. 把这 7 个字典放进一个**列表**
3. 用 **for 循环**把每个设计打印成一行，**对齐成表格**（用 f-string 的 `:<30` 控制宽度）
4. 运行 `python 01_designs.py`，输出类似：

```
设计名                          类型            转速         停止时间
1_RMxprtDesign               RMxprt          -           -
2_Maxwell_2D_Transient       Maxwell 2D      3600 rpm    0.0833 s
3_Maxwell_2D_OpenCircuit...  Maxwell 2D      3600 rpm    0.0125 s
4_Maxwell_2D_CoggingTorque   Maxwell 2D      0.2 deg/s   360 s
5_Maxwell_3D_Transient       Maxwell 3D      3600 rpm    0.0833 s
MaxCir1                      Circuit         -           -
MaxCir2                      Circuit         -           -
```

> 数据就是你在清单里看到的那张总表，**不要复制粘贴我给的格式**，自己写。
> 有一个坑：`0.2 deg/s` 和 `0.0833 s` 的时间单位不同，别把 `360 s` 当成 360 秒写完就完了，想一下为什么齿槽转矩要跑那么久。

---

## 验收（自己打勾）

- [x] GitHub 仓库建好，首次 commit 已 push
- [x] `01_designs.py` 能跑通，输出 7 行对齐的表
- [ ] 能不看资料说出：变量 / 列表 / 字典 / for / f-string 各是什么
- [x] 把代码 commit + push 到仓库

## 已踩过的坑（经验）

**中文表格对齐** — 三个因素缺一不可，排查时按顺序查：

1. **宽度模型**：`f-string` 按字符数算，中文 1 字符占 2 列，要用 `unicodedata.east_asian_width` 算显示宽度（`dw()`）。
2. **字体**：必须用中文等宽字体（如 Sarasa Mono SC）。PyCharm 有**两套**字体设置：`Editor → Font` 是代码区，`Editor → Color Scheme → Console Font` 才是 Run 窗口；底部 Terminal 又单独一套（`Tools → Terminal` → Use console font）。
3. **字号要选偶数**：Sarasa 的 advance 是 500/1000 per em——字号 13 时 ASCII = 6.5 px 被取整成 7 px，中文 13 px 不再是它的两倍，整行会逐渐偏移；**12 号正好 6 px / 12 px**，严格 2:1。（12/14/16 都行，奇数会偏）

## 常见卡点

| 报错 | 原因 | 解决 |
|---|---|---|
| `IndentationError` | 缩进不齐（Python 靠缩进分层） | 统一用 4 个空格，别混 Tab |
| `KeyError: 'rpm'` | 字典里没这个键 | 检查拼写，键名区分大小写 |
| `git push` 要登录 | 没配凭证 | 跟浏览器弹窗走，或 `git config --global credential.helper manager` |

---

## 做完之后

下一课是 **Python 语法骨架第 2 部分**：函数、文件读写、`try/except`、`import` 拆模块。
再往后（约第 7 周）就是重头戏：**用 PyAEDT 接管 Maxwell**，把"改参数 → 跑求解 → 收结果"变成一条命令。

> 提示：每周日花 15 分钟填 `F:\ITEM\projects\weekly.md`，记录卡在哪。
