# SPDX-License-Identifier: GPL-3.0-or-later
"""ScummVM (the point-and-click adventure engine): an arrow cursor over a verb panel,
low-poly.

ScummVM has no hardware; the object standing for it is the picture of its line-art
icon, the SCUMM adventure screen: a toy board 42 x 38 cm. What makes it read as a
point-and-click adventure:
  * a big white arrow cursor with a black rim standing out from the board's upper left,
    pointing up and to the left, its tail cut square, as on the screen
  * the verb panel along the bottom: three raised lavender verb keys in a row
  * the inventory box on the right, a framed square with a gold coin in it
  * a dark indigo board with bevelled edges behind them, the game screen
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import Mat, Model  # noqa: E402
from _engines_a import arc, bevel_xy, offset, rounded  # noqa: E402

SUBJECT = "ScummVM: a point-and-click arrow cursor over a verb panel, toy-like"
REFS = ["kit/system_glyphs.py: scummvm (no hardware)"]
VIEW = (22, 14)
FLAT = (0, 0)

BOARD = Mat('shell', (70, 66, 128))        # indigo board
BOARD2 = Mat('shell2', (48, 44, 92))       # its bevel and sides
VERB = Mat('button', (196, 170, 240))      # verb keys
INV = Mat('trim', (34, 30, 62))            # the inventory box's floor
FRAME = Mat('button', (150, 128, 210))     # the inventory box's frame
COIN = Mat('accent', (244, 196, 56))
WHITE = Mat('shell2', (250, 250, 250))     # the cursor
INK = Mat('trim', (20, 20, 24))            # its rim

m = Model('scummvm')

# icon coordinates (y down, about 104 x 90) to cm
K = 0.42


def P(gx, gy):
    return (gx * K, 1.8 + (40 - gy) * K)


ZF = 1.2         # the board's front
bevel_xy(m, rounded(-21.0, 0.0, 21.0, 38.4, 2.4, 3), -1.2, ZF, 0.8, BOARD, side=BOARD2, edge=BOARD2)

# verb keys
for gx in (-44, -14, 16):
    x0, y0 = P(gx, 40)
    x1, y1 = P(gx + 26, 26)
    bevel_xy(m, rounded(x0, y0, x1, y1, 0.8, 2), ZF - 0.2, ZF + 1.0, 0.45, VERB, back=False)

# inventory box: a raised frame round a sunk floor, a coin in it
x0, y0 = P(10, 8)
x1, y1 = P(44, -30)
out = rounded(x0, y0, x1, y1, 0.9, 2)
inn = offset(out, 1.1)
bevel_xy(m, out, ZF - 0.2, ZF + 0.9, 0.35, FRAME, back=False)
m.decal_xy(inn, ZF + 0.9, INV, lift=0.01)
cx, cy = P(27, -11)
bevel_xy(m, [(x, y) for x, y in arc(cx, cy, 2.6, 0, 360, 20)[:-1]], ZF + 0.9, ZF + 1.7, 0.4, COIN, back=False)

# the cursor: white arrow on a black rim, standing out of the board
ARROW = [P(*q) for q in ((-30, -42), (-30, 8), (-18, -4), (-8, 18), (0, 14), (-10, -8), (6, -8))]
rim = offset(ARROW, -0.85, limit=2.2)
bevel_xy(m, rim, ZF - 0.2, ZF + 1.6, 0.0, INK)
bevel_xy(m, ARROW, ZF + 1.6, ZF + 2.6, 0.35, WHITE, side=WHITE, back=False)

# leaning back a little, as the bubble does
m.transform(range(len(m.tris)), Model.rot_x(-8, 0.0, -1.2))
