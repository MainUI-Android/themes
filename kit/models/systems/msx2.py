# SPDX-License-Identifier: GPL-3.0-or-later
"""Sony HitBit HB-F1XD (1987), the Japanese MSX2 with the floppy drive built in, black,
low-poly.

Real size about 41 x 6.3 x 25.5 cm (W x H x D). What makes it read as an MSX2, and not
as the MSX1 HitBit (msx):
  * the 3.5-inch floppy drive built into the right end: a taller block whose front holds
    the drive's slot (a disk half out of it), its eject button and its light; the cursor
    keys in a cross on top
  * the all-black MSX keyboard on a lower slope at the left: the five wide function keys
    along the back, the tall RETURN
  * the two cartridge slots side by side in the back deck, their dust flaps closed
  * the speed controller (a slide) and the PAUSE button at the back left
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import Mat, Model  # noqa: E402
from _micros_eu_msx import (PITCH, Slope, case, cross, key_wells, keyboard, msx_keys, rect,  # noqa: E402
                            rounded, slope_with_wells)

SUBJECT = "Sony HitBit HB-F1XD (1987), black MSX2 with the built-in floppy drive"
REFS = []
VIEW = (32, 28)
FLAT = (16, 40)

BODY = Mat('shell', (30, 30, 34))         # black case
UNDER = Mat('shell', (22, 22, 25))
WALL = Mat('trim', (20, 20, 23))          # keyboard well walls
FLOOR = Mat('hole', (8, 8, 10))           # between the keys
KEY = Mat('button', (54, 54, 60))         # black keys
MOD = Mat('button', (86, 86, 94))         # function keys, a shade lighter
DRIVE = Mat('trim', (80, 80, 88))         # drive front, cartridge slot frames
FLAP = Mat('shell2', (46, 46, 52))        # the cartridge slots' dust flaps
EJECT = Mat('button', (150, 150, 158))
DISK = Mat('shell2', (52, 62, 84))        # a 3.5-inch floppy disk
DLABEL = Mat('label', (232, 232, 226))    # its label (no text)
HOLE = Mat('hole', (6, 6, 8))
RED = Mat('accent', (210, 40, 40))        # PAUSE button
LED = Mat('light', (240, 60, 40))
GREEN = Mat('light', (80, 230, 90))       # drive light

HX, HZ = 20.5, 12.75
XS = 9.3                         # where the drive block starts
YT = 6.0                         # the back deck (both parts)

m = Model('msx2')


def part(prof, a, x0, x1, cols):
    """Sweep prof from x0 to x1, leaving out its edge that starts at a (the top slope):
    returns that slope."""
    k = next(i for i, p in enumerate(prof) if abs(p[0] - a[0]) < 1e-6 and abs(p[1] - a[1]) < 1e-6)
    n0 = len(m.tris)
    case(m, prof, (x1 - x0) / 2, BODY, cols=cols, skip={k})
    m.transform(list(range(n0, len(m.tris))), Model.move((x0 + x1) / 2, 0, 0))
    return Slope(a, prof[k + 1])


# ---------------------------------------------------------------- the keyboard part
A = (11.1, 2.3)
B = (-3.2, YT)
f = part(rounded([(-HZ, 0.0), (HZ, 0.0), (HZ, 1.75), A, B, (-HZ, YT)], {2: 0.5, 4: 0.6, 5: 0.5}, 3),
         A, -HX, XS, {0: UNDER})
KX0 = -HX + 0.85
KU0 = 1.0
wells = key_wells([(0, 15, 0, 6)], KX0, KU0)
slope_with_wells(m, f, -HX, XS, wells, BODY, WALL, FLOOR, 0.7)
keyboard(m, f, msx_keys(), KX0, KU0, -0.7, 0.55, {'k': KEY, 'm': KEY, 's': KEY, 'e': KEY, 'f': MOD}, inset=0.1)

# ---------------------------------------------------------------- the drive block
YD = 4.4                         # its front height
C = (HZ - 0.6, YD + 0.3)
g = part(rounded([(-HZ, 0.0), (HZ, 0.0), (HZ, YD), C, B, (-HZ, YT)], {2: 0.4, 4: 0.6, 5: 0.5}, 3),
         C, XS, HX, {0: UNDER})

# the drive: bezel, slot, eject button, light; a disk half out of it
DX0, DX1 = XS + 0.45, HX - 0.5
m.decal_xy(rect(DX0, 0.7, DX1, 3.9), HZ, DRIVE)
m.decal_xy(rect(DX0 + 0.35, 2.4, DX1 - 0.35, 3.05), HZ, HOLE, lift=0.05)
DXC = (DX0 + DX1) / 2
m.box(DXC - 4.5, 2.56, HZ - 0.3, DXC + 4.5, 2.88, HZ + 3.2, DISK, faces={'back': None})
m.decal_xz(rect(DXC - 3.9, HZ + 0.7, DXC + 3.9, HZ + 2.9), 2.88, DLABEL)
m.box(DX1 - 2.4, 1.05, HZ, DX1 - 0.5, 1.75, HZ + 0.3, EJECT, faces={'back': None})
m.decal_xy(rect(DX0 + 0.5, 1.2, DX0 + 1.3, 1.6), HZ, GREEN, lift=0.05)

# the cursor keys on top of it
CX0 = (XS + HX) / 2 - 1.5 * PITCH
cw = key_wells([(0, 3, 0, 3)], CX0, 0.9)
slope_with_wells(m, g, XS, HX, cw, BODY, WALL, FLOOR, 0.6, u1=g.length)
keyboard(m, g, cross(0, 0), CX0, 0.9, -0.6, 0.55, {'c': KEY}, inset=0.1)

# ---------------------------------------------------------------- the back deck
for sx in (-1.2, 8.6):
    x0, x1 = sx, sx + 8.6
    m.box(x0, YT - 0.1, -10.9, x1, YT + 0.3, -6.3, DRIVE, faces={'bottom': None})
    m.decal_xz(rect(x0 + 0.7, -9.4, x1 - 0.7, -7.6), YT + 0.3, HOLE)
    m.decal_xz(rect(x0 + 0.9, -9.2, x1 - 0.9, -8.3), YT + 0.3, FLAP, lift=0.05)
# speed controller (slide) and PAUSE, the power light
m.decal_xz(rect(-17.8, -8.2, -12.6, -7.6), YT, HOLE)
m.box(-16.4, YT, -8.5, -15.4, YT + 0.45, -7.3, MOD, faces={'bottom': None})
m.cylinder(-10.2, -7.9, 0.75, YT, YT + 0.3, RED, segments=16, bottom=False)
m.decal_xz(rect(-7.6, -8.1, -7.0, -7.7), YT, LED, lift=0.04)
