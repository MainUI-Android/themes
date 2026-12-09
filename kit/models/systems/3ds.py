# SPDX-License-Identifier: GPL-3.0-or-later
"""Nintendo 3DS (original CTR-001, 2011), Flame Red, opened on the table: low-poly.

Real size closed 13.4 x 2.1 x 7.4 cm (W x H x D); the lower half 1.2 thick, the upper 13.4 x
6.9 x 0.9. The lower half lies on the table, the upper half is raised on the hinge. What
makes it read as the 3DS (and not the DS):
  * a smaller, squarer clamshell than the DS, glossy red all over the outside
  * the upper half's inner face black inside a thin red rim, the wide 5:3 3D screen (7.7 x 4.6 cm) low in it,
    the round inner camera over it, a small cross of speaker holes left and right, the 3D
    depth slider on the right edge
  * the lower half's red face: the 4:3 touch screen in a black frame on a raised red
    plate that runs to the front edge, the SELECT / HOME / START keys under it; on the left
    the grey Circle Pad in its ring above the red D-pad; on the right the red X / Y / A / B
    diamond with the POWER key under it
  * the thick red hinge barrel across the back of the lower half
"""
from model import Mat, Model  # noqa: E402
from models import module  # noqa: E402

h = module('_nintendo_modern')

SUBJECT = "Nintendo 3DS (original CTR-001, 2011), Flame Red, opened"
REFS = ["owner photo: original 3DS in red, opened, straight front (refs/3ds/1.png)",
        "owner photo: original 3DS in Aqua Blue, opened, three-quarter view (refs/3ds/2.png, "
        "tiny: proportions and opening angle only)"]
VIEW = (16, 32)
FLAT = (0, 30)

RED = Mat('shell', (214, 38, 52))           # glossy Flame Red shell and lower face
RED_D = Mat('shell', (176, 28, 42))         # the hinge barrel (in its own shadow)
BLACK = Mat('shell2', (22, 22, 26))         # the upper half's black inner face
FRAME = Mat('trim', (18, 18, 20))           # touch screen frame, Circle Pad well
LCD = Mat('screen', (60, 72, 86))           # the (off) screens
PAD = Mat('button', (198, 198, 200))        # the Circle Pad's grey cap
KEY = Mat('button', (192, 28, 44))          # red D-pad, X / Y / A / B, POWER
BAR = Mat('trim', (140, 22, 34))            # SELECT / HOME / START, seams
SLIDER = Mat('metal', (170, 172, 178))      # 3D depth slider nub
HOLE = Mat('hole', (8, 8, 10))              # speaker holes, camera, slider track, socket
LED = Mat('light', (60, 200, 120))          # 3D lamp

W2 = 6.7
DL, TL = 7.4, 1.2               # lower half: depth, thickness
DU, TU = 6.9, 0.9               # upper half
ZL0, ZL1 = -TL / 2, TL / 2
ZU0, ZU1 = -TU / 2, TU / 2
HR = 0.5                        # hinge barrel radius
HY = DL - 0.55                  # its axis, in the lower half's frame (y from the front edge)
HZ = ZL1 + 0.1
HX = 5.1                        # half length of the barrel
OPEN = 45                       # the lid raised this many degrees from the table

m = Model('3ds')

# ---------------------------------------------------------------- lower half
lo = Model('3ds_lower')
h.slab(lo, lambda i: h.rrect(-W2 + i, i, W2 - i, DL - i, (0.6 - i, 0.6 - i, 0.9 - i, 0.9 - i), 3),
       ZL0, ZL1, RED, back_bevel=0.3, front_bevel=0.25)

