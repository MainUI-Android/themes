# SPDX-License-Identifier: GPL-3.0-or-later
"""Capcom CP System (CPS-1, 1988): the bare board stack, low-poly.

About 33 x 6.4 x 30 cm (W x H x D). The A-board at the bottom, the B-board
on metal standoffs above it and, as on Street Fighter II, the small C-board
on top. What makes it read as CPS-1:
  * no case: two big green boards stacked a couple of centimetres apart, the
    same size, with the lower one seen through the gap
  * the JAMMA edge sticking out of the lower (A) board's front: a green
    tongue with gold fingers and the key slot, the kick-harness connector
    beside it
  * the B-board's left half a block of three rows of socketed EPROMs, each
    with its white label: the look of every CPS-1 game board; the long 68000
    and the three DIP switch banks along the front on its right half
  * the small C-board standing on spacers at the back right, its square
    custom chip on top
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import Mat, Model  # noqa: E402
from _arcade_boards import card_edge, chip  # noqa: E402

SUBJECT = "Capcom CP System (CPS-1) A/B/C board stack, green PCBs"
REFS = []  # no photos: built from the real hardware
VIEW = (28, 28)
FLAT = (16, 44)

PCB = Mat('shell', (44, 118, 70))          # green solder mask
PCB2 = Mat('shell2', (34, 98, 58))         # the C-board (a little darker)
CHIP = Mat('trim', (32, 32, 36))           # black chips
LABEL = Mat('label', (238, 236, 224))      # EPROM labels
SOCK = Mat('trim', (70, 70, 76))           # sockets, board-to-board connectors
WHITE = Mat('metal', (226, 222, 206))      # white JST connectors
HOLE = Mat('hole', (36, 36, 40))           # connector openings
DIP = Mat('accent', (40, 96, 200))         # DIP switch banks (blue)
TOG = Mat('button', (240, 240, 240))       # their toggles
POT = Mat('accent', (40, 72, 160))         # volume pot
CAP = Mat('accent', (30, 30, 120))         # electrolytic capacitors
METAL = Mat('metal', (204, 206, 212))      # standoffs
FOOT = Mat('metal', (232, 230, 222))       # nylon feet

HX, HZ = 16.5, 15.0                        # half size of the boards
T = 0.16                                   # board thickness
A0 = 0.9                                   # A-board underside (on feet)
A1 = A0 + T
B0 = 4.2                                   # B-board underside
B1 = B0 + T
C0 = 5.6                                   # C-board underside
C1 = C0 + T

m = Model('cps1')

# ---------------------------------------------------------------- the boards
m.box(-HX, A0, -HZ, HX, A1, HZ, PCB)
m.box(-HX, B0, -HZ, HX, B1, HZ, PCB)
# nylon feet under the A-board, metal standoffs between the boards
for sx in (-1, 1):
    for sz in (-1, 1):
        x, z = sx * (HX - 0.8), sz * (HZ - 0.8)
        m.cylinder(x, z, 0.45, 0.0, A0, FOOT, segments=8, top=False)
        m.cylinder(x, z, 0.38, A1, B0, METAL, segments=6, top=False, bottom=False)
for x, z in ((0.0, -HZ + 0.8), (0.0, HZ - 0.8)):
    m.cylinder(x, z, 0.38, A1, B0, METAL, segments=6, top=False, bottom=False)

# ---------------------------------------------------------------- A-board (lower)
# JAMMA edge and the kick harness
card_edge(m, PCB, A0, A1, 1.0, fn=Model.move(-5.5, 0.0, HZ))
chip(m, 1.6, HZ - 1.6, 5.2, HZ - 0.6, A1, 0.85, WHITE, top=HOLE)
# a volume pot at the left
chip(m, -15.2, HZ - 2.4, -13.6, HZ - 0.8, A1, 0.9, POT)
m.cylinder(-14.4, HZ - 1.6, 0.4, A1 + 0.9, A1 + 1.3, TOG, segments=8, bottom=False)
# rows of logic, seen through the gap
for r, z in enumerate((9.8, 2.2, -4.0)):
    for k in range(6 if r else 4):
        x0 = (-1.5 if r == 0 else -14.0) + k * 2.5
        chip(m, x0, z, x0 + 0.8, z + 2.0, A1, 0.45, CHIP)
chip(m, 3.0, 3.0, 6.6, 6.6, A1, 0.35, CHIP)                      # CPS-A custom
for x in (9.0, 11.0, 13.0):
    m.cylinder(x, 8.0, 0.5, A1, A1 + 1.3, CAP, segments=10)
# board-to-board connectors (they carry the B-board)
for x0 in (-13.0, 1.5):
    chip(m, x0, -8.4, x0 + 11.5, -7.4, A1, B0 - A1, SOCK)

# ---------------------------------------------------------------- B-board (upper)
# program EPROMs with white labels across the front
for k in range(8):
    x0 = -15.0 + k * 1.95
    chip(m, x0 - 0.15, 8.5, x0 + 1.65, 13.9, B1, 0.25, SOCK)       # socket
    chip(m, x0, 8.7, x0 + 1.5, 13.7, B1 + 0.25, 0.3, CHIP)
    m.decal_xz([(x0 + 0.12, 10.2), (x0 + 1.38, 10.2), (x0 + 1.38, 12.6), (x0 + 0.12, 12.6)],
               B1 + 0.55, LABEL, lift=0.02)
# graphics EPROMs, socketed and labelled like the program ROMs: two more rows of eight
for z0 in (1.4, -5.6):
    for k in range(8):
        x0 = -15.0 + k * 1.95
        chip(m, x0 - 0.15, z0 - 0.2, x0 + 1.65, z0 + 5.6, B1, 0.25, SOCK)
        chip(m, x0, z0, x0 + 1.5, z0 + 5.4, B1 + 0.25, 0.3, CHIP)
        m.decal_xz([(x0 + 0.12, z0 + 1.5), (x0 + 1.38, z0 + 1.5), (x0 + 1.38, z0 + 3.9), (x0 + 0.12, z0 + 3.9)],
                   B1 + 0.55, LABEL, lift=0.02)
# logic and RAM on the right half
for k in range(3):
    x0 = 2.0 + k * 4.4
    chip(m, x0, 9.0, x0 + 1.5, 12.6, B1, 0.4, CHIP)
    chip(m, x0, 2.4, x0 + 1.5, 6.0, B1, 0.4, CHIP)
chip(m, 9.0, -3.2, 13.5, 0.4, B1, 0.4, CHIP)
for x in (2.0, 3.6):
    m.cylinder(x, -2.0, 0.5, B1, B1 + 1.2, CAP, segments=10)
chip(m, 2.0, -6.0, 10.0, -3.8, B1, 0.5, CHIP)                    # 68000
# three DIP switch banks along the front
for i in range(3):
    x0 = 7.0 + i * 3.0
    chip(m, x0, 13.0, x0 + 2.4, 14.0, B1, 0.45, DIP)
    for k in range(4):
        tx = x0 + 0.25 + k * 0.55
        m.decal_xz([(tx, 13.25), (tx + 0.3, 13.25), (tx + 0.3, 13.6), (tx, 13.6)],
                   B1 + 0.45, TOG, lift=0.02)

# ---------------------------------------------------------------- C-board (top, back right)
CX0, CX1, CZ0, CZ1 = 3.5, 15.5, -14.0, -5.0
m.box(CX0, C0, CZ0, CX1, C1, CZ1, PCB2)
for x, z in ((CX0 + 0.6, CZ0 + 0.6), (CX1 - 0.6, CZ0 + 0.6), (CX0 + 0.6, CZ1 - 0.6), (CX1 - 0.6, CZ1 - 0.6)):
    m.cylinder(x, z, 0.3, B1, C0, METAL, segments=6, top=False, bottom=False)
chip(m, 4.5, -12.0, 8.5, -8.0, C1, 0.35, CHIP)                    # CPS-B custom
for k in range(3):
    x0 = 10.0 + k * 1.7
    chip(m, x0, -12.5, x0 + 0.8, -9.8, C1, 0.4, CHIP)
chip(m, 10.0, -8.4, 14.8, -7.2, C1, 0.6, WHITE, top=HOLE)
