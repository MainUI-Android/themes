# SPDX-License-Identifier: GPL-3.0-or-later
"""Sony HitBit HB-75P (1984), the European MSX1 HitBit, black, low-poly.

Real size about 40.5 x 6.3 x 24.4 cm (W x H x D). What makes it read as an MSX1:
  * the black wedge of the Japanese home micros: a low front, the keyboard on one slope,
    a flat deck along the back
  * the MSX keyboard: five rows staggered like a typewriter's with the tall RETURN, and
    along the back the five wide, light grey function keys F1 to F5 with SELECT, STOP,
    HOME, INS and DEL beside them
  * the four cursor keys in a cross right of the main keys
  * the cartridge slot in the right of the back deck with a game cartridge standing in it
    (MSX1 games came on cartridges), a small grey name badge on the left (its place only,
    no text) and the red power light
  * the two joystick ports in the right side
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import Mat, Model  # noqa: E402
from _micros_eu_msx import (Slope, case, cross, key_wells, keyboard, msx_keys, rect, rounded,  # noqa: E402
                            side_decal, slope_with_wells)

SUBJECT = "Sony HitBit HB-75P (1984), black MSX1"
REFS = []
VIEW = (24, 34)
FLAT = (12, 42)

BODY = Mat('shell', (34, 34, 38))         # black case
UNDER = Mat('shell', (26, 26, 29))
WALL = Mat('trim', (22, 22, 25))          # keyboard well walls
FLOOR = Mat('hole', (10, 10, 12))         # between the keys
KEY = Mat('button', (52, 52, 58))         # black keys
FKEY = Mat('button', (176, 176, 182))     # function and cursor keys, light grey
PLATE = Mat('label', (120, 122, 128))     # name badge (no text)
SLOT = Mat('trim', (58, 58, 64))          # cartridge slot frame
CART = Mat('shell2', (70, 70, 76))        # the game cartridge
LABEL = Mat('label', (236, 214, 120))     # its label (no picture)
HOLE = Mat('hole', (8, 8, 10))
LED = Mat('light', (226, 40, 32))

HX, HZ = 20.25, 12.2
A = (10.9, 2.75)                 # front end of the keyboard slope (z, y)
B = (-3.4, 6.0)                  # its back end; the flat deck runs on to the back
YT = 6.0

m = Model('msx')

prof = rounded([(-HZ, 0.0), (HZ, 0.0), (HZ, 2.1), A, B, (-HZ, YT)], {2: 0.6, 4: 0.5, 5: 0.5}, 3)
k = next(i for i, p in enumerate(prof) if abs(p[0] - A[0]) < 1e-6 and abs(p[1] - A[1]) < 1e-6)
case(m, prof, HX, BODY, cols={0: UNDER}, skip={k})
f = Slope(A, prof[k + 1])

# ---------------------------------------------------------------- keyboard
KX0 = -HX + 1.7
KU0 = 1.05
KEYS = msx_keys() + cross(15.6, 1)
wells = key_wells([(0, 15, 0, 6), (15.6, 18.6, 1, 4)], KX0, KU0)
slope_with_wells(m, f, -HX, HX, wells, BODY, WALL, FLOOR, 0.7)
keyboard(m, f, KEYS, KX0, KU0, -0.7, 0.55, {'k': KEY, 'm': KEY, 's': KEY, 'e': KEY, 'f': FKEY, 'c': FKEY}, inset=0.1)

# ---------------------------------------------------------------- the back deck
# cartridge slot: a raised frame, a game cartridge standing in it
SX0, SX1, SZ0, SZ1 = 8.4, 17.6, -10.5, -5.6
YS = YT + 0.3
m.box(SX0, YT - 0.1, SZ0, SX1, YS, SZ1, SLOT, faces={'bottom': None})
m.decal_xz(rect(SX0 + 0.5, -9.3, SX1 - 0.5, -6.9), YS, HOLE)
CX, CZ, CW, CT, CH = (SX0 + SX1) / 2, -8.1, 8.0, 1.7, 6.2
cart = rounded([(CX - CW / 2, YS), (CX + CW / 2, YS), (CX + CW / 2, YS + CH), (CX - CW / 2, YS + CH)],
               {2: 0.6, 3: 0.6}, 3)
m.extrude_xy(cart, CZ - CT / 2, CZ + CT / 2, CART)
m.decal_xy(Model.rounded_rect(CX - CW / 2 + 0.6, YS + 1.3, CX + CW / 2 - 0.6, YS + CH - 0.6, 0.3, 2),
           CZ + CT / 2, LABEL)
for i in range(5):              # the grip ridges along its top
    m.decal_xz(rect(CX - 2.4 + 1.2 * i - 0.25, CZ - 0.5, CX - 2.4 + 1.2 * i + 0.25, CZ + 0.5), YS + CH, SLOT)
# name plate and power light
m.decal_xz(rect(-17.6, -8.0, -11.6, -6.8), YT, PLATE)
m.decal_xz(rect(-0.9, -5.0, -0.3, -4.4), YT, LED, lift=0.04)

# ---------------------------------------------------------------- right side: joystick ports
for z in (2.0, 6.4):
    side_decal(m, HX, [(z - 1.6, 0.6), (z + 1.6, 0.6), (z + 1.3, 1.6), (z - 1.3, 1.6)], HOLE)
