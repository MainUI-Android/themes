# SPDX-License-Identifier: GPL-3.0-or-later
"""Sony PlayStation Vita (PCH-1000, the OLED launch model), black, low-poly.

Real size 18.2 x 8.35 x 1.86 cm. Stands upright, screen facing +Z. Layout measured on the
photo's front plane (rectified on the screen's corners). What makes it read as the Vita
(and not the PSP):
  * a black slab, longer, taller and thinner than the PSP, its ends near half-ellipses; one
    flat black front with a thin chrome line round its edge
  * the big 5 in screen (11.05 x 6.26 cm) in the middle, the controls close beside it
  * TWO small thumbsticks with chrome rings, one under each control group (the PSP has one
    flat nub); each group sits in a peanut-shaped dark plate with its stick
  * left: four arrow keys above the left stick; right: the diamond of face buttons above
    the right stick, the front camera at its upper left
  * the six-hole speaker grilles outside the sticks; the PS button (a pill) bottom left;
    SELECT and START bottom right
  * chrome at the top corners (L / R) and in the scooped-out bottom corners
  * back: the rear touch pad filling the middle
"""
import math

from models import module
from model import Mat, Model

S = module('_sony_portable')

SUBJECT = "Sony PlayStation Vita (PCH-1000, OLED), black"
REFS = ["File:PlayStation-Vita-1101-FL.jpg"]
VIEW = (22, 14)
FLAT = (0, 0)
FOV = 24

FRONT = Mat('shell', (42, 42, 46))         # the black front
BACK = Mat('shell', (34, 34, 38))          # edge and back
CHROME = Mat('metal', (196, 198, 200))     # chrome line, top corners, bottom corner scoops
PLATE = Mat('trim', (28, 28, 31))          # the plates round each control group
SCREEN = Mat('screen', (70, 71, 74))       # the OLED, off
KEY = Mat('button', (52, 52, 56))          # D-pad, face buttons, PS, SELECT, START
CAP = Mat('button', (30, 30, 33))          # stick caps
DIMPLE = Mat('button', (22, 22, 25))       # their dished middle
WELL = Mat('hole', (14, 14, 16))           # round the sticks, speaker holes
LENS = Mat('trim', (78, 82, 80))           # front camera ring
PAD = Mat('trim', (26, 26, 30))            # rear touch pad

HW, H = 9.1, 8.35
YC = 4.6                                   # height of the widest point
XT, XB = 5.7, 5.6
NT, NB = 2.3, 2.0
ZB, ZF = -0.93, 0.93
ZP = 0.45                                  # back of the front panel
SH, T0 = 0.26, 48                          # chrome corner pieces: depth, where they start (degrees)
NOTCH_Y, NOTCH_X = 1.1, 6.05               # top and inner end of the bottom corner scoops
PANEL_Y = 0.0

m = Model('psvita')


def top_right():
    """The right end from the widest point up to the top edge, and how far each point is cut
    back for the chrome corner piece."""
    rx, ry = HW - XT, H - YC
    a = S.se_arc(XT, YC, rx, ry, 0, T0, 7, NT)
    b = S.se_arc(XT, YC, rx, ry, T0, 90, 6, NT)
    return a + b + [(XT - 0.12, H)], [0.0] * len(a) + [SH] * len(b) + [0.0]


def bottom_left(notch):
    rx, ry = HW - XB, YC
    if not notch:
        return S.se_arc(-XB, YC, rx, ry, 180, 270, 12, NB)
    t = 180 + math.degrees(math.asin((YC - NOTCH_Y) / YC))
    return (S.thin(S.se_arc(-XB, YC, rx, ry, 180, t, 8, NB), 0.3)
            + [(-NOTCH_X - 0.2, NOTCH_Y), (-NOTCH_X + 0.05, NOTCH_Y - 0.1), (-NOTCH_X + 0.15, NOTCH_Y - 0.35),
               (-NOTCH_X + 0.2, PANEL_Y + 0.28), (-NOTCH_X + 0.35, PANEL_Y)])


