# SPDX-License-Identifier: GPL-3.0-or-later
"""Milton Bradley Microvision (1979) with a game cartridge in it: low-poly.

Real size about 9.4 x 24.0 x 3.2 cm. Stands upright, the face to +Z. Layout read from
the owner's small photo of a unit with the Block Buster cartridge. What makes it read
as a Microvision:
  * the long narrow black base, a black band across its top end
  * the tan cartridge clipped over its upper two thirds, forming the face: the blue
    title label at the top, the small square LCD window in its framed recess, the
    row of three blue keys and the single key below them
  * the bottom third left black, with the round paddle knob and the raised plate
    beside it
"""
from model import Mat, Model  # noqa: E402
from models import module  # noqa: E402

h = module('_handheld_misc')

SUBJECT = "Milton Bradley Microvision with the Block Buster cartridge"
REFS = ["owner-supplied photo: Milton Bradley Microvision with a cartridge, at an angle"]
VIEW = (24, 16)
FLAT = (0, 0)

BASE = Mat('shell', (46, 43, 43))          # black base
EDGE = Mat('trim', (30, 28, 28))           # its seams
CART = Mat('shell2', (212, 186, 160))      # tan cartridge
RECESS = Mat('trim', (176, 152, 128))      # the window recess and seams
LABEL = Mat('label', (52, 112, 176))       # blue title label
LABEL2 = Mat('accent', (120, 196, 96))     # the green stripe under the title
FRAME = Mat('trim', (58, 56, 54))          # dark frame round the LCD
LCD = Mat('screen', (156, 156, 144))       # grey LCD
KEY = Mat('button', (54, 116, 178))        # blue keys
KNOB = Mat('button', (40, 36, 36))         # paddle knob
RING = Mat('metal', (150, 150, 152))       # its bright rim
PRINT = Mat('trim', (98, 96, 96))          # the band's printed name area
PLATE = Mat('trim', (62, 58, 58))          # the raised plate by the knob

W2, H = 4.5, 24.0
ZB, ZF = -1.6, 0.9               # base
ZC = 1.55                        # the cartridge's face
CY0, CY1 = 6.3, 22.6             # the cartridge's ends

m = Model('mv')

# ---------------------------------------------------------------- base
h.slab(m, h.rrect(-W2, 0, W2, H, 0.6), ZB, ZF, BASE, bevel=0.25, back_bevel=0.25)
m.decal_xy(h.rect(-2.6, 23.1, 1.4, 23.45), ZF, PRINT, lift=0.02)

# ---------------------------------------------------------------- cartridge
cart = h.rrect(-4.12, CY0, 4.12, CY1, 0.3, 0.3, 0.2, 0.2, seg=2)
h.slab(m, cart, ZF - 0.3, ZC, CART, bevel=0.12, back_bevel=0, back=False)
zc = ZC
# blue title label with its stripe
m.decal_xy(h.rrect(-3.35, 19.3, 3.35, 22.15, 0.3), zc, LABEL, lift=0.03)
m.decal_xy(h.rect(-2.6, 19.75, 2.6, 19.9), zc, LABEL2, lift=0.05)
# LCD window in its recess
m.decal_xy(h.rect(-2.75, 14.3, 2.75, 18.75), zc, RECESS, lift=0.02)
m.decal_xy(h.rect(-2.15, 14.75, 2.15, 18.4), zc, FRAME, lift=0.04)
m.decal_xy(h.rect(-1.7, 15.05, 1.7, 17.95), zc, LCD, lift=0.06)
# keys: a row of three and one below
for kx in (-2.25, 0.0, 2.25):
    m.decal_xy(h.rrect(kx - 0.92, 11.2, kx + 0.92, 12.45, 0.2), zc, RECESS, lift=0.02)
    h.button(m, h.rrect(kx - 0.8, 11.3, kx + 0.8, 12.35, 0.15), zc, 0.18, KEY)
m.decal_xy(h.rrect(-0.92, 8.9, 0.92, 10.15, 0.2), zc, RECESS, lift=0.02)
h.button(m, h.rrect(-0.8, 9.0, 0.8, 10.05, 0.15), zc, 0.18, KEY)

# ---------------------------------------------------------------- bottom: paddle knob and plate
m.cylinder_z(-1.1, 4.1, 1.0, ZF - 0.25, ZF + 0.2, RING, segments=20, back=False)
m.cylinder_z(-1.1, 4.1, 0.76, ZF + 0.2, ZF + 0.7, KNOB, segments=20, back=False)
h.button(m, h.rect(0.8, 1.1, 3.6, 5.7), ZF, 0.22, PLATE)
