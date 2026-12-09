# SPDX-License-Identifier: GPL-3.0-or-later
"""Sufami Turbo (Bandai, 1996): the adapter plugged into the Super Nintendo's cartridge
slot, two mini cartridges standing in it; low-poly.

The console is the snes model (20.0 x 24.2 x 7.2 cm). What makes it read as the Sufami
Turbo:
  * the grey adapter standing up out of the slot like an oversized cartridge, 15 cm
    wide and 6 cm above the slot housing, wider at the top with rounded shoulders
  * its two cartridge slots side by side in the top (A at the left, B at the right),
    each with a small mini cartridge standing in it, label to the front
  * the console under it, as the snes icon shows it (its dust flaps folded down
    under the adapter)
Made from knowledge of the real adapter (no photo of it was available); the console is the
North American SNES of the snes model.
"""
from models import module
from model import Mat, Model

F = module('_snes_family')
S = F.S

SUBJECT = "Sufami Turbo adapter with two mini cartridges, in a Super Nintendo"
REFS = ["user-supplied lineup photo: North American SNES with its controller, studio photo on white"]
VIEW = (26, 20)
FLAT = (10, 24)
FOV = 22

ADAPTER = Mat('shell2', (192, 193, 202))   # the adapter's light grey
SEAM = Mat('trim', (130, 132, 144))        # parting line
PLATE = Mat('trim', (140, 142, 156))        # name plate
WELL = Mat('hole', (24, 24, 30))           # the slots
CART = Mat('shell', (150, 151, 160))       # mini cartridge shells
LABEL_A = Mat('label', (232, 92, 52))      # their labels
LABEL_B = Mat('label', (54, 120, 220))

m = Model('sufami')
F.console(m, flaps=False)

Y0 = S.HP                  # the housing top
ZC = S.SLOT_Z
HD = 1.65                  # half depth of the adapter above the slot (front behind the slanted face)
YT = Y0 + 6.0              # its top
SX, SZ, SD = 2.95, 0.6, 3.2    # each slot: half width, half depth, depth
SXC = 3.55                 # slot centres at x = -SXC, +SXC
CW, CD, CH = 2.85, 0.5, 5.6    # mini cartridge: half width, half depth, height
CY = YT - SD + 0.05        # cartridge bottom

# ---------------------------------------------------------------- the adapter
# the plug in the slot
m.box(-F.CART_X, F.CART_Y0, ZC - F.CART_Z, F.CART_X, Y0, ZC + F.CART_Z, ADAPTER, faces={'top': None})
# the body: front outline widening to rounded shoulders, extruded through its depth
body = ([(-6.8, Y0), (6.8, Y0), (7.5, Y0 + 3.2)] + F.arc(6.0, YT - 1.5, 1.5, 0, 90, 4)
        + F.arc(-6.0, YT - 1.5, 1.5, 90, 180, 4) + [(-7.5, Y0 + 3.2)])
m.extrude_xy(body, ZC - HD, ZC + HD, ADAPTER)
# the slots: the cartridges fill them, so the dark rim round each is all that shows
for sx in (-SXC, SXC):
    m.decal_xz(F.rect(sx - SX, ZC - SZ, sx + SX, ZC + SZ), YT, WELL)
# parting line across the front, the name plate above it (plain, no logo)
m.decal_xy(F.rect(-7.2, Y0 + 3.0, 7.2, Y0 + 3.12), ZC + HD, SEAM)
m.decal_xy(Model.rounded_rect(-5.2, Y0 + 3.55, 5.2, YT - 0.6, 0.5, 2), ZC + HD, PLATE)

# ---------------------------------------------------------------- the mini cartridges
for sx, lab in ((-SXC, LABEL_A), (SXC, LABEL_B)):
    m.box(sx - CW, CY, ZC - CD, sx + CW, CY + CH, ZC + CD, CART, faces={'bottom': None})
    m.decal_xy(F.rect(sx - CW + 0.35, YT + 0.3, sx + CW - 0.35, CY + CH - 0.45), ZC + CD, lab)