def outline(notch):
    """(points, cuts) of the whole outline, counter-clockwise from the rightmost point."""
    tr, ct = top_right()
    bl = bottom_left(notch)
    pts = tr + [(-x, y) for x, y in reversed(tr)] + bl[1:] + [(-x, y) for x, y in reversed(bl)][:-1]
    return pts, ct + list(reversed(ct)) + [0.0] * (2 * len(bl) - 2)


BODY_OUT, _ = outline(False)
PANEL_OUT, CUTS = outline(True)

# ---------------------------------------------------------------- body
S.slab(m, S.dedupe(BODY_OUT), S.rounded(ZB, 0.8, ZP, 0.0, 4),
       BACK, back=BACK, front=CHROME)
S.slab(m, PANEL_OUT, [(ZP, 0.0), (ZF - 0.27, 0.0)] + S.bevel(ZF - 0.2, ZF, 0.16),
       [BACK, CHROME] + [FRONT] * 2, back=False, front=FRONT, extra=CUTS)

# chrome on the top corners, a step below the front
zone = S.first_run(CUTS)
outer = S.offset(PANEL_OUT, [-0.02 if c else 0.0 for c in CUTS])
inner = S.offset(PANEL_OUT, CUTS)
corner = [outer[i] for i in zone] + [PANEL_OUT[zone[-1] + 1]] + [inner[i] for i in reversed(zone)]
for pts in (corner, S.mirror(corner)):
    S.slab(m, pts, [(-0.5, 0.04), (-0.44, 0.0), (ZF - 0.1, 0.0)], CHROME)

# ---------------------------------------------------------------- front
Y0 = 1.39                                  # screen bottom
S.front_decal(m, S.rect(-5.525, Y0, 5.525, Y0 + 6.26), ZF, SCREEN, lift=0.02)

DX, DY = -7.42, 5.55                       # D-pad, left stick
LX, LY = -6.94, 3.32
FX, FY = 7.4, 5.5                          # face buttons, right stick
RX, RY = 6.94, 3.28
S.front_decal(m, S.blob([(DX, DY, 1.25), (LX, LY, 0.95)], 0.8, 44), ZF, PLATE, lift=0.01)
S.front_decal(m, S.blob([(FX, FY, 1.25), (RX, RY, 0.95)], 0.8, 44), ZF, PLATE, lift=0.01)

S.arrow_keys(m, DX, DY, ZF, 0.8, 0.2, 1.0, 0.16, KEY, tip=0.5)
S.face_buttons(m, FX, FY, ZF, 0.74, 0.33, 0.16, KEY, seg=12)
for x, y in ((LX, LY), (RX, RY)):
    S.stick(m, x, y, ZF, 0.58, 0.34, CAP, WELL, rim=CHROME, dimple=DIMPLE, seg=16)

S.raised(m, S.pill(-7.09, 1.72, 1.22, 0.58), ZF, 0.06, KEY)              # PS button
for x in (6.61, 7.59):                                                    # SELECT, START
    S.raised(m, S.pill(x, 1.66, 0.78, 0.34), ZF, 0.05, KEY)
S.front_decal(m, S.circle(6.5, 6.67, 0.17, 10), ZF, LENS, lift=0.02)     # front camera
S.front_decal(m, S.circle(6.5, 6.67, 0.08, 8), ZF, WELL, lift=0.03)
for sx in (-1, 1):                                                        # speakers
    S.dots(m, [(sx * x, y) for x, y in S.grid(8.09, 3.04, 0.3, 0.27, 3, 2)], ZF, 0.065, WELL)

# ---------------------------------------------------------------- back: touch pad
S.back_decal(m, S.rrect(-6.0, 1.4, 6.0, 7.0, 0.5, 2), ZB, PAD)
