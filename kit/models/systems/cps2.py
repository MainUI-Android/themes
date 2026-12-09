# SPDX-License-Identifier: GPL-3.0-or-later
"""Capcom CP System II (CPS-2, 1993): the A-board and B-board in their blue plastic
cases, clipped together, low-poly.

About 34 x 8 x 23 cm (W x H x D), the USA/Europe blue. What makes it read as CPS-2:
  * a closed plastic box, not a bare board: two stacked rounded shells of the same
    blue, the game's B-board on top of the A-board, a dark seam between them and the
    clips that hold them together on the long sides
  * the white game sticker on the top of the B-board, at the left; a raised plate
    with vent slots at the right
  * the JAMMA edge sticking out of the A-board's right end (a green tongue with gold
    fingers), the kick-harness connector beside it
  * rows of vent slots along the A-board's sides
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import Mat, Model  # noqa: E402
from _arcade_boards import card_edge, rect, side_decal, slab, then  # noqa: E402

SUBJECT = "Capcom CP System II (CPS-2) A+B board cases, USA/Europe blue"
REFS = []  # no photos: built from the real hardware
VIEW = (32, 28)
FLAT = (24, 42)

BLUE = Mat('shell', (40, 88, 182))          # case plastic
SEAM = Mat('trim', (16, 34, 84))            # seam between the shells, clip slots
VENT = Mat('hole', (12, 20, 44))            # vent slots, openings
LABEL = Mat('label', (238, 236, 226))       # game sticker
PCB = Mat('accent', (44, 118, 70))          # the board's edge
CONN = Mat('trim', (34, 34, 38))            # kick-harness connector
FOOT = Mat('trim', (26, 26, 30))            # rubber feet

HX, HZ = 17.0, 11.5
YF = 0.35            # case bottom (on feet)
YA = 4.1             # A-case top
YS = 4.28            # B-case bottom (above the seam)
YB = 7.7             # B-case top

m = Model('cps2')

# ---------------------------------------------------------------- the two cases
for sx in (-1, 1):
    for sz in (-1, 1):
        m.cylinder(sx * (HX - 2.0), sz * (HZ - 2.0), 0.9, 0.0, YF, FOOT, segments=10, top=False)
slab(m, -HX, -HZ, HX, HZ, 1.2, YF, YA, BLUE, bevel=0.2, bottom=True)
slab(m, -HX + 0.45, -HZ + 0.45, HX - 0.45, HZ - 0.45, 0.8, YA, YS, SEAM)
top = slab(m, -HX + 0.3, -HZ + 0.3, HX - 0.3, HZ - 0.3, 1.0, YS, YB, BLUE, bevel=0.45)

# game sticker on the B-board, a raised plate at the right
m.decal_xz(rect(-15.0, -8.6, -1.5, 8.6), YB, LABEL, lift=0.02)
m.box(3.0, YB, -7.0, 14.0, YB + 0.25, 7.0, BLUE, faces={'bottom': None})
for z0 in (-5.6, -2.3, 1.0, 4.3):
    m.decal_xz(rect(4.4, z0, 12.6, z0 + 1.3), YB + 0.25, SEAM, lift=0.02)

# clips holding the B-board on the A-board (two on each long side)
for x in (-9.0, 9.0):
    for sz in (-1, 1):
        z0 = sz * (HZ - 0.45)
        z1 = sz * (HZ + 0.12)
        m.box(x - 1.6, YA - 1.3, min(z0, z1), x + 1.6, YS + 1.1, max(z0, z1), BLUE,
              faces={'back' if sz > 0 else 'front': None})
        zz = max(z0, z1) if sz > 0 else min(z0, z1)
        pts = rect(x - 1.0, YA - 0.9, x + 1.0, YA - 0.55)
        m.polygon([(px, py, zz + sz * 0.02) for px, py in pts], SEAM, normal=(0, 0, sz))

# vent slots along the A-case sides
for sz in (-1, 1):
    z = sz * HZ
    for k in range(9):
        x0 = -6.4 + k * 1.45
        pts = rect(x0, 1.2, x0 + 0.7, 3.4)
        m.polygon([(px, py, z + sz * 0.02) for px, py in pts], VENT, normal=(0, 0, sz))
    for x0 in (-15.4, 10.4):
        for k in range(3):
            pts = rect(x0, 1.35 + k * 0.8, x0 + 5.0, 1.75 + k * 0.8)
            m.polygon([(px, py, z + sz * 0.02) for px, py in pts], VENT, normal=(0, 0, sz))

# ---------------------------------------------------------------- right end: JAMMA, kick harness
ZJ = -3.2            # centre of the JAMMA edge
side_decal(m, rect(ZJ - 6.0, 1.25, ZJ + 6.0, 2.35), HX, VENT)
card_edge(m, PCB, 1.6, 1.76, 1.3, fn=then(Model.rot_y(90), Model.move(HX, 0.0, ZJ)))
m.box(HX, 1.3, 5.2, HX + 0.5, 2.8, 8.6, CONN, faces={'left': None})
side_decal(m, rect(5.5, 1.6, 8.3, 2.5), HX + 0.5, VENT)
