# SPDX-License-Identifier: GPL-3.0-or-later
"""Sony PSP (PSP-1000, the launch model), piano black, low-poly.

Real size 17.0 x 7.4 x 2.3 cm. Stands upright, screen facing +Z. Shape and layout from the
front photo (held in a hand, so matched by eye). What makes it read as the PSP-1000:
  * a long black slab whose ends are big rounded arcs, fuller at the top than at the bottom,
    with a rounded front edge and a thin silver frame round the middle of the edge
  * the wide screen (9.8 x 5.55 cm window) filling the middle, close under the top edge
  * left: four separate arrow keys in a round well, and under it the flat round analog nub
  * right: the diamond of four round face buttons on a thin ring
  * the row of small keys along the bottom: HOME, volume - and +; screen, sound, SELECT and
    START; the power light high on the right end
  * the clear L and R buttons on the top corners, a step below the top edge
  * the front panel cut back at the bottom corners over the silver frame (the speakers)
  * back: the UMD door with its window in the middle
"""
import math

from models import module
from model import Mat, Model

S = module('_sony_portable')

SUBJECT = "Sony PSP (PSP-1000), piano black"
REFS = ["File:PSP In Hand Front.JPG"]
VIEW = (24, 14)
FLAT = (0, 0)

BODY = Mat('shell', (30, 30, 35))          # piano black front panel and back
FRAME = Mat('shell2', (168, 170, 172))     # the silver frame round the edge
SCREEN = Mat('screen', (62, 67, 78))       # the LCD, off
WELL = Mat('trim', (16, 16, 20))           # D-pad well, ring round the nub, seams
KEY = Mat('button', (46, 46, 52))          # arrow keys, face buttons, the row of keys
NUB = Mat('button', (64, 64, 68))          # the analog nub
CLEAR = Mat('button', (156, 160, 162))     # the clear L / R buttons
SLOT = Mat('hole', (12, 12, 14))           # speakers, LED windows
JACK = Mat('accent', (196, 138, 20))       # the yellow part in the right corner
LED = Mat('light', (90, 210, 120))         # power light
UMD = Mat('trim', (22, 22, 26))            # UMD door window (back)

HW, H = 8.5, 7.4                           # half width, height
YC = 3.6                                   # height of the widest point
XT, XB = 5.6, 7.0                          # where the top / bottom edges start to curve
NT = NB = 2.5
ZB, ZF = -1.15, 1.15
ZP = 0.5                                   # back of the front panel
SH = 0.3                                   # depth of the L / R step
T_SH = 52                                  # where L / R end on the corner curve (degrees)
NOTCH_Y, PANEL_Y = 0.9, 0.3                # bottom of the front panel in / between the corner cuts
NOTCH_X = 6.05                             # where the corner cuts start

m = Model('psp')


def top_right():
    """The right end from the widest point up to the top edge, and how far each point is cut
    back for R (the step round the corner)."""
    rx, ry = HW - XT, H - YC
    a = S.se_arc(XT, YC, rx, ry, 0, T_SH, 8, NT)
    b = S.se_arc(XT, YC, rx, ry, T_SH, 90, 5, NT)
    return a + b + [(XT - 0.18, H)], [0.0] * len(a) + [SH] * len(b) + [0.0]


def bottom_left(notch):
    """The left end from the widest point down to the bottom edge."""
    rx, ry = HW - XB, YC
    if not notch:
        return S.se_arc(-XB, YC, rx, ry, 180, 270, 10, NB)
    # the curve down to the top of the corner cut
    s = ((YC - NOTCH_Y) / YC) ** (NB / 2.0)
    t = 180 + math.degrees(math.asin(min(1.0, s)))
    return (S.thin(S.se_arc(-XB, YC, rx, ry, 180, t, 8, NB), 0.3)
            + [(-NOTCH_X, NOTCH_Y), (-NOTCH_X + 0.3, PANEL_Y)])


def outline(notch):
    """(points, cuts) of the whole outline, counter-clockwise from the rightmost point."""
    tr, ct = top_right()
    bl = bottom_left(notch)
    pts = tr + [(-x, y) for x, y in reversed(tr)] + bl[1:] + [(-x, y) for x, y in reversed(bl)][:-1]
    return pts, ct + list(reversed(ct)) + [0.0] * (2 * len(bl) - 2)


BODY_OUT, _ = outline(False)
PANEL_OUT, CUTS = outline(True)

