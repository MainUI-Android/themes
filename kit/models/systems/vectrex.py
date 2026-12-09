# SPDX-License-Identifier: GPL-3.0-or-later
"""GCE / Milton Bradley Vectrex (1982), low-poly.

Real size about 24.4 x 35 x 30 cm (W x H x D): an upright black cabinet with its own 9-inch
portrait vector monitor; shape from a photo from the front right. What makes it read as
the Vectrex:
  * the tall black box, taller than wide, its top band standing out over the front like a
    hood, a thin light stripe along it
  * the big portrait screen sunk deep in the cabinet: a thin frame round a wide opening,
    the tunnel walls narrowing to the dark tube far inside
  * the slot under the frame where the controller is stowed, the cartridge slot low in the
    right side, the top bevelled down at the back

The controller is not modelled. Front faces +Z, origin at the bottom centre.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import Mat, Model  # noqa: E402
from _consoles_80s import FRONT, SIDE, face_with_hole, rect, rounded, sweep  # noqa: E402

SUBJECT = "GCE Vectrex (1982), black"
REFS = ["File:Vectrex-Console-Set.jpg"]
VIEW = (24, 14)
FLAT = (0, 6)

BODY = Mat('shell', (44, 40, 37))        # black cabinet, a little warm
TUNNEL = Mat('trim', (66, 60, 54))       # the walls round the screen
TUBE = Mat('screen', (30, 38, 52))       # the dark tube
EDGE = Mat('trim', (96, 98, 104))        # the tube's rim
STRIPE = Mat('accent', (196, 194, 182))  # the light stripe along the hood
SLOT = Mat('hole', (10, 9, 8))
FOOT = Mat('trim', (16, 15, 14))

m = Model('vectrex')

HX = 12.2                  # half width
H = 35.0
ZF, ZB = 15.0, -15.0       # hood front / back
YH = 31.7                  # bottom of the hood band
ZW = ZF - 1.2              # the frame's face, behind the hood
YW = 4.2                   # bottom of the cabinet: the legs and the controller slot under it
R = 1.5                    # the hood's rounded top front edge
ZT, YR = ZB + 6.0, H - 5.0  # the rear chamfer
PROF = ([(ZB, YW), (ZW, YW), (ZW, YH), (ZF, YH)] +
        [(ZF - R + R * math.cos(math.radians(a)), H - R + R * math.sin(math.radians(a))) for a in (0, 30, 60, 90)] +
        [(ZT, H), (ZB, YR)])

# the opening in the frame, and the tube deep inside
OX, OY0, OY1 = 11.2, 8.4, 31.4
SX, SY0, SY1 = 8.0, 8.1, 30.1
SD = 9.0

# ---------------------------------------------------------------- cabinet
sweep(m, PROF, -HX, HX, BODY, cols={0: FOOT}, skip={1})
front = FRONT(ZW)
face_with_hole(front, m, rect(-HX, YW, HX, YH), rounded(-OX, OY0, OX, OY1, 1.4, 3), BODY)

# the tunnel: walls from the opening to the tube
win = rounded(-OX, OY0, OX, OY1, 1.4, 3)
tube = rounded(-SX, SY0, SX, SY1, 1.0, 3)
n = len(win)
for i in range(n):
    (a0, b0), (a1, b1) = win[i], win[(i + 1) % n]
    (c0, d0), (c1, d1) = tube[i], tube[(i + 1) % n]
    m.polygon([(a0, b0, ZW), (c0, d0, ZW - SD), (c1, d1, ZW - SD), (a1, b1, ZW)], TUNNEL,
              normal=(-(b1 - b0), a1 - a0, 0.6 * math.hypot(a1 - a0, b1 - b0)))
m.polygon([(x, y, ZW - SD) for x, y in tube], EDGE, normal=(0, 0, 1))
m.polygon([(x, y, ZW - SD + 0.05) for x, y in rounded(-SX + 0.45, SY0 + 0.45, SX - 0.45, SY1 - 0.45, 0.8, 3)],
          TUBE, normal=(0, 0, 1))

# the base: two legs at the sides, the controller slot between them, solid behind it
LX0, LX1 = HX - 3.7, HX - 1.4
CD = 10.0
m.box(-LX1, 0.0, ZB + 1.5, LX1, YW, ZW - CD, BODY, faces={'front': SLOT, 'top': None})
for sx in (-1, 1):
    x0, x1 = (LX0, LX1) if sx > 0 else (-LX1, -LX0)
    m.box(x0, 0.0, ZW - CD, x1, YW, ZW - 1.5, BODY, faces={'top': None, 'back': None})
m.polygon([(-HX, YW - 0.01, ZW), (HX, YW - 0.01, ZW), (HX, YW - 0.01, ZB), (-HX, YW - 0.01, ZB)],
          SLOT, normal=(0, -1, 0))

# the light stripe along the hood band
FRONT(ZF).decal(m, rect(-HX + 0.9, YH + 0.35, HX - 0.9, YH + 0.7), STRIPE)

# the cartridge slot low in the right side, near the front
SIDE(HX).decal(m, rect(ZW - 2.8, YW + 0.4, ZW - 1.4, YW + 6.4), SLOT)
# vents in the back
for k in range(8):
    m.polygon([(x, y, ZB - 0.02) for x, y in rect(-8.0, 12.0 + k * 1.4, 8.0, 12.6 + k * 1.4)], SLOT,
              normal=(0, 0, -1))
