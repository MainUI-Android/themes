# SPDX-License-Identifier: GPL-3.0-or-later
"""Sinclair ZX81 (1981), low-poly.

Real size 16.7 x 4.0 x 17.5 cm (W x H x D). What makes it read as the ZX81:
  * the small, almost square black wedge: a thin front, the flat membrane keyboard on the
    gently sloping front half, then a steeper rise to the higher back half
  * the membrane keyboard: forty flat black keys in a plain grid of four rows of ten, the
    white print around them making a grid of lines, nothing standing up from it
  * the plain back half where the name is moulded (left plain here)
  * the left side: the 9V, EAR and MIC jacks near the back and the larger TV socket; the edge connector slot in the
    back with the circuit board's contacts
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import Mat, Model  # noqa: E402
from _uk_micros import Slope, back_decal, case, circle, rect, rounded, side_decal  # noqa: E402

SUBJECT = "Sinclair ZX81 (1981), black with the membrane keyboard"
REFS = []
VIEW = (24, 40)
FLAT = (15, 40)

BODY = Mat('shell', (30, 30, 32))         # black case
UNDER = Mat('shell', (20, 20, 22))
MEMBRANE = Mat('label', (214, 214, 208))  # the printed key outlines
KEY = Mat('button', (22, 22, 24))         # the black key areas
PORT = Mat('hole', (8, 8, 10))
EDGE = Mat('metal', (196, 170, 96))       # the circuit board's edge contacts
RIM = Mat('trim', (56, 56, 60))           # the jacks' rims

HX, HZ = 8.35, 8.75
A = (8.45, 1.3)                  # front end of the keyboard slope
B = (0.0, 2.15)                  # its back end
C = (-1.9, 3.5)                  # top of the rise
D = (-HZ, 4.0)                   # back top

m = Model('zx81')

prof = rounded([(-HZ, 0.0), (HZ, 0.0), (HZ, 0.95), A, B, C, D],
               {2: 0.25, 4: 0.8, 5: 0.8, 6: 0.5}, 6)
case(m, prof, HX, BODY, cols={0: UNDER}, lean=0.45)
f = Slope(A, B)

# the membrane: 4 rows of 10 keys
PX = 1.5                         # key pitch across
PU = 1.8                         # row pitch
KX0 = -5 * PX
KU0 = 0.55
LINE = 0.2                       # the white printed between the keys
f.decal(m, rect(KX0, KU0, -KX0, KU0 + 4 * PU), MEMBRANE, lift=0.02)
for r in range(4):
    for c in range(10):
        x0, u0 = KX0 + c * PX + LINE / 2, KU0 + r * PU + LINE / 2
        f.decal(m, Model.rounded_rect(x0, u0, x0 + PX - LINE, u0 + PU - LINE, 0.14, 2), KEY, lift=0.03)

# left side: 9V, EAR and MIC jacks near the back, then the TV socket; the back: the edge
# connector slot
xs = -(HX - 0.45 * 1.5 / 4.0)            # the leaning left wall at the jacks' height
for cz in (-7.0, -5.8, -4.6):
    side_decal(m, xs, circle(cz, 1.5, 0.42, 12), RIM, lift=0.07)
    side_decal(m, xs, circle(cz, 1.5, 0.27, 12), PORT, lift=0.09)
side_decal(m, xs, circle(-3.2, 1.5, 0.45, 14), RIM, lift=0.07)
side_decal(m, xs, circle(-3.2, 1.5, 0.175, 10), PORT, lift=0.09)
back_decal(m, -HZ, rect(-3.4, 0.55, 3.4, 1.45), PORT)
back_decal(m, -HZ, rect(-3.2, 0.85, 3.2, 1.0), EDGE, lift=0.05)
