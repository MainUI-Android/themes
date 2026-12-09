# SPDX-License-Identifier: GPL-3.0-or-later
"""OpenBOR (the beat 'em up engine): a punching fist, low-poly.

OpenBOR has no hardware; the object standing for it is the fist of its line-art icon:
Beats of Rage. A chunky toy fist 13 cm wide, seen knuckles first. What makes it read as
a fist:
  * four curled fingers side by side across the top, rounded blocks with gaps between
    them and the knuckles standing out in front of the back of the hand
  * the thumb folded up the left side, the palm block behind and below the fingers
  * a red fighter's wristband under it (the icon's impact marks are left to the 2D
    styles: in 3D they read as stray dashes)
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import Mat, Model  # noqa: E402
from _fantasy import block  # noqa: E402
from _engines_a import bevel_xy, rot_z, rounded  # noqa: E402

SUBJECT = "OpenBOR: a clenched fist with a red wristband, toy-like"
REFS = ["kit/system_glyphs.py: openbor (no hardware)"]
VIEW = (-26, 14)
FLAT = (0, 0)

SKIN = Mat('shell', (238, 182, 138))
SKIN2 = Mat('shell2', (222, 160, 118))     # the thumb, a shade darker
BAND = Mat('accent', (208, 36, 40))        # wristband
BAND2 = Mat('trim', (150, 22, 28))         # its ribs

m = Model('openbor')

# wristband
block(m, -4.6, 0.0, -3.2, 4.6, 4.6, 3.2, 0.7, BAND)
for y in (1.4, 3.2):
    block(m, -4.75, y - 0.25, -3.35, 4.75, y + 0.25, 3.35, 0.2, BAND2)
# the back of the hand / palm
bevel_xy(m, rounded(-6.0, 4.2, 6.6, 9.8, 2.0), -3.6, 2.8, 1.0, SKIN)
# fingers: index (left) to little finger, rounded tops, the knuckles in front
X = [-6.0, -2.8, 0.4, 3.6, 6.6]
TOP = [12.6, 13.0, 12.7, 12.0]
for i in range(4):
    bevel_xy(m, rounded(X[i] + 0.1, 6.0 + (0.5 if i == 3 else 0.0), X[i + 1] - 0.1, TOP[i], 1.45), -2.6, 4.0, 0.75,
             SKIN)
# thumb folded up the left side
n0 = len(m.tris)
bevel_xy(m, rounded(-8.3, 4.4, -4.8, 10.4, 1.6), -1.6, 3.4, 0.7, SKIN2)
m.transform(range(n0, len(m.tris)), rot_z(-6, -6.5, 7.4))
