#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""A model next to a reference photo, from the photo's angle, for checking its shape and colours.

    python3 kit/models/compare.py ID PHOTO OUT.png [--view=YAW,PITCH] [--fov 30] [--ortho] [--size 520]
                                  [--crop X0,Y0,X1,Y1] [--all]

Writes three panels: the photo, the model shaded from --view, and the photo with the model's
outline over it (red), scaled to the object in the photo. The object is found as everything
that differs from the photo's border colour, so it works best on product photos with a plain
background. Only the largest object counts (a controller beside the console is left out):
--all keeps every object, --crop keeps the part of the photo given as fractions of its width
and height (0,0,0.6,1 = the left 60%). A yaw > 0 looks from the front right, < 0 from the front left (write --view=-35,25:
with a space, argparse takes the minus for an option); pitch > 0 from above.
Turn the view until the outlines agree, then compare proportions, features and colours.
"""
import argparse
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

KIT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KIT))
import render3d  # noqa: E402


def object_mask(photo):
    """Pixels that differ from the background (the median colour of the border)."""
    a = np.asarray(photo.convert("RGB"), dtype=np.int32)
    border = np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]])
    bg = np.median(border, axis=0)
    diff = np.abs(a - bg).sum(axis=2)
    m = Image.fromarray(((diff > 40) * 255).astype(np.uint8))
    return np.asarray(m.filter(ImageFilter.MedianFilter(5))) > 0


def largest(mask, step=3):
    """The biggest connected object of [mask] (found on every [step]th pixel)."""
    small = mask[::step, ::step]
    H, W = small.shape
    lab = np.zeros((H, W), np.int32)
    best, n = (0, 0), 0
    for y in range(H):
        for x in range(W):
            if not small[y, x] or lab[y, x]:
                continue
            n += 1
            lab[y, x] = n
            stack, cnt = [(y, x)], 0
            while stack:
                cy, cx = stack.pop()
                cnt += 1
                for ny, nx in ((cy + 1, cx), (cy - 1, cx), (cy, cx + 1), (cy, cx - 1)):
                    if 0 <= ny < H and 0 <= nx < W and small[ny, nx] and not lab[ny, nx]:
                        lab[ny, nx] = n
                        stack.append((ny, nx))
            if cnt > best[0]:
                best = (cnt, n)
    keep = np.repeat(np.repeat(lab == best[1], step, 0), step, 1)[:mask.shape[0], :mask.shape[1]]
    keep = np.asarray(Image.fromarray((keep * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(2 * step + 1))) > 0
    return mask & keep


def bbox(mask):
    ys, xs = np.nonzero(mask)
    if not len(xs):
        return None
    return xs.min(), ys.min(), xs.max() + 1, ys.max() + 1


def outline(mask, width=2):
    m = Image.fromarray((mask * 255).astype(np.uint8))
    grown = np.asarray(m.filter(ImageFilter.MaxFilter(2 * width + 1))) > 0
    return grown & ~mask


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("id")
    ap.add_argument("photo")
    ap.add_argument("out")
    ap.add_argument("--view", default="-35,25")
    ap.add_argument("--fov", type=float, default=None)
    ap.add_argument("--ortho", action="store_true", help="orthographic, as the flat icons")
    ap.add_argument("--size", type=int, default=520)
    ap.add_argument("--crop")
    ap.add_argument("--all", action="store_true")
    a = ap.parse_args()
    view = tuple(float(v) for v in a.view.split(","))
    S = a.size

    photo = Image.open(a.photo).convert("RGB")
    photo.thumbnail((S, S))
    pm = object_mask(photo)
    if a.crop:
        x0, y0, x1, y1 = (float(v) for v in a.crop.split(","))
        keep = np.zeros_like(pm)
        keep[int(y0 * pm.shape[0]):int(y1 * pm.shape[0]), int(x0 * pm.shape[1]):int(x1 * pm.shape[1])] = True
        pm &= keep
    if not a.all:
        pm = largest(pm)
    pb = bbox(pm)

    gb = render3d.gbuffer(a.id, S, S, flat=a.ortho, view=view, fov=a.fov, pad=4)
    model = render3d.shaded(gb)
    mm = np.asarray(model)[..., 3] > 127
    mb = bbox(mm)

    over = photo.copy()
    if pb and mb:
        crop = Image.fromarray((mm * 255).astype(np.uint8)).crop(mb)
        pw, ph = pb[2] - pb[0], pb[3] - pb[1]
        s = min(pw / crop.width, ph / crop.height)
        crop = crop.resize((max(1, round(crop.width * s)), max(1, round(crop.height * s))))
        layer = np.zeros(pm.shape, dtype=bool)
        x0 = pb[0] + (pw - crop.width) // 2
        y0 = pb[1] + (ph - crop.height) // 2
        cm = np.asarray(crop) > 127
        h, w = cm.shape
        y1, x1 = min(y0 + h, layer.shape[0]), min(x0 + w, layer.shape[1])
        layer[y0:y1, x0:x1] = cm[: y1 - y0, : x1 - x0]
        ov = np.asarray(over).copy()
        ov[outline(layer)] = (255, 30, 30)
        ov[outline(pm, 1)] = (30, 160, 255)
        over = Image.fromarray(ov)
        ratio_photo, ratio_model = pw / ph, (mb[2] - mb[0]) / (mb[3] - mb[1])
        note = f"w:h photo {ratio_photo:.2f}  model {ratio_model:.2f}"
    else:
        note = "no object found in the photo" if not pb else "empty render"

    W = S * 3 + 40
    out = Image.new("RGB", (W, S + 30), (236, 236, 240))
    out.paste(photo, ((S - photo.width) // 2, (S - photo.height) // 2))
    bgm = Image.new("RGB", (S, S), (236, 236, 240))
    bgm.paste(model, (0, 0), model)
    out.paste(bgm, (S + 20, 0))
    out.paste(over, (2 * S + 40 + (S - over.width) // 2, (S - over.height) // 2))
    d = ImageDraw.Draw(out)
    d.text((6, S + 8), f"{Path(a.photo).name}", fill=(40, 40, 40))
    d.text((S + 26, S + 8), f"{a.id} view {view[0]:g},{view[1]:g}{' ortho' if a.ortho else ''}", fill=(40, 40, 40))
    d.text((2 * S + 46, S + 8), f"red: model, blue: photo   {note}", fill=(40, 40, 40))
    out.save(a.out)
    print(a.out, note)


if __name__ == "__main__":
    main()
