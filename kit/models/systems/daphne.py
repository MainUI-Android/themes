# SPDX-License-Identifier: GPL-3.0-or-later
"""Pioneer LaserActive (CLD-A100) LaserDisc player, black: the stand-in for Daphne, the
LaserDisc arcade emulator (Dragon's Lair, Space Ace).

42 x 14.9 x 39 cm. Front measured from the owner's straight-front photo (about 45.6 px/cm
in a 4x enlargement). What makes it read as a LaserDisc player, not a VCR or a CD deck:
  * the wide, low, black box with the vented top
  * the long disc tray across the upper front: the three button panels at its left,
    the raised drawer front in the middle, two small round buttons above its right end
  * the dark groove under the tray, the PAC bay cover on the lower left, the gold-rimmed
    remote sensor standing proud in the middle, memory button, phones jack and level knob
    on the lower right
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import Mat, Model  # noqa: E402
from _arcade_cabinets import circle, rect  # noqa: E402

SUBJECT = "Pioneer LaserActive CLD-A100 LaserDisc player, black (front, from slightly above)"
REFS = ["owner-supplied photo: Pioneer LaserActive CLD-A100, front (refs/daphne/1.png)"]
VIEW = (18, 16)
FLAT = (0, 8)

BODY = Mat('shell', (64, 64, 68))
TOP = Mat('shell', (74, 74, 74))
PANEL = Mat('trim', (78, 82, 90))       # tray and button panels
DRAWER = Mat('trim', (86, 90, 98))      # disc drawer front
SEAM = Mat('trim', (22, 22, 26))
BAY = Mat('shell2', (46, 45, 44))       # PAC bay cover
HOLE = Mat('hole', (12, 12, 14))
GOLD = Mat('accent', (206, 160, 58))
GLOSS = Mat('screen', (18, 18, 22))     # remote sensor window
WIN = Mat('label', (150, 150, 150))     # its little grey label window
KNOB = Mat('button', (24, 24, 26))
VENT = Mat('hole', (24, 24, 26))

m = Model('daphne')

W, D, F = 42.0, 39.0, 0.6
X0, X1 = -W / 2, W / 2
ZF, ZB = D / 2, -D / 2
H = F + 14.3


def py(v):
    """photo y (4x enlargement) -> height in cm."""
    return F + (950.0 - v) / 45.6


def px(v):
    return (v - 1017.0) / 45.6


Y_TRAY0, Y_TRAY1, Y_BAND = py(615), py(410), py(300)
Y_GROOVE = py(680)
ZL = ZF - 0.6                           # lower front, set back under the groove
ZG = ZF - 2.0                           # back of the groove

# ---------------------------------------------------------------- case
# upper part (tray and logo band) full depth
m.box(X0, Y_TRAY0, ZB, X1, H, ZF, BODY, faces={'top': TOP, 'bottom': None})
# groove and lower part
m.box(X0, Y_GROOVE, ZB, X1, Y_TRAY0, ZG, BODY, faces={'top': None, 'bottom': None, 'front': SEAM})
m.box(X0, F, ZB, X1, Y_GROOVE, ZL, BODY, faces={'top': SEAM})
# sides of the groove, so it reads as a slot from an angle
for sx in (-1, 1):
    xa, xb = sorted((sx * (X1 - 0.3), sx * X1))
    m.box(xa, Y_GROOVE, ZG, xb, Y_TRAY0, ZL, BODY, faces={'top': None, 'bottom': None})
# underside of the overhang
m.polygon([(X0, Y_TRAY0, ZF), (X0, Y_TRAY0, ZG), (X1, Y_TRAY0, ZG), (X1, Y_TRAY0, ZF)], SEAM,
          normal=(0, -1, 0))
# feet
for fx in (-17.0, 17.0):
    for fz in (-16.0, 16.0):
        m.cylinder(fx, fz, 1.6, 0.0, F, HOLE, segments=8, top=False)

# top vents: two fields of slots near the back, a short and a long band each side
for xa, xb in ((-15.0, -3.0), (3.0, 17.0)):
    for band, zs in ((0, -14.5), (1, -6.5)):
        for k in range(5):
            z = zs + k * 0.9
            m.decal_xz(rect(xa + band * 1.2, z, xb - band * 0.6, z + 0.35), H, VENT)
# top cover seam along the front edge
m.decal_xy(rect(X0, H - 0.12, X1, H - 0.05), ZF, SEAM)

# ---------------------------------------------------------------- upper front
# logo band: small round buttons at the right
for bx in (px(1750), px(1850)):
    m.cylinder_z(bx, py(365), 0.42, ZF, ZF + 0.2, KNOB, segments=10, back=False)
m.decal_xy(rect(px(1792), py(380), px(1808), py(350)), ZF, WIN)
# the tray row: a dark panel with the three button blocks and the drawer front
m.decal_xy(rect(px(105), Y_TRAY0 + 0.05, px(1935), Y_TRAY1), ZF, SEAM, lift=0.02)
for xa, xb in ((110, 322), (332, 437), (445, 552)):
    m.box(px(xa), Y_TRAY0 + 0.12, ZF, px(xb), Y_TRAY1 - 0.12, ZF + 0.35, PANEL, faces={'back': None})
m.box(px(562), Y_TRAY0 + 0.12, ZF, px(1928), Y_TRAY1 - 0.12, ZF + 0.25, PANEL, faces={'back': None})
m.decal_xy(rect(px(456), py(455), px(470), py(440)), ZF + 0.35, GOLD)        # play LED
# the drawer front with its rounded right end
m.box(px(892), Y_TRAY0 + 0.25, ZF + 0.25, px(1608), py(492), ZF + 0.55, DRAWER, faces={'back': None})
m.decal_xy(circle(px(1530), py(548), 0.35, 10), ZF + 0.55, GOLD)              # disc mark's place

# ---------------------------------------------------------------- lower front
# PAC bay cover with its pull tab
m.box(px(152), py(935), ZL, px(865), py(752), ZL + 0.3, BAY, faces={'back': None})
m.box(px(470), py(940), ZL + 0.3, px(582), py(905), ZL + 0.7, KNOB, faces={'back': None})
m.decal_xy(rect(px(160), py(850), px(330), py(830)), ZL + 0.3, GOLD)          # LaserDisc logo
# remote sensor: gold-rimmed, standing proud, narrower at the top
sensor = [(px(960), py(912)), (px(1108), py(912)), (px(1112), py(700)), (px(1090), py(684)),
          (px(978), py(684)), (px(956), py(700))]
m.extrude_xy(sensor, ZL, ZF + 0.9, GOLD, front=GOLD, back=False)
inner = [(px(978), py(890)), (px(1090), py(890)), (px(1094), py(706)), (px(1078), py(696)),
         (px(990), py(696)), (px(974), py(706))]
m.decal_xy(inner, ZF + 0.9, GLOSS, lift=0.04)
m.decal_xy(rect(px(995), py(800), px(1075), py(765)), ZF + 0.9, WIN, lift=0.08)
# memory button, phones jack, level knob
m.cylinder_z(px(1578), py(830), 0.42, ZL, ZL + 0.3, KNOB, segments=10, back=False)
m.decal_xy(circle(px(1692), py(830), 0.5, 12), ZL, GOLD)
m.decal_xy(circle(px(1692), py(830), 0.3, 12), ZL, HOLE, lift=0.05)
m.cylinder_z(px(1792), py(830), 0.9, ZL, ZL + 1.4, KNOB, segments=14, back=False)
# the shallow dip of the lower front's top edge behind the sensor
m.decal_xy([(px(880), Y_GROOVE), (px(1200), Y_GROOVE), (px(1160), py(700)), (px(920), py(700))],
           ZL, SEAM)

# ---------------------------------------------------------------- back
for k in range(4):
    m.decal_xy(circle(-10.0 + 3.0 * k, 9.0, 0.6, 10), ZB, HOLE, lift=-0.02)
m.polygon([(X1 - 3, 3, ZB - 0.02), (X1 - 9, 3, ZB - 0.02), (X1 - 9, 7, ZB - 0.02), (X1 - 3, 7, ZB - 0.02)],
          HOLE, normal=(0, 0, -1))
