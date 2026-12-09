# SPDX-License-Identifier: GPL-3.0-or-later
"""Satellaview (Nintendo BS-X, SHVC-029): the Super Nintendo sitting on the satellite
receiver's base unit; low-poly.

The console is the snes model (20.0 x 24.2 x 7.2 cm). The Satellaview plugs into the
expansion port under the console and takes its whole footprint. What makes it read as
the Satellaview:
  * a second, lower storey under the console: a slab the same width and depth, 4.0 cm
    tall, in the console's grey, so the pair stands as one tall stack
  * its grey front with a dark band across it (the logo's place, left plain), the red
    power light at its right, a groove round the sides, bevelled top edges and a
    recessed plinth
  * vent slots along each side, the receiver's cable socket and vents at the back
  * the BS-X cartridge in the console's slot: a dark cartridge rising 4 cm out of it, the
    8M memory pack standing in its top
Made from knowledge of the real unit (no photo of it was available); the console on top is
the North American SNES, as the snes model shows it.
"""
from models import module
from model import Mat, Model

F = module('_snes_family')
S = F.S

SUBJECT = "Satellaview (BS-X) base unit under a Super Nintendo"
REFS = ["user-supplied lineup photo: North American SNES with its controller, studio photo on white"]
VIEW = (30, 18)
FLAT = (20, 30)
FOV = 22

UNIT = Mat('shell2', (186, 186, 194))      # the unit's grey, a shade darker than the console
PANEL = Mat('trim', (70, 70, 78))          # dark front panel
GROOVE = Mat('trim', (128, 127, 136))      # groove round the sides
PLINTH = Mat('trim', (120, 120, 128))      # recessed plinth
SLOT = Mat('hole', (40, 40, 46))           # vents, socket
LIGHT = Mat('light', (226, 40, 36))        # power light
BSX = Mat('shell2', (92, 92, 100))         # BS-X cartridge
BSX_LABEL = Mat('label', (40, 40, 48))     # its label
PACK = Mat('trim', (52, 52, 58))           # memory pack

H = 4.0                    # height of the unit
YP = 0.5                   # plinth height
BV = 0.4                   # top edge bevel
X1 = S.W2                  # half width (the console's)
ZB, ZF = S.ZB, S.ZF        # back, front

m = Model('satellaview')
F.console(m, dy=H, flaps=False)

# ---------------------------------------------------------------- the unit
prof = [(ZB, YP), (ZF, YP), (ZF, H - BV), (ZF - BV, H), (ZB + BV, H), (ZB, H - BV)]
m.extrude_yz(prof, -X1, X1, UNIT)
m.box(-X1 + 0.6, 0.0, ZB + 0.6, X1 - 0.6, YP, ZF - 0.6, PLINTH, faces={'top': None})

# dark band across the front, the power light at its right
m.decal_xy(F.rect(-X1 + 0.4, 1.6, X1 - 0.4, 2.8), ZF, PANEL)
m.decal_xy(F.rect(7.4, 2.05, 8.4, 2.35), ZF, LIGHT, lift=0.04)

# groove round the sides, vent slots above it
YG = 1.4
for sx in (-1, 1):
    x = sx * (X1 + 0.02)
    m.polygon([(x, YG, ZB + 0.05), (x, YG, ZF - 0.05), (x, YG + 0.12, ZF - 0.05), (x, YG + 0.12, ZB + 0.05)],
              GROOVE, normal=(sx, 0, 0))
    for k in range(10):
        z = ZB + 3.0 + k * 1.2
        m.polygon([(x, 1.9, z), (x, 1.9, z + 0.45), (x, 3.2, z + 0.45), (x, 3.2, z)], SLOT, normal=(sx, 0, 0))

# back: the receiver's cable socket and a vent row
zb = ZB - 0.02
for x0, x1, y0, y1 in ((-7.4, -5.6, 1.2, 2.4), (3.0, 3.25, 1.1, 3.2), (3.6, 3.85, 1.1, 3.2),
                       (4.2, 4.45, 1.1, 3.2), (4.8, 5.05, 1.1, 3.2), (5.4, 5.65, 1.1, 3.2)):
    m.polygon([(x1, y0, zb), (x0, y0, zb), (x0, y1, zb), (x1, y1, zb)], SLOT, normal=(0, 0, -1))

# ---------------------------------------------------------------- the BS-X cartridge
ZC = S.SLOT_Z
X, Z = F.CART_X, F.CART_Z
YT = H + S.HP + 4.0
RC = 0.6
cart = F.rect(-X, H + F.CART_Y0, X, YT - RC)[:2] + F.arc(X - RC, YT - RC, RC, 0, 90, 3) \
    + F.arc(-X + RC, YT - RC, RC, 90, 180, 3)
m.extrude_xy(cart, ZC - Z, ZC + Z, BSX)
m.decal_xy(F.rect(-X + 0.8, H + S.HP + 0.5, X - 0.8, YT - 0.7), ZC + Z, BSX_LABEL)
m.box(-2.75, YT - 0.4, ZC - 0.5, 2.75, YT + 1.2, ZC + 0.5, PACK, faces={'bottom': None})
