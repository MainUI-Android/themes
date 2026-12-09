# SPDX-License-Identifier: GPL-3.0-or-later
"""TIC-80 (the fantasy computer by Vadim Grigoruk, Nesbox): a tiny computer, a monitor on
its keyboard, with a pixel smiley on the screen, low-poly.

TIC-80 has no hardware; the object standing for it is the tiny computer of its line-art
icon, in TIC-80's default Sweetie 16 palette. About 24 x 17 x 19 cm. What makes it read
as TIC-80 (and not the LowRes NX monitor):
  * a boxy monitor with a wide screen in TIC-80's 240 x 136 proportions, set in a plain
    frame with a deeper chin, a short hood behind
  * the monitor standing on the back of a low keyboard unit whose sloped front carries
    three rows of dark keys and a space bar: a computer you type code into
  * on the dark (#1A1C2C) screen a big yellow (#FFCD75) 8 x 8 pixel smiley
  * steel-blue case (#94B0C2), slate keys (#333C57), a lime (#A7F070) power light
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import Mat, Model  # noqa: E402
from _fantasy import block, pixels_xy, rect, ring, slab, tube  # noqa: E402

SUBJECT = "TIC-80 fantasy computer: a tiny computer with a pixel smiley, Sweetie 16 palette"
REFS = ["search: TIC-80 tiny computer",
        "search: TIC-80 Sweetie 16 palette"]
VIEW = (28, 20)
FLAT = (0, 22)

CASE = Mat('shell', (148, 176, 194))       # Sweetie 16 #94B0C2
SIDE = Mat('shell2', (86, 108, 134))       # #566C86: the hood behind the monitor
TRIM = Mat('trim', (51, 60, 87))           # #333C57: the walls round the sunk screen
SCREEN = Mat('screen', (26, 28, 44))       # #1A1C2C
FACE = Mat('accent', (255, 205, 117))      # #FFCD75
KEY = Mat('button', (51, 60, 87))          # #333C57
LED = Mat('light', (167, 240, 112))        # #A7F070

SMILEY = ["..XXXX..",
          ".XXXXXX.",
          "XX.XX.XX",
          "XXXXXXXX",
          "X.XXXX.X",
          "XX....XX",
          ".XXXXXX.",
          "..XXXX.."]

# keyboard unit: side profile (z, y)
HX = 12.0
ZB, ZF = -9.6, 9.0           # back, front
YS = 2.4                     # the flat shelf the monitor stands on
ZS = 1.5                     # where the slope starts
YF = 1.0                     # front edge height
# monitor
MX = 11.0                    # half width
M0, M1 = YS, 16.8            # bottom, top
MZ0, MZ1 = -5.6, 0.4         # back, front of the box
MB = 0.5                     # chamfer
SW, SH = 17.0, 17.0 * 136 / 240     # screen (240 x 136)
SY0 = 5.0                    # screen bottom (the chin below is deeper)
SD = 0.45                    # screen depth in the frame

m = Model('tic80')

# ---------------------------------------------------------------- keyboard unit
prof = [(ZB, 0.0), (ZF, 0.0), (ZF, YF), (ZS, YS), (ZB, YS)]
m.extrude_yz(prof, -HX, HX, CASE)
# keys on the slope: built flat (y up, +z down the slope from its top edge), then tilted
ang = math.degrees(math.atan2(YS - YF, ZF - ZS))
keys = []
pitch = 2.3
for row in range(3):
    u0 = 0.55 + row * 1.65
    for k in range(9):
        x0 = -4.5 * pitch + k * pitch + 0.2
        keys.append((x0, u0, x0 + pitch - 0.4))
keys.append((-3.0 * pitch + 0.2, 0.55 + 3 * 1.65, 3.0 * pitch - 0.2))     # space bar
start = len(m.tris)
for x0, u0, x1 in keys:
    slab(m, x0, u0, x1, u0 + 1.3, 0.15, 0.0, 0.55, KEY, bevel=0.18, drop=0.08, seg=1)
keys = list(range(start, len(m.tris)))
m.transform(keys, lambda p: Model.move(0, YS, ZS)(Model.rot_x(ang)(p)))

# ---------------------------------------------------------------- monitor
block(m, -MX, M0, MZ0, MX, M1, MZ1, MB, CASE, faces={'front': None, 'bottom': None})
# its front face, round the screen opening
sx0, sx1, sy0, sy1 = -SW / 2, SW / 2, SY0, SY0 + SH
outer = rect(-MX + MB, M0 + MB, MX - MB, M1 - MB)
inner = rect(sx0, sy0, sx1, sy1)
ring(m, outer, inner, lambda x, y: (x, y, MZ1), (0, 0, 1), CASE)
tube(m, inner, lambda x, y: (x, y, MZ1), lambda x, y: (x, y, MZ1 - SD), TRIM, inward=True)
m.polygon([(x, y, MZ1 - SD) for x, y in inner], SCREEN, normal=(0, 0, 1))
cell = 0.95
pixels_xy(m, SMILEY, -4 * cell, (sy0 + sy1) / 2 + 4 * cell, cell, MZ1 - SD, {'X': FACE}, lift=0.02)
# power light on the chin
m.cylinder_z(MX - 2.0, (M0 + sy0) / 2 + 0.1, 0.28, MZ1, MZ1 + 0.08, LED, segments=10, back=False)
# hood behind
hood0 = rect(-8.5, 4.2, 8.5, 15.0)
hood1 = rect(-5.8, 6.2, 5.8, 13.4)
HZ1 = MZ0 - 3.6
for i in range(4):
    a, b = hood0[i], hood0[(i + 1) % 4]
    c, d = hood1[(i + 1) % 4], hood1[i]
    ex, ey = b[0] - a[0], b[1] - a[1]
    m.polygon([(a[0], a[1], MZ0), (b[0], b[1], MZ0), (c[0], c[1], HZ1), (d[0], d[1], HZ1)], SIDE,
              normal=(ey, -ex, -0.4 * math.hypot(ex, ey)))
m.polygon([(x, y, HZ1) for x, y in hood1], SIDE, normal=(0, 0, -1))
