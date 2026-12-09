# SPDX-License-Identifier: GPL-3.0-or-later
"""Arduboy (2016), the credit-card sized open-source handheld: low-poly.

No photo: built from the real thing. Real size 8.56 x 5.4 x 0.5 cm (a credit card,
a few millimetres thick), landscape, the face to +Z. What makes it read as an Arduboy:
  * the thin card with small rounded corners: a silver face plate over a black core
  * the black window centred at the top with the small white-on-black OLED in it
  * the four separate square direction buttons on the left, the round A and B to the
    right, all low on the card; the USB port and power switch on the top edge
"""
from model import Mat, Model  # noqa: E402
from models import module  # noqa: E402

h = module('_handheld_misc')

SUBJECT = "Arduboy (production model, 2016)"
REFS = []
VIEW = (22, 14)
FLAT = (0, 0)

FACE = Mat('shell', (196, 198, 204))       # silver face plate
CORE = Mat('trim', (36, 38, 42))           # black board between the plates
BACK = Mat('shell2', (176, 178, 184))      # back plate
WINDOW = Mat('trim', (20, 20, 22))         # black screen window
OLED = Mat('screen', (14, 16, 20))         # the OLED (off pixels)
PIX = Mat('light', (236, 240, 244))        # lit pixels
KEY = Mat('button', (60, 62, 68))          # buttons
RING = Mat('trim', (150, 152, 158))        # rings round the buttons
PORT = Mat('hole', (20, 20, 22))

W2, H = 4.28, 5.4
ZB, ZF = -0.25, 0.25

m = Model('arduboy')

card = h.rrect(-W2, 0, W2, H, 0.32)
# back plate, black core, face plate
h.slab(m, card, ZB, ZB + 0.12, BACK, bevel=0, back_bevel=0.05, front=False)
h.slab(m, card, ZB + 0.12, ZF - 0.12, CORE, bevel=0, back_bevel=0, front=False, back=False)
h.slab(m, card, ZF - 0.12, ZF, FACE, bevel=0.05, back_bevel=0, back=False)

# screen window and OLED
m.decal_xy(h.rrect(-2.25, 2.55, 2.25, 4.95, 0.2), ZF, WINDOW, lift=0.02)
m.decal_xy(h.rect(-1.55, 3.0, 1.55, 4.55), ZF, OLED, lift=0.03)
# a few lit pixels: a ship and two blocks, a line of ground
for q in (h.rect(-1.1, 3.55, -0.75, 3.8), h.rect(-0.95, 3.8, -0.85, 3.95),
          h.rect(0.35, 3.9, 0.6, 4.15), h.rect(0.9, 3.45, 1.15, 3.7),
          h.rect(-1.45, 3.12, 1.45, 3.18)):
    m.decal_xy(q, ZF, PIX, lift=0.05)

# direction buttons: four separate squares
DX, DY = -2.85, 1.45
for ox, oy in ((0, 1), (1, 0), (0, -1), (-1, 0)):
    cx, cy = DX + 0.62 * ox, DY + 0.62 * oy
    m.decal_xy(h.rrect(cx - 0.33, cy - 0.33, cx + 0.33, cy + 0.33, 0.08), ZF, RING, lift=0.01)
    h.button(m, h.rrect(cx - 0.26, cy - 0.26, cx + 0.26, cy + 0.26, 0.06), ZF, 0.1, KEY)
# A and B
for bx, by in ((2.3, 1.15), (3.3, 1.7)):
    m.decal_xy(h.ngon(bx, by, 0.42, 16), ZF, RING, lift=0.01)
    h.dome(m, bx, by, 0.34, ZF, 0.12, KEY, seg=16)

# top edge: micro USB and the power switch
h.top_decal(m, h.rect(-0.4, -0.08, 0.4, 0.08), H, PORT)
m.box(1.6, H, -0.08, 2.0, H + 0.08, 0.08, KEY, faces={'bottom': None})