# the raised plate round the touch screen, the screen in its black frame, the key bar
PZ = ZL1 + 0.08
lo.extrude_xy(h.rrect(-3.8, 0.05, 3.8, 6.3, (0.3, 0.3, 0.5, 0.5), 2), ZL1 - 0.01, PZ, RED, back=False)
h.decal(lo, h.rrect(-3.45, 1.0, 3.45, 6.0, 0.15, 1), PZ, FRAME)
h.decal(lo, h.rect(-3.07, 1.2, 3.07, 5.8), PZ, LCD, lift=0.04)
for x in (-2.2, 0.0, 2.3):
    h.decal(lo, h.pill(x, 0.5, 1.5, 0.22), PZ, BAR)
# Circle Pad in its ring over the D-pad
h.decal(lo, h.circle(-4.85, 4.4, 1.08, 24), ZL1, BAR)
h.decal(lo, h.circle(-4.85, 4.4, 0.9, 24), ZL1, FRAME, lift=0.03)
h.dome(lo, -4.85, 4.4, 0.72, ZL1, 0.3, PAD, segments=20, rings=2)
h.key(lo, h.cross(-4.95, 2.05, 0.8, 0.25), ZL1, 0.16, KEY)
# X / Y / A / B, POWER under them
for dx, dy in ((0, 0.76), (-0.76, 0), (0.76, 0), (0, -0.76)):
    h.button(lo, 5.0 + dx, 4.3 + dy, 0.34, ZL1, 0.16, KEY, segments=14)
h.key(lo, h.rrect(4.25, 0.5, 4.75, 0.95, 0.1, 1), ZL1, 0.08, KEY)
# the headphone socket in the front edge
lo.polygon([(x, -0.02, z) for x, z in reversed(h.circle(0, 0.0, 0.22, 10))], HOLE, normal=(0, -1, 0))

# ---------------------------------------------------------------- upper half
up = Model('3ds_upper')
h.slab(up, lambda i: h.rrect(-W2 + i, i, W2 - i, DU - i, (0.75 - i, 0.75 - i, 0.4 - i, 0.4 - i), 3),
       ZU0, ZU1, RED, back_bevel=0.25, front_bevel=0.08, steps=2, side_colors=[(ZU0, RED)])
# the black inner face, a thin band of red framing it
h.decal(up, h.rrect(-W2 + 0.15, 0.05, W2 - 0.15, DU - 0.15, 0.6, 3), ZU1, BLACK)
h.decal(up, h.rect(-3.9, 0.9, 3.9, 5.55), ZU1, LCD, lift=0.08)
h.decal(up, h.circle(0, 6.3, 0.2, 10), ZU1, HOLE, lift=0.07)             # inner camera
for sx in (-1, 1):
    for dx, dy in ((0, 0), (0.3, 0), (-0.3, 0), (0, 0.3), (0, -0.3)):
        h.decal(up, h.circle(sx * 5.25 + dx, 3.5 + dy, 0.06, 6), ZU1, HOLE, lift=0.07)
# 3D depth slider down the right edge, the lamp beside it
h.decal(up, h.rect(6.1, 2.2, 6.3, 4.4), ZU1, HOLE, lift=0.07)
up.box(6.05, 2.35, ZU1 + 0.05, 6.35, 2.85, ZU1 + 0.15, SLIDER, faces={'back': None})
h.decal(up, h.circle(5.55, 2.4, 0.07, 6), ZU1, LED, lift=0.07)

# ---------------------------------------------------------------- pose
FRONT_Z = 3.7
m.merge(lo, h.lower_pose(FRONT_Z, ZL0))
AY, AZ = HZ - ZL0, FRONT_Z - HY                     # the hinge axis on the table
m.merge(up, h.upper_pose(AY, AZ, OPEN, HR - 0.15))

# the hinge barrel
m.cylinder_x(AZ, AY, HR, -HX, HX, RED_D, segments=16)
for s in (-1, 1):
    x0, x1 = sorted((s * HX, s * (W2 - 0.15)))
    m.cylinder_x(AZ, AY, HR - 0.08, x0, x1, BAR, segments=16)

h.recentre(m)
