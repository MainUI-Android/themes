# SPDX-License-Identifier: GPL-3.0-or-later
"""Fairchild Channel F (Video Entertainment System, model 1, 1976), low-poly.

Real size about 37 x 11.6 x 35 cm (W x H x D). What makes it read as the Channel F:
  * the walnut wood-grain case: the band along the bottom of the front and the two side
    walls
  * the black top: flat, with its pair of thin stripes across the back, then the
    controllers' storage lid sloping down to the low back
  * the front: on the left, under the lid's grey front face, the recessed ledge with the
    yellow RESET and the four cream console buttons; on the right, the cartridge bay cut up
    to the lid's edge, the ribbed black flap with its label plate, the eject bar under it

Front faces +Z, origin at the bottom centre.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import Mat, Model  # noqa: E402
from _consoles_early import Slope, feet, grain, rect, sweep  # noqa: E402

SUBJECT = "Fairchild Channel F (model 1, 1976), wood grain and black"
REFS = ["File:Fairchild-Channel-F.jpg"]
VIEW = (22, 30)
FLAT = (20, 35)
FOV = 20

LID = Mat('shell', (60, 60, 63))          # black lid and front panels
FACE = Mat('shell2', (104, 104, 112))       # the lid's grey front face
WOOD = Mat('wood', (98, 66, 52))
GRAIN = Mat('wood', (66, 42, 32))
GRAIN2 = Mat('wood', (124, 88, 70))
DARK = Mat('trim', (26, 26, 28))          # ledge, flap, recesses
STRIPE = Mat('trim', (150, 146, 136))     # the lid's thin stripes
RESET = Mat('accent', (231, 200, 58))     # yellow RESET
KEY = Mat('button', (226, 216, 182))      # cream console buttons
PLATE = Mat('label', (40, 38, 36))        # flap's label plate
EDGE = Mat('trim', (178, 160, 110))       # gold rim of the label plate
HOLE = Mat('hole', (10, 10, 10))
FOOT = Mat('trim', (12, 12, 12))

HX, HZ = 18.5, 17.5
SIDE = 1.1                # side wall thickness
YW = 3.8                  # top of the front wood band
YF = 11.4                 # the lid's front top edge
ZF = HZ - 0.15            # the lid's front face
ZT, YT = -7.5, 11.6       # the back of the flat top, where the storage lid slopes down
YU = 7.0                  # underside of the lid's front face (left part)
YC = 10.3                 # top of the cartridge bay
XS = 5.0                  # where the button ledge ends and the cartridge bay begins

TOP_BACK = [(ZF, YF), (ZF - 0.5, YF + 0.2), (ZT, YT), (-HZ, 3.2)]
P_LEFT = [(-HZ, 0.0), (HZ, 0.0), (HZ, YW), (HZ - 0.8, YW), (HZ - 3.4, YW + 1.6), (HZ - 3.4, YU),
          (ZF, YU)] + TOP_BACK
P_CART = [(-HZ, 0.0), (HZ, 0.0), (HZ, YW), (HZ - 1.6, YW), (HZ - 1.6, YW + 0.7), (HZ - 4.0, YC - 0.7),
          (HZ - 4.0, YC), (ZF, YC)] + TOP_BACK
P_SIDE = [(-HZ, 0.0), (HZ, 0.0), (HZ, YF), (ZF - 0.5, YF + 0.2), (ZT, YT), (-HZ, 3.2)]

m = Model('channelf')

# ---------------------------------------------------------------- case
IX = HX - SIDE
sweep(m, P_LEFT, -IX, XS, LID, cols={1: WOOD, 3: DARK, 4: DARK, 5: DARK, 6: FACE}, left=False)
sweep(m, P_CART, XS, IX, LID, cols={1: WOOD, 2: DARK, 3: DARK, 4: DARK, 5: DARK, 6: DARK},
      right=False)
# the wood side walls
sweep(m, P_SIDE, -HX, -IX, WOOD, cols={2: LID, 3: LID, 4: LID})
sweep(m, P_SIDE, IX, HX, WOOD, cols={2: LID, 3: LID, 4: LID})
for x0, x1, nx in ((-HX, -IX, -1), (IX, HX, 1)):
    xs = x1 if nx > 0 else x0
    grain(m, lambda z, y, xs=xs, nx=nx: (xs + 0.03 * nx, y, z), (nx, 0, 0), -HZ, HZ, 0.0, YF,
          [(1.0, 0.2, -HZ + 1, 9.0, 0.3), (2.6, 0.16, -10.0, HZ, 0.3), (4.4, 0.22, -6.0, 11.0, 0.4),
           (6.4, 0.16, -2.0, HZ, 0.3), (8.4, 0.2, 1.0, HZ, 0.35), (10.6, 0.16, 6.0, HZ, 0.3)],
          [GRAIN, GRAIN2])
grain(m, lambda x, y: (x, y, HZ + 0.03), (0, 0, 1), -IX, IX, 0.0, YW,
      [(0.7, 0.14, -IX, 6.0, 0.15), (1.6, 0.1, -10.0, IX, 0.15), (2.5, 0.14, -IX, 3.0, 0.15),
       (3.2, 0.1, -2.0, IX, 0.12)],
      [GRAIN, GRAIN2])

# the lid's stripes along the back, the logo's plate at their left
top = Slope((ZF - 0.5, YF + 0.3), (ZT, YT))
L = top.length
for u in (L - 2.6, L - 2.1):
    top.decal(m, rect(-13.5, u, 15.5, u + 0.14), STRIPE)
top.decal(m, rect(-12.0, L - 2.9, -8.0, L - 1.8), STRIPE, lift=0.05)

# RESET and the four console buttons on the ledge
ledge = Slope((HZ - 0.8, YW), (HZ - 3.4, YW + 1.6))
lu = ledge.length / 2
ledge.decal(m, rect(-11.2, lu - 1.1, 1.4, lu + 1.1), DARK, lift=0.02)
for k in range(5):
    x = -9.9 + k * 2.5
    ledge.block(m, x - 0.8, x + 0.8, lu - 0.75, lu + 0.75, 0.0, 0.35, RESET if k == 0 else KEY)

# the cartridge flap with its label plate, the eject bar under it
flap = Slope((HZ - 1.6, YW + 0.7), (HZ - 4.0, YC - 0.7))
fl = flap.length
for k in range(8):
    u = 2.6 + k * (fl - 2.9) / 8
    flap.decal(m, rect(XS + 1.2, u, IX - 1.6, u + 0.16), HOLE)
flap.decal(m, rect(XS + 2.6, 0.3, IX - 3.2, 2.2), EDGE, lift=0.05)
flap.decal(m, rect(XS + 2.75, 0.42, IX - 3.35, 2.08), PLATE, lift=0.07)
m.box(XS + 1.4, YW, HZ - 1.4, IX - 1.6, YW + 0.45, HZ - 0.4, LID, faces={'bottom': None})

feet(m, [(x, z) for x in (-16.0, 16.0) for z in (-15.0, 15.0)], FOOT)
