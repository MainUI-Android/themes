# SPDX-License-Identifier: GPL-3.0-or-later
"""Japanese sit-down "candy" cabinet in the style of Sega's Astro City (1993), the
picture for MAME 2003: a third cabinet shape, beside arcade's upright and mame's
cocktail table.

74 x 153 x 88 cm (W x H x D, 95 cm with the control panel), built from memory of the
Astro City. What makes it read as a Japanese candy cabinet:
  * low and wide, off-white all over, with a rounded hood over the top
  * the big 25" CRT leaning back under the hood, framed in black between the white
    cheeks, the thin lit marquee strip with a speaker at each end on the hood's front
  * the wide black control panel right across the front at seat height, two players
    each with a red ball-top stick and six buttons in two rows of three
  * the knee recess under it: the lower front leans back, the coin door low in it
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import Mat, Model  # noqa: E402
from _arcade_cabinets import arc, button, circle, joystick, rect, srect, then  # noqa: E402

SUBJECT = "Japanese candy cabinet, Sega Astro City style (1993), off-white"
REFS = []
VIEW = (34, 16)
FLAT = (30, 10)

WHITE = Mat('shell', (228, 226, 216))      # off-white body
GREY = Mat('shell2', (170, 170, 168))      # knee recess, back door
BASE = Mat('shell', (200, 198, 188))       # toe and base band, a darker cream
BLACK = Mat('trim', (28, 28, 32))          # monitor bezel, control panel
SCREEN = Mat('screen', (20, 34, 84))
GLOW = Mat('light', (250, 214, 120))       # shapes on the screen
GLOW2 = Mat('accent', (90, 200, 250))
MARQ = Mat('label', (252, 246, 226))       # lit marquee strip
GRILLE = Mat('hole', (40, 40, 44))
RED = Mat('accent', (226, 36, 40))
BLUE = Mat('accent', (40, 90, 220))
YEL = Mat('accent', (248, 208, 40))
STICK = Mat('button', (34, 34, 38))
METAL = Mat('metal', (150, 152, 160))
COIN = Mat('light', (240, 60, 40))
HOLE = Mat('hole', (12, 12, 14))

m = Model('mame2003')

HW = 36.75                   # half width
CW = 3.5                     # side cheek thickness
ZB = -42.0                   # back

# (z, y) side profile, front +Z. Base toe, the knee recess leaning back, the control
# panel jutting out, the monitor leaning back, the hood's front, its rounded top and
# the sloping back.
P_TOE0, P_TOE1 = (32.0, 0.0), (32.0, 9.0)
P_KNEE = (20.0, 58.0)
P_PU = (46.5, 64.0)          # panel underside front
P_PF = (48.0, 71.0)          # panel front top edge
P_PB = (30.0, 76.0)          # panel back edge
P_M0, P_M1 = (27.0, 79.0), (11.0, 126.0)      # monitor bezel bottom / top
P_H0, P_H1 = (19.0, 128.0), (19.0, 139.0)     # hood front (marquee)
hood = arc(3.0, 137.0, 16.0, 0.0, 90.0, 6)    # rounded top
SIDE = ([(ZB, 0.0), P_TOE0, P_TOE1, P_KNEE, P_PU, P_PF, P_PB, P_M0, P_M1, P_H0]
        + [(z, y) for z, y in hood] + [(-16.0, 153.0), (ZB, 128.0)])
# the middle sits back 3 cm where the monitor is (between the cheeks)
MID = ([(ZB, 0.0), P_TOE0, P_TOE1, P_KNEE, P_PU, P_PF, P_PB, (P_M0[0] - 2.5, P_M0[1]),
        (P_M1[0] - 3.5, P_M1[1]), (P_H0[0] - 3.5, P_M1[1] + 0.5), P_H0]
       + [(z, y) for z, y in hood] + [(-16.0, 153.0), (ZB, 128.0)])

# ---------------------------------------------------------------- body
for sx in (-1, 1):
    x0, x1 = sorted((sx * HW, sx * (HW - CW)))
    m.extrude_yz(SIDE, x0, x1, WHITE)
m.extrude_yz(MID, -HW + CW, HW - CW, WHITE, right=False, left=False)
# recolour the middle's front faces: grey lower front, black panel and bezel
n = len(MID)


def mid_face(i, color, lift=0.04, x=HW - CW):
    srect(m, MID[i], MID[i + 1], -x, 0.0, x, 1.0, color, lift)


mid_face(1, BASE)            # toe
mid_face(2, GREY)            # knee recess
mid_face(3, BLACK)           # panel underside
mid_face(4, BLACK)           # panel front edge
mid_face(5, BLACK)           # panel top
mid_face(6, BLACK)           # step to the monitor
mid_face(7, BLACK)           # monitor bezel
mid_face(8, BLACK)           # hood underside
# the panel runs over the cheeks too, full width
for i in (3, 4, 5):
    for sx in (-1, 1):
        xa, xb = sorted((sx * (HW - CW), sx * HW))
        srect(m, SIDE[i], SIDE[i + 1], xa, 0.0, xb, 1.0, BLACK, 0.04)
for sx in (-1, 1):
    pts = [(z, y) for z, y in (P_KNEE, P_PU, P_PF, P_PB)]
    m.polygon([(sx * (HW + 0.03), y, z) for z, y in pts], BLACK, normal=(sx, 0, 0))
# base band on the sides
for sx in (-1, 1):
    m.polygon([(sx * (HW + 0.03), y, z) for z, y in ((ZB, 0.0), (32.0, 0.0), (32.0, 9.0), (ZB, 9.0))],
              BASE, normal=(sx, 0, 0))

# ---------------------------------------------------------------- monitor
M0 = (P_M0[0] - 2.5, P_M0[1])
M1 = (P_M1[0] - 3.5, P_M1[1])
SX = 26.0                                   # 25" CRT, half width of the picture
srect(m, M0, M1, -SX, 0.12, SX, 0.86, SCREEN, 0.1)
for x0, t0, w, col in ((-20.0, 0.70, 6.0, GLOW2), (-8.0, 0.70, 6.0, GLOW2), (4.0, 0.70, 6.0, GLOW2),
                       (14.0, 0.62, 6.0, GLOW2), (-14.0, 0.40, 8.0, GLOW), (6.0, 0.36, 9.0, GLOW),
                       (-3.0, 0.18, 6.0, RED)):
    srect(m, M0, M1, x0, t0, x0 + w, t0 + 0.07, col, 0.16)

# ---------------------------------------------------------------- hood front
srect(m, P_H0, P_H1, -24.0, 0.18, 24.0, 0.82, MARQ, 0.05)
for sx in (-1, 1):
    cx = sx * 29.0
    m.decal_xy(circle(cx, 133.5, 3.6, 14), P_H0[0], GRILLE, lift=0.05)
    for k in (-1, 0, 1):
        m.decal_xy(rect(cx - 2.6, 133.3 + 1.2 * k, cx + 2.6, 133.7 + 1.2 * k), P_H0[0], WHITE, lift=0.1)

# ---------------------------------------------------------------- control panel
# panel top from P_PF (front) to P_PB (back); panel-local y up, x across, z towards the front
import math  # noqa: E402
TILT = math.degrees(math.atan2(P_PB[1] - P_PF[1], P_PF[0] - P_PB[0]))
CZ, CY = (P_PF[0] + P_PB[0]) / 2, (P_PF[1] + P_PB[1]) / 2
place = then(Model.rot_x(-TILT), Model.move(0.0, CY, CZ))

for sx in (-1, 1):
    ox = sx * 17.0                       # middle of a player's half
    ids = joystick(m, ox - 9.0, 1.0, RED, STICK, washer=HOLE, r=1.7, h=6.0)
    cols = (RED, YEL, BLUE) if sx < 0 else (BLUE, YEL, RED)
    for row, bz in ((0, -1.6), (1, 2.6)):
        for k in range(3):
            bx = ox - 1.5 + 4.2 * k
            ids += button(m, bx, bz - 0.8 * k, cols[k] if row == 0 else GREY, r=1.4, h=0.8)
    ids += button(m, ox + 6.0, -6.0, WHITE, r=0.9, h=0.6)    # start
    m.transform(ids, place)

# ---------------------------------------------------------------- coin door
# low on the knee recess: metal plate, two lit coin entries, coin return
for x0, t0, x1, t1, col, lift in ((-12.0, 0.18, 12.0, 0.62, METAL, 0.1),
                                  (-8.0, 0.44, -3.0, 0.56, BLACK, 0.16), (3.0, 0.44, 8.0, 0.56, BLACK, 0.16),
                                  (-6.0, 0.46, -5.0, 0.54, COIN, 0.2), (5.0, 0.46, 6.0, 0.54, COIN, 0.2),
                                  (-4.0, 0.24, 4.0, 0.32, HOLE, 0.16)):
    srect(m, P_TOE1, P_KNEE, x0, t0, x1, t1, col, lift)

# ---------------------------------------------------------------- back
m.polygon([(16.0, 40.0, ZB - 0.05), (-16.0, 40.0, ZB - 0.05), (-16.0, 110.0, ZB - 0.05),
           (16.0, 110.0, ZB - 0.05)], GREY, normal=(0, 0, -1))
for y in (95.0, 99.0, 103.0):
    m.polygon([(10.0, y, ZB - 0.1), (-10.0, y, ZB - 0.1), (-10.0, y + 1.5, ZB - 0.1), (10.0, y + 1.5, ZB - 0.1)],
              HOLE, normal=(0, 0, -1))
