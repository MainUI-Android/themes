# SPDX-License-Identifier: GPL-3.0-or-later
"""Amstrad GX4000 (1990), low-poly.

Real size about 30 x 8 x 20 cm (W x H x D). What makes it read as the GX4000:
  * the low, wide wedge of a case in two greys: a dark body whose wings slope down to
    the left and right from a lighter raised spine, the whole top running down to the
    front
  * the vent slots running down both wings
  * the black cartridge housing on the back of the spine with the slot in its top
  * the round button and the power light at the front of the spine, the two joypad
    ports in the front

The joypads are separate (not modelled). Front faces +Z, origin at the bottom centre.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import Mat, Model  # noqa: E402
from _consoles_80s import Frame, ngon, rect, rounded  # noqa: E402

SUBJECT = "Amstrad GX4000 (1990), grey"
REFS = ["search: Amstrad GX4000 console Evan Amos", "search: Amstrad GX4000"]
VIEW = (26, 28)
FLAT = (0, 45)

BODY = Mat('shell', (70, 72, 78))        # dark grey body and wings
SPINE = Mat('shell2', (150, 152, 158))   # the lighter raised spine
HOUSE = Mat('trim', (34, 34, 38))        # cartridge housing
SEAM = Mat('trim', (30, 30, 34))
VENT = Mat('hole', (16, 16, 18))
SLOT = Mat('hole', (8, 8, 9))
BTN = Mat('button', (104, 106, 112))
LED = Mat('light', (240, 40, 30))
FOOT = Mat('trim', (24, 24, 26))

m = Model('gx4000')

ZB, ZF = -10.0, 10.0
# cross-sections (x, y), counter-clockwise from the front: at the back and at the front
# (each edge parallel to its partner, so every band is flat)
SEC_B = [(-15.0, 0.0), (15.0, 0.0), (15.0, 2.2), (8.2, 6.6), (7.6, 7.6), (-7.6, 7.6), (-8.2, 6.6), (-15.0, 2.2)]
F = 0.85                  # the wings are shorter at the front: the top runs down to it


def _front():
    lip = (14.4, 1.4)
    wing = (lip[0] - 6.8 * F, lip[1] + 4.4 * F)
    step = (wing[0] - 0.6, wing[1] + 1.0)
    return [(-14.4, 0.0), (14.4, 0.0), lip, wing, step, (-step[0], step[1]), (-wing[0], wing[1]), (-lip[0], lip[1])]


SEC_F = _front()
COLS = {0: FOOT, 3: SPINE, 4: SPINE, 5: SPINE}


def pt(e, s, t):
    """A point on the band of outline edge e: s along the edge (0..1), t from the back (0)
    to the front (1)."""
    n = len(SEC_B)
    a = [SEC_B[e][i] + (SEC_B[(e + 1) % n][i] - SEC_B[e][i]) * s for i in (0, 1)]
    b = [SEC_F[e][i] + (SEC_F[(e + 1) % n][i] - SEC_F[e][i]) * s for i in (0, 1)]
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, ZB + (ZF - ZB) * t)


def band_normal(e):
    p0, p1, q0 = pt(e, 0, 0.5), pt(e, 1, 0.5), pt(e, 0.5, 0)
    q1 = pt(e, 0.5, 1)
    u = [p1[i] - p0[i] for i in range(3)]
    v = [q1[i] - q0[i] for i in range(3)]
    nn = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
    out2 = (u[1], -u[0])                       # outward in the cross-section
    if nn[0] * out2[0] + nn[1] * out2[1] < 0:
        nn = (-nn[0], -nn[1], -nn[2])
    return nn


def band_decal(e, pts, col, lift=0.03):
    nn = band_normal(e)
    ln = (nn[0] ** 2 + nn[1] ** 2 + nn[2] ** 2) ** 0.5
    off = [c / ln * lift for c in nn]
    m.polygon([tuple(c + o for c, o in zip(pt(e, s, t), off)) for s, t in pts], col, normal=nn)


# ---------------------------------------------------------------- case
for e in range(len(SEC_B)):
    m.polygon([pt(e, 0, 0), pt(e, 1, 0), pt(e, 1, 1), pt(e, 0, 1)], COLS.get(e, BODY), normal=band_normal(e))
m.polygon([(x, y, ZF) for x, y in SEC_F], BODY, normal=(0, 0, 1))
m.polygon([(x, y, ZB) for x, y in SEC_B], BODY, normal=(0, 0, -1))

# vent slots down both wings (edges 2 and 6 of the outline)
for e in (2, 6):
    for k in range(5):
        t = 0.16 + k * 0.1
        band_decal(e, [(0.2, t), (0.85, t), (0.85, t + 0.045), (0.2, t + 0.045)], VENT)

# the spine top: cartridge housing at the back, round button and power light at the front
YB_, YF_ = SEC_B[4][1], SEC_F[4][1]
slope = Frame.slope((ZF - 0.0, YF_), (ZB, YB_))       # a = x, b from the front edge to the back
SL = ((ZF - ZB) ** 2 + (YB_ - YF_) ** 2) ** 0.5
slope.prism(m, rounded(-6.4, SL - 6.4, 6.4, SL - 0.6, 0.6, 2), 0.0, 1.5, HOUSE)
slope.decal(m, rect(-5.2, SL - 4.0, 5.2, SL - 3.2), SLOT, lift=1.53)
slope.decal(m, ngon(0, 3.6, 1.45, 18), SEAM, lift=0.02)
slope.disc(m, 0, 3.6, 1.15, 0.0, 0.35, BTN, n=18)
slope.decal(m, ngon(-4.2, 2.4, 0.3, 8), LED, lift=0.03)

# joypad ports in the front
for sx in (-1, 1):
    m.decal_xy(rounded(sx * 9.8 - 1.0, 0.7, sx * 9.8 + 1.0, 1.5, 0.25, 1), ZF, SLOT, lift=0.03)
for fx in (-12.5, 12.5):
    for fz in (ZB + 2.0, ZF - 2.0):
        m.cylinder(fx, fz, 1.0, -0.3, 0.0, FOOT, segments=8, top=False)
m.transform(list(range(len(m.tris))), Model.move(0, 0.3, 0))

