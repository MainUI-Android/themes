# SPDX-License-Identifier: GPL-3.0-or-later
"""Tandy Color Computer 3 (Radio Shack 26-3334, 1986), light grey, low poly.

Real size about 37 x 30 x 8 cm (W x D x H), in the later CoCo 2 case. What makes it read
as the CoCo 3:
  * the light grey case in two levels: a thin rounded front lip, the keyboard deck
    sloping up from it, then a step up to the flat rear section over the back 45 %
  * the full-width keyboard in a dark grey surround: light grey keys, the special
    keys (BREAK, CLEAR, ENTER, ALT, CTRL, the SHIFTs, the arrows, F1 / F2) darker
  * the dark nameplate strip on the deck's left, just behind the keyboard, and the
    ventilation slots on the right of the rear section
  * the cartridge (Program Pak) slot in the right side, near the front
The owner's photo shows an earlier, silver-grey Color Computer: its shape only (the
two levels, the step, the keyboard's place).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import Mat, Model  # noqa: E402
from _micros_us import along, back_decal, keyboard, loft, ngon, placed, rect, section, side_decal, slope  # noqa: E402

SUBJECT = "Tandy Color Computer 3 (26-3334), light grey"
REFS = ["owner-supplied photo: an earlier Tandy Color Computer, silver-grey (mural crop; shape only)"]
VIEW = (-28, 30)
FLAT = (0, 50)
FOV = 24

GREY = Mat('shell', (212, 212, 206))      # case
SIDE = Mat('shell', (190, 190, 184))
UNDER = Mat('shell', (168, 168, 164))
KEY = Mat('button', (226, 226, 220))      # light grey keys
FKEY = Mat('button', (120, 120, 126))     # darker special keys
WELL = Mat('trim', (70, 70, 76))          # keyboard surround
PLATE = Mat('label', (64, 64, 70))        # nameplate strip (its place only)
SLOT = Mat('hole', (60, 60, 64))          # vent slots
HOLE = Mat('hole', (24, 24, 28))          # sockets, cartridge port

m = Model('coco3')

X, Z = 18.5, 15.0
FRONT = (14.6, 2.2)         # top of the front lip
DECK = (-0.8, 6.4)          # back of the keyboard deck
STEP = (-1.6, 8.0)          # front edge of the rear section
BACK = (-14.5, 8.0)

secs = [section(X, Z, FRONT, 0.6, 2)]
secs += [section(X, z, (z, y), 0.6, 2) for z, y in (DECK, STEP, BACK)]
secs.append(section(X, -Z, (-Z, 7.5), 0.6, 2))
N = len(secs[0])


def col(i, k):
    if k == N - 1:
        return UNDER
    return GREY if 1 <= k <= N - 3 else SIDE


loft(m, secs, col, front=SIDE, back=SIDE)

# ---------------------------------------------------------------- keyboard
P = 1.9
F = FKEY
ROWS = [
    (0.0, [1] * 12 + [(1.5, F)]),                          # 1 .. 0 : - BREAK
    (0.0, [(1, F)] + [1] * 11 + [(1.5, F)]),               # ALT Q .. P @ CLEAR
    (0.0, [(1.5, F)] + [1] * 10 + [(2.0, F)]),             # CTRL A .. L ; ENTER
    (0.0, [(2.0, F)] + [1] * 10 + [(1.5, F)]),             # SHIFT Z .. / SHIFT
    (0.0, [(1, F)] * 4 + [-0.25, 7.0, -0.25] + [(1, F)] * 2),  # arrows, space, F1 F2
]
KW = 13.5 * P
K0 = -KW / 2 - 0.4
ang = slope(FRONT, DECK)
at = along(FRONT, DECK, 1.6)


def well():
    m.decal_xz(rect(K0 - 0.5, -5 * P - 0.5, K0 + KW + 0.5, 0.5), 0.0, WELL)


def plate():
    m.decal_xz(rect(-X + 2.4, -5 * P - 1.6, -3.0, -5 * P - 0.7), 0.0, PLATE)


placed(m, well, ang, at)
placed(m, plate, ang, at)
placed(m, lambda: keyboard(m, ROWS, P, K0, KEY), ang, at)

# ---------------------------------------------------------------- rear section
for k in range(5):
    z = STEP[0] - 2.4 - k * 1.5
    m.decal_xz(rect(3.0, z - 0.55, X - 2.4, z), BACK[1], SLOT)

# ---------------------------------------------------------------- sides and back
side_decal(m, rect(2.0, 0.8, 11.0, 2.2), X, HOLE)                  # cartridge slot
for cx in (-15.0, -12.2, -9.4, -6.6):                               # joysticks, cassette, serial
    back_decal(m, ngon(cx, 3.6, 0.85, 10), -Z, HOLE)
for cx, w in ((-1.0, 2.6), (4.0, 2.0), (9.0, 1.4)):                 # monitor, TV, power
    back_decal(m, rect(cx - w / 2, 2.6, cx + w / 2, 4.6), -Z, HOLE)
