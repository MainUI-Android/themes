# SPDX-License-Identifier: GPL-3.0-or-later
"""Ports (native PC game ports): a ship's anchor, low-poly.

Ports have no hardware; the object standing for them is the anchor its line-art icon draws
(games brought into port), a chunky toy about 20.5 x 20.6 x 2.9 cm. What makes it read as an
anchor:
  * the grey iron shank with the ring at its head and the curved arms sweeping up from
    the crown at its foot, each ending in a broad pointed fluke
  * the wooden crossbar (the stock) under the ring, in the arms' plane, with iron bands
    at its ends
  * every edge bevelled, so the iron reads as a cast toy and not a flat sign
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import Mat, Model  # noqa: E402
from _engines_b import arc, slab_xy, torus_z  # noqa: E402

SUBJECT = "Ports: a ship's anchor in grey iron with a wooden stock (stands for the game ports)"
REFS = ["kit/system_glyphs.py: ports (anchor)"]
VIEW = (24, 10)
FLAT = (0, 0)

IRON = Mat('shell', (76, 84, 98))
WOOD = Mat('wood', (152, 104, 58))
BAND = Mat('metal', (120, 124, 132))
RINGC = Mat('metal', (150, 154, 162))

S = 0.25
YB = 39.6                   # icon y of the anchor's lowest point
T = 1.0                     # half thickness of the iron


def g(x, y):
    return (x * S, (YB - y) * S)


m = Model('ports')

# ---------------------------------------------------------------- arms and flukes
R, CY = 34, 2               # the arms' circle in icon units
W2 = 3.6                    # half width of the arms
A0, A1 = 26, 154            # the arms' ends (icon angles, y down)
pts_o = [(0 + (R + W2) * math.cos(math.radians(a)), CY + (R + W2) * math.sin(math.radians(a)))
         for a in [A0 + (A1 - A0) * i / 16 for i in range(17)]]
pts_i = [(0 + (R - W2) * math.cos(math.radians(a)), CY + (R - W2) * math.sin(math.radians(a)))
         for a in [A1 - (A1 - A0) * i / 16 for i in range(17)]]
slab_xy(m, [g(*p) for p in pts_o + pts_i], -T, T, 0.3, IRON, back='bevel')

for sx in (-1, 1):
    ca, sa = math.cos(math.radians(A0 if sx > 0 else A1)), math.sin(math.radians(A0 if sx > 0 else A1))
    x, y = R * ca, CY + R * sa                      # the arm's end
    # a broad arrow-head fluke pointing up and out along the arm
    fl = [(x - sx * 1.0, y - 13.5), (x + sx * 10.5, y + 4.5), (x + sx * 0.5, y + 2.6), (x - sx * 9.5, y + 6.5)]
    slab_xy(m, [g(*p) for p in fl], -T * 0.7, T * 0.7, 0.3, IRON, back='bevel')

# ---------------------------------------------------------------- shank and crown
slab_xy(m, [g(-4.0, 35.5), g(4.0, 35.5), g(3.2, -26.5), g(-3.2, -26.5)], -T, T, 0.35, IRON, back='bevel')
slab_xy(m, arc(*g(0, 34.2), 5.4 * S, 0, 360, 14)[:-1], -T * 1.1, T * 1.1, 0.3, IRON, back='bevel')

# ---------------------------------------------------------------- stock
sy0, sy1 = g(0, -11.0)[1], g(0, -17.4)[1]
slab_xy(m, [g(-20.5, -11.0), g(20.5, -11.0), g(20.5, -17.4), g(-20.5, -17.4)], -T * 1.35, T * 1.35, 0.4, WOOD,
        back='bevel')
for bx in (-17.6, 17.6):
    x0, x1 = (bx - 1.5) * S, (bx + 1.5) * S
    m.box(x0, sy0 - 0.08, -T * 1.35 - 0.08, x1, sy1 + 0.08, T * 1.35 + 0.08, BAND)

# ---------------------------------------------------------------- ring
rx, ry = g(0, -34)
torus_z(m, rx, ry, 0.0, 6.6 * S, 0.62, RINGC, seg=18, tube=8)
