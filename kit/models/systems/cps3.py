# SPDX-License-Identifier: GPL-3.0-or-later
"""Capcom CP System III (CPS-3, 1996): the game's security cartridge with its CD-ROM,
low-poly.

The cartridge about 25 x 3.8 x 16 cm (W x H x D), the disc 12 cm. A CPS-3 game came
as a black cartridge (the BIOS and the game's key, kept alive by its battery) and a
CD-ROM that the board loads into its flash memory; the cart is the part everyone
knows. What makes it read as CPS-3:
  * a big, thick black plastic cartridge lying flat: rounded corners, a bevelled top,
    the four shell screws in the corners
  * the game sticker in a moulded frame across the top, two short grip ribs behind it
  * the connector end at the right: a dark slot with the gold contacts inside
  * the silver CD-ROM lying in front of it: a cartridge AND a disc, no other arcade
    board came that way
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import Mat, Model  # noqa: E402
from _arcade_boards import GOLD, circle, rect, ring_quads, side_decal, slab  # noqa: E402

SUBJECT = "Capcom CP System III (CPS-3) game cartridge and CD-ROM, black"
REFS = []  # no photos: built from the real hardware
VIEW = (30, 34)
FLAT = (20, 50)

BLACK = Mat('shell', (36, 36, 40))         # cartridge plastic
RIM = Mat('trim', (18, 18, 20))            # moulded rim, grooves, screw recesses
LABEL = Mat('label', (236, 234, 226))      # game sticker
ART = Mat('accent', (200, 40, 36))         # the sticker's art band
SLOT = Mat('hole', (8, 8, 10))             # connector opening
SCREW = Mat('metal', (150, 152, 158))      # shell screws
DISC = Mat('metal', (206, 210, 220))       # the disc's silver side
HUB = Mat('trim', (150, 156, 166))         # clear hub ring

HX, HZ = 12.5, 8.0
H = 3.8
OX, OZ = 0.2, -6.3           # the cartridge's centre
DX, DZ, DR = -6.8, 8.3, 6.0  # the disc's centre and radius
DT = 0.12

m = Model('cps3')

# ---------------------------------------------------------------- cartridge
slab(m, OX - HX, OZ - HZ, OX + HX, OZ + HZ, 1.2, 0.0, H, BLACK, bevel=0.5, bottom=True)


def top(pts, color, lift):
    m.decal_xz([(OX + x, OZ + z) for x, z in pts], H, color, lift=lift)


# the sticker in a moulded frame on the front of the top, two short grip ribs behind it
top(Model.rounded_rect(-10.2, -2.4, 10.2, 7.0, 0.4, 2), RIM, 0.01)
top(rect(-9.8, -2.0, 9.8, 6.6), LABEL, 0.03)
top(rect(-1.6, -1.6, 9.4, 6.2), ART, 0.05)
for k in range(2):
    z0 = -5.6 + k * 0.7
    m.box(OX - 3.0, H, OZ + z0, OX + 3.0, H + 0.2, OZ + z0 + 0.3, BLACK, faces={'bottom': None})
# the four screws in round recesses
for x in (-10.9, 10.9):
    for z in (-6.4, 6.4):
        top(circle(x, z, 0.6, 12), RIM, 0.01)
        m.cylinder(OX + x, OZ + z, 0.32, H, H + 0.06, SCREW, segments=8, bottom=False)

# connector end (right): the slot with the contacts in it
side_decal(m, [(OZ + z, y) for z, y in rect(-5.0, 1.1, 5.0, 2.9)], OX + HX, SLOT)
side_decal(m, [(OZ + z, y) for z, y in rect(-4.6, 1.85, 4.6, 2.15)], OX + HX, GOLD, lift=0.05)
# the groove round the sides where the two halves meet
for sz in (-1, 1):
    pts = rect(OX - HX + 1.2, 1.7, OX + HX - 1.2, 1.85)
    m.polygon([(x, y, OZ + sz * (HZ + 0.02)) for x, y in pts], RIM, normal=(0, 0, sz))
side_decal(m, [(OZ + z, y) for z, y in rect(-HZ + 1.2, 1.7, -5.3, 1.85)], OX + HX, RIM)
side_decal(m, [(OZ + z, y) for z, y in rect(5.3, 1.7, HZ - 1.2, 1.85)], OX + HX, RIM)

# ---------------------------------------------------------------- the CD-ROM, silver side up
N = 32


for r0, r1, color in ((2.3, DR, DISC), (0.75, 2.3, HUB)):
    for q in ring_quads(DX, DZ, r0, r1, N):
        m.decal_xz(q, DT, color, lift=0.0)
m.cylinder(DX, DZ, DR, 0.0, DT, DISC, segments=N, top=False, bottom=False)
for q in ring_quads(DX, DZ, 0.75, DR, N):
    m.polygon([(x, 0.0, z) for x, z in q], DISC, normal=(0, -1, 0))
