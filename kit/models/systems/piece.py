# SPDX-License-Identifier: GPL-3.0-or-later
"""Aquaplus P/ECE (2001), the small hobbyist handheld: low-poly.

No photo: built from the real thing. Real size about 8.1 x 5.8 x 1.8 cm, landscape and
pebble-like, the face to +Z. What makes it read as a P/ECE:
  * the small pale landscape body with big round corners and a rounded edge all round
  * the dark screen surround in the middle with the grey 128 x 88 LCD
  * the dark cross pad on the left, A and B on the right, and the two little
    START / SELECT buttons on the face's top corners
"""
from model import Mat, Model  # noqa: E402
from models import module  # noqa: E402

h = module('_handheld_misc')

SUBJECT = "Aquaplus P/ECE (2001), white"
REFS = []
VIEW = (22, 14)
FLAT = (0, 0)

BODY = Mat('shell', (226, 228, 232))       # pearl white body
SEAM = Mat('trim', (176, 180, 188))        # seam round the edge, rings
BEZEL = Mat('trim', (58, 62, 72))          # screen surround
LCD = Mat('screen', (150, 160, 140))       # grey LCD
PAD = Mat('button', (70, 74, 86))          # cross pad
AB = Mat('button', (70, 74, 86))           # A / B
SMALL = Mat('button', (150, 154, 164))     # START / SELECT
PORT = Mat('hole', (30, 30, 34))

W2, H = 4.05, 5.8
ZB, ZF = -0.9, 0.9

m = Model('piece')

body = h.rrect(-W2, 0, W2, H, 1.6, 1.6, 1.8, 1.8, seg=5)
h.slab(m, body, ZB, ZF, BODY, bevel=0.35, back_bevel=0.35)
# the seam between the halves, round the side wall
h.slab(m, h.inset(h.ccw(body), -0.02), -0.04, 0.04, SEAM, bevel=0, back_bevel=0, front=False, back=False)

# screen
m.decal_xy(h.rrect(-2.15, 1.15, 2.15, 4.75, 0.3), ZF, BEZEL, lift=0.03)
m.decal_xy(h.rect(-1.78, 1.55, 1.78, 4.05), ZF, LCD, lift=0.05)

# cross pad
m.decal_xy(h.ngon(-2.95, 2.75, 0.68, 20), ZF, SEAM, lift=0.02)
h.button(m, h.cross(-2.95, 2.75, 0.58, 0.22), ZF, 0.2, PAD)
# B and A
for bx, by in ((2.65, 2.2), (3.25, 3.2)):
    m.decal_xy(h.ngon(bx, by, 0.42, 16), ZF, SEAM, lift=0.02)
    h.dome(m, bx, by, 0.34, ZF, 0.2, AB, seg=16)
# START / SELECT
for sx in (-2.9, 2.9):
    h.button(m, h.pill(sx, 4.75, 0.2, 0.14, 0, 2), ZF, 0.08, SMALL)

# top edge: the USB port; back: battery door
h.top_decal(m, h.rect(-0.5, -0.15, 0.5, 0.15), H, PORT)
h.back_decal(m, h.rrect(-2.3, 1.0, 2.3, 4.6, 0.4), ZB, SEAM)
h.back_decal(m, h.rrect(-2.22, 1.08, 2.22, 4.52, 0.35), ZB - 0.02, BODY)
