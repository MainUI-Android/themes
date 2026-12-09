# SPDX-License-Identifier: GPL-3.0-or-later
"""Nintendo 64DD (NUS-010) with the Nintendo 64 sitting on it, a disk half in the drive:
low-poly.

The 64DD is a charcoal drive unit the console stands on, plugged into the console's
underside: the same footprint as the N64 (26.0 x 19.0 cm), about 7 cm tall (from knowledge: no photo). What makes
it read as the 64DD (and not the plain N64):
  * the two-storey stack: the N64 (the n64 model, without a Game Pak: its empty slot
    shows) on a deep charcoal base of the same plan, with the big round front corners
  * the base's front, curving back a little in the middle like the console's: the wide
    disk slot in the middle with the EJECT button to its right, and a grey 64DD disk
    standing half out of the slot, its label on top
  * a seam round the base under the console, vents and the connector on its back
"""
from model import Mat, Model  # noqa: E402
from models import load, module  # noqa: E402

h = module('_nintendo_home')
n64 = module('n64')

SUBJECT = "Nintendo 64DD (NUS-010) with a Nintendo 64 on top and a disk in the drive"
REFS = []
VIEW = (34, 26)
FLAT = (0, 24)
FOV = 24

BODY, SEAM, BLACK, SLIDER = n64.BODY, n64.SEAM, n64.BLACK, n64.SLIDER
DISK = Mat('shell2', (96, 96, 104))       # the disk's grey case
LABEL = Mat('label', (226, 220, 204))     # its label (plain)

HDD = 7.2                   # the drive's height: the console stands on it
ZF, SAG = n64.ZF, 0.0

m = Model('n64dd')


def plan(i):
    return h.sag_plan(n64.HX, n64.ZB, ZF, n64.RF_A, 1.5, SAG, i)


def front_z(x):
    return h.sag_z(x, n64.HX, ZF, n64.RF_A, SAG)


def on_front(pts, color, lift=0.03):
    return m.polygon([(x, y, front_z(x) + lift) for x, y in pts], color, normal=(0.0, 0.0, 1.0))


# ---------------------------------------------------------------- the drive
rings = [h.ring_xz(plan(0.3), 0.0), h.ring_xz(plan(0.0), 0.3), h.ring_xz(plan(0.0), HDD - 0.3),
         h.ring_xz(plan(0.25), HDD)]
h.loft(m, rings, BODY, cap0=SEAM, cap1=SEAM)
on_front([(-12.0, HDD - 0.55), (12.0, HDD - 0.55), (12.0, HDD - 0.42), (-12.0, HDD - 0.42)], SEAM)

# the disk slot in the middle with its door frame, EJECT to the right
SX0, SX1, SY0, SY1 = -5.9, 5.3, 2.7, 4.1
on_front(h.rrect(SX0 - 0.4, SY0 - 0.4, SX1 + 0.4, SY1 + 0.4, 0.45, 2), SEAM)
on_front([(SX0, SY0), (SX1, SY0), (SX1, SY1), (SX0, SY1)], BLACK, lift=0.06)
zb = front_z(8.0)
m.box(7.2, 2.9, zb - 0.3, 8.8, 3.9, zb + 0.25, SLIDER, faces={'back': None})
on_front(h.circle(-9.0, 3.4, 0.2, 8), SEAM)

# the disk, half out of the slot (the shutter end inside), its label on top
with m.part('disk'):
    DX0, DX1, DY0, DY1 = SX0 + 0.55, SX1 - 0.55, SY0 + 0.2, SY0 + 1.2
    zs = front_z(0.0)
    DZ0, DZ1 = zs - 5.5, zs + 4.6
    m.box(DX0, DY0, DZ0, DX1, DY1, DZ1, DISK)
    m.decal_xz([(DX0 + 0.9, zs + 0.7), (DX1 - 0.9, zs + 0.7), (DX1 - 0.9, DZ1 - 0.9), (DX0 + 0.9, DZ1 - 0.9)],
               DY1, LABEL)

# back: the vent and the connector
for k in range(6):
    x = -9.0 + 0.7 * k
    m.polygon([(x + 0.3, 2.0, n64.ZB - 0.02), (x, 2.0, n64.ZB - 0.02), (x, 5.2, n64.ZB - 0.02),
               (x + 0.3, 5.2, n64.ZB - 0.02)], BLACK, normal=(0, 0, -1))
m.polygon([(6.5, 2.4, n64.ZB - 0.02), (3.5, 2.4, n64.ZB - 0.02), (3.5, 3.6, n64.ZB - 0.02),
           (6.5, 3.6, n64.ZB - 0.02)], BLACK, normal=(0, 0, -1))

# ---------------------------------------------------------------- the N64 on top
# without its Game Pak (the slot shows)
CART_MATS = {(c.role, tuple(c)) for c in (n64.CART, n64.CART_DK)}
m.merge(load('n64'), m.move(0, HDD, 0), keep=lambda pts, c: (c.role, tuple(c)) not in CART_MATS)
