# SPDX-License-Identifier: GPL-3.0-or-later
"""Atari 5200 SuperSystem (1982, the four-port model), black, low-poly.

Real size 38 x 10 x 33 cm (W x H x D): a big console, much larger than the 2600, shaped
to small photos from the front right. What makes it read as the 5200:
  * a large, low, almost square black box whose top slopes down over its front third
    to a short front face
  * the broad brushed silver band right across the upper part of the slope, up to the
    flat top, the power switch and its red light at its left end
  * the cartridge slot behind the band in the middle, closed by its dark dust door
  * the big lid of the controller storage compartment over the back of the top, with
    the finger notch at its front edge
  * the four controller ports in a row across the front face
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import Mat, Model  # noqa: E402
from _atari import Slope, arc, back_decal, de9, front_decal, rect, sweep  # noqa: E402
from _atari_consoles import top_rect, top_with_well  # noqa: E402

SUBJECT = "Atari 5200 SuperSystem (1982, four-port model), black with the silver band"
REFS = ["chart crops: Atari 5200 (4-port) with its controller (owner-supplied, refs/atari5200/1.png, 2.png)"]
VIEW = (28, 32)
FLAT = (0, 48)
FOV = 24

BODY = Mat('shell', (32, 32, 34))         # black case
LID = Mat('shell2', (24, 24, 26))         # storage lid
SEAM = Mat('trim', (10, 10, 11))          # seams round the lid and the slot
BAND = Mat('metal', (196, 196, 200))      # brushed silver band
DOOR = Mat('shell2', (46, 46, 50))        # dust door
HOLE = Mat('hole', (6, 6, 7))             # ports, slot, notch
POWER = Mat('button', (40, 40, 44))
LED = Mat('light', (232, 36, 30))
FOOT = Mat('trim', (14, 14, 15))

HX, HZ, R = 19.0, 16.5, 0.8
XI = HX - R
YT = 9.6                                   # flat top
ZC = 0.0                                   # crease: the slope's back edge
PROF = [(-HZ, 0.0), (HZ, 0.0), (HZ, 3.0), (HZ - 0.5, 3.5), (ZC, YT), (-HZ + 0.6, YT), (-HZ, YT - 0.6)]
TOP_E = 4

m = Model('atari5200')
sweep(m, PROF, HX, BODY, skip={3, TOP_E}, r=R, steps=3)
f = Slope(PROF[3], PROF[4])                # the front slope
BU = f.length - 7.0                        # the band covers its upper part

# ---------------------------------------------------------------- the top
SLOT = (-7.2, 7.2, ZC - 4.2, ZC - 0.6, 0.35)
LZ0, LZ1 = -HZ + 1.3, ZC - 5.0             # storage lid
top_with_well(m, -XI, XI, -HZ + 0.6, ZC, YT, SLOT, BODY, HOLE, DOOR)
f.rect(m, -XI, XI, 0, BU, 0, BODY)
f.rect(m, -XI, XI, BU, f.length, 0, BAND)
# the dust door's two flaps meet in the middle
top_rect(m, SLOT[0] + 0.2, (SLOT[2] + SLOT[3]) / 2 - 0.08, SLOT[1] - 0.2, (SLOT[2] + SLOT[3]) / 2 + 0.08,
         YT - SLOT[4], HOLE)
# storage lid: raised a little, its seam and the finger notch at its front
LX = 16.6
top_rect(m, -LX - 0.15, LZ0 - 0.15, LX + 0.15, LZ1 + 0.15, YT, SEAM, lift=0.02)
m.box(-LX, YT, LZ0, LX, YT + 0.18, LZ1, LID, faces={'bottom': None})
m.polygon([(x, YT + 0.21, z) for x, z in
           [(-2.6, LZ1 - 0.2)] + [(px, LZ1 - pz) for px, pz in arc(-2.1, 0.8, 0.5, 180, 270, 3)] +
           [(px, LZ1 - pz) for px, pz in arc(2.1, 0.8, 0.5, 270, 360, 3)] + [(2.6, LZ1 - 0.2)]],
          HOLE, normal=(0, 1, 0))

# power switch and its light at the left end of the band
f.block(m, -16.4, -14.9, BU + 2.9, BU + 3.9, 0, 0.25, POWER)
f.decal(m, rect(-13.6, BU + 3.2, -13.0, BU + 3.8), LED, lift=0.05)

# ---------------------------------------------------------------- walls
for cx in (-12.6, -4.2, 4.2, 12.6):
    front_decal(m, HZ, de9(cx, 1.6, 3.4, 1.4), HOLE)
back_decal(m, -HZ, rect(-14.0, 3.0, -11.4, 4.6), HOLE)
back_decal(m, -HZ, rect(10.0, 3.2, 12.0, 4.2), HOLE)
# rubber feet: the case stands on them
for fx in (-15.5, 15.5):
    for fz in (-13.0, 13.0):
        m.cylinder(fx, fz, 1.0, -0.35, 0.0, FOOT, segments=8, top=False)
m.transform(list(range(len(m.tris))), Model.move(0, 0.35, 0))
