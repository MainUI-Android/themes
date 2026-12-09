#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Contact sheets of the system models, for checking them.

    python3 kit/models/sheet.py OUT.png [ID ...] [--style shaded|flat|mono|lines|roles|all]
                                [--size 200] [--cols 8] [--view YAW,PITCH] [--bg 40,44,56]

--style all     every style of each model side by side (one row per model)
--style roles   flat view, each role in its own colour (shell grey, screen cyan, button blue...)
Prints each model's triangle count and any problem models.check() finds.
"""
import argparse
import sys
import time
from pathlib import Path

from PIL import Image, ImageDraw

KIT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KIT))
import models  # noqa: E402
import render3d  # noqa: E402

ROLE_COLORS = {"shell": (170, 170, 176), "shell2": (110, 110, 120), "trim": (60, 60, 70), "screen": (60, 220, 230),
               "button": (60, 110, 240), "accent": (240, 150, 40), "hole": (20, 20, 24), "light": (250, 250, 60),
               "metal": (210, 210, 230), "label": (230, 80, 200), "wood": (150, 90, 40)}


def tile(sid, style, size, view):
    w, h = size, int(size * 0.86)
    if style == "roles":
        gb = render3d.gbuffer(sid, w, h, flat=True)
        return render3d.flat(gb, colors=ROLE_COLORS)
    if style == "shaded":
        return render3d.shaded(render3d.gbuffer(sid, w, h, view=view))
    gb = render3d.gbuffer(sid, w, h, flat=True, view=view)
    if style == "flat":
        return render3d.flat(gb)
    if style == "mono":
        return render3d.mono(gb, (235, 235, 240))
    return render3d.lines(gb, (235, 235, 240), width=size / 46, inner_w=size / 130)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("ids", nargs="*")
    ap.add_argument("--style", default="shaded")
    ap.add_argument("--size", type=int, default=200)
    ap.add_argument("--cols", type=int, default=8)
    ap.add_argument("--view")
    ap.add_argument("--bg", default="40,44,56")
    a = ap.parse_args()
    ids = a.ids or models.ids()
    view = tuple(float(v) for v in a.view.split(",")) if a.view else None
    bg = tuple(int(v) for v in a.bg.split(","))
    styles = ["shaded", "flat", "mono", "lines", "roles"] if a.style == "all" else [a.style]
    cols = len(styles) if a.style == "all" else a.cols
    cells = [(sid, st) for sid in ids for st in styles]
    tw, th = a.size, int(a.size * 0.86) + 16
    rows = (len(cells) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tw, rows * th), bg)
    d = ImageDraw.Draw(sheet)
    t0 = time.time()
    for i, (sid, st) in enumerate(cells):
        x, y = (i % cols) * tw, (i // cols) * th
        try:
            im = tile(sid, st, a.size, view)
            sheet.paste(im, (x, y), im)
            label = sid if a.style != "all" else f"{sid} {st}"
            if st == styles[0]:
                label += f"  {len(models.load(sid).tris)}t"
        except Exception as e:  # noqa: BLE001  a broken model shouldn't stop the sheet
            label = f"{sid}: {type(e).__name__}"
            print(sid, "FAILED:", repr(e))
        d.text((x + 4, y + th - 14), label, fill=(220, 220, 150))
    sheet.save(a.out)
    print(f"{a.out}: {len(cells)} tiles in {time.time() - t0:.1f}s")
    for sid in ids:
        try:
            p = models.check(sid)
        except Exception as e:  # noqa: BLE001
            p = [repr(e)]
        if p:
            print(sid, "PROBLEMS:", "; ".join(p))


if __name__ == "__main__":
    main()
