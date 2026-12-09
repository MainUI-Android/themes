# SPDX-License-Identifier: GPL-3.0-or-later
"""Thomson MO5 (1984), the first version with the rubber keyboard, black, with its light
pen, low poly.

The MO5 stands for "thomson": the French school computer of the Informatique pour Tous
plan. Real size about 33 x 5.5 x 20.5 cm (W x H x D). What makes it read as the MO5 and
not as the other black micros:
  * a small, low black case: the keyboard on a shallow slope sunk into the case, then a
    step up to a raised bar across the back
  * the grey rubber keys: four staggered rows and the space bar in the main block, and a
    block of its own at the right with INS / EFF / ACC over the four arrows in a cross
  * the light pen, the MO5's pointing device, laid on the back bar for the picture (the
    MO5 has no pen rest), its cable running over the back edge
  * the Memo5 cartridge slot in the back bar at the right; DIN sockets in the back
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import Mat, Model  # noqa: E402
from _micros_eu_msx import (Slope, back_decal, case, cross, key_wells, keyboard, profile_edge, rect,  # noqa: E402
                            rod, rounded, rows, slope_with_wells)

SUBJECT = "Thomson MO5 (1984), rubber keyboard, black, with its light pen"
REFS = []
VIEW = (-24, 36)
FLAT = (0, 50)

BLACK = Mat('shell', (36, 36, 40))        # case
UNDER = Mat('shell', (26, 26, 30))
WALL = Mat('trim', (22, 22, 26))          # keyboard well walls
FLOOR = Mat('hole', (12, 12, 14))         # between the keys
KEY = Mat('button', (160, 160, 166))      # grey rubber keys
FKEY = Mat('button', (144, 144, 150))     # the editing block, a shade darker
HOLE = Mat('hole', (8, 8, 10))            # slots, sockets
PEN = Mat('shell2', (232, 232, 236))      # light pen body
TIP = Mat('metal', (150, 150, 156))
CABLE = Mat('trim', (64, 64, 70))

m = Model('thomson')

HX, HZ = 16.5, 10.25
A = (9.4, 2.45)               # front end of the keyboard slope (z, y)
B = (-3.6, 3.7)               # its back end, at the foot of the step
YR = 5.5                      # top of the back bar
ZR = -4.5                     # front edge of the back bar
PROF = rounded([(-HZ, 0.0), (HZ, 0.0), (HZ, 1.9), A, B, (ZR, YR), (-HZ, YR)], {2: 0.6, 5: 0.35, 6: 0.4}, 3)
case(m, PROF, HX, BLACK, cols={0: UNDER}, skip={profile_edge(PROF, A)})
f = Slope(A, B)

# ---------------------------------------------------------------- rubber keyboard
P = 1.74
KEYS = rows([
    (0, 2.0, [(8.0, 'k')]),                                      # space bar
    (1, 0.0, [(1.5, 'k')] + [1] * 10 + [(1.5, 'k')]),             # SHIFT W X C ... BASIC
    (2, 0.0, [(1.25, 'k')] + [1] * 11 + [(0.75, 'k')]),           # CNT Q S D ... ENT
    (3, 0.0, [(0.75, 'k')] + [1] * 12),                           # STOP A Z E ...
    (4, 0.0, [1] * 13),                                           # 1 2 3 ... ACC
]) + [(14.0, 4, 1, 1, 'f'), (15.0, 4, 1, 1, 'f'), (16.0, 4, 1, 1, 'f')] + cross(14.0, 1, 'f')
KX0 = -HX + 1.15
KU0 = 0.9
wells = key_wells([(0, 13, 0, 5), (14, 17, 1, 5)], KX0, KU0, pitch=P)
slope_with_wells(m, f, -HX, HX, wells, BLACK, WALL, FLOOR, 0.45)
keyboard(m, f, KEYS, KX0, KU0, -0.45, 0.12, {'k': KEY, 'f': FKEY}, pitch=P, gap=0.3, inset=0.08)

# ---------------------------------------------------------------- back bar
# Memo5 cartridge slot at the right
m.decal_xz(rect(6.0, -8.2, HX - 1.6, -6.9), YR, HOLE)

# light pen lying on the bar, pointing left; its cable runs back over the edge
R = 0.65
PA, PB = (-12.5, YR + R, -7.6), (1.2, YR + R, -6.6)


def lerp(p, q, t):
    return tuple(p[k] + (q[k] - p[k]) * t for k in range(3))


L = sum((PB[k] - PA[k]) ** 2 for k in range(3)) ** 0.5
rod(m, lerp(PA, PB, -0.02), lerp(PA, PB, 1.6 / L), 0.08, 0.36, TIP, n=10)
rod(m, lerp(PA, PB, 1.6 / L), PB, 0.42, R, PEN, n=10)
YC = YR + 0.2
q0 = (PB[0], YC, PB[2])
q1 = (PB[0] + 3.0 * (PB[0] - PA[0]) / L, YC, PB[2] + 3.0 * (PB[2] - PA[2]) / L)
q2 = (4.6, YC, -HZ + 0.2)
c = [PB] + [tuple((1 - t) ** 2 * q0[k] + 2 * (1 - t) * t * q1[k] + t * t * q2[k] for k in range(3))
            for t in (0.25, 0.5, 0.75, 1.0)] + [(4.6, YR - 0.3, -HZ - 0.2), (4.6, 0.3, -HZ - 0.2)]
for p, q in zip(c, c[1:]):
    rod(m, p, q, 0.2, 0.2, CABLE, n=6)

# ---------------------------------------------------------------- back: peritel, cassette, light pen, power
for cx, w in ((-12.0, 3.8), (-6.4, 1.6), (-3.4, 1.6), (12.5, 1.2)):
    back_decal(m, -HZ, rect(cx - w / 2, 1.6, cx + w / 2, 3.4), HOLE)
