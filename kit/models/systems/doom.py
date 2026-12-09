# SPDX-License-Identifier: GPL-3.0-or-later
"""Doom (id Software's engine, PrBoom): a chunky toy skull, low-poly.

Doom has no hardware; the object standing for it is the skull its line-art icon draws,
made solid, about 13.4 x 14.8 x 15.7 cm. What makes it read as a skull, and as Doom's:
  * the round cranium running flush into a flat face whose cheeks slope in to a
    narrower jaw, as in the icon's outline, its edge rounding over and tapering back
    into the skull, with no step where face and head meet
  * two big round eye sockets, deep and dark, each with a small red glow in it
  * the upside-down V of the nose hole, and the mouth: a dark slot with three upper
    and three lower teeth
  * old-bone colours: warm ivory, the teeth a shade lighter
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import Mat, Model  # noqa: E402
from _engines_b import arc, ccw, holed, loft, walls  # noqa: E402

SUBJECT = "Doom: a toy skull with red-glowing eye sockets (stands for the engine)"
REFS = ["kit/system_glyphs.py: doom (skull)"]
VIEW = (24, 12)
FLAT = (0, 0)

BONE = Mat('shell', (222, 210, 180))
TOOTH = Mat('shell2', (238, 232, 212))
SOCKET = Mat('hole', (58, 42, 34))
DEEP = Mat('hole', (24, 16, 14))
GLOW = Mat('light', (236, 52, 24))

S = 0.2                     # cm per icon unit


def g(x, y):
    """An icon point (x right, y down, bottom of the jaw at y = 32) in cm."""
    return (x * S, (32 - y) * S)


m = Model('doom')

ZF = 6.5                    # front of the face
ZS = 3.0                    # back of the face's tapered sides, where the head takes over
TAPER = 0.85                # the face's outline there, relative to its front

# ---------------------------------------------------------------- head
# horizontal sections, elliptical round the back: below the brow they carry on from the
# face's tapered sides (the cheekbones rounding back into the skull) behind its front;
# from the brow up the forehead starts flush with the face and rounds back into the cranium
CY, RY, ZM, RB = 8.4, 6.4, -1.6, 7.6
BROW = 10.2                 # top of the face

# the face's half width (cm) at a height (cm), from its outline below
FACE_W = [(0.0, 4.6), (2.6, 4.92), (4.0, 5.6), (6.0, 6.52), (7.2, 6.72),
          (8.8, 6.64), (BROW, 6.3)]


def face_w(y):
    for (y0, w0), (y1, w1) in zip(FACE_W, FACE_W[1:]):
        if y <= y1:
            return w0 + (w1 - w0) * max(0.0, y - y0) / (y1 - y0)
    return FACE_W[-1][1]


def back_w(y):
    """The half width of the face's back outline: the front one shrunk by TAPER about the
    middle of its top edge, so every side of the taper is flat."""
    return TAPER * face_w(BROW + (y - BROW) / TAPER)


YB = BROW * (1 - TAPER)     # bottom of the face's back outline
C1 = math.cos(math.pi / 12)  # the front arc's outer points land on the face's corners

# the face's edge rounds over (radius R, in steps of 22.5 degrees) before its sides taper
# back into the head
R = 0.45
ROLL = [math.radians(a) for a in (0, 22.5, 45, 67.5, 90)]


def roll(t):
    """(how far the face's sides are pulled in, z) at angle t round its edge."""
    return R * (1 - math.sin(t)), ZF - R + R * math.cos(t)


def back(pts, y, wt, z2, zb):
    for i in range(13):
        t = math.pi * i / 12
        pts.append((-wt * math.cos(t), y, z2 - (z2 - zb) * math.sin(t)))
    return pts


def section(y):
    """The head's section at [y] below the brow: the face's tapered back at the front, hidden
    behind the face, straight sides back to z2, then an ellipse round the back to zb."""
    q = max(0.0, 1 - ((y - CY) / RY) ** 2)
    wt = back_w(y)
    pts = [(wt, y, ZS)]
    for i in range(1, 12):
        c_ = math.cos(math.pi * i / 12)
        pts.append((wt * math.copysign((abs(c_) / C1) ** 0.42, c_), y, ZS))
    pts.append((-wt, y, ZS))
    z2 = ZM + (ZS - 0.05 - ZM) * max(0.0, 1 - (y - YB) / (CY - RY))
    return back(pts, y, wt, z2, z2 - max(RB * math.sqrt(q), 0.3))


def cranium(y):
    """The section at [y] from the brow up: at the brow the face's top edge and its roll back
    into the head; higher, that scaled down about the head's middle, so the cranium rounds
    off with every facet flat."""
    k = math.sqrt(max(0.0, 1 - ((y - BROW) / (CY + RY - BROW)) ** 2))
    wf, wt = face_w(BROW), back_w(BROW)
    side = [(wf - d, z) for d, z in (roll(t) for t in ROLL)] + [(wt, ZS)]
    pts = side[::-1]
    for i in range(2, 11):
        c_ = math.cos(math.pi * i / 12)
        pts.append(((wf - R) * math.copysign((abs(c_) / C1) ** 0.42, c_), ZF))
    pts += [(-x, z) for x, z in side]
    z2 = ZM + (ZS - 0.05 - ZM) * max(0.0, 1 - (BROW - YB) / (CY - RY))
    out = back([(x, y, z) for x, z in pts], y, wt, z2, z2 - RB * math.sqrt(1 - ((BROW - CY) / RY) ** 2))
    return [(x * k, y, ZM + (z - ZM) * k) for x, _, z in out]


# ---------------------------------------------------------------- face
# the cranium's sides down to the cheekbones, the cheeks sloping in to the jaw; behind its
# front the sides taper back into the head
face = [g(31.5, -19), g(-31.5, -19)]
face += [g(-33.2, -12), g(-33.6, -4), g(-32.6, 2), g(-28, 12), g(-24.6, 19), g(-23, 32)]
face += [g(23, 32), g(24.6, 19), g(28, 12), g(32.6, 2), g(33.6, -4), g(33.2, -12)]
face = ccw(face)


def pulled(d):
    """The face's outline with its sides pulled in by d."""
    return [(x - math.copysign(d, x), y) for x, y in face]


eyes = [ccw(arc(*g(sx * 15, -5), 9.4 * S, 0, 360, 18)[:-1]) for sx in (-1, 1)]
nose = ccw([g(-4.6, 16.0), g(4.6, 16.0), g(0.8, 6.0), g(-0.8, 6.0)])
mouth = ccw([g(-14, 21), g(14, 21), g(14, 28), g(-14, 28)])
holes = [e for e in eyes] + [nose, mouth]

# ---------------------------------------------------------------- head, cranium
ys = [BROW + (y - BROW) * TAPER for y in (0.0, 0.7, 1.4, 2.0, 2.6, 3.3, 4.0, 5.0, 6.0, 7.2, 8.0, 8.8, 9.6, 10.2)]
loft(m, [section(y) for y in ys], BONE, cap0=BONE)
# the cranium sits on the head and the face's top; its first section is the brow, the next
# high enough that its facets turn clearly off the face's (nearly parallel ones draw a seam)
cys = [BROW + (CY + RY - BROW) * math.sin(math.radians(a)) for a in [0, 7] + list(range(15, 90, 10))]
rings = [cranium(y) for y in cys]
loft(m, rings, BONE)
# the crown closes on a point, so the cranium has no flat lid
top = (0.0, CY + RY, ZM)
last = rings[-1]
for i in range(len(last)):
    a, b = last[i], last[(i + 1) % len(last)]
    u = [a[k] - top[k] for k in range(3)]
    v = [b[k] - top[k] for k in range(3)]
    n = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
    if n[1] < 0:
        n = tuple(-c for c in n)
    m.polygon([top, a, b], BONE, normal=n)

# ---------------------------------------------------------------- face
holed(m, pulled(R), holes, lambda u, v: (u, v, ZF), (0, 0, 1), BONE)
loft(m, [[(x, y, z) for x, y in pulled(d)] for d, z in (roll(t) for t in ROLL)]
     + [[(x * TAPER, BROW + (y - BROW) * TAPER, ZS) for x, y in face]], BONE)


def recess(pts, depth, wall, floor):
    walls(m, ccw(pts), lambda u, v: (u, v, ZF), lambda u, v: (u, v, ZF - depth), wall, inward=True)
    m.polygon([(x, y, ZF - depth) for x, y in pts], floor, normal=(0, 0, 1))


for e in eyes:
    recess(e, 1.6, SOCKET, DEEP)
recess(nose, 1.0, SOCKET, DEEP)
recess(mouth, 1.2, SOCKET, DEEP)

# the glow at the back of each socket
for sx in (-1, 1):
    cx, cy = g(sx * 15, -4)
    m.decal_xy(arc(cx, cy, 2.6 * S, 0, 360, 10)[:-1], ZF - 1.6, GLOW, lift=0.03)

# teeth: three upper, three lower, a dark gap between the rows
for row, (y0, y1) in enumerate(((21.0, 24.4), (25.4, 28.0))):
    for k in range(3):
        x0 = -14 + k * 28 / 3.0
        a, b = g(x0 + 0.7, y1), g(x0 + 28 / 3.0 - 0.7, y0)
        m.box(a[0], a[1], ZF - 1.2, b[0], b[1], ZF - 0.15, TOOTH, faces={'back': None})
