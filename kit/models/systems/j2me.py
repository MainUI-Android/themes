# SPDX-License-Identifier: GPL-3.0-or-later
"""A Java (J2ME) feature phone of the early 2000s: a generic candybar with a keypad, low-poly.

Real size 4.6 x 10.6 x 1.9 cm (antenna stub not counted), between a Nokia 6230 (4.4 x 10.3 x
1.9) and the stub-antenna Siemens and Motorola bars of the time. Stands upright, the screen facing
+Z. No brand: built from knowledge of the candybar phones that ran J2ME games (no reference
photos). What makes it read as a keypad phone (and not the touchscreen android):
  * the short, thick candybar with well rounded ends, a silver front cover on a dark grey
    back, the stub antenna at the top right
  * the earpiece slot over a small colour screen in a black glass window in the top half
  * the controls below it: the round navigation key with its select key in the middle, two
    soft keys above and the green call and red end keys below on either side
  * the twelve-key number pad in four rows of three filling the bottom half
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import Mat, Model  # noqa: E402
from _handheld_pc import decal, offset, pill, rect, rod, round_key, rr, rr_key, rrect, slab  # noqa: E402

SUBJECT = "Generic J2ME candybar feature phone (early 2000s), silver and dark grey"
REFS = ["none: built from knowledge of early-2000s candybar phones"]
VIEW = (24, 12)
FLAT = (0, 0)
FOV = 24

FRONT = Mat('shell', (190, 194, 200))      # silver front cover
BACK = Mat('shell2', (66, 68, 74))         # dark grey back and antenna
GLASS = Mat('trim', (22, 24, 28))          # the black window round the screen
SCREEN = Mat('screen', (104, 156, 214))    # lit colour screen
BAR = Mat('screen', (44, 82, 150))         # its status bar
SOFT = Mat('screen', (222, 230, 238))      # its soft-key bar
HOLE = Mat('hole', (30, 30, 34))           # earpiece, ports
KEY = Mat('button', (64, 68, 76))          # number keys, soft keys, navigation ring
SELECT = Mat('button', (176, 182, 190))    # the select key in the middle
CALL = Mat('accent', (64, 168, 84))
END = Mat('accent', (206, 52, 50))

W, H, D = 4.6, 10.6, 1.9
HW = W / 2
ZB, ZF = -D / 2, D / 2

m = Model('j2me')

# ---------------------------------------------------------------- body: dark back, silver front cover
OUT = rrect(-HW, 0.0, HW, H, (1.0, 1.0, 1.15, 1.15), 6)
slab(m, lambda i: offset(OUT, -i), ZB, ZF, FRONT, back_bevel=0.5, front_bevel=0.3, steps=3, back=BACK,
     side_colors=[(ZB, BACK), (0.3, FRONT)])

# ---------------------------------------------------------------- top half: earpiece, screen
decal(m, pill(0.0, 10.0, 1.1, 0.18), ZF, HOLE)
decal(m, rr(-1.78, 5.95, 1.78, 9.7, 0.32), ZF, GLASS)
decal(m, rect(-1.38, 6.3, 1.38, 9.34), ZF, SCREEN, lift=0.05)
decal(m, rect(-1.38, 9.08, 1.38, 9.34), ZF, BAR, lift=0.07)
decal(m, rect(-1.38, 6.3, 1.38, 6.6), ZF, SOFT, lift=0.07)

# ---------------------------------------------------------------- navigation, soft keys, call / end
NY = 5.0
round_key(m, 0.0, NY, 0.64, ZF, 0.12, KEY, seg=20)
round_key(m, 0.0, NY, 0.27, ZF + 0.12, 0.07, SELECT, seg=14)
for sx in (-1, 1):
    rr_key(m, sx * 1.36 - 0.44, NY + 0.32, sx * 1.36 + 0.44, NY + 0.66, 0.17, ZF, 0.11, KEY)
    rr_key(m, sx * 1.36 - 0.44, NY - 0.66, sx * 1.36 + 0.44, NY - 0.32, 0.17, ZF, 0.11, CALL if sx < 0 else END)

# ---------------------------------------------------------------- number pad, 4 rows of 3
for r, y in enumerate((3.62, 2.76, 1.9, 1.04)):
    for x in (-1.26, 0.0, 1.26):
        rr_key(m, x - 0.54, y - 0.31, x + 0.54, y + 0.31, 0.22, ZF, 0.12, KEY)

# ---------------------------------------------------------------- antenna stub, side keys, ports
AX, AZ = 1.25, -0.2
m.cylinder(AX, AZ, 0.36, H - 0.3, H + 0.85, BACK, segments=14, bottom=False, top=False)
rod(m, (AX, H + 0.85, AZ), (AX, H + 1.05, AZ), 0.36, 0.22, BACK, n=14, cap_a=False)
m.box(-HW - 0.08, 7.3, -0.25, -HW + 0.2, 8.6, 0.35, KEY)                  # volume key, left side
m.polygon([(x, -0.02, z) for x, z in rr(-0.5, -0.22, 0.5, 0.22, 0.1)], HOLE, normal=(0, -1, 0))   # charger port
