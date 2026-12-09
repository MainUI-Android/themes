# SPDX-License-Identifier: GPL-3.0-or-later
"""Entex Adventure Vision (1982), low-poly.

Real size about 26 x 15.5 x 16 cm (W x H x D): a black table-top box with its own screen.
What makes it read as the Adventure Vision:
  * the squat black box, wider than tall, the screen sunk deep in a hood that fills the
    upper front: the hood's top and cheeks stand out past the screen
  * the screen: smoked red, wide and short, with red LED pictures on it (a ship over a
    line of ground, the way the spinning-mirror display draws). Unlike the Vectrex's
    overlay art these stay: lit red LEDs on the dark red screen are what identify it
  * the sloping control deck under the hood: the joystick in the middle, a cluster of
    four buttons on each side (for either hand)
  * the cartridge slot in the top

Front faces +Z, origin at the bottom centre.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import Mat, Model  # noqa: E402
from _consoles_80s import Frame, ngon, rect, sweep  # noqa: E402

SUBJECT = "Entex Adventure Vision (1982), black"
REFS = ["search: Entex Adventure Vision console", "search: Adventure Vision Entex 1982 front"]
VIEW = (24, 18)
FLAT = (0, 12)

BODY = Mat('shell', (36, 36, 40))       # black case
HOOD = Mat('shell2', (24, 24, 27))      # inside of the hood
SEAM = Mat('trim', (12, 12, 14))
SCREEN = Mat('screen', (74, 12, 16))    # smoked red filter
LED = Mat('light', (255, 56, 40))       # lit LEDs
KEY = Mat('button', (92, 92, 100))      # buttons, joystick knob
STICK = Mat('button', (60, 60, 66))
SLOT = Mat('hole', (8, 8, 9))
FOOT = Mat('trim', (14, 14, 15))

m = Model('advision')

HX = 13.0
SX = 9.4                  # half width of the screen recess
ZB, ZF = -8.0, 8.0        # back, front lip
YL = 3.0                  # top of the front lip
ZD, YD = 3.6, 6.0         # back edge of the control deck = front of the hood
ZS = 0.6                  # the screen, 3 cm inside the hood
YS0, YS1 = 6.0, 13.4      # screen recess bottom / top
H = 15.5
B = 0.5                   # edge bevels

CHEEK = [(ZB, 0.0), (ZF, 0.0), (ZF, YL), (ZD, YD), (ZD, H - B), (ZD - B, H), (ZB + B, H), (ZB, H - B)]
CENTRE = [(ZB, 0.0), (ZF, 0.0), (ZF, YL), (ZD, YD), (ZS, YS0), (ZS, YS1), (ZD, YS1), (ZD, H - B),
          (ZD - B, H), (ZB + B, H), (ZB, H - B)]

# ---------------------------------------------------------------- case
sweep(m, CHEEK, -HX, -SX, BODY, cols={0: FOOT}, right=False)
sweep(m, CHEEK, SX, HX, BODY, cols={0: FOOT}, left=False)
sweep(m, CENTRE, -SX, SX, BODY, cols={0: FOOT, 3: HOOD, 4: SCREEN, 5: HOOD}, left=False, right=False)
# the cheeks' inner walls beside the recess
wall = [(ZD, YD), (ZS, YS0), (ZS, YS1), (ZD, YS1)]
m.polygon([(-SX, y, z) for z, y in wall], HOOD, normal=(1, 0, 0))
m.polygon([(SX, y, z) for z, y in wall], HOOD, normal=(-1, 0, 0))

# the LED picture on the screen: a ship, two enemies, the ground
scr = Frame((0, YS0, ZS), (1, 0, 0), (0, 1, 0), (0, 0, 1))
PX = 0.44                 # one LED
pics = [
    # ship (pointing right)
    [(-8, 10, 1), (-9, 9, 7), (-8, 8, 4)],
    # enemies
    [(3, 12, 3), (4, 13, 1), (4, 11, 1)],
    [(11, 7, 3), (12, 8, 1), (12, 6, 1)],
    # the ground: a broken line with hills
    [(-19, 2, 7), (-12, 3, 4), (-8, 4, 2), (-6, 3, 2), (-4, 2, 9), (5, 3, 5), (10, 2, 8), (14, 3, 2), (16, 2, 3)],
]
for pic in pics:
    for i, j, n in pic:          # a run of n LEDs from column i, row j
        scr.decal(m, rect(i * PX, j * PX, (i + n) * PX, (j + 1) * PX), LED, lift=0.03)

# the control deck: joystick in the middle, four buttons each side
deck = Frame.slope((ZF, YL), (ZD, YD))
DL = ((ZF - ZD) ** 2 + (YD - YL) ** 2) ** 0.5
deck.decal(m, ngon(0, DL / 2, 1.5, 16), SEAM, lift=0.02)
deck.lathe(m, 0, DL / 2, [(1.2, 0.0), (0.9, 0.3), (0.3, 0.45), (0.3, 2.4), (0.7, 2.6), (0.85, 3.0),
                          (0.7, 3.4), (0.0, 3.55)], STICK, n=12)
for sx in (-1, 1):
    for i in range(2):
        for j in range(2):
            a = sx * (5.4 + i * 1.9)
            b = DL / 2 + (j - 0.5) * 1.9
            deck.disc(m, a, b, 0.95, 0.0, 0.05, SEAM, n=14)
            deck.disc(m, a, b, 0.72, 0.05, 0.42, KEY, n=14)

# the cartridge slot in the top, towards the back
m.decal_xz(rect(-6.5, -5.2, 6.5, -3.9), H, SLOT, lift=0.02)
m.decal_xz(rect(-6.9, -5.6, 6.9, -3.5), H, SEAM, lift=0.01)
# vents in the back
for k in range(7):
    y = 4.0 + k * 1.2
    m.polygon([(x, y + yy, ZB - 0.02) for x, yy in rect(-8.0, 0, 8.0, 0.5)], SLOT, normal=(0, 0, -1))
