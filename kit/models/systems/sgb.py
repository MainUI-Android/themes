# SPDX-License-Identifier: GPL-3.0-or-later
"""Super Game Boy (SNS-027, North America): the adapter cartridge in the Super Nintendo's
slot, a Game Boy Game Pak standing in it; low-poly.

The console is the snes model (20.0 x 24.2 x 7.2 cm). What makes it read as the Super
Game Boy:
  * a dark grey Super Nintendo cartridge (13.0 x 2.0 cm, 6 cm of it above the slot
    housing) with its black label across the lower front (the logo's place, plain)
  * the scoop cut into the middle of its top front edge, and in it the light grey
    Game Boy Game Pak (5.7 x 6.5 x 0.8 cm) standing upright, label to the front,
    3 cm of it rising above the adapter's top
  * the console under it, as the snes icon shows it (its dust flaps folded down
    under the cartridge)
Made from knowledge of the real Super Game Boy (no photo of it was available); the console
is the North American SNES of the snes model.
"""
from models import module
from model import Mat, Model

F = module('_snes_family')
S = F.S

SUBJECT = "Super Game Boy (North American) with a Game Boy Game Pak, in a Super Nintendo"
REFS = ["user-supplied lineup photo: North American SNES with its controller, studio photo on white"]
VIEW = (24, 18)
FLAT = (10, 22)
FOV = 22

SGB = Mat('shell2', (112, 112, 120))       # the adapter cartridge, dark grey
SGB_LABEL = Mat('label', (34, 34, 42))     # its black label (no text)
GRIP = Mat('trim', (84, 84, 92))           # grip ridges
PAK = Mat('shell', (178, 176, 170))        # Game Boy Game Pak grey
PAK_LABEL = Mat('label', (206, 64, 60))    # the Game Pak's label
PAK_RIB = Mat('trim', (140, 138, 132))     # the Game Pak's ridges

m = Model('sgb')
F.console(m, flaps=False)

ZC = S.SLOT_Z
X1, Z1 = F.CART_X, F.CART_Z
Y0 = F.CART_Y0             # bottom, inside the slot
YT = S.HP + 6.0            # top
RC = 0.6                   # top corners
ZS = ZC - 0.25             # back of the scoop
NX, ND, NR = 3.1, 2.6, 0.6     # scoop: half width, depth, corner radius
PW, PH, PD = 2.85, 6.5, 0.8    # Game Pak: half width, height, thickness
PY = YT - ND - 0.8         # its bottom (it goes on into the adapter)
PZ = ZC - 0.2              # its back

# ---------------------------------------------------------------- the adapter cartridge
back = F.rect(-X1, Y0, X1, YT - RC)[:2] + F.arc(X1 - RC, YT - RC, RC, 0, 90, 3) \
    + F.arc(-X1 + RC, YT - RC, RC, 90, 180, 3)
front = (F.rect(-X1, Y0, X1, YT - RC)[:2] + F.arc(X1 - RC, YT - RC, RC, 0, 90, 3)
         + [(NX, YT)] + F.arc(NX - NR, YT - ND + NR, NR, 0, -90, 3)
         + F.arc(-NX + NR, YT - ND + NR, NR, 270, 180, 3) + [(-NX, YT)]
         + F.arc(-X1 + RC, YT - RC, RC, 90, 180, 3))
m.extrude_xy(back, ZC - Z1, ZS, SGB)
m.extrude_xy(front, ZS, ZC + Z1, SGB)
# label across the lower front, grip ridges across the top of the back
m.decal_xy(F.rect(-X1 + 0.7, S.HP + 0.5, X1 - 0.7, YT - ND - 0.5), ZC + Z1, SGB_LABEL)
for k in range(4):
    y = YT - 0.7 - 0.45 * k
    m.polygon([(X1 - 0.8, y, ZC - Z1 - 0.02), (-X1 + 0.8, y, ZC - Z1 - 0.02),
               (-X1 + 0.8, y + 0.16, ZC - Z1 - 0.02), (X1 - 0.8, y + 0.16, ZC - Z1 - 0.02)], GRIP, normal=(0, 0, -1))

# ---------------------------------------------------------------- the Game Pak
zf = PZ + PD
m.box(-PW, PY, PZ, PW, PY + PH, zf, PAK, faces={'bottom': None})
m.decal_xy(F.rect(-PW + 0.55, PY + 1.0, PW - 0.55, PY + 4.7), zf, PAK_LABEL)
for k in range(3):
    y = PY + PH - 0.5 - 0.35 * k
    m.decal_xy(F.rect(-PW + 0.5, y, PW - 0.5, y + 0.12), zf, PAK_RIB)
