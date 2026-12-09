# SPDX-License-Identifier: GPL-3.0-or-later
"""Sega Master System (model 1, 1986): black, 36.5 x 7.0 x 17.0 cm (W x H x D).

What makes it read as the Master System model 1:
  * a long, low black case: a 4 cm front face (a red pinstripe along its top edge, a
    groove over the set-back lower band), the top rising gently to 7 cm at the back
  * big sloped facets on both ends, narrow at the front and wide at the back, falling to
    low end walls covered in vertical vent slats
  * the red control panel on the right half of the top, from the front edge back to the
    cartridge slot: the white-edged black "play" triangle, the small black button, and a
    black strip with the PAUSE and RESET keys near its back
  * the cartridge slot right behind it: a raised black frame with the grey dust flap
  * the small red badge at the left of the front face; in the lower band the port flap,
    the two controller ports and the recessed card slot right of centre
Proportions follow the owner's lineup photo from the front right (about 20, 34); the
layout of the panel and the front follows the larger studio photo too.
"""
import math

from models import module
from model import Mat, Model

S = module('_sega_8bit')
face = S.face

SUBJECT = "Sega Master System (model 1), black with the red control panel"
REFS = ["user-supplied lineup photo: Master System model 1 with its pad, white background",
        "user-supplied lineup photo: Master System model 1 with its pad (studio photo on white)",
        "user-supplied lineup photo: Master System model 1, dark background"]
VIEW = (22, 40)
FLAT = (16, 48)
FOV = 18

BODY = Mat('shell', (36, 36, 39))        # black plastic
FACET = Mat('shell2', (62, 62, 67))      # the end facets (they catch the light)
LOWER = Mat('trim', (22, 22, 24))        # recessed lower front band, plinth
DARK = Mat('hole', (10, 10, 12))         # ports, slots, vents
RED = Mat('accent', (200, 36, 38))       # control panel, pinstripe, badge
FLAP = Mat('shell2', (106, 106, 110))    # grey dust flap of the cartridge slot
WHITE = Mat('label', (232, 228, 228))    # white edging on the panel
KEY = Mat('button', (16, 16, 18))        # the black triangle, button and keys

W2 = 18.25                 # half width
ZF, ZB = 8.5, -8.5         # front, back
YF = 4.0                   # top of the front face and of the end walls at the front
YEB = 5.0                  # top of the end walls at the back
YB = 4.8                   # top of the back face
ZT0, YT0 = 7.25, 4.75      # front edge of the top (behind the front bevel)
ZT1, YT1 = -4.9, 7.0       # back edge of the top
XT0, XT1 = 17.4, 11.6      # half width of the top at the front and at the back
YG = 2.2                   # the groove between the upper front face and the lower band
ZL = 7.95                  # face of the lower band (set back)
YP = 0.45                  # top of the plinth

TOP = S.Plane(ZT0, YT0, ZT1, YT1)
BEV = S.Plane(ZF, YF, ZT0, YT0)

m = Model('mastersystem')

# ------------------------------------------------------------------ body
m.box(-W2 + 0.3, 0, ZB + 0.3, W2 - 0.3, YP, ZL - 0.3, LOWER, faces={'top': None})
for sx in (-1, 1):
    face(m, [(sx * W2, YP, ZF), (sx * W2, YP, ZB), (sx * W2, YEB, ZB), (sx * W2, YF, ZF)], BODY, (sx, 0, 0))
    a, b = (sx * W2, YF, ZF), (sx * W2, YEB, ZB)
    c, d = (sx * XT1, YT1, ZT1), (sx * XT0, YT0, ZT0)
    face(m, [a, b, c], FACET, (sx, 1, 0))
    face(m, [a, c, d], FACET, (sx, 1, 0))
    face(m, [b, (sx * XT1, YB, ZB), c], FACET, (sx, 1, -0.3))
face(m, [(-W2, YP, ZB), (W2, YP, ZB), (W2, YP, ZF), (-W2, YP, ZF)], LOWER, (0, -1, 0))
CX0, CX1, CY0, CY1, CD = 3.5, 8.0, 0.5, 2.1, 0.8           # the recessed card slot in the lower band
for xa, xb, ya, yb in ((-W2, CX0, YP, YG), (CX1, W2, YP, YG), (CX0, CX1, YP, CY0), (CX0, CX1, CY1, YG)):
    face(m, [(xa, ya, ZL), (xb, ya, ZL), (xb, yb, ZL), (xa, yb, ZL)], LOWER, (0, 0, 1))
face(m, [(-W2, YG, ZL), (W2, YG, ZL), (W2, YG, ZF), (-W2, YG, ZF)], DARK, (0, -1, 0))
for sx in (-1, 1):                                          # the end walls beside the set-back band
    face(m, [(sx * W2, YP, ZL), (sx * W2, YP, ZF), (sx * W2, YG, ZF), (sx * W2, YG, ZL)], BODY, (sx, 0, 0))
face(m, [(-W2, YG, ZF), (W2, YG, ZF), (W2, YF, ZF), (-W2, YF, ZF)], BODY, (0, 0, 1))
face(m, [(-W2, YP, ZB), (W2, YP, ZB), (W2, YEB, ZB), (XT1, YB, ZB), (-XT1, YB, ZB), (-W2, YEB, ZB)], BODY, (0, 0, -1))
face(m, [(-XT1, YB, ZB), (XT1, YB, ZB), (XT1, YT1, ZT1), (-XT1, YT1, ZT1)], BODY, (0, 1, -1))
face(m, [(-W2, YF, ZF), (W2, YF, ZF), (XT0, YT0, ZT0), (-XT0, YT0, ZT0)], BODY, (0, 1, 1))
face(m, [(-XT0, YT0, ZT0), (XT0, YT0, ZT0), (XT1, YT1, ZT1), (-XT1, YT1, ZT1)], BODY, (0, 1, 0))

