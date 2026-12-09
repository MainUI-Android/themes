#!/usr/bin/env python3
"""Every system model as stand-alone icons, for use outside the themes.

    python3 kit/icon_packs.py OUT [ID ...] [--size 256] [--zip FILE] [--sheets DIR]

Writes square, transparent PNGs of each system (every model in kit/models by default):
  OUT/3d/<id>.png     shaded full colour, from the front right
  OUT/flat/<id>.png   flat full colour with an ink outline (the model's flat view)
  OUT/mono/<id>.png   one colour, white, details cut out: tint it to any colour
  OUT/lines/<id>.png  a white line drawing
--zip FILE      also packs OUT into FILE (fixed dates and order: the same icons give the same zip)
--sheets DIR    contact sheets of each style: DIR/icons-<style>.png (the README's pictures)
"""
import argparse
import sys
import zipfile
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import models  # noqa: E402
import render3d  # noqa: E402

STYLES = ("3d", "flat", "mono", "lines")
WHITE = (255, 255, 255)


def draw(sid, style, size):
    pad = size * 0.06
    if style == "3d":
        return render3d.shaded(render3d.gbuffer(sid, size, size, pad=pad))
    gb = render3d.gbuffer(sid, size, size, flat=True, pad=pad)
    if style == "flat":
        return render3d.flat(gb, ink_w=size / 100, inner_w=size / 170)
    if style == "mono":
        return render3d.mono(gb, WHITE, gap=size / 120)
    return render3d.lines(gb, WHITE, width=size / 46, inner_w=size / 130)


def square(pic, size):
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    out.alpha_composite(pic, ((size - pic.width) // 2, (size - pic.height) // 2))
    return out


def sheet(out, style, ids, path, cell=96, cols=16):
    rows = (len(ids) + cols - 1) // cols
    bg = (238, 238, 242) if style in ("3d", "flat") else (34, 38, 50)
    im = Image.new("RGB", (cols * cell, rows * (cell + 14)), bg)
    d = ImageDraw.Draw(im)
    ink = (60, 60, 70) if style in ("3d", "flat") else (170, 176, 196)
    for i, sid in enumerate(ids):
        x, y = (i % cols) * cell, (i // cols) * (cell + 14)
        pic = Image.open(out / style / f"{sid}.png").resize((cell - 8, cell - 8), Image.LANCZOS)
        im.paste(pic, (x + 4, y + 4), pic)
        d.text((x + cell // 2, y + cell + 6), sid, fill=ink, anchor="mm")
    im.save(path, optimize=True)


def write_zip(out, path):
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for f in sorted(p for st in STYLES for p in (out / st).glob("*.png")):
            info = zipfile.ZipInfo(f"system-icons/{f.relative_to(out).as_posix()}", (1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            z.writestr(info, f.read_bytes())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("ids", nargs="*")
    ap.add_argument("--size", type=int, default=256)
    ap.add_argument("--zip")
    ap.add_argument("--sheets")
    a = ap.parse_args()
    out = Path(a.out)
    ids = a.ids or models.ids()
    for st in STYLES:
        (out / st).mkdir(parents=True, exist_ok=True)
    for sid in ids:
        for st in STYLES:
            square(draw(sid, st, a.size), a.size).save(out / st / f"{sid}.png", optimize=True)
    print(f"{out}: {len(ids)} systems x {len(STYLES)} styles at {a.size} px")
    if a.sheets:
        Path(a.sheets).mkdir(parents=True, exist_ok=True)
        for st in STYLES:
            sheet(out, st, ids, Path(a.sheets) / f"icons-{st}.png")
    if a.zip:
        Path(a.zip).parent.mkdir(parents=True, exist_ok=True)
        write_zip(out, a.zip)
        print(f"{a.zip}: {Path(a.zip).stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
