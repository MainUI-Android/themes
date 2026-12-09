# SPDX-License-Identifier: GPL-3.0-or-later
"""Atari 7800 ProSystem (1986), low-poly.

Real size 32 x 6.8 x 24 cm (W x H x D), shaped to a studio photo from the front right
and above. What makes it read as the 7800:
  * a flat, nearly square charcoal slab with softly rounded ends and a dead level top
  * the brushed silver band right across the middle of the top, a thin rainbow line
    running along its front part
  * the wide, deep black cartridge opening just behind the band, in the middle
  * a row of short vent slits along the back edge of the top
  * across the whole front a fat rounded bumper roll, and between it and the top a
    narrow dark key strip with the four flat console keys: power and pause at the
    left (a red light between them), select and reset at the right
  * the two controller ports in the recessed front face under the bumper, at the left
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import Mat, Model  # noqa: E402
from _atari import Slope, rect, sweep  # noqa: E402
from _atari_consoles import arc_zy, rainbow_line, top_rect, top_with_well, vents_top  # noqa: E402

SUBJECT = "Atari 7800 ProSystem (1986), charcoal with the silver band and rainbow line"
REFS = ["File:Atari-7800-Console-Set.jpg (as cropped in the owner's chart, refs/atari7800/3.jpg)",
        "chart crops: Atari 7800 with its joystick (owner-supplied, refs/atari7800/1.png, 2.png)"]
VIEW = (28, 34)
FLAT = (0, 50)
FOV = 24

SHELL = Mat('shell', (62, 62, 66))        # charcoal case
SIDE = Mat('shell', (54, 54, 58))         # bumper roll, ends, back face
STRIP = Mat('trim', (34, 34, 37))         # key strip and the grooves round it
BASE = Mat('shell2', (24, 24, 26))        # recessed base under the bumper
SILVER = Mat('metal', (214, 214, 216))    # brushed band
KEY = Mat('button', (28, 28, 31))         # console keys
HOLE = Mat('hole', (8, 8, 9))             # cartridge opening, vents, ports
WELL = Mat('hole', (26, 26, 28))          # the opening's walls
LED = Mat('light', (200, 30, 26))

m = Model('atari7800')

HX, R = 16.0, 1.0                 # half width, end rounding
XI = HX - R
ZF, ZB = 12.0, -12.0
YT = 6.8                          # level top
ZTF = 7.6                         # front edge of the flat top
BUMP = (10.0, 3.5, 2.0)           # bumper roll: centre z, y, radius

# side profile, counter-clockwise (z right, y up)
roll = arc_zy(BUMP[0], BUMP[1], BUMP[2], -90, 112, 10)
PROF = ([(ZB + 0.3, 0.0), (9.0, 0.0), (9.0, 1.5)] + roll
        + [(8.85, 5.55), (8.1, 6.45), (ZTF, YT), (ZB + 0.5, YT), (ZB, YT - 0.5), (ZB, 0.3)])
ITOP = PROF.index((ZTF, YT))      # the flat top: drawn below, with the opening cut in
STRIP_EDGES = {PROF.index((8.85, 5.55)): STRIP, PROF.index((8.85, 5.55)) - 1: STRIP}
BASE_EDGES = {1: BASE, 2: BASE}
COLS = {i: SIDE for i in range(3, 3 + len(roll) - 1)}
COLS.update(STRIP_EDGES)
COLS.update(BASE_EDGES)
sweep(m, PROF, HX, SHELL, cols=COLS, skip={ITOP}, r=R, steps=3, end_col=SIDE)

# ---------------------------------------------------------------- top
BAND = (1.4, -4.4)                # silver band: front / back edge (z)
WELL_ = (-4.6, 4.6, BAND[1] - 4.0, BAND[1] - 0.35, 3.0)
top_with_well(m, -XI, XI, ZB + 0.5, ZTF, YT, WELL_, SHELL, WELL, HOLE)
top_rect(m, -XI, BAND[1], XI - 1.0, BAND[0], YT, SILVER)
rainbow_line(m, -XI, XI - 1.0, BAND[0] - 1.6, YT)
vents_top(m, -12.6, 14.2, 30, ZB + 0.9, ZB + 2.2, YT, HOLE, w=0.42)
# a slanted cartridge door seen inside the opening
m.polygon([(-4.0, YT - 2.4, BAND[1] - 0.5), (4.0, YT - 2.4, BAND[1] - 0.5),
           (4.0, YT - 1.0, BAND[1] - 3.8), (-4.0, YT - 1.0, BAND[1] - 3.8)], WELL, normal=(0, 1, 0.5))

# ---------------------------------------------------------------- key strip
k = Slope((8.85, 5.55), (8.1, 6.45))
for x0, x1 in ((-11.4, -9.6), (-8.4, -6.6), (6.2, 8.0), (9.4, 11.2)):
    k.block(m, x0, x1, 0.15, k.length - 0.15, 0, 0.12, KEY)
k.decal(m, rect(-9.15, 0.45, -8.85, 0.75), LED)

# ---------------------------------------------------------------- front, under the bumper
for cx in (-11.5, -7.5):
    m.polygon([(cx - 1.4, 0.35, 9.03), (cx + 1.4, 0.35, 9.03), (cx + 1.4, 1.3, 9.03), (cx - 1.4, 1.3, 9.03)],
              HOLE, normal=(0, 0, 1))
