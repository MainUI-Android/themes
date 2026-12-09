# SPDX-License-Identifier: GPL-3.0-or-later
"""Sharp X68000 (CZ-600C, 1987), the "Manhattan shape" twin tower, titan grey, low-poly.

Real size about 17.5 x 36.6 x 37.6 cm (W x H x D). What makes it read as the X68000:
  * the tall, narrow, deep case split into two towers by a slot down the middle of the
    front, across the top and down the back
  * the carrying handle that bridges the slot at the top front
  * the black panel across the upper front with the two 5.25-inch floppy drives one over
    the other, each slot with its eject button and busy light
  * the power button and lights on the front of the left tower, the joystick ports,
    headphone socket and volume knob low on the right one
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import Mat, Model  # noqa: E402
from _japan_micros import circle, rect, rounded  # noqa: E402
from _uk_micros import back_decal, side_decal  # noqa: E402

SUBJECT = "Sharp X68000 (CZ-600C, 1987), titan grey twin tower"
REFS = []  # no photos: built from the real dimensions
VIEW = (32, 18)
FLAT = (24, 12)
FOV = 28

GREY = Mat('shell', (108, 110, 116))      # titan grey case
UNDER = Mat('shell', (80, 82, 88))
SLOT = Mat('trim', (66, 68, 74))          # the slot between the towers
PANEL = Mat('shell2', (32, 32, 36))       # the black drive panel
HOLE = Mat('hole', (8, 8, 10))
EJECT = Mat('button', (150, 152, 158))
HANDLE = Mat('shell', (100, 102, 108))
BUTTON = Mat('button', (140, 142, 148))
GREEN = Mat('light', (80, 230, 90))
RED = Mat('light', (240, 60, 40))
PORT = Mat('hole', (20, 20, 22))

HX, H, HZ = 8.75, 36.6, 18.8
XI = 0.7                        # half width of the slot
DZ = 2.6                         # how deep the slot goes in at the front and the back
DY = 4.0                         # and from the top
R = 0.7                          # the towers' rounded vertical edges

m = Model('x68000')

for s in (-1, 1):
    # round the outer vertical edges only
    out = [(s * XI, -HZ), (s * HX, -HZ), (s * HX, HZ), (s * XI, HZ)]
    m.prism(rounded(out, {1: R, 2: R}, 5), 0.0, H, GREY, bottom=UNDER)
# the core joining them, sunk into the slot
m.box(-XI, 0.0, -HZ + DZ, XI, H - DY, HZ - DZ, SLOT, faces={'bottom': UNDER, 'left': None, 'right': None})
# the drive panel's bridge across the slot
YD0, YD1 = 23.4, 31.8
m.box(-XI, YD0, HZ - DZ, XI, YD1, HZ, GREY, faces={'left': None, 'right': None, 'back': None})
# the handle across the top of the slot, at the front
m.cylinder_x(HZ - 1.4, H - 1.1, 0.8, -XI, XI, HANDLE, segments=16, right=False, left=False)

# ---------------------------------------------------------------- front
m.decal_xy(Model.rounded_rect(-HX + 0.55, YD0, HX - 0.55, YD1, 0.4, 2), HZ, PANEL)
for y in (29.3, 25.6):
    m.decal_xy(rect(-6.9, y, 6.9, y + 0.75), HZ, HOLE, lift=0.05)
    m.box(4.6, y - 1.25, HZ, 6.6, y - 0.45, HZ + 0.3, EJECT, faces={'back': None})
    m.decal_xy(rect(-6.6, y - 1.0, -5.8, y - 0.65), HZ, RED, lift=0.05)
# power button and lights on the left tower
m.box(-6.4, 19.6, HZ, -3.6, 21.0, HZ + 0.4, BUTTON, faces={'back': None})
m.decal_xy(rect(-6.4, 18.4, -5.8, 18.8), HZ, GREEN, lift=0.05)
m.decal_xy(rect(-5.2, 18.4, -4.6, 18.8), HZ, RED, lift=0.05)

# the front sockets low on the right tower: two joystick ports, headphones, volume
m.decal_xy(Model.rounded_rect(2.3, 1.6, 8.0, 9.4, 0.4, 2), HZ, PANEL)
for y in (7.0, 4.4):
    m.decal_xy([(3.4, y), (6.9, y), (6.6, y + 1.3), (3.7, y + 1.3)], HZ, HOLE, lift=0.05)
m.decal_xy(circle(3.6, 2.7, 0.35, 12), HZ, HOLE, lift=0.05)
m.cylinder_z(6.3, 2.7, 0.6, HZ, HZ + 0.5, BUTTON, segments=16, back=False)

# ---------------------------------------------------------------- side vents, back
for s in (-1, 1):
    for k in range(6):
        y = 3.0 + k * 1.4
        side_decal(m, s * HX, rect(-HZ + 3.0, y, -HZ + 13.0, y + 0.5), HOLE)
# the back: the fan's grille and the sockets on the right tower, two expansion slot covers on
# the left one
for r0, r1 in ((3.4, 3.0), (2.4, 2.0), (1.4, 1.0)):
    ring = circle(5.1, 29.0, r0, 20)
    inner = circle(5.1, 29.0, r1, 20)
    for i in range(20):
        j = (i + 1) % 20
        back_decal(m, -HZ, [ring[j], ring[i], inner[i], inner[j]], PORT)
for x0, x1, y0, y1 in ((2.6, 7.6, 18.5, 20.0), (2.6, 5.6, 15.5, 17.0), (6.0, 7.6, 15.5, 17.0),
                       (2.6, 7.6, 11.5, 13.5), (2.6, 7.6, 4.0, 9.5)):
    back_decal(m, -HZ, rect(x0, y0, x1, y1), PORT)
for x0 in (-7.6, -4.6):
    back_decal(m, -HZ, rect(x0, 4.0, x0 + 2.4, 30.0), SLOT)