# ---------------------------------------------------------------- body
S.slab(m, S.dedupe(BODY_OUT), S.rounded(ZB, 0.6, ZB + 0.55, 0.0, 3) + [(0.14, 0.0), (ZP, 0.0)],
       [BODY] * 4 + [FRAME], back=BODY, front=FRAME)
# front panel: R and L cut out of the top corners, cut back at the bottom corners (the frame
# shows there)
S.slab(m, PANEL_OUT, [(ZP, 0.0)] + S.bevel(ZF - 0.22, ZF, 0.22),
       BODY, back=False, front=BODY, extra=CUTS)

# ---------------------------------------------------------------- L / R
zone = S.first_run(CUTS)
outer = S.offset(PANEL_OUT, [-0.02 if c else 0.0 for c in CUTS])
inner = S.offset(PANEL_OUT, CUTS)
shoulder = [outer[i] for i in zone] + [PANEL_OUT[zone[-1] + 1]] + [inner[i] for i in reversed(zone)]
for pts in (shoulder, S.mirror(shoulder)):
    S.slab(m, pts, [(-0.95, 0.05), (-0.88, 0.0), (ZF - 0.24, 0.0)], CLEAR)

# ---------------------------------------------------------------- front
S.front_decal(m, S.rect(-4.95, 1.5, 4.95, 6.95), ZF, SCREEN, lift=0.02)

# D-pad: four arrow keys in a round well
DX, DY = -6.66, 4.38
S.front_decal(m, S.circle(DX, DY, 1.26, 24), ZF, WELL, lift=0.01)
S.arrow_keys(m, DX, DY, ZF, 0.8, 0.26, 1.07, 0.16, KEY, tip=0.45)

# analog nub, flat, in a dark ring
NX, NY = -6.85, 2.15
S.front_decal(m, S.circle(NX, NY, 0.74, 16), ZF, WELL, lift=0.01)
S.raised(m, S.circle(NX, NY, 0.58, 16), ZF, 0.12, NUB)

# face buttons on their ring
FX, FY = 6.64, 4.36
S.ring(m, FX, FY, 0.96, 1.03, ZF, WELL, seg=24, lift=0.01)
S.face_buttons(m, FX, FY, ZF, 1.0, 0.45, 0.18, KEY, seg=12)

# the row of keys under the screen
RY = 0.9


def tab(cx, w, h=0.42, r=0.16):
    """HOME / SELECT / START: flat top, rounded lower corners."""
    x0, x1, y0, y1 = cx - w / 2, cx + w / 2, RY - h / 2, RY + h / 2
    return S.dedupe([(x1, y1), (x0, y1)] + S.arc(x0 + r * 1.6, y0 + r, r, 180, 270, 3)
                    + S.arc(x1 - r * 1.6, y0 + r, r, 270, 360, 3))


S.raised(m, tab(-5.2, 0.96), ZF, 0.1, KEY)                                   # HOME
S.raised(m, tab(3.5, 0.92), ZF, 0.1, KEY)                                    # SELECT
S.raised(m, tab(4.68, 0.92), ZF, 0.1, KEY)                                   # START
for x in (-3.95, -2.8, 1.58, 2.38):                                         # vol -, vol +, screen, sound
    S.raised(m, S.rrect(x - 0.28, RY - 0.2, x + 0.28, RY + 0.2, 0.17, 2), ZF, 0.1, KEY)

S.front_decal(m, S.circle(8.0, 2.47, 0.07, 6), ZF, LED, lift=0.02)          # power light
for x, y in ((-6.0, 1.46), (5.45, 1.33)):                                   # access lights
    S.front_decal(m, S.pill(x, y, 0.36, 0.14, 2), ZF, SLOT, lift=0.02)

# corner cuts: speaker slot on the left, the yellow part on the right
S.front_decal(m, S.pill(-7.0, 0.5, 1.3, 0.3), ZP, SLOT, lift=0.02)
S.front_decal(m, S.pill(7.0, 0.5, 1.3, 0.3), ZP, SLOT, lift=0.02)
S.front_decal(m, S.rect(6.35, 0.38, 6.95, 0.66), ZP, JACK, lift=0.04)

# ---------------------------------------------------------------- back: UMD door
S.back_decal(m, S.rrect(-4.4, 0.95, 4.4, 6.45, 2.0, 4), ZB, WELL, lift=0.01)
S.back_decal(m, S.rrect(-4.3, 1.05, 4.3, 6.35, 1.9, 4), ZB, BODY, lift=0.02)
S.back_decal(m, S.ellipse(0.0, 3.7, 3.2, 2.3, 24), ZB, UMD, lift=0.03)
