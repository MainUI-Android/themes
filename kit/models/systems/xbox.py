# SPDX-License-Identifier: GPL-3.0-or-later
"""Microsoft Xbox (2001), the original black console, low-poly.

Real size 32.4 x 10.4 x 26.3 cm (W x H x D). Front faces +Z, origin at the bottom centre.
What makes it read as the original Xbox:
  * the big black box with the raised X across its top: four wide arms from the corners
    meeting in the middle, where the round lime-green jewel sits in a dark ring
  * between the arms: the left and right quarters fall steeply to the sides as banks
    of ribs (the vent fins), the front and back quarters are narrow wedges sloping down
    to the middle of the front and back edges, so those edges dip in the middle
  * the front: the disc tray across the upper left, the narrow centre column under the
    front wedge with the round power button and the eject button below it, the seam
    across the lower front and the four controller ports, two each side of the column
No text or logos (the word mark on the tray and the logo on the jewel are left out).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import Mat, Model  # noqa: E402
from _consoles_90s import FRONT, ngon, rect, rounded  # noqa: E402

SUBJECT = "Microsoft Xbox (2001), black, green jewel"
REFS = ["owner-supplied photo: original Xbox with a Controller S, studio photo on white",
        "owner-supplied photo: original Xbox with its controllers (tiny)"]
VIEW = (32, 30)
FLAT = (20, 45)
FOV = 24

BODY = Mat('shell', (40, 40, 43))        # black plastic
ARM = Mat('shell', (46, 46, 49))         # the X arms (satin, catch the light)
FIN = Mat('trim', (14, 14, 16))          # the gaps between the vent fins
STEP = Mat('shell2', (30, 30, 33))       # walls between the arms and the quarters
TRAY = Mat('trim', (22, 22, 24))         # disc tray front
SEAM = Mat('trim', (16, 16, 18))
PORT = Mat('hole', (8, 8, 9))
RING = Mat('trim', (28, 30, 28))         # the dark ring round the jewel
JEWEL = Mat('accent', (112, 184, 44))    # lime-green jewel
BTN = Mat('button', (150, 150, 154))     # power / eject
LED = Mat('light', (120, 220, 60))       # power ring

m = Model('xbox')

W2, D2 = 16.2, 13.15
YC = 10.4            # top at the centre
YA = 9.9             # arm ends at the corners
YF = 7.8             # the front wedge's lower end
YB = 9.0             # the back wedge's lower end
QL = 12.7            # the side banks reach this far forward / back at their foot
YS = 2.2             # the side banks' lower edge
Y0 = 0.6             # bottom (on feet)
QF = 2.8             # half width of the front / back wedges at the edge
QS = 11.6            # half depth of the side banks at the side
BANK = [(2.9, YC), (10.0, 8.8), (W2, YS)]   # side bank profile (|x|, y)
IN = [(1.4, 2.9), (2.9, 1.4), (2.9, -1.4), (1.4, -2.9), (-1.4, -2.9), (-2.9, -1.4), (-2.9, 1.4), (-1.4, 2.9)]


def P(x, z, y):
    return (x, y, z)


def zh(x):
    """Half depth of a side bank at |x| = x."""
    return 1.4 + (x - 2.9) * (QL - 1.4) / (W2 - 2.9)


def outward(pts, sz):
    """The normal of the triangle pts (x, z, y) whose z component has the sign of sz."""
    a, b, c = [P(*p) for p in pts]
    u = (b[0] - a[0], b[1] - a[1], b[2] - a[2])
    v = (c[0] - a[0], c[1] - a[1], c[2] - a[2])
    n = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
    return n if n[2] * sz > 0 else (-n[0], -n[1], -n[2])


def face(pts, col, out):
    """A planar polygon of (x, z, y) points, facing the direction [out] (x, y, z)."""
    m.polygon([P(*p) for p in pts], col, normal=out)


# ---------------------------------------------------------------- top
face([(x, z, YC) for x, z in IN], ARM, (0, 1, 0))
for sx in (-1, 1):
    for sz in (-1, 1):
        # an arm: from the centre out to its corner
        a = (sx * 1.4, sz * 2.9, YC)
        b = (sx * 2.9, sz * 1.4, YC)
        s = (sx * W2, sz * QS, YA)
        c = (sx * W2, sz * D2, YA)
        f = (sx * QF, sz * D2, YA)
        for t in ((a, b, s), (a, s, c), (a, c, f)):
            face(t, ARM, (0, 1, 0))
        # walls down from the arm to the wedge and to the side bank
        face([a, f, (sx * QF, sz * D2, YF if sz > 0 else YB)], STEP, (-sx, 0.3, 0))
        bank = [(x, sz * zh(x), y) for x, y in BANK]
        for t in ((b, s, bank[1]), (bank[1], s, bank[2])):
            face([(sx * p[0], p[1], p[2]) if p is bank[1] or p is bank[2] else p for p in t], STEP,
                 outward([(sx * p[0], p[1], p[2]) if p is bank[1] or p is bank[2] else p for p in t], -sz))
# front / back wedges
for sz, yl in ((1, YF), (-1, YB)):
    face([(-1.4, sz * 2.9, YC), (1.4, sz * 2.9, YC), (QF, sz * D2, yl), (-QF, sz * D2, yl)],
         BODY, (0, 1, sz * (YC - yl) / (D2 - 2.9)))
# side banks, flat near the jewel and steep at the side, with their fins
FINS = 30
for sx in (-1, 1):
    for (x0, y0), (x1, y1) in zip(BANK, BANK[1:]):
        k = (y0 - y1) / (x1 - x0)
        nrm = (sx * k, 1, 0)
        ln = math.sqrt(k * k + 1)
        face([(sx * x0, zh(x0), y0), (sx * x0, -zh(x0), y0), (sx * x1, -zh(x1), y1), (sx * x1, zh(x1), y1)],
             BODY, nrm)
        lift = 0.04
        for i in range(FINS):
            z0 = -QL + (2 * QL) * (i + 0.3) / FINS
            z1 = -QL + (2 * QL) * (i + 0.7) / FINS
            zm = max(abs(z0), abs(z1))
            x_in = max(x0, 2.9 + max(0.0, zm - 1.4) * (W2 - 2.9) / (QL - 1.4) + 0.25)
            if x_in > x1 - 0.2:
                continue

            def on(x, z):
                y = y0 - (x - x0) * k
                return (sx * x + sx * lift * k / ln, z, y + lift / ln)
            face([on(x_in, z0), on(x1, z0), on(x1, z1), on(x_in, z1)], FIN, nrm)

# the jewel
JR = 3.2
ring = ngon(0, 0, JR + 0.35, 24)
face([(x, z, YC + 0.02) for x, z in ring], RING, (0, 1, 0))
m.prism(ngon(0, 0, JR, 24), YC, YC + 0.25, JEWEL)

# ---------------------------------------------------------------- walls
for sz, yl in ((1, YF), (-1, YB)):
    wall = [(-W2, Y0), (W2, Y0), (W2, YA), (QF, YA), (QF, yl), (-QF, yl), (-QF, YA), (-W2, YA)]
    m.polygon([(x, y, sz * D2) for x, y in wall], BODY, normal=(0, 0, sz))
for sx in (-1, 1):
    wall = [(-D2, Y0), (D2, Y0), (D2, YA), (QS, YA), (QL, YS), (-QL, YS), (-QS, YA), (-D2, YA)]
    m.polygon([(sx * W2, y, z) for z, y in wall], BODY, normal=(sx, 0, 0))
m.polygon([(-W2, Y0, -D2), (W2, Y0, -D2), (W2, Y0, D2), (-W2, Y0, D2)], BODY, normal=(0, -1, 0))
for sx in (-1, 1):
    for sz in (-1, 1):
        m.cylinder(sx * (W2 - 3.0), sz * (D2 - 3.0), 1.2, 0.0, Y0, SEAM, segments=10, bottom=False)

# ---------------------------------------------------------------- front
fr = FRONT(D2)
fr.box(m, -13.8, 6.1, -QF - 0.1, 8.5, 0.0, 0.12, TRAY)                       # disc tray
fr.decal(m, rect(-W2, 5.55, W2, 5.7), SEAM, lift=0.02)                      # seam across the front
fr.decal(m, rect(QF + 0.3, 6.6, W2 - 0.4, 6.72), SEAM, lift=0.02)           # AV slot line, right
fr.box(m, -QF, Y0 + 0.4, QF, YF, 0.0, 0.25, BODY)                           # centre column
fr.decal(m, rect(-QF, 6.1, QF, 6.2), SEAM, lift=0.27)
fr.decal(m, rect(-0.05, 6.2, 0.05, YF), SEAM, lift=0.27)
fr.disc(m, 0, 4.1, 0.78, 0.25, 0.32, LED, n=16)
fr.disc(m, 0, 4.1, 0.62, 0.32, 0.5, BTN, n=16)
fr.disc(m, 0, 2.2, 0.42, 0.25, 0.42, BTN, n=12)
for x in (-10.0, -6.0, 5.2, 9.2):                                            # controller ports
    fr.box(m, x - 1.05, 2.6, x + 1.05, 4.2, 0.0, 0.05, SEAM)
    fr.decal(m, rounded(x - 0.8, 2.8, x + 0.8, 4.0, 0.35, 2), PORT, lift=0.08)
