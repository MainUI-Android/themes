# SPDX-License-Identifier: GPL-3.0-or-later
"""NEC TurboGrafx-CD (1989): the TurboGrafx-16 docked to the CD-ROM interface
unit behind it, the CD-ROM player seated in the unit's tray.

No photo: built from knowledge of the real unit. The TurboGrafx-16 is the
pcengine model (36 x 23 cm); the interface unit behind it is as wide, about
16 cm deep and 7 cm high, rounded at the rear, with a tray on its left in
which the square black CD-ROM player (14.5 x 14.5 x 3.8 cm) sits, vents on
the right. What makes it read as the TurboGrafx-CD: the black TurboGrafx-16
in front and, behind it, the square player whose top is almost all a round
lid with a dark band across it, the red track display at its front left
corner and the play buttons at its front right.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import Mat, Model  # noqa: E402
from _nec import loft, ngon, rrect  # noqa: E402
from models import load  # noqa: E402

SUBJECT = "NEC TurboGrafx-CD (1989): TurboGrafx-16, CD-ROM interface unit and CD-ROM player, black"
REFS = []
VIEW = (26, 36)
FLAT = (14, 46)

IFU = Mat('shell2', (50, 50, 54))
PLAYER = Mat('shell', (58, 58, 64))
LID = Mat('shell', (86, 86, 94))
RIM = Mat('trim', (110, 110, 120))
GROOVE = Mat('trim', (20, 20, 22))
WINDOW = Mat('screen', (100, 102, 116))
DISPLAY = Mat('screen', (150, 26, 30))
BTN = Mat('button', (110, 112, 122))
HOLE = Mat('hole', (10, 10, 12))

m = Model('pcenginecd')
m.merge(load('pcengine'))

ZF, ZB = -11.5, -27.5          # interface unit front (the console's rear) / back
HI = 7.0                       # its top
HT = 5.0                       # tray floor (player bottom)
TX0, TX1 = -17.0, -1.6         # tray
TZ0, TZ1 = ZB + 0.6, ZF - 0.6
PS = 14.5
PX0, PZ0 = (TX0 + TX1) / 2 - PS / 2, (TZ0 + TZ1) / 2 - PS / 2
PX1, PZ1 = PX0 + PS, PZ0 + PS
PCX, PCZ = (PX0 + PX1) / 2, (PZ0 + PZ1) / 2
HP = HT + 3.8                  # player top

# ---------------------------------------------------------------- interface unit
# right part (full height) and the tray walls as one outline with the tray cut out
body = rrect(-18.0, ZB, 18.0, ZF, 2.6, rf=0.01)
loft(m, [(0.0, body), (HI, body)], IFU, top=False, bottom=GROOVE)
# top around the tray: front strip, rounded back strip, left and right parts
rest = rrect(-18.0, ZB, 18.0, ZF, 2.6, rf=0.01)
back = [p for p in rest if p[1] < TZ0 - 1e-6]
top_parts = [[(-18.0, TZ1), (18.0, TZ1), (18.0, ZF), (-18.0, ZF)],
             [(18.0, TZ0)] + back + [(-18.0, TZ0)],
             [(-18.0, TZ0), (TX0, TZ0), (TX0, TZ1), (-18.0, TZ1)],
             [(TX1, TZ0), (18.0, TZ0), (18.0, TZ1), (TX1, TZ1)]]
for pts in top_parts:
    m.polygon([(x, HI, z) for x, z in pts], IFU, normal=(0, 1, 0))
# tray walls and floor
m.decal_xz([(TX0, TZ0), (TX1, TZ0), (TX1, TZ1), (TX0, TZ1)], HT, HOLE, lift=0.0)
m.polygon([(TX0, HT, TZ1), (TX1, HT, TZ1), (TX1, HI, TZ1), (TX0, HI, TZ1)], IFU, normal=(0, 0, -1))
m.polygon([(TX0, HT, TZ0), (TX1, HT, TZ0), (TX1, HI, TZ0), (TX0, HI, TZ0)], IFU, normal=(0, 0, 1))
m.polygon([(TX0, HT, TZ0), (TX0, HT, TZ1), (TX0, HI, TZ1), (TX0, HI, TZ0)], IFU, normal=(1, 0, 0))
m.polygon([(TX1, HT, TZ0), (TX1, HT, TZ1), (TX1, HI, TZ1), (TX1, HI, TZ0)], IFU, normal=(-1, 0, 0))
# vent slots on the right part of the top
for k in range(9):
    z = ZB + 3.0 + k * 1.15
    m.decal_xz([(2.0, z), (15.0, z), (15.0, z + 0.45), (2.0, z + 0.45)], HI, GROOVE)

# ---------------------------------------------------------------- CD-ROM player
m.box(PX0, HT, PZ0, PX1, HP, PZ1, PLAYER, faces={'bottom': None})
m.decal_xy([(PX0 + 0.1, HT + 1.6), (PX1 - 0.1, HT + 1.6), (PX1 - 0.1, HT + 1.72), (PX0 + 0.1, HT + 1.72)], PZ1,
           GROOVE)
RL = 6.2
LCZ = PCZ - 0.4
with m.part('lid'):
    m.cylinder(PCX, LCZ, RL, HP, HP + 0.3, LID, segments=24, bottom=False)
    m.decal_xz(ngon(PCX, LCZ, RL - 0.05, 24), HP + 0.3, RIM, lift=0.01)
    m.decal_xz(ngon(PCX, LCZ, RL - 0.35, 24), HP + 0.3, LID, lift=0.02)
    hx = math.sqrt(RL ** 2 - 1.4 ** 2) - 0.2
    m.decal_xz([(PCX - hx, LCZ - 1.4), (PCX + hx, LCZ - 1.4), (PCX + hx, LCZ + 1.0), (PCX - hx, LCZ + 1.0)],
               HP + 0.3, GROOVE)
    for wx0, wx1 in ((-hx + 0.4, -hx + 2.8), (hx - 2.8, hx - 0.4)):
        m.decal_xz([(PCX + wx0, LCZ - 1.0), (PCX + wx1, LCZ - 1.0), (PCX + wx1, LCZ + 0.6), (PCX + wx0, LCZ + 0.6)],
                   HP + 0.3, WINDOW, lift=0.04)
m.decal_xz([(PCX - 2.5, PZ0 + 0.2), (PCX + 2.5, PZ0 + 0.2), (PCX + 2.5, PZ0 + 0.7), (PCX - 2.5, PZ0 + 0.7)], HP,
           GROOVE)
# red track display (front left corner), buttons (front right)
m.decal_xz(ngon(PX0 + 1.2, PZ1 - 1.2, 0.75, 10), HP, DISPLAY)
m.decal_xz(ngon(PX1 - 1.2, PZ1 - 1.2, 0.65, 10), HP, BTN)
m.decal_xz([(PX1 - 3.6, PZ1 - 0.9), (PX1 - 2.3, PZ1 - 0.9), (PX1 - 2.3, PZ1 - 0.45), (PX1 - 3.6, PZ1 - 0.45)], HP,
           BTN)
m.decal_xz([(PX1 - 1.7, PZ1 - 3.0), (PX1 - 0.7, PZ1 - 3.0), (PX1 - 0.7, PZ1 - 2.4), (PX1 - 1.7, PZ1 - 2.4)], HP,
           BTN)

# centre on z = 0
_zs = [v[2] for v in m.verts]
DZ = round(-(min(_zs) + max(_zs)) / 2, 3)
m.transform(list(range(len(m.tris))), m.move(0, 0, DZ))
