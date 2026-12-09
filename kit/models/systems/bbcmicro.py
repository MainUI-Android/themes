# SPDX-License-Identifier: GPL-3.0-or-later
"""Acorn BBC Microcomputer Model B (1981), low-poly.

Real size 40.9 x 7.8 x 35.8 cm (W x H x D). What makes it read as the BBC Micro:
  * the big, deep cream case: a thin front edge, the keyboard deck sloping up over the
    front half and bending into the long flat top that covers the back half (monitors
    stood on it)
  * the near-black keys standing in one wide aperture: five rows staggered like a
    typewriter's, the long space bar, the cursor keys at the right ends of the top rows
  * the row of ten red-orange function keys f0 to f9 across the back of the keyboard, the
    clear strip for the function-key card behind them in the same dark aperture, BREAK
    alone at the top right
  * the three red lights (cassette motor, caps lock, shift lock) left of the space bar
  * the back: the row of sockets (UHF, video, RGB, RS423, cassette, analogue, Econet)
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import Mat, Model  # noqa: E402
from _uk_micros import (Slope, back_decal, case, circle, key_wells, keyboard, post, rect,  # noqa: E402
                        rounded, rows, slope_with_wells)

SUBJECT = "Acorn BBC Micro Model B (1981), cream with red function keys"
REFS = ["user-supplied lineup photo: BBC Micro Model B from the front, above, blue background (tiny)"]
VIEW = (28, 34)
FLAT = (15, 38)

CREAM = Mat('shell', (216, 206, 184))     # the case
UNDER = Mat('shell', (186, 176, 156))     # underside
WALL = Mat('hole', (120, 110, 92))        # aperture walls
FLOOR = Mat('hole', (30, 27, 24))         # between the keys
KEY = Mat('button', (54, 47, 43))         # near-black keys
RED = Mat('accent', (212, 64, 38))        # function keys f0..f9
STRIP = Mat('trim', (92, 86, 74))         # the clear function-key strip over the dark well
LED = Mat('light', (224, 40, 30))
PORT = Mat('hole', (34, 32, 30))

HX, HZ = 20.45, 17.9
YF = 2.5                         # straight front face
A = (17.3, 3.8)                  # front end of the keyboard deck
B = (-2.6, 7.8)                  # where it meets the flat back top

m = Model('bbcmicro')

prof = rounded([(-HZ, 0.0), (HZ, 0.0), (HZ, YF + 0.5), A, B, (-HZ, 7.8)],
               {2: 0.9, 4: 2.0, 5: 0.6}, 4)
# the front face's top corner rounds into the deck: find the deck edge (A -> B)
k = next(i for i, p in enumerate(prof) if abs(p[0] - A[0]) < 1e-6 and abs(p[1] - A[1]) < 1e-6)
case(m, prof, HX, CREAM, cols={0: UNDER}, skip={k})

f = Slope(A, prof[k + 1])
# keyboard: 16.5 key units wide, centred; the aperture spans about 35 of the 41 cm
P = 2.05
KX0 = -16.5 * P / 2
KU0 = 1.0
KEYS = rows([
    (0, 3.0, [9.0]),                                                   # space bar
    (1, 0.0, [1, 1.75] + [1] * 10 + [1.75, 1, 1]),                     # SHIFT LOCK .. COPY
    (2, 0.0, [1, 1.25] + [1] * 12 + [2.25]),                           # CAPS LOCK .. RETURN
    (3, 0.0, [1.5] + [1] * 13 + [1, 1]),                               # TAB .. cursor up/down
    (4, 0.0, [1] * 14 + [('gap', 0.5), 1, 1]),                         # ESCAPE .. cursor left/right
]) + [(x, 5.25, 1, 1, 'f') for x in [1.5 + i for i in range(10)]] + [(15.5, 5.25, 1, 1, 'k')]
wells = key_wells([(0, 16.5, 0, 7.8)], KX0, KU0, P, 0.5)
slope_with_wells(m, f, -HX, HX, wells, CREAM, WALL, FLOOR, 1.0)
keyboard(m, f, KEYS, KX0, KU0, -1.0, 0.85, {'k': KEY, 'f': RED}, pitch=P)

# the three lights left of the space bar
for i in range(3):
    lx = KX0 + (0.55 + 0.8 * i) * P
    post(m, f, lx, KU0 + P / 2, 0.22, -1.0, -0.6, LED, seg=10)

# the clear function-key strip behind f0..f9, at the back of the aperture
ub = KU0 + 6.3 * P
sx0, sx1 = KX0 + 1.4 * P, KX0 + 11.6 * P
f.rect(m, sx0, sx1, ub, ub + 2.0, -0.7, STRIP)

# the back: sockets in a row
for cx in (-16.0, -12.6, -9.2, -5.8, -2.4):
    back_decal(m, -HZ, circle(cx, 3.2, 0.85, 12), PORT)
back_decal(m, -HZ, rect(1.2, 2.5, 5.4, 3.9), PORT)
for cx in (8.4, 11.8, 15.2):
    back_decal(m, -HZ, circle(cx, 3.2, 0.85, 12), PORT)
