# SPDX-License-Identifier: GPL-3.0-or-later
"""Vircon32 (Carra's 32-bit virtual console): its imagined console, a low white box with a
game cartridge standing in the slot on top, low-poly.

Vircon32 has no hardware; the object standing for it is the console of its line-art
icon, built as a console of its 32-bit era would be. About 26 x 15 x 19 cm with the
cartridge in. What makes it read as Vircon32 (and not the Atomiswave, SNES or N64):
  * a wide white case, a third as tall as it is wide, with a bevelled top over a grey base band
  * a dark cartridge standing upright in a raised slot collar in the middle of the top,
    its dark label a small screen showing a 3 x 3 pixel grid, an X of bright blue
    squares with dim ones between, the picture the icon draws above the console
  * on the front only the round red power light at the left and the memory card slot
    at the right
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import Mat, Model  # noqa: E402
from _fantasy import block, rect, slab  # noqa: E402

SUBJECT = "Vircon32 virtual console: a white console with a cartridge in the top slot"
REFS = ["search: Vircon32 virtual console",
        "search: Vircon32 cartridge"]
VIEW = (30, 22)
FLAT = (15, 32)

CASE = Mat('shell', (236, 236, 240))       # white case
BASE = Mat('shell2', (128, 130, 140))      # grey base band
SEAM = Mat('trim', (70, 72, 82))           # seam between them, the collar's slot edge
SLOT = Mat('hole', (18, 18, 22))           # memory card slot, cartridge slot
CART = Mat('shell2', (52, 54, 62))         # the cartridge shell
LABEL = Mat('screen', (24, 30, 58))        # its label, dark as a screen
PIX = Mat('accent', (80, 170, 255))        # the label's pixel X
PIXD = Mat('accent', (48, 102, 153))       # the dim cells between
LED = Mat('light', (240, 40, 40))          # power light

HX, HZ = 13.0, 9.5
YB = 1.8                     # top of the grey base band
YT = 7.4                     # top of the case
# cartridge, centred in x, a little behind the middle
CW, CT = 5.8, 0.9            # half width, half thickness
CZ = -1.5
CY1 = 15.2                   # cartridge top

m = Model('vircon32')

# ---------------------------------------------------------------- case
slab(m, -HX, -HZ, HX, HZ, 2.2, 0.0, YB, BASE, bottom=True, seg=4)
slab(m, -HX + 0.05, -HZ + 0.05, HX - 0.05, HZ - 0.05, 2.15, YB + 0.12, YT, CASE, bevel=0.9, drop=0.7, seg=4)
slab(m, -HX + 0.25, -HZ + 0.25, HX - 0.25, HZ - 0.25, 2.0, YB, YB + 0.12, SEAM, seg=4)

# slot collar: a low rounded block with the dark slot round the cartridge
slab(m, -CW - 1.3, CZ - CT - 1.1, CW + 1.3, CZ + CT + 1.1, 0.8, YT - 0.2, YT + 0.7, CASE, bevel=0.3, drop=0.2, seg=3)
m.decal_xz(rect(-CW - 0.25, CZ - CT - 0.25, CW + 0.25, CZ + CT + 0.25), YT + 0.7, SLOT, lift=0.02)

# ---------------------------------------------------------------- cartridge
block(m, -CW, YT, CZ - CT, CW, CY1, CZ + CT, 0.25, CART, faces={'bottom': None})
# grip ridges along its top
for k in range(5):
    x = -2.0 + k * 1.0
    m.box(x - 0.15, CY1 - 0.02, CZ - 0.5, x + 0.15, CY1 + 0.25, CZ + 0.5, CART, faces={'bottom': None})
# label with the pixel X on its front
LX, LY0, LY1 = CW - 0.8, YT + 1.6, CY1 - 0.9
m.decal_xy(rect(-LX, LY0, LX, LY1), CZ + CT, LABEL, lift=0.02)
cell = 1.5
yc = (LY0 + LY1) / 2
for i in (-1, 0, 1):
    for j in (-1, 0, 1):
        x, y = i * cell, yc + j * cell
        m.decal_xy(rect(x - cell / 2 + 0.06, y - cell / 2 + 0.06, x + cell / 2 - 0.06, y + cell / 2 - 0.06),
                   CZ + CT, PIX if (i + j) % 2 == 0 else PIXD, lift=0.04)

# ---------------------------------------------------------------- front
m.cylinder_z(-HX + 3.2, (YB + YT) / 2 - 0.3, 0.38, HZ - 0.05, HZ + 0.1, LED, segments=12, back=False)
m.decal_xy(rect(HX - 7.6, (YB + YT) / 2 - 0.55, HX - 2.6, (YB + YT) / 2 - 0.05), HZ - 0.05, SLOT, lift=0.03)
