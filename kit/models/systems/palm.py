# SPDX-License-Identifier: GPL-3.0-or-later
"""Palm III PDA (1998) with its stylus, low-poly.

Real size 8.1 x 11.9 x 1.8 cm (the published 3.2 x 4.7 x 0.7 in); the flip lid is left off.
Stands upright, the screen facing +Z; the stylus lies along its right side. Built from
knowledge of the hardware (no reference photos). What makes it read as a Palm:
  * the dark grey-green pocket slab, taller than wide, rounded more at the bottom
  * the digitizer window over the top two thirds: the big square grey-green 160 x 160 LCD
    (5.7 cm), and under it the Graffiti area, its writing box split by two small marks,
    between the four silkscreened icons (applications and menu on the left, calculator and
    find on the right)
  * the row along the bottom: four big round application buttons, the up / down scroll
    rocker between the middle two, the small power button at the lower left
  * the IR window in the top edge, the stylus silo at the top right, the contrast wheel in
    the left side, the stylus with its metal point and end
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import Mat  # noqa: E402
from model import Model  # noqa: E402
from _handheld_pc import circle, decal, offset, rect, round_key, rr, rr_key, rrect, slab, stylus  # noqa: E402

SUBJECT = "Palm III PDA (1998) with its stylus, dark grey-green, lid off"
REFS = ["none: built from knowledge of the Palm III"]
VIEW = (24, 12)
FLAT = (0, 0)
FOV = 24

BODY = Mat('shell', (92, 102, 98))          # charcoal slate case, a hint of green
BEZEL = Mat('trim', (58, 66, 62))          # the dark frame of the digitizer window
LCD = Mat('screen', (166, 178, 140))       # grey-green monochrome LCD
GRAF = Mat('label', (142, 154, 122))       # Graffiti area under the same digitizer
PRINT = Mat('trim', (52, 60, 50))          # silkscreened box and icons
KEY = Mat('button', (74, 82, 78))          # application buttons
ROCKER = Mat('button', (132, 142, 136))    # scroll rocker
RSEAM = Mat('trim', (60, 66, 64))          # the line across the rocker, the battery door's seam
POWER = Mat('button', (90, 120, 100))      # power button, faintly green
WHEEL = Mat('button', (60, 64, 64))
IR = Mat('trim', (70, 28, 32))             # IR window, dark red
HOLE = Mat('hole', (24, 26, 26))
PEN = Mat('shell2', (52, 56, 58))          # stylus barrel
TIP = Mat('metal', (196, 200, 204))        # its metal point and end

W, H, D = 8.1, 11.9, 1.8
HW = W / 2
ZB, ZF = -D / 2, D / 2

m = Model('palm')

# ---------------------------------------------------------------- case
OUT = rrect(-HW, 0.0, HW, H, (0.6, 0.6, 1.4, 1.4), 5)
slab(m, lambda i: offset(OUT, -i), ZB, ZF, BODY, back_bevel=0.6, front_bevel=0.22, steps=3)

# ---------------------------------------------------------------- digitizer window: LCD and Graffiti area
decal(m, rr(-3.4, 2.9, 3.4, 11.3, 0.35), ZF, BEZEL, lift=0.02)
decal(m, rect(-2.86, 5.2, 2.86, 10.92), ZF, LCD, lift=0.05)
decal(m, rect(-3.02, 3.2, 3.02, 5.0), ZF, GRAF, lift=0.05)
# the writing box (letters left, numbers right) and the two marks splitting it
GX = 1.98
for x0, y0, x1, y1 in ((-GX, 3.4, GX, 3.48), (-GX, 4.72, GX, 4.8), (-GX, 3.4, -GX + 0.08, 4.8),
                       (GX - 0.08, 3.4, GX, 4.8)):
    decal(m, rect(x0, y0, x1, y1), ZF, PRINT, lift=0.08)
decal(m, [(-0.16, 4.72), (0.0, 4.5), (0.16, 4.72)], ZF, PRINT, lift=0.08)
decal(m, [(0.0, 3.7), (-0.16, 3.48), (0.16, 3.48)], ZF, PRINT, lift=0.08)
# the four silkscreened icons, two each side
for x in (-2.5, 2.5):
    for y in (3.68, 4.52):
        decal(m, circle(x, y, 0.27, 12), ZF, PRINT, lift=0.08)

# ---------------------------------------------------------------- buttons
BY = 1.55
for x in (-2.86, -1.58, 1.58, 2.86):
    round_key(m, x, BY, 0.52, ZF, 0.16, KEY, seg=16)
rr_key(m, -0.36, BY - 0.72, 0.36, BY + 0.72, 0.34, ZF, 0.13, ROCKER)  # scroll rocker
decal(m, rect(-0.3, BY - 0.03, 0.3, BY + 0.03), ZF, RSEAM, lift=0.15)
round_key(m, -3.1, 0.55, 0.22, ZF, 0.1, POWER, seg=10)                # power

# ---------------------------------------------------------------- edges
m.decal_xz(rr(-1.05, -0.36, 1.05, 0.36, 0.25), H, IR)                 # IR window on top
m.decal_xz(circle(3.25, 0.0, 0.24, 10), H, HOLE)                     # stylus silo
m.cylinder_x(-0.1, 9.9, 0.55, -HW - 0.1, -HW + 0.2, WHEEL, segments=12, right=False)
m.polygon([(x, -0.02, z) for x, z in rect(-1.5, -0.1, 1.5, 0.4)], HOLE, normal=(0, -1, 0))   # HotSync connector
for x0, y0, x1, y1 in ((-2.7, 1.0, 2.7, 1.06), (-2.7, 5.34, 2.7, 5.4), (-2.7, 1.0, -2.64, 5.4), (2.64, 1.0, 2.7, 5.4)):
    m.polygon([(x, y, ZB - 0.02) for x, y in rect(x0, y0, x1, y1)], RSEAM, normal=(0, 0, -1))   # battery door

# ---------------------------------------------------------------- stylus (10.5 cm), along the right side
stylus(m, (4.35, 0.0, 0.15), (4.27, 10.5, 0.15), 0.2, PEN, TIP)
