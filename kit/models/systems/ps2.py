# SPDX-License-Identifier: GPL-3.0-or-later
"""Sony PlayStation 2, the original "fat" black console (SCPH-30000 / 50000), lying flat;
low-poly.

Real size 30.1 x 7.8 x 18.2 cm (W x H x D); positions measured from a photo of one standing
on its vertical stand, turned to lie flat. What makes it read as the PS2:
  * a wide, flat, black box made of two stacked slabs: the upper one (4.4 cm) full size,
    the lower one (2.6 cm) under it, cut short at the right end so the upper slab
    overhangs there; a dark plinth set in under both
  * the upper slab's front is five long horizontal ribs over deep grooves that run round
    both ends
  * on those ribs: the two memory card slots over the two controller ports at the left,
    the DVD tray (the middle rib) from the centre to the right, and at the right end the
    small RESET (green light) over EJECT (blue light)
  * the lower slab's front: the i.LINK and two USB ports at the left end, then two long rows
    of narrow vent slots
  * back: the expansion bay cover and the fan grille
"""
from models import module
from model import Mat, Model

H = module('_sony_home')
S = H.S

SUBJECT = "Sony PlayStation 2 (SCPH-30000 / 50000), black, lying flat"
REFS = ["File:PlayStation 2.png"]
VIEW = (24, 26)
FLAT = (12, 22)
FOV = 24

BODY = Mat('shell', (50, 52, 60))          # matt blue-black body
RIB = Mat('shell', (44, 46, 54))           # the ribbed front
TRAY = Mat('shell2', (54, 53, 56))         # DVD tray front
GROOVE = Mat('trim', (16, 15, 16))         # grooves, feet
PANEL = Mat('trim', (28, 28, 32))          # port panel, card slot frames
GAP = Mat('hole', (8, 8, 9))               # slots, ports
VENT = Mat('hole', (20, 20, 22))           # vent grilles
KEY = Mat('button', (34, 34, 38))          # RESET / EJECT
PIN = Mat('metal', (120, 120, 116))
GREEN = Mat('light', (50, 220, 160))
BLUE = Mat('light', (60, 120, 255))

HX, HZ = 15.05, 9.1                        # half width, half depth
YP = 0.8                                   # plinth, set in under the console
YL0, YL1 = YP, 3.38                        # lower slab
YU0, YU1 = YL1, 7.8                        # upper slab
YR0 = 3.74                                 # ribs from here up; a plain band under them
RIBH = (YU1 - YR0) / 5                     # five ribs
XL1 = HX - 3.3                             # right end of the lower slab
LIN, LF = 0.3, 0.1                         # the lower slab is set in this much (left/back, front)

m = Model('ps2')

# ---------------------------------------------------------------- feet, lower slab
m.box(-HX + 1.8, 0.0, -HZ + 1.8, XL1 - 1.8, YP, HZ - 1.8, GROOVE, faces={'top': None})
m.box(-HX + LIN, YL0, -HZ + LIN, XL1, YL1, HZ - LF, BODY, faces={'top': None})

# ---------------------------------------------------------------- upper slab: ribbed front, chamfered top
c, g, gh = 0.12, 0.3, 0.2                  # top chamfer, groove depth and height
yr = [YR0 + k * RIBH for k in range(6)]    # rib boundaries, bottom to top
prof = [(-HZ, YU0), (HZ, YU0)]
cols = [BODY, RIB]
for y in yr[:5]:
    prof += [(HZ, y), (HZ - g, y), (HZ - g, y + gh), (HZ, y + gh)]
    cols += [GROOVE, GROOVE, GROOVE, RIB]
prof += [(HZ, YU1 - c)]
cols += [BODY]
prof += [(HZ - c, YU1), (-HZ + c, YU1), (-HZ, YU1 - c)]
cols += [BODY, BODY, BODY]
H.profile_x(m, prof, -HX, HX, cols, ends=BODY)
for x in (-HX, HX):                        # the grooves run round the ends
    for y in yr[:5]:
        H.side(m, S.rect(-HZ, y, HZ - g, y + gh), x, GROOVE, lift=0.03)

# ---------------------------------------------------------------- upper front: cards, ports, tray, buttons
for x0 in (-12.8, -7.55):
    H.front(m, S.rrect(x0, yr[3] - 0.42, x0 + 4.4, yr[3] + 0.4, 0.12, 1), HZ, PANEL)       # memory card
    H.front(m, S.rect(x0 + 0.25, yr[3] + 0.08, x0 + 4.15, yr[3] + 0.26), HZ, GAP, lift=0.04)
    cx = x0 + 2.2
    H.front(m, H.controller_port(cx, yr[1] - 0.3, 4.1, 0.8, 0.25), HZ, PANEL)             # controller
    for k in (-1, 0, 1):
        H.front(m, S.rect(cx + 1.3 * k - 0.58, yr[1] - 0.2, cx + 1.3 * k + 0.58, yr[1] + 0.32),
                HZ, GAP, lift=0.04)
# the tray: the middle rib from the centre to the buttons, the gaps at its ends
TX0, TX1 = -0.5, 12.3
for x in (TX0 - 0.12, TX1):
    H.front(m, S.rect(x, yr[2] - 0.2, x + 0.12, yr[3] + 0.3), HZ, GAP)
H.front(m, S.rect(TX0, yr[2] + gh + 0.06, TX1, yr[3] - 0.06), HZ, TRAY)
# RESET over EJECT at the right end, each with its light
for x0, y0, y1, lamp in ((13.0, 6.2, 7.25, GREEN), (12.8, 3.85, 4.9, BLUE)):
    S.raised(m, S.rrect(x0, y0, x0 + 1.0, y1, 0.08, 1), HZ, 0.1, KEY)
    H.front(m, S.circle(x0 + 0.5, (y0 + y1) / 2 + 0.1, 0.18, 8), HZ + 0.1, lamp)

# ---------------------------------------------------------------- lower front: USB / i.LINK, vents
ZL = HZ - LF
H.front(m, S.rect(-14.1, YL0 + 0.5, -10.45, YL1 - 0.05), ZL, PANEL)
for y in (2.9, 2.05):
    H.front(m, S.rect(-13.75, y, -12.5, y + 0.42), ZL, GAP, lift=0.04)
    H.front(m, S.rect(-13.55, y + 0.16, -12.7, y + 0.26), ZL, PIN, lift=0.06)
H.front(m, S.rect(-11.7, 2.78, -11.1, 3.1), ZL, GAP, lift=0.04)
for y0, y1 in ((1.55, 2.25), (2.45, 3.15)):
    for x0, x1 in H.slots(18, -9.15, 9.05, 0.45):
        H.front(m, S.rect(x0, y0, x1, y1), ZL, VENT)

# ---------------------------------------------------------------- back: expansion bay, fan grille
H.back(m, S.rect(-13.6, YL0 + 0.35, -3.6, YL1 - 0.3), -HZ + LIN, PANEL)
H.back(m, S.rect(4.5, YR0 + 0.3, 12.5, YU1 - 0.6), -HZ, GAP)
for y0, y1 in H.slots(6, YR0 + 0.45, YU1 - 0.75, 0.22):
    H.back(m, S.rect(4.7, y0, 12.3, y1), -HZ, BODY, lift=0.04)
H.back(m, S.rect(6.0, 1.3, 8.6, 2.1), -HZ + LIN, GAP)                  # AV multi out
H.back(m, S.rrect(9.6, 1.2, 11.0, 2.2, 0.2, 2), -HZ + LIN, GAP)         # AC IN
