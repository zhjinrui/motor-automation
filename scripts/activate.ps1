# =============================================================
#  F:\ITEM 工作环境激活脚本
#  用法（每次开新终端）：
#     . F:\ITEM\scripts\activate.ps1
#  需要时先放开策略：
#     Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
# =============================================================

$ErrorActionPreference = 'Stop'

$ItemRoot = 'F:\ITEM'
$Venv     = Join-Path $ItemRoot '.venv'
$CfgPath  = Join-Path $ItemRoot 'config\paths.json'

# ---------- 1. Ansys 环境变量 ----------
# AEDT 2024 R2 (Maxwell) —— 注意必须指向 Win64 这一层，ansysedt.exe 在这里
$env:ANSYSEM_ROOT242 = 'D:\Program Files\AnsysEM\v242\Win64'
# ANSYS 2025 R2 全套
$env:AWP_ROOT252     = 'D:\ANSYS Inc\v252'
$env:ANSYSLMD_LICENSE_FILE = '1055@localhost'
# Motor-CAD
$env:MOTORCAD_ROOT   = 'D:\Ansys_Motor-CAD\2025_1_1'

# ---------- 2. 控制台与 Python 编码（避免中文乱码） ----------
$env:PYTHONUTF8       = '1'
$env:PYTHONIOENCODING = 'utf-8'
# Ansys 包在 3.11 上反复提示升级解释器（SPEC 0000），噪音，屏蔽掉
$env:PYTHONWARNINGS   = 'ignore::FutureWarning'
try { [Console]::OutputEncoding = [System.Text.UTF8Encoding]::new() } catch { }

# ---------- 3. 让脚本能 import config ----------
$env:ITEM_ROOT   = $ItemRoot
$env:ITEM_CONFIG = $CfgPath

# ---------- 4. 关闭 Ansys 遥测/更新检查（减少启动卡顿） ----------
$env:ANSYS_ANALYTICS_OPT_OUT = '1'

# ---------- 5. 激活虚拟环境 ----------
if (-not (Test-Path (Join-Path $Venv 'Scripts\Activate.ps1'))) {
    Write-Host "[错误] 找不到虚拟环境：$Venv" -ForegroundColor Red
    Write-Host "       请重新创建：F:\ITEM\tools\python\python.exe -m venv $Venv" -ForegroundColor Red
    return
}
& (Join-Path $Venv 'Scripts\Activate.ps1')

# ---------- 6. 附加工具进 PATH ----------
$extraPaths = @(
    (Join-Path $ItemRoot 'tools\uv'),
    'D:\Ansys_Motor-CAD\2025_1_1\licensingclient\winx64'   # lmutil，用于查授权
)
foreach ($p in $extraPaths) {
    if (Test-Path $p) { $env:Path = "$p;$env:Path" }
}

Write-Host ""
Write-Host "  ==============================================" -ForegroundColor Cyan
Write-Host "    F:\ITEM  环境已激活" -ForegroundColor Cyan
Write-Host "  ==============================================" -ForegroundColor Cyan
Write-Host "   Python  : $(& python --version 2>&1)" -ForegroundColor Green
Write-Host "   AEDT    : 2024 R2  (Maxwell)" -ForegroundColor Green
Write-Host "   ANSYS   : 2025 R2  (Mechanical / MAPDL / optiSLang)" -ForegroundColor Green
Write-Host "   MotorCAD: 2025.1.1" -ForegroundColor Green
Write-Host "   SolidWks: 2026 SP0" -ForegroundColor Green
Write-Host ""
Write-Host "   自检    : python scripts\check_env.py" -ForegroundColor Yellow
Write-Host "   验证联动: python examples\01_hello_aedt.py --no-launch" -ForegroundColor Yellow
Write-Host "   退出    : deactivate" -ForegroundColor DarkGray
Write-Host ""
