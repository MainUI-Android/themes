# SPDX-License-Identifier: GPL-3.0-or-later
"""Wolfenstein 3D (ECWolf): a block of stone-walled corridor with a steel door, low-poly.

Wolfenstein 3D has no hardware; the object standing for it is the first-person corridor
its line-art icon draws, built as a toy diorama about 18.4 x 15.2 x 14 cm. What makes it
read as that corridor:
  * a square block of blue-grey stone, open at the front, its tunnel narrowing to the
    back like a stage set in forced perspective, so even a straight-on view shows the
    walls running away to a small far end, as the icon does
  * blue-grey stone blocks laid in courses on both walls and round the outside, dark
    mortar between them; a dark ceiling and a grey floor
  * the steel door at the end of the corridor, teal-grey, in a dark frame with its
    handle notch
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import Mat, Model  # noqa: E402
from _engines_b import _newell, patch, stones  # noqa: E402

SUBJECT = "Wolfenstein 3D: a stone-walled corridor block with a steel door (stands for the engine)"
REFS = ["kit/system_glyphs.py: wolf (first-person corridor)"]
VIEW = (12, 6)
FLAT = (0, 0)

STONE = Mat('shell', (96, 108, 160))
MORTAR = Mat('trim', (50, 56, 92))
CEIL = Mat('shell2', (70, 70, 74))
FLOOR = Mat('shell2', (96, 96, 94))
DOOR = Mat('metal', (104, 160, 168))
FRAME = Mat('trim', (40, 60, 66))
NOTCH = Mat('hole', (28, 36, 40))

S = 0.2
W, H, D = 92 * S / 2, 76 * S, 14.0      # half width, height, depth
ZF, ZB = D / 2, -D / 2
YC = H / 2
F = 0.9                                 # frame round the front opening
DW, DH = 14 * S, 15 * S                 # half size of the far end
ZE = ZB + 1.0                           # depth of the far end

m = Model('wolf')

# the four corners of the opening at the front and at the far end
fo = [(-W + F, F), (W - F, F), (W - F, H - F), (-W + F, H - F)]
fe = [(-DW, YC - DH), (DW, YC - DH), (DW, YC + DH), (-DW, YC + DH)]


def P(p, z):
    return (p[0], p[1], z)


# ---------------------------------------------------------------- outside (mortar under stones)
m.box(-W, 0, ZB, W, H, ZF, MORTAR, faces={'front': None})
# front frame round the opening
for a, b in ((0, 1), (1, 2), (2, 3), (3, 0)):
    oa = [(-W, 0), (W, 0), (W, H), (-W, H)][a]
    ob = [(-W, 0), (W, 0), (W, H), (-W, H)][b]
    m.polygon([P(oa, ZF), P(ob, ZF), P(fo[b], ZF), P(fo[a], ZF)], MORTAR, normal=(0, 0, 1))

# stones on the outside: left, right, top, back, and the front frame
stones(m, ((-W, 0, ZB), (-W, 0, ZF), (-W, H, ZF), (-W, H, ZB)), 6, 3.2, STONE, gap=0.09, seed=3, normal=(-1, 0, 0))
stones(m, ((W, 0, ZF), (W, 0, ZB), (W, H, ZB), (W, H, ZF)), 6, 3.2, STONE, gap=0.09, seed=7, normal=(1, 0, 0))
stones(m, ((-W, H, ZF), (W, H, ZF), (W, H, ZB), (-W, H, ZB)), 5, 4.0, STONE, gap=0.09, seed=11, normal=(0, 1, 0))
stones(m, ((W, 0, ZB), (-W, 0, ZB), (-W, H, ZB), (W, H, ZB)), 6, 4.0, STONE, gap=0.09, seed=5, normal=(0, 0, -1))
for (x0, y0, x1, y1) in ((-W, 0, W, F), (-W, H - F, W, H), (-W, F, -W + F, H - F), (W - F, F, W, H - F)):
    g = 0.08
    if x1 - x0 > y1 - y0:
        n = 6
        for k in range(n):
            xa = x0 + (x1 - x0) * k / n
            xb = x0 + (x1 - x0) * (k + 1) / n
            m.decal_xy([(xa + g, y0 + g), (xb - g, y0 + g), (xb - g, y1 - g), (xa + g, y1 - g)], ZF, STONE, lift=0.03)
    else:
        n = 6
        for k in range(n):
            ya = y0 + (y1 - y0) * k / n
            yb = y0 + (y1 - y0) * (k + 1) / n
            m.decal_xy([(x0 + g, ya + g), (x1 - g, ya + g), (x1 - g, yb - g), (x0 + g, yb - g)], ZF, STONE, lift=0.03)

# ---------------------------------------------------------------- the tunnel
left = (P(fo[3], ZF), P(fe[3], ZE), P(fe[0], ZE), P(fo[0], ZF))
right = (P(fo[1], ZF), P(fe[1], ZE), P(fe[2], ZE), P(fo[2], ZF))
ceil = (P(fo[2], ZF), P(fe[2], ZE), P(fe[3], ZE), P(fo[3], ZF))
floor = (P(fo[0], ZF), P(fe[0], ZE), P(fe[1], ZE), P(fo[1], ZF))


def inward(c):
    """The normal of a tunnel face c, pointing into the tunnel."""
    n = _newell(list(c))
    cx = sum(p[0] for p in c) / 4
    cy = sum(p[1] for p in c) / 4
    if n[0] * (0 - cx) + n[1] * (YC - cy) < 0:
        n = tuple(-v for v in n)
    return n


for c, col in ((left, MORTAR), (right, MORTAR), (ceil, CEIL), (floor, FLOOR)):
    m.polygon(list(c), col, normal=inward(c))
# wall stones: courses run along the corridor (u: front to back, v across the wall)
lw = ((fo[0][0], fo[0][1], ZF), (fe[0][0], fe[0][1], ZE), (fe[3][0], fe[3][1], ZE), (fo[3][0], fo[3][1], ZF))
rw = ((fo[2][0], fo[2][1], ZF), (fe[2][0], fe[2][1], ZE), (fe[1][0], fe[1][1], ZE), (fo[1][0], fo[1][1], ZF))
stones(m, lw, 5, 2.6, STONE, gap=0.06, seed=17, normal=inward(lw))
stones(m, rw, 5, 2.6, STONE, gap=0.06, seed=23, normal=inward(rw))

# ---------------------------------------------------------------- the door at the far end
m.polygon([P(p, ZE) for p in fe], FRAME, normal=(0, 0, 1))
dz = ZE + 0.02
door = ((-DW + 0.35, YC - DH, dz), (DW - 0.35, YC - DH, dz), (DW - 0.35, YC + DH - 0.35, dz),
        (-DW + 0.35, YC + DH - 0.35, dz))
m.polygon(list(door), DOOR, normal=(0, 0, 1))
# the handle notch on the right, a seam down the middle
patch(m, door, 0.80, 0.42, 0.9, 0.58, NOTCH, lift=0.02, normal=(0, 0, 1))
