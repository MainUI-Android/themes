# SPDX-License-Identifier: GPL-3.0-or-later
"""ONScripter (the NScripter visual novel engine): a speech bubble with lines of text,
low-poly.

ONScripter has no hardware; the object standing for it is the speech bubble of its
line-art icon: a visual novel is dialogue in a text box. A chunky toy bubble 46 x 37 cm,
standing on the tip of its tail. What makes it read as a speech bubble:
  * a thick white rounded slab (46 x 28 cm, corners r 5) with a bevelled face
  * its pointed tail down to the floor under the left third, as in the icon
  * three raised lines of dark text on the face, the last one short
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import Mat, Model  # noqa: E402
from _engines_a import bevel_xy, rounded  # noqa: E402

SUBJECT = "ONScripter: a speech bubble with three lines of text, toy-like"
REFS = ["kit/system_glyphs.py: onscripter (no hardware)"]
VIEW = (24, 12)
FLAT = (0, 0)

BUBBLE = Mat('shell', (248, 248, 244))
EDGE = Mat('shell2', (214, 222, 236))     # the bevel and the sides, cool shadowed white
TEXT = Mat('accent', (46, 56, 96))

X0, X1, Y0, Y1 = -23.0, 23.0, 9.0, 37.0
R = 5.5
T0, T1 = -2.8, 2.8              # back, front
TAIL = (-12.0, -4.0, (-15.0, 0.0))   # tail base from x, to x, its tip

m = Model('onscripter')


def outline():
    pts = rounded(X0, Y0, X1, Y1, R, 5)
    # rounded() starts at the bottom-right corner's arc (270 deg): the bottom edge runs
    # from the last point (bottom-left) to the first; put the tail into it
    tx0, tx1, tip = TAIL
    return pts + [(tx0, Y0), tip, (tx1, Y0)]


bevel_xy(m, outline(), T0, T1, 1.3, BUBBLE, side=EDGE, edge=EDGE)
for y, x1 in ((30.5, 16.5), (24.0, 16.5), (17.5, 3.0)):
    bevel_xy(m, rounded(-16.5, y - 1.3, x1, y + 1.3, 1.3, 3), T1 - 0.2, T1 + 0.55, 0.3, TEXT, back=False)

# leaning back a little on the tail's tip
m.transform(range(len(m.tris)), Model.rot_x(-10, 0.0, T0))
