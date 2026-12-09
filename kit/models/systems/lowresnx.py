# SPDX-License-Identifier: GPL-3.0-or-later
"""LowRes NX (Timo Kloss's fantasy console): a small round-cornered monitor on a stand
showing a pixel city skyline at sunset, low-poly.

LowRes NX has no hardware; the object standing for it is the monitor of its line-art
icon. About 22 x 23 x 14 cm. What makes it read as LowRes NX (and not the TIC-80
computer):
  * a rounded CRT-style monitor alone, no keyboard: a cream case with big round
    corners, a deep tapered back, a dark bezel round a screen in LowRes NX's
    160 x 128 (5 : 4) proportions
  * the monitor raised on a stand, two legs splaying a little down to a wide foot
  * on the screen a pixel-art city skyline, dark against an orange sunset sky with a
    pale sun going down behind it
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import Mat, Model  # noqa: E402
from _fantasy import fan, pixels_xy, rect, ring, rounded, slab, tube  # noqa: E402

SUBJECT = "LowRes NX fantasy console: a small monitor on a stand with a pixel skyline"
REFS = ["search: LowRes NX fantasy console",
        "search: LowRes NX Timo Kloss"]
VIEW = (30, 16)
FLAT = (0, 6)

CASE = Mat('shell', (240, 234, 218))       # cream case
STAND = Mat('shell2', (92, 92, 104))       # stand and foot
BEZEL = Mat('trim', (58, 58, 68))          # dark bezel round the screen
SKY = Mat('screen', (242, 136, 74))        # sunset sky
CITY = Mat('accent', (59, 31, 79))         # the skyline
SUN = Mat('accent', (255, 224, 138))       # the sun

# the picture, 20 x 16 cells (160 x 128 at 8 px a cell)
HEIGHTS = [5, 5, 7, 7, 3, 3, 10, 10, 4, 4, 5, 5, 4, 4, 4, 9, 9, 6, 6, 4]
SUN_C, SUN_R = (11.5, 9.5), 3.2


def picture():
    rows = []
    for j in range(16):
        row = ''
        for i in range(20):
            if 16 - j <= HEIGHTS[i]:
                row += 'c'
            elif math.hypot(i + 0.5 - SUN_C[0], j + 0.5 - SUN_C[1]) < SUN_R:
                row += 's'
            else:
                row += '.'
        rows.append(row)
    return rows


# monitor
W, H = 22.0, 18.0            # front of the case
R = 3.6                      # its corner radius
Y0 = 5.0                     # case bottom
Z1 = 4.5                     # front face
Z0 = 1.0                     # where the tapered back starts
ZB = -9.5                    # back plate
SW, SH = 15.0, 12.0          # screen (160 x 128)
BZ = 1.1                     # bezel margin round the screen
SD = 0.5                     # screen depth
SEG = 5

m = Model('lowresnx')

cy = Y0 + H / 2
front = rounded(-W / 2, Y0, W / 2, Y0 + H, R, SEG)
# the case: front ring around the bezel, the straight band behind it, the tapered back
bez = rounded(-SW / 2 - BZ, cy - SH / 2 - BZ, SW / 2 + BZ, cy + SH / 2 + BZ, 1.6, SEG)
ring(m, front, bez, lambda x, y: (x, y, Z1), (0, 0, 1), CASE)
tube(m, front, lambda x, y: (x, y, Z1), lambda x, y: (x, y, Z0), CASE)
back = rounded(-W / 2 + 4.0, Y0 + 3.0, W / 2 - 4.0, Y0 + H - 2.4, 2.4, SEG)
n = len(front)
for i in range(n):
    j = (i + 1) % n
    a, b = front[i], front[j]
    ex, ey = b[0] - a[0], b[1] - a[1]
    m.polygon([(a[0], a[1], Z0), (back[i][0], back[i][1], ZB), (back[j][0], back[j][1], ZB), (b[0], b[1], Z0)],
              CASE, normal=(ey, -ex, -0.35 * math.hypot(ex, ey)))
fan(m, [(x, y, ZB) for x, y in back], CASE, normal=(0, 0, -1))
# the bezel, sunk a little, and the screen sunk into it
scr = rounded(-SW / 2, cy - SH / 2, SW / 2, cy + SH / 2, 0.6, SEG)
ZBZ = Z1 - 0.25
tube(m, bez, lambda x, y: (x, y, Z1), lambda x, y: (x, y, ZBZ), CASE, inward=True)
ring(m, bez, scr, lambda x, y: (x, y, ZBZ), (0, 0, 1), BEZEL)
tube(m, scr, lambda x, y: (x, y, ZBZ), lambda x, y: (x, y, ZBZ - SD), BEZEL, inward=True)
fan(m, [(x, y, ZBZ - SD) for x, y in scr], SKY, normal=(0, 0, 1))
cell = SW / 20
pixels_xy(m, picture(), -SW / 2, cy + SH / 2, cell, ZBZ - SD, {'c': CITY, 's': SUN}, lift=0.02)

# ---------------------------------------------------------------- stand
FZ0, FZ1 = -6.0, 3.0
slab(m, -9.0, FZ0, 9.0, FZ1, 1.2, 0.0, 0.9, STAND, bevel=0.3, drop=0.15, seg=3)
# two legs: square bars from the foot up into the case's underside, splaying outwards
LZ, T = -1.0, 0.6                         # their centre in z, half thickness
for sx in (-1, 1):
    xb, xt = sx * 5.6, sx * 3.6           # leg centre at the foot / under the case
    sq = rect(-T, -T, T, T)
    for i in range(4):
        (ax, az), (bx, bz) = sq[i], sq[(i + 1) % 4]
        m.polygon([(xb + ax, 0.9, LZ + az), (xb + bx, 0.9, LZ + bz), (xt + bx, Y0 + 1.5, LZ + bz),
                   (xt + ax, Y0 + 1.5, LZ + az)], STAND, normal=(ax + bx, 0.0, az + bz))
