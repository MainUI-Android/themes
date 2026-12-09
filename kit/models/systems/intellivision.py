# SPDX-License-Identifier: GPL-3.0-or-later
"""Mattel Intellivision (Master Component, 1979), low-poly.

Real size about 42 x 7.3 x 20 cm (W x H x D): a long, low case in three steps from front
to back. What makes it read as the Intellivision:
  * the walnut wood-grain front face between dark brown end caps
  * the champagne-gold panels on the two raised decks: the front deck (with the RESET
    button and the ON-OFF slide at its right end) and the higher back deck
  * the trench between them holding the two controllers lengthwise, each with its 3 x 4
    keypad at its left (cord) end and its gold disc at the right, the two vent grilles
    between the bays
  * the cartridge slot in the right end, near the front

Front faces +Z, origin at the bottom centre.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import Mat, Model  # noqa: E402
from _consoles_early import Slope, feet, grain, loft, rect, rounded  # noqa: E402

SUBJECT = "Mattel Intellivision (Master Component, 1979), both controllers in their bays"
REFS = ["owner's console-generations chart: Intellivision from the front right (studio photo)",
        "owner's lineup image: Intellivision with a controller (tiny)"]
VIEW = (30, 30)
FLAT = (15, 45)
FOV = 20

CASE = Mat('shell', (78, 71, 66))        # dark brown-grey case
CASED = Mat('trim', (44, 38, 34))        # trench walls, seams
WOOD = Mat('wood', (102, 66, 56))
GRAIN = Mat('wood', (66, 40, 33))
GRAIN2 = Mat('wood', (128, 88, 74))
GOLD = Mat('accent', (232, 210, 182))    # champagne-gold deck panels
DISC = Mat('button', (238, 214, 184))    # the controllers' discs
PAD = Mat('shell2', (66, 60, 56))        # controller bodies
KEYF = Mat('trim', (40, 36, 33))         # keypad frames
KEY = Mat('button', (196, 182, 164))     # keypad keys
SW = Mat('button', (52, 47, 43))         # RESET and ON-OFF
HOLE = Mat('hole', (20, 17, 15))         # vents, slot, switch track
FOOT = Mat('trim', (18, 16, 14))

HX, HZ = 21.0, 10.0
YD = 5.9                  # front deck top
YB = 7.3                  # back deck top
YT = 4.1                  # trench floor
ZD = 3.4                  # back edge of the front deck (front of the trench)
ZB = -3.2                 # front of the back deck (back of the trench)
PROF = [(-HZ, 0.0), (HZ, 0.0), (HZ - 0.3, YD - 0.9), (HZ - 0.65, YD - 0.15), (HZ - 1.1, YD), (ZD, YD),
        (ZD, YT), (ZB, YT), (ZB, YB - 0.3), (ZB - 0.3, YB), (-HZ + 0.6, YB), (-HZ, YB - 0.6)]
FRONT_E = 1

m = Model('intellivision')

# ---------------------------------------------------------------- case
loft(m, PROF, -HX, HX, CASE, r=1.0, cols={6: CASED, 7: CASED})

# wood-grain front between the end caps
front = Slope((HZ, 0.35), (HZ - 0.3, YD - 1.05))
WX = HX - 0.9
front.decal(m, rect(-WX, 0.0, WX, front.length), WOOD, lift=0.02)
grain(m, lambda x, u: front.p(x, u, 0.04), front.normal(), -WX, WX, 0.0, front.length,
      [(0.6, 0.10, -WX, 2.0, 0.15), (1.3, 0.08, -12.0, WX, 0.12), (2.1, 0.12, -WX, 9.0, 0.18),
       (2.9, 0.08, -4.0, WX, 0.12), (3.4, 0.10, -WX, -3.0, 0.12)],
      [GRAIN, GRAIN2])

# the gold panels on the two decks
m.decal_xz(rect(-HX + 0.9, ZD + 0.45, HX - 0.9, HZ - 1.3), YD, GOLD)
m.decal_xz(rect(-HX + 0.9, -HZ + 1.0, HX - 0.9, ZB - 0.5), YB, GOLD)

# RESET and the ON-OFF slide at the right of the front deck
m.decal_xz(rect(9.6, 5.9, 12.4, 6.6), YD, HOLE, lift=0.03)
m.box(9.8, YD, 5.95, 12.2, YD + 0.35, 6.55, SW, faces={'bottom': None})
m.decal_xz(rect(11.6, 7.2, 18.2, 7.6), YD, HOLE, lift=0.03)
m.box(15.6, YD, 6.95, 17.8, YD + 0.4, 7.85, SW, faces={'bottom': None})

# cartridge slot in the right end, near the front
m.polygon([(HX + 0.02, 1.4, 8.2), (HX + 0.02, 1.4, 1.2), (HX + 0.02, 4.0, 1.2), (HX + 0.02, 4.0, 8.2)],
          HOLE, normal=(1, 0, 0))

# ---------------------------------------------------------------- the trench
# vent block in the middle, two staggered grilles
VX = 3.0
m.box(-VX, YT, ZB, VX, YT + 0.9, ZD, CASE, faces={'bottom': None, 'front': None, 'back': None})
YV = YT + 0.9
for gx0, gx1, gz0, gz1 in ((-1.6, 2.4, -2.6, -0.4), (-2.6, 1.4, 0.4, 2.7)):
    m.decal_xz(rect(gx0, gz0, gx1, gz1), YV, CASED, lift=0.02)
    for k in range(9):
        x = gx0 + 0.25 + k * (gx1 - gx0 - 0.5) / 8.5
        m.decal_xz(rect(x, gz0 + 0.2, x + 0.2, gz1 - 0.2), YV, HOLE, lift=0.04)

# the controllers lying lengthwise in their bays, keypad (cord end) left, disc right
CL, CW, CT = 15.0, 5.4, 1.1


def controller(xk, xd):
    """A controller face up in its tray: keypad end at xk, disc end at xd."""
    s = 1 if xd > xk else -1
    x0, x1 = min(xk, xd), max(xk, xd)
    zc = (ZB + ZD) / 2
    yb = YT + 0.25
    y1 = yb + CT
    # its tray
    m.box(x0 - 0.35, YT, zc - CW / 2 - 0.35, x1 + 0.35, yb, zc + CW / 2 + 0.35, CASED, faces={'bottom': None})
    m.prism(rounded(x0, zc - CW / 2, x1, zc + CW / 2, 0.8, 3), yb, y1, PAD, bottom=False)
    # keypad in its raised frame
    kx = xk + s * 4.4
    m.box(kx - 3.4, y1, zc - 2.3, kx + 3.4, y1 + 0.35, zc + 2.3, KEYF, faces={'bottom': None})
    for r in range(4):
        for c in range(3):
            x = kx + (r - 1.5) * 1.5 * -s
            z = zc + (c - 1) * 1.38
            m.box(x - 0.55, y1 + 0.35, z - 0.5, x + 0.55, y1 + 0.5, z + 0.5, KEY, faces={'bottom': None})
    # the disc in its ring
    dx = xd - s * 2.7
    m.cylinder(dx, zc, 1.95, y1, y1 + 0.12, KEYF, segments=24, bottom=False)
    m.cylinder(dx, zc, 1.6, y1 + 0.12, y1 + 0.3, DISC, segments=24, bottom=False)


BX = HX - 1.0
controller(-BX, -VX - 0.6)
controller(VX + 0.6, BX)

feet(m, [(x, z) for x in (-18.0, 18.0) for z in (-7.5, 7.5)], FOOT)