# ------------------------------------------------------------------ front
# the red pinstripe along the front bevel, full width
BEV.poly(m, [(-W2 + 0.1, 8.32), (W2 - 0.1, 8.32), (W2 - 0.35, 8.12), (-W2 + 0.35, 8.12)], RED)
m.decal_xy([(-15.4, 2.75), (-12.0, 2.75), (-12.0, 3.35), (-15.4, 3.35)], ZF, RED)          # badge
m.decal_xy([(-15.6, 0.7), (-12.6, 0.7), (-12.6, 2.05), (-15.6, 2.05)], ZL, Mat('shell2', (58, 58, 62)))   # port flap
for cx in (-1.6, 1.6):                                      # controller ports
    m.decal_xy([(cx - 1.05, 0.8), (cx + 1.05, 0.8), (cx + 1.05, 1.8), (cx - 1.05, 1.8)], ZL, DARK)
zc = ZL - CD
face(m, [(CX0, CY0, zc), (CX1, CY0, zc), (CX1, CY1, zc), (CX0, CY1, zc)], DARK, (0, 0, 1))
face(m, [(CX0, CY0, ZL), (CX1, CY0, ZL), (CX1, CY0, zc), (CX0, CY0, zc)], LOWER, (0, 1, 0))
face(m, [(CX0, CY1, zc), (CX1, CY1, zc), (CX1, CY1, ZL), (CX0, CY1, ZL)], DARK, (0, -1, 0))
face(m, [(CX0, CY0, zc), (CX0, CY1, zc), (CX0, CY1, ZL), (CX0, CY0, ZL)], LOWER, (1, 0, 0))
face(m, [(CX1, CY0, ZL), (CX1, CY1, ZL), (CX1, CY1, zc), (CX1, CY0, zc)], LOWER, (-1, 0, 0))

# vent slats on the end walls
for sx in (-1, 1):
    x = sx * (W2 + 0.02)
    for i in range(18):
        z0 = ZF - 1.0 - i * 0.86
        top = YF + (YEB - YF) * (ZF - z0) / (ZF - ZB) - 0.55
        face(m, [(x, 1.0, z0), (x, 1.0, z0 - 0.34), (x, top, z0 - 0.34), (x, top, z0)], DARK, (sx, 0, 0))

# ------------------------------------------------------------------ the control panel
X0, X1 = 0.6, 10.9
TOP.rect(m, X0, -3.0, X1, 7.15, RED)
TOP.rect(m, X0, -1.7, X1, -0.35, KEY, 0.04)                  # black strip with PAUSE / RESET
for xa, xb in ((1.5, 5.4), (6.1, 10.0)):
    TOP.rect(m, xa, -1.5, xb, -0.55, WHITE, 0.06)
    TOP.rect(m, xa + 0.13, -1.37, xb - 0.13, -0.68, KEY, 0.08)
TOP.poly(m, [(2.4, 1.2), (2.4, 4.6), (6.5, 2.9)], WHITE, 0.06)      # the "play" triangle
TOP.block(m, [(2.75, 1.75), (2.75, 4.05), (5.65, 2.9)], 0.1, KEY, lift=0.06)
TOP.rect(m, 8.0, 2.2, 10.3, 3.9, WHITE, 0.06)               # the small black button
TOP.block(m, [(8.22, 2.42), (10.08, 2.42), (10.08, 3.68), (8.22, 3.68)], 0.1, KEY, lift=0.06)
TOP.rect(m, 2.4, 0.5, 4.2, 0.8, WHITE, 0.06)                # white tabs above and below the triangle
TOP.rect(m, 3.4, 5.0, 5.2, 5.3, WHITE, 0.06)

# ------------------------------------------------------------------ cartridge slot
SX0, SX1, SZ0, SZ1, SH = 0.9, 11.7, -4.75, -3.0, 0.7
TOP.block(m, [(SX0, SZ0), (SX1, SZ0), (SX1, SZ1), (SX0, SZ1)], SH, BODY)
TOP.rect(m, SX0 + 0.35, SZ0 + 0.3, SX1 - 0.35, SZ1 - 0.35, DARK, SH + 0.02)
TOP.rect(m, SX0 + 0.5, SZ0 + 0.4, SX1 - 0.5, SZ0 + 1.2, FLAP, SH + 0.04)

# ------------------------------------------------------------------ back ports
for cx, r in ((-3.5, 0.6), (-6.9, 0.42), (-8.8, 0.3)):
    pts = [(cx + r * math.cos(math.radians(a)), 2.3 + r * math.sin(math.radians(a))) for a in range(0, 360, 60)]
    face(m, [(x, y, ZB - 0.02) for x, y in pts], DARK, (0, 0, -1))
face(m, [(-5.6, 2.0, ZB - 0.02), (-5.0, 2.0, ZB - 0.02), (-5.0, 2.6, ZB - 0.02), (-5.6, 2.6, ZB - 0.02)], DARK, (0, 0, -1))
