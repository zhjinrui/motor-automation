"""安装字体（当前用户级，不需要管理员）。

用法：
    python scripts\\install_fonts.py F:\\ITEM\\tools\\fonts\\SarasaMonoSC-TTF-1.0.44.7z

做的事：
    1. 如果是 .7z/.zip，先解压到临时目录
    2. 逐个子目录下的 .ttf/.otf，读取字体名表得到 real 字体全名
    3. 复制到 %LOCALAPPDATA%\\Microsoft\\Windows\\Fonts
    4. 在 HKCU 的 Fonts 注册表键下登记
    5. 调用 AddFontResourceEx + 广播 WM_FONTCHANGE，让新字体立刻可用
"""
from __future__ import annotations

import ctypes
import os
import shutil
import sys
import tempfile
import winreg
from pathlib import Path

from fontTools.ttLib import TTFont

KEY_PATH = r"Software\Microsoft\Windows NT\CurrentVersion\Fonts"
FONT_EXT = {".ttf", ".otf", ".ttc"}


def extract(archive: Path) -> Path:
    """解压 7z/zip 到临时目录，返回解压目录。"""
    tmp = Path(tempfile.mkdtemp(prefix="fonts_"))
    suffix = archive.suffix.lower()
    if suffix == ".7z":
        import py7zr

        with py7zr.SevenZipFile(archive, mode="r") as z:
            z.extractall(tmp)
    elif suffix == ".zip":
        import zipfile

        with zipfile.ZipFile(archive) as z:
            z.extractall(tmp)
    else:
        raise SystemExit(f"不认识的压缩格式: {archive}")
    return tmp


def font_names(ttf: Path) -> tuple[str, str]:
    """读字体名表：返回 (family, full_name)。"""
    font = TTFont(str(ttf), fontNumber=0, lazy=True)
    family = full = None
    for rec in font["name"].names:
        # platformID 3 = Windows, langID 0x409 = 英文
        if rec.nameID == 1 and rec.platformID == 3 and rec.langID == 0x409:
            family = rec.toUnicode()
        if rec.nameID == 4 and rec.platformID == 3 and rec.langID == 0x409:
            full = rec.toUnicode()
    # 有些字体没有英文名，退回到第一个同 nameID 的
    if full is None:
        for rec in font["name"].names:
            if rec.nameID == 4:
                full = rec.toUnicode()
                break
    if family is None:
        family = (full or ttf.stem).split(" ")[0]
    font.close()
    return (family or ttf.stem), (full or ttf.stem)


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 1

    src = Path(sys.argv[1])
    if src.suffix.lower() in {".7z", ".zip"}:
        print(f"解压 {src.name} ...")
        root = extract(src)
    else:
        root = src

    dst_dir = Path(os.environ["LOCALAPPDATA"]) / "Microsoft" / "Windows" / "Fonts"
    dst_dir.mkdir(parents=True, exist_ok=True)

    fonts = [p for p in root.rglob("*") if p.suffix.lower() in FONT_EXT and p.is_file()]
    if not fonts:
        print("没有找到字体文件")
        return 2
    print(f"找到 {len(fonts)} 个字体文件")

    key = winreg.CreateKey(winreg.HKEY_CURRENT_USER, KEY_PATH)
    added = 0
    for f in sorted(fonts):
        try:
            family, full = font_names(f)
        except Exception as exc:  # noqa: BLE001
            print(f"  跳过 {f.name}: 读名表失败 {exc}")
            continue
        target = dst_dir / f.name
        shutil.copy2(f, target)
        reg_name = f"{full} (TrueType)"
        try:
            winreg.SetValueEx(key, reg_name, 0, winreg.REG_SZ, str(target))
        except OSError as exc:
            print(f"  写注册表失败 {f.name}: {exc}")
            continue
        # 让字体在当前会话立即生效（重启后由注册表加载）
        ctypes.windll.gdi32.AddFontResourceExW(str(target), 0, 0)
        added += 1
        print(f"  已安装: {full}  <- {f.name}")

    # 广播 WM_FONTCHANGE，通知所有窗口字体列表变了
    HWND_BROADCAST = 0xFFFF
    WM_FONTCHANGE = 0x001D
    SMTO_ABORTIFHUNG = 0x0002
    ctypes.windll.user32.SendMessageTimeoutW(
        HWND_BROADCAST, WM_FONTCHANGE, 0, 0, SMTO_ABORTIFHUNG, 1000, None
    )

    winreg.CloseKey(key)
    print(f"\n完成：安装 {added} 个字体。")
    print("提示：PyCharm 需要重启（或重新打开设置里的字体下拉框）才能看到新字体。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
