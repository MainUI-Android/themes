# SPDX-License-Identifier: GPL-3.0-or-later
"""Sinclair ZX Spectrum 48K (1982), the rubber-key model, low-poly.

Real size 23.3 x 3.0 x 14.4 cm (W x H x D). What makes it read as the Spectrum:
  * the small, thin black wedge: the top slopes down to a thin front edge, a rounded
    ridge runs along the back
  * the dark keyboard plate covering the top, on it the forty grey-blue rubber keys in four
    rows of ten, staggered like a typewriter's, with room between the rows for the
    keywords printed on the plate
  * the rainbow: red, yellow, green and cyan stripes running diagonally across the plate's
    front right corner, beside the space key
  * the back: the expansion edge connector at the left, the 9V, EAR and MIC jacks and the
    TV socket
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import Mat, Model  # noqa: E402
from _uk_micros import Slope, back_decal, case, circle, keyboard, rect, rounded, rows  # noqa: E402

SUBJECT = "Sinclair ZX Spectrum 48K (1982), black with grey rubber keys and the rainbow"
REFS = []
VIEW = (22, 40)
FLAT = (12, 50)

BODY = Mat('shell', (26, 26, 28))         # black plastic case
UNDER = Mat('shell', (18, 18, 20))
PLATE = Mat('shell2', (40, 40, 44))       # the keyboard plate
KEY = Mat('button', (150, 154, 168))      # grey-blue rubber keys
RED = Mat('accent', (218, 36, 32))
YELLOW = Mat('accent', (246, 196, 0))
GREEN = Mat('accent', (40, 170, 70))
CYAN = Mat('accent', (0, 164, 226))
PORT = Mat('hole', (10, 10, 12))

HX, HZ = 11.65, 7.2
A = (6.9, 1.62)                  # front end of the plate
B = (-4.7, 2.5)                  # back end of the plate
YR = 3.0                         # top of the back ridge

m = Model('zxspectrum')

prof = rounded([(-HZ, 0.0), (HZ, 0.0), (HZ, 1.25), A, B, (B[0] - 0.5, YR), (-HZ, YR)],
               {2: 0.3, 5: 0.35, 6: 0.9}, 3)
k = next(i for i, p in enumerate(prof) if abs(p[0] - A[0]) < 1e-6 and abs(p[1] - A[1]) < 1e-6)
case(m, prof, HX, BODY, cols={0: UNDER, k: PLATE})
f = Slope(A, B)

# the keys: 10 per row; the rows' left ends staggered
PX = 1.92                        # key pitch across
PU = 2.3                         # row pitch (keywords printed between the rows)
KX0 = -10.2
KEYS = rows([
    (0, 0.25, [1] * 10),         # CAPS SHIFT .. BREAK SPACE
    (1, 0.75, [1] * 10),         # A .. ENTER
    (2, 0.5, [1] * 10),          # Q .. P
    (3, 0.0, [1] * 10),          # 1 .. 0
])
keyboard(m, f, KEYS, KX0, 0.75, 0.0, 0.42, {'k': KEY}, pitch=PX, rpitch=PU, size=(1.42, 1.12),
         inset=0.13, r=0.28)

# the rainbow across the plate's front right corner
SW = 0.42                        # stripe width across
ANG = math.radians(62)
dx, du = math.cos(ANG), math.sin(ANG)
xr = HX - 0.02
x_start = 8.95                   # where the first stripe meets the front edge
for i, col in enumerate((RED, YELLOW, GREEN, CYAN)):
    xa = x_start + i * SW / math.sin(ANG)
    xb = xa + SW / math.sin(ANG)
    ta, tb = (xr - xa) / dx, (xr - xb) / dx
    f.decal(m, [(xa, 0.0), (xb, 0.0), (xr, tb * du), (xr, ta * du)], col, lift=0.02)

# the back: edge connector, jacks, TV socket
z = -HZ
back_decal(m, z, rect(-9.6, 0.8, -4.0, 1.5), PORT)
for cx in (-1.6, 0.4, 2.4):
    back_decal(m, z, circle(cx, 1.3, 0.3, 10), PORT)
back_decal(m, z, circle(7.0, 1.4, 0.55, 12), PORT)
