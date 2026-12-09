#!/usr/bin/env python3
"""A theme's system icons as MainUI's Games grid shows them, for checking a set at a glance.

    python3 kit/icon_sheet.py THEME OUT.png [ID ...] [--cols 10] [--scale 1]

THEME is a module in kit/themes/ (or "mainui" for MainUI's default theme). Each system is
drawn on the theme's grid cell (bg-game-item-n) with its icon fitted as MainUI fits it, and
every other row on the focused cell (bg-game-item-f, with icons/sel/ when the theme has it).
"""
import argparse
import importlib
import sys
import time
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import theme_kit  # noqa: E402


def fit(dst, im, x, y, w, h):
    s = min(w / im.width, h / im.height)
    im = im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.LANCZOS)
    dst.alpha_composite(im, (int(x + (w - im.width) / 2), int(y + (h - im.height) / 2)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("theme")
    ap.add_argument("out")
    ap.add_argument("ids", nargs="*")
    ap.add_argument("--cols", type=int, default=10)
    ap.add_argument("--scale", type=float, default=1.0)
    a = ap.parse_args()
    if a.theme == "mainui":
        import make_mainui_theme as mm
        icon = mm.system_icon
        cell_n = cell_f = None
        bg = mm.background().convert("RGBA")
        sel_icons = True
    else:
        st = importlib.import_module(f"themes.{a.theme}").Theme()
        icon = st.system_icon
        cell_n, cell_f = st.card(155, 170, False), st.card(155, 170, True)
        bg = st.background().convert("RGBA")
        sel_icons = st.sel_icons
    ids = a.ids or theme_kit.system_ids()
    cols = a.cols
    rows = (len(ids) + cols - 1) // cols
    W, H = cols * 155, rows * 170
    sheet = bg.resize((640, 480)).resize((W, H)) if bg else Image.new("RGBA", (W, H), (40, 40, 40, 255))
    d = ImageDraw.Draw(sheet)
    t0 = time.time()
    for i, sid in enumerate(ids):
        x, y = (i % cols) * 155, (i // cols) * 170
        focused = (i // cols) % 2 == 1
        cell = cell_f if focused else cell_n
        if cell is not None:
            sheet.alpha_composite(cell.resize((155, 170)), (x, y))
        fit(sheet, icon(sid, focused and sel_icons), x + 10, y + 8, 135, 124)
        d.text((x + 6, y + 154), sid, fill=(255, 255, 0, 255))
    if a.scale != 1:
        sheet = sheet.resize((int(W * a.scale), int(H * a.scale)), Image.LANCZOS)
    sheet.convert("RGB").save(a.out)
    print(f"{a.out}: {len(ids)} icons in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
