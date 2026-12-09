# SPDX-License-Identifier: GPL-3.0-or-later
"""Cave Story (NXEngine): a rocky cave mouth with stalactites and a small explorer, low-poly.

Cave Story has no hardware; the object standing for it is the cave mouth its line-art icon
draws, made a toy hill about 20 x 14.7 x 11.3 cm. What makes it read as that cave:
  * the faceted brown rock mound with the icon's outline: steep shoulders, a peaked top
    and a wide flat foot, grass on its crown
  * the big arched mouth, dark inside, with four pale stalactites hanging from its roof
  * a small explorer in a red cap standing in the mouth, as in the icon
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import Mat, Model  # noqa: E402
from _engines_b import band, ccw, cone_down, ellipsoid, loft, walls  # noqa: E402

SUBJECT = "Cave Story: a rocky cave mouth with stalactites and a small explorer (stands for the engine)"
REFS = ["kit/system_glyphs.py: cavestory (cave mouth with stalactites)"]
VIEW = (22, 14)
FLAT = (0, 0)

ROCK = Mat('shell', (136, 106, 80))
PALE = Mat('shell2', (184, 160, 128))
GRASS = Mat('accent', (98, 150, 62))
CAVE = Mat('hole', (40, 30, 26))
DEEP = Mat('hole', (18, 13, 12))
GROUND = Mat('hole', (74, 58, 44))
CAP = Mat('accent', (206, 40, 36))
SKIN = Mat('accent', (240, 196, 150))
SHIRT = Mat('accent', (232, 232, 226))
PANTS = Mat('accent', (56, 64, 104))

S = 0.2
ZF = 4.0                    # the front face
ZT = -1.8                   # the back of the cave


def g(x, y):
    return (x * S, (36 - y) * S)


def jitter(i, k, a):
    """A fixed pseudo-random offset in -a..a for point i of layer k."""
    v = math.sin(i * 12.9898 + k * 78.233) * 43758.5453
    return (v - math.floor(v) - 0.5) * 2 * a


m = Model('cavestory')

# the icon's outline, its long edges split so the rock can be faceted
ICON = [(50, 36), (45, 15), (40, -6), (32, -17), (24, -28), (12, -33), (0, -36), (-12, -33),
        (-24, -28), (-32, -17), (-40, -6), (-45, 15), (-50, 36)]
OUT = []
for i in range(len(ICON) - 1):
    (xa, ya), (xb, yb) = ICON[i], ICON[i + 1]
    OUT += [(xa, ya), ((xa + xb) / 2 + jitter(i, 5, 1.2), (ya + yb) / 2 + jitter(i, 6, 1.2))]
OUT = ccw([g(*p) for p in OUT + [ICON[-1]]])
n = len(OUT)

# ---------------------------------------------------------------- the mound
LAYERS = ((1.0, 1.0, ZF, 0.0), (1.03, 1.02, ZF - 1.4, 0.35), (1.0, 0.99, ZF - 3.6, 0.45),
          (0.88, 0.86, ZF - 6.4, 0.45), (0.62, 0.6, ZF - 8.6, 0.35), (0.3, 0.3, ZF - 9.8, 0.1))


def layer(k):
    sx, sy, z, a = LAYERS[k]
    pts = []
    for i, (x, y) in enumerate(OUT):
        if y < 1e-6:
            pts.append((x * sx + jitter(i, k, a), 0.0, z))
        else:
            pts.append((x * sx + jitter(i, k, a), y * sy + jitter(i + 31, k, a), z + jitter(i + 57, k, a)))
    return pts


def rock(c, nrm):
    if nrm[1] > 0.45 and c[1] > 10.5:
        return GRASS
    return ROCK


rings = [layer(k) for k in range(len(LAYERS))]
loft(m, rings, rock, cap1=ROCK)

# ---------------------------------------------------------------- the mouth
INNER = [(x * 0.72 + jitter(i, 9, 0.12), y * 0.74 + (jitter(i, 8, 0.12) if y > 0 else 0.0)) for i, (x, y) in enumerate(OUT)]
band(m, OUT, INNER, lambda u, v: (u, v, ZF), (0, 0, 1), ROCK)


def inside(nx, ny):
    return GROUND if ny < -0.7 else CAVE


walls(m, ccw(INNER), lambda u, v: (u, v, ZF), lambda u, v: (u * 0.9, v * 0.94, ZT), inside, inward=True)
m.polygon([(x * 0.9, y * 0.94, ZT) for x, y in INNER], DEEP, normal=(0, 0, 1))


def roof(x):
    """The height of the cave's roof at x, just inside the mouth."""
    best = 0.0
    pts = INNER
    for i in range(len(pts)):
        (xa, ya), (xb, yb) = pts[i - 1], pts[i]
        if (xa - x) * (xb - x) <= 0 and xa != xb:
            best = max(best, ya + (yb - ya) * (x - xa) / (xb - xa))
    return best


# stalactites: (icon x, length in icon units, radius cm, depth)
for gx, h, r, z in ((-20, 12, 0.62, ZF - 0.7), (-6, 18, 0.72, ZF - 1.3), (10, 14, 0.66, ZF - 0.9),
                    (22, 10, 0.55, ZF - 0.6), (-12, 7, 0.4, ZF - 2.6), (4, 8, 0.42, ZF - 3.0)):
    x = gx * S
    top = roof(x) * (1 - 0.03 * (ZF - z)) + 0.15
    cone_down(m, x, top, z, r, h * S + 0.4, PALE, seg=6, rot=gx * 7)

# two boulders at the foot of the mound
ellipsoid(m, (-8.4, 0.0, ZF + 0.2), (1.5, 1.1, 1.2), ROCK, seg=7, rings=4, y_min=0.0)
ellipsoid(m, (8.9, 0.0, ZF - 0.6), (1.1, 0.8, 1.0), ROCK, seg=6, rings=4, y_min=0.0)

# ---------------------------------------------------------------- the explorer
EX, EZ = 0.0, ZF - 1.6
m.box(EX - 0.42, 0.0, EZ - 0.26, EX + 0.42, 0.62, EZ + 0.26, PANTS)
m.box(EX - 0.52, 0.62, EZ - 0.3, EX + 0.52, 1.5, EZ + 0.3, SHIRT)
ellipsoid(m, (EX, 2.05, EZ), (0.55, 0.55, 0.52), SKIN, seg=10, rings=6)
ellipsoid(m, (EX, 2.28, EZ - 0.04), (0.6, 0.42, 0.58), CAP, seg=10, rings=6, y_min=2.28)
m.box(EX - 0.5, 2.24, EZ + 0.3, EX + 0.5, 2.34, EZ + 0.86, CAP)
