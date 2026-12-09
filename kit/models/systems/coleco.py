# SPDX-License-Identifier: GPL-3.0-or-later
"""ColecoVision (Coleco, 1982), low-poly.

Real size about 35.5 x 6.6 x 20.5 cm (W x H x D): a wide, flat black box. What makes it
read as the ColecoVision:
  * the all-black case with the brushed-silver band across the whole front face
  * the expansion-module door standing out of the front below the band, right of centre
  * the deep controller bay in the back left of the top, the two controllers lying in it
    lengthwise: each a black slab with the knob of its short joystick at the left and the
    twelve-key keypad to the right
  * the ribbed vents in front of the bay and along the back of the big stippled panel
    that covers the right half of the top
  * the cartridge slot with its silver plate in front of that panel, the power switch
    left of it and the square reset button right of it

Front faces +Z, origin at the bottom centre.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import Mat, Model  # noqa: E402
from _consoles_early import feet, loft, rect, rounded, top_with_holes, well  # noqa: E402

SUBJECT = "ColecoVision (1982), black, both controllers in their bay"
REFS = ["owner's console-generations chart: ColecoVision with its controller from the front right "
        "(studio photo)", "owner's lineup images: ColecoVision with its controllers (tiny)"]
VIEW = (32, 30)
FLAT = (15, 45)
FOV = 20

CASE = Mat('shell', (40, 40, 42))         # black case
PANEL = Mat('shell2', (52, 52, 54))       # the stippled panel on the right of the top
SEAM = Mat('trim', (16, 16, 17))          # grooves, seams, panel borders
BAND = Mat('metal', (186, 188, 186))      # the silver front band and slot plate
PAD = Mat('shell2', (30, 30, 32))         # controller bodies
KEY = Mat('button', (176, 178, 180))      # silver keypad keys
KNOB = Mat('button', (196, 196, 194))     # the joysticks' brushed knob tops
STICK = Mat('button', (22, 22, 24))       # joystick shafts, reset, power
HOLE = Mat('hole', (8, 8, 8))             # bay, slot, vents
FOOT = Mat('trim', (10, 10, 10))

HX, HZ = 17.75, 10.25
YT = 7.0                  # top
YL = 1.6                  # top of the recessed plinth under the front
ZP = HZ - 0.9             # plinth front
PROF = [(-HZ, 0.0), (ZP, 0.0), (ZP, YL), (HZ, YL), (HZ, YT - 0.8), (HZ - 0.25, YT - 0.25), (HZ - 0.8, YT),
        (-HZ + 0.6, YT), (-HZ, YT - 0.6)]
TOP_E = 6

# the controller bay, back left
BX0, BX1, BZ0, BZ1 = -HX + 1.4, -0.6, -HZ + 0.9, 1.2
YBF = 2.2

m = Model('coleco')

# ---------------------------------------------------------------- case
loft(m, PROF, -HX, HX, CASE, r=0.6, seg=2, cols={1: SEAM}, skip={TOP_E})
top_with_holes(m, YT, -HX + 0.6, HX - 0.6, -HZ + 0.6, HZ - 0.8, [(BX0, BX1, BZ0, BZ1)], CASE)
well(m, BX0, BX1, BZ0, BZ1, YBF, YT, HOLE)

# the silver band across the front face
m.decal_xy(rect(-HX + 0.9, 3.9, HX - 0.9, 6.0), HZ, BAND)
m.decal_xy(rect(-HX + 0.9, 3.7, HX - 0.9, 3.9), HZ, SEAM)

# vents in the plinth
for k in range(14):
    x = -15.0 + k * 1.05
    m.decal_xy(rect(x, 0.35, x + 0.5, YL - 0.25), ZP, HOLE)

# expansion-module door, front right of centre, standing out under the band
DX0, DX1 = 2.6, 14.4
m.box(DX0, 0.0, ZP, DX1, 3.5, HZ + 0.7, CASE, faces={'bottom': None})
m.decal_xy(rect(DX0 + 0.6, 0.5, DX1 - 0.6, 3.0), HZ + 0.7, SEAM)
m.decal_xy(rect(DX0 + 0.8, 0.7, DX1 - 0.8, 2.8), HZ + 0.7, CASE, lift=0.04)

# ribbed vents in front of the bay
for k in range(12):
    x = BX0 + 0.3 + k * 1.0
    m.decal_xz(rect(x, 2.2, x + 0.45, 7.6), YT, HOLE)

# power switch on its small panel, in front of the bay's right end
m.decal_xz(rect(-4.6, 2.2, -0.6, 8.4), YT, PANEL)
m.decal_xz(rect(-2.2, 5.8, -0.9, 7.8), YT, HOLE, lift=0.04)
m.box(-2.0, YT, 6.0, -1.1, YT + 0.45, 6.9, STICK, faces={'bottom': None})

# the stippled panel on the right, ribbed vents along its back
PX0, PX1, PZ0, PZ1 = 0.4, HX - 1.0, -HZ + 1.0, 3.6
m.decal_xz(rect(PX0, PZ0, PX1, PZ1), YT, SEAM)
m.decal_xz(rect(12.6, PZ1 - 0.5, PX1, 5.9), YT, SEAM)
m.decal_xz(rect(PX0 + 0.25, PZ0 + 2.4, PX1 - 0.25, PZ1 - 0.25), YT, PANEL, lift=0.04)
m.decal_xz(rect(12.85, PZ1 - 0.5, PX1 - 0.25, 5.65), YT, PANEL, lift=0.04)
for k in range(22):
    x = PX0 + 0.4 + k * 0.74
    m.decal_xz(rect(x, PZ0 + 0.3, x + 0.36, PZ0 + 2.1), YT, HOLE, lift=0.04)

# cartridge slot with its silver plate, reset button to its right
m.decal_xz(rect(0.8, 4.2, 12.0, 8.9), YT, SEAM)
m.decal_xz(rect(1.1, 4.5, 11.7, 5.6), YT, HOLE, lift=0.04)
m.decal_xz(rect(1.1, 6.0, 11.7, 8.6), YT, BAND, lift=0.04)
m.decal_xz(rect(4.6, 4.5, 11.0, 5.4), YT, BAND, lift=0.06)
m.decal_xz(rect(12.9, 6.2, 15.3, 8.6), YT, SEAM)
m.box(13.3, YT, 6.6, 14.9, YT + 0.3, 8.2, STICK, faces={'bottom': None})

# ---------------------------------------------------------------- the controllers in the bay
CL, CW, CT = 14.8, 5.2, 2.6


def controller(x0, zc, y0):
    """A controller lying lengthwise, face up: joystick end at x0, keypad towards +x."""
    x1 = x0 + CL
    y1 = y0 + CT
    m.prism(rounded(x0, zc - CW / 2, x1, zc + CW / 2, 0.9, 3), y0, y1, PAD, bottom=False)
    jx = x0 + 3.0
    m.cylinder(jx, zc, 1.7, y1, y1 + 0.3, SEAM, segments=16, bottom=False)
    m.cylinder(jx, zc, 0.5, y1 + 0.3, y1 + 1.6, STICK, segments=8, top=False, bottom=False)
    m.cylinder(jx, zc, 1.3, y1 + 1.6, y1 + 2.3, STICK, segments=20, bottom=False, top=KNOB)
    kx = x0 + 6.6
    m.decal_xz(rect(kx, zc - 2.3, x1 - 0.5, zc + 2.3), y1, SEAM)
    for r in range(4):
        for c in range(3):
            x = kx + 1.0 + r * 1.85
            z = zc + (c - 1) * 1.45
            m.box(x - 0.6, y1, z - 0.5, x + 0.6, y1 + 0.22, z + 0.5, KEY, faces={'bottom': None})


zc = (BZ0 + BZ1) / 2
controller(BX0 + 0.3, zc - CW / 2 - 0.15, YBF)
controller(BX0 + 0.3, zc + CW / 2 + 0.15, YBF)

feet(m, [(x, z) for x in (-15.5, 15.5) for z in (-8.0, 7.0)], FOOT)
