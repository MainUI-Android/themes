# SPDX-License-Identifier: GPL-3.0-or-later
"""Philips CD-i 210/220 (1991), the grey front-loading player, low-poly.

Real size 32 x 7.6 x 27.5 cm (W x H x D), on four low feet. Front faces +Z, origin at the
bottom centre. What makes it read as the CD-i:
  * the low, wide, flat dark-grey box of a hi-fi CD player, its top a plain sheet with
    two vent grilles: a strip along the back edge and a block along the right edge
  * the front in two bands: above, the disc drawer across the left 37 %, the long
    smoked display window and three square buttons at the right; below, the row of
    small round knobs and sockets at the left and two more under the square buttons
  * vent slots in the right side near the front
No text or logos (the Philips name's place on the lower right is left plain).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import Mat, Model  # noqa: E402
from _consoles_90s import FRONT, SIDE, TOP, rect, sweep  # noqa: E402

SUBJECT = "Philips CD-i 210/220 (1991), grey front-loader"
REFS = ["owner-supplied photo: CD-i 210/220 front-loader from the front right, on white",
        "owner-supplied photo: CD-i 220/910-style grey front-loader from the front"]
VIEW = (26, 26)
FLAT = (0, 28)
FOV = 24

CASE = Mat('shell', (112, 113, 117))     # the grey cover
PANEL = Mat('shell2', (98, 99, 103))     # the front panel
SEAM = Mat('trim', (64, 65, 68))         # seams between the bands and round the drawer
DRAWER = Mat('trim', (84, 85, 89))       # disc drawer face
WINDOW = Mat('screen', (26, 27, 30))     # smoked display window
KEY = Mat('button', (92, 93, 97))        # the three square buttons
KNOB = Mat('button', (30, 30, 32))       # small round knobs / sockets
VENT = Mat('hole', (70, 71, 74))
FOOT = Mat('trim', (40, 40, 42))
BADGE = Mat('label', (124, 125, 130))    # the disc badge on the drawer

m = Model('cdimono1')

W2 = 16.0
H = 7.6
Y0 = 0.45                 # feet height
ZB, ZF = -13.75, 13.25    # cover back / front; the panel stands 0.5 proud of it
ZP = ZF + 0.5

# ---------------------------------------------------------------- cover (side profile swept)
prof = [(ZB, Y0), (ZF, Y0), (ZF, H - 0.15), (ZF - 0.15, H), (ZB + 0.15, H), (ZB, H - 0.15)]
sweep(m, prof, -W2, W2, CASE, cols={0: FOOT})

# ---------------------------------------------------------------- front panel
panel = [(ZF, Y0 + 0.05), (ZP, Y0 + 0.05), (ZP, H - 0.25), (ZF, H - 0.1)]
sweep(m, panel, -W2 + 0.05, W2 - 0.05, PANEL, cols={0: FOOT}, skip=(3,))
fr = FRONT(ZP)
fr.decal(m, rect(-W2 + 0.05, 3.05, W2 - 0.05, 3.15), SEAM, lift=0.01)          # band seam
# upper band: drawer, window, square buttons
fr.box(m, -15.3, 3.35, -3.5, 7.15, 0.0, 0.05, SEAM)
fr.box(m, -15.15, 3.45, -3.65, 7.05, 0.05, 0.25, DRAWER)
fr.decal(m, rect(-10.1, 4.3, -9.1, 5.3), BADGE, lift=0.27)
fr.decal(m, rect(-15.15, 6.65, -3.65, 7.05), PANEL, lift=0.27)                 # drawer's top lip
fr.decal(m, rect(-2.9, 3.45, 8.7, 6.95), SEAM, lift=0.02)
fr.decal(m, rect(-2.7, 3.6, 8.5, 6.8), WINDOW, lift=0.04)
for a in (9.0, 11.1, 13.2):
    fr.box(m, a, 3.45, a + 1.85, 6.95, 0.0, 0.18, KEY)
    fr.decal(m, rect(a + 0.7, 5.0, a + 1.15, 5.3), SEAM, lift=0.2)
# lower band: knobs and sockets
for a, r in ((-12.2, 0.32), (-9.5, 0.3), (-7.6, 0.3), (-5.8, 0.36), (-2.8, 0.26), (11.9, 0.26), (14.1, 0.26)):
    fr.disc(m, a, 2.3, r, 0.0, 0.12, KNOB, n=10)
fr.decal(m, rect(12.4, 0.75, 15.2, 1.05), BADGE, lift=0.02)

# ---------------------------------------------------------------- vents
top = TOP(H)
for k in range(60):                                    # strip along the back edge
    a = -14.85 + 0.5 * k
    top.decal(m, rect(a, 11.9, a + 0.2, 13.15), VENT)
for k in range(12):                                    # fine grille along the right edge
    a = 11.4 + 0.3 * k
    top.decal(m, rect(a, -1.6, a + 0.12, 11.2), VENT)
side = SIDE(W2)
for k in range(9):                                     # right side, near the front
    a = -12.6 + 0.5 * k
    side.decal(m, rect(a, 1.6, a + 0.24, 6.0), VENT)
side.disc(m, 11.5, 6.0, 0.25, 0.0, 0.02, SEAM, n=8)    # screw

# ---------------------------------------------------------------- feet
for sx in (-1, 1):
    for z in (ZB + 2.5, ZF - 2.5):
        m.cylinder(sx * (W2 - 2.5), z, 1.0, 0.0, Y0, FOOT, segments=10, bottom=False)
