# SPDX-License-Identifier: GPL-3.0-or-later
"""A typical Tiger Electronics LCD handheld game of the early 1990s, black: low-poly.

No photo: built from the common layout of Tiger's licensed single-game handhelds.
Real size about 10.8 x 14.8 x 2.4 cm, upright, the face to +Z. What makes it read as a
Tiger LCD game:
  * the black portrait case with a big window filling its upper half: a brightly printed
    artwork frame (yellow, red and blue bands) round the pale fixed-segment LCD, whose
    dark segments are drawn in place (a figure, platforms, a score)
  * the row of four small grey function buttons (ON, START, SOUND, PAUSE) under it
  * four round direction buttons in a diamond on the left, two big red action buttons
    on the right, and the speaker holes between them
"""
from model import Mat, Model  # noqa: E402
from models import module  # noqa: E402

h = module('_handheld_misc')

SUBJECT = "Tiger Electronics LCD handheld game (typical early-1990s layout), black"
REFS = []
VIEW = (24, 16)
FLAT = (0, 0)

BODY = Mat('shell', (40, 40, 44))          # black case
SEAM = Mat('trim', (70, 70, 76))           # raised rims, seams
ART = Mat('accent', (240, 192, 40))        # printed artwork frame, yellow
ART2 = Mat('accent', (210, 48, 40))        # its red band
ART3 = Mat('accent', (40, 92, 186))        # its blue band
LCD = Mat('screen', (184, 192, 168))       # pale LCD
SEG = Mat('trim', (44, 50, 44))            # LCD segments
FUNC = Mat('button', (150, 150, 156))      # small function buttons
DIR = Mat('button', (96, 96, 104))         # direction buttons
RED = Mat('button', (212, 40, 40))         # action buttons
HOLE = Mat('hole', (16, 16, 18))           # speaker holes

W2, H = 4.8, 13.6
ZB, ZF = -1.1, 1.1

m = Model('tigerlcd')

h.slab(m, h.rrect(-W2, 0, W2, H, 1.0, 1.0, 1.4, 1.4), ZB, ZF, BODY, bevel=0.3, back_bevel=0.3)

# window: a raised rim, the printed artwork frame and the LCD
h.button(m, h.rrect(-4.15, 6.75, 4.15, 13.0, 0.6), ZF, 0.1, SEAM)
zw = ZF + 0.1
m.decal_xy(h.rrect(-3.95, 6.95, 3.95, 12.8, 0.5), zw, ART, lift=0.02)
m.decal_xy(h.rect(-3.95, 11.95, 3.95, 12.45), zw, ART2, lift=0.03)
m.decal_xy(h.rect(-3.95, 7.25, 3.95, 7.65), zw, ART3, lift=0.03)
m.decal_xy(h.rect(-3.1, 7.95, 3.1, 11.75), zw, LCD, lift=0.04)
# segments: a running figure, two platforms, a score
zs = zw + 0.04
for q in (h.ngon(-1.6, 10.05, 0.22, 8),                       # head
          h.rect(-1.75, 9.05, -1.45, 9.8),                    # body
          [(-1.75, 9.1), (-1.45, 9.1), (-1.9, 8.45), (-2.15, 8.55)],
          [(-1.65, 9.1), (-1.4, 9.15), (-1.05, 8.5), (-1.3, 8.42)],
          h.rect(-2.6, 8.2, -0.4, 8.32), h.rect(0.3, 9.2, 2.5, 9.32),
          h.ngon(1.4, 9.7, 0.28, 6)):
    m.decal_xy(q, zs, SEG, lift=0.02)
for i in range(3):
    m.decal_xy(h.rect(1.4 + 0.45 * i, 11.05, 1.7 + 0.45 * i, 11.5), zs, SEG, lift=0.02)

# four small function buttons
for i, fx in enumerate((-2.55, -0.85, 0.85, 2.55)):
    m.decal_xy(h.ngon(fx, 5.75, 0.36, 12), ZF, SEAM, lift=0.02)
    h.dome(m, fx, 5.75, 0.27, ZF, 0.16, FUNC, seg=12)

# direction buttons in a diamond
DX, DY = -2.55, 2.85
m.decal_xy(h.ngon(DX, DY, 1.75, 20), ZF, SEAM, lift=0.02)
for ox, oy in ((0, 1), (1, 0), (0, -1), (-1, 0)):
    h.dome(m, DX + 1.0 * ox, DY + 1.0 * oy, 0.45, ZF, 0.24, DIR, seg=14)

# two action buttons
for bx, by in ((2.0, 2.35), (3.35, 3.45)):
    m.decal_xy(h.ngon(bx, by, 0.78, 18), ZF, SEAM, lift=0.02)
    h.dome(m, bx, by, 0.64, ZF, 0.3, RED, seg=18)

# speaker holes
for i in range(3):
    for j in range(2):
        m.decal_xy(h.ngon(-0.3 + 0.3 * i, 0.75 + 0.3 * j, 0.09, 6), ZF, HOLE, lift=0.03)

# back: battery door
h.back_decal(m, h.rrect(-3.0, 1.0, 3.0, 5.0, 0.3), ZB, SEAM)
h.back_decal(m, h.rrect(-2.92, 1.08, 2.92, 4.92, 0.25), ZB - 0.02, BODY)

# laid out at 9.6 x 13.6 x 2.2 cm, scaled up to the real size
m.transform(range(len(m.tris)), lambda p: (p[0] * 5.4 / W2, p[1] * 14.8 / H, p[2] * 1.2 / ZF))
