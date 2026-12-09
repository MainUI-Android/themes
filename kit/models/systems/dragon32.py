# SPDX-License-Identifier: GPL-3.0-or-later
"""Dragon Data Dragon 32 (1982), low poly.

Real size about 38 x 32 x 8.5 cm (W x D x H): a big cream case in two levels. What
makes it read as the Dragon 32:
  * the cream (off-white) case: a low front deck sloping up to a taller rear section,
    joined by a steep step
  * the full-size black keyboard in a black well on the deck: four rows (the
    CoCo layout: 1-0 : - BREAK, arrow keys at the row ends, ENTER, two SHIFTs) and a
    long space bar
  * on the rear section: the red badge on the left (its place only, no lettering) and
    the ventilation slots on the right
  * the cartridge port in the right side; joystick, cassette, printer and TV sockets
    on the back
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import Mat, Model  # noqa: E402
from _micros_us import along, keyboard, loft, ngon, placed, rect, section, slope  # noqa: E402

SUBJECT = "Dragon Data Dragon 32, cream with the black keyboard"
REFS = []
VIEW = (-26, 32)
FOV = 24
FLAT = (0, 48)

CREAM = Mat('shell', (228, 220, 198))     # case
SIDE = Mat('shell', (210, 202, 180))      # walls
UNDER = Mat('shell', (196, 188, 168))     # underside
KEY = Mat('button', (56, 54, 54))         # black keys
WELL = Mat('trim', (16, 14, 14))          # black keyboard well
SLOT = Mat('hole', (60, 56, 50))          # vent slots
RED = Mat('accent', (204, 34, 40))        # the badge
HOLE = Mat('hole', (20, 20, 22))          # sockets, cartridge port

m = Model('dragon32')

X, Z = 19.0, 16.0           # half width, half depth
NOSE = (15.5, 3.0)          # top of the rounded front edge (z, y)
DECK = 9.0                  # keyboard deck slope, degrees
DL = 14.6                   # deck length along the slope
YR = 8.4                    # rear section top
STEP = 1.6                  # the step face leans back this far (z)

deck_back = (NOSE[0] - DL * math.cos(math.radians(DECK)), NOSE[1] + DL * math.sin(math.radians(DECK)))
ZR = deck_back[0] - STEP    # front edge of the rear top

secs = [section(X, Z, (Z - 0.3, 2.4), 0.7, 2)]
secs += [section(X, z, (z, y), 0.7, 2) for z, y in (NOSE, deck_back, (ZR, YR), (-Z + 0.5, YR))]
secs.append(section(X, -Z, (-Z, YR - 0.5), 0.7, 2))
N = len(secs[0])


def col(i, k):
    return UNDER if k == N - 1 else (CREAM if 1 <= k <= N - 3 else SIDE)


loft(m, secs, col, front=SIDE, back=SIDE)

# ---------------------------------------------------------------- keyboard on the deck
P = 1.9
ROWS = [
    (0.0, [1] * 12 + [1.25]),                         # 1 .. 0 : - BREAK
    (0.0, [1] * 14),                                  # up Q .. P @ left right
    (0.3, [1] * 12 + [1.7]),                          # down A .. L ; CLEAR ENTER
    (0.0, [1.6] + [1] * 10 + [1.6]),                  # SHIFT Z .. / SHIFT
    (3.6, [6.6]),                                     # space bar
]
KW = 14.25 * P
K0 = -KW / 2
KS = 2.7                    # keyboard front edge, along the deck from the nose
ang = slope(NOSE, deck_back)


def well():
    m.decal_xz(rect(K0 - 0.6, -5 * P - 0.6, K0 + KW + 0.6, 0.6), 0.0, WELL, lift=0.02)


placed(m, well, ang, along(NOSE, deck_back, KS))
placed(m, lambda: keyboard(m, ROWS, P, K0, KEY), ang,
       along(NOSE, deck_back, KS))

# ---------------------------------------------------------------- rear section
m.decal_xz(rect(-X + 3.0, ZR - 4.2, -5.0, ZR - 1.4), YR, RED)   # badge, left
for k in range(4):                                     # vent slots, right
    z = ZR - 1.5 - k * 1.65
    m.decal_xz(rect(2.0, z - 0.5, X - 3.0, z), YR, SLOT)

# ---------------------------------------------------------------- sides and back
m.polygon([(X + 0.02, 0.9, 11.5), (X + 0.02, 0.9, 2.0), (X + 0.02, 2.3, 2.0), (X + 0.02, 2.3, 11.5)],
          HOLE, normal=(1, 0, 0))                     # cartridge port
for cx in (-14.5, -11.0):                              # joystick ports
    m.polygon([(x, y, -Z - 0.02) for x, y in ngon(cx, 3.6, 0.9, 10)], HOLE, normal=(0, 0, -1))
for cx, w in ((-6.0, 1.8), (-1.5, 3.4), (4.5, 2.2)):   # cassette, printer, TV
    m.polygon([(x, y, -Z - 0.02) for x, y in rect(cx - w / 2, 2.6, cx + w / 2, 4.6)], HOLE, normal=(0, 0, -1))
m.polygon([(x, y, -Z - 0.02) for x, y in rect(12.0, 3.0, 13.4, 4.4)], HOLE, normal=(0, 0, -1))  # power switch
