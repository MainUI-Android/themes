# SPDX-License-Identifier: GPL-3.0-or-later
"""Videoton TV Computer (TVC 32k / 64k, Hungary 1985), low poly.

Real size about 41 x 6.5 x 25 cm (W x H x D). What makes it read as the TVC and not as
the black micros or the white ones with grey keys:
  * a wide, flat off-white wedge: the keyboard deck rising from a rounded front edge to a
    flat strip across the back
  * the black keys in one wide dark grey well: five rows (the Hungarian QWERTZ block with
    its long RETURN and the space bar flanked by CTRL / ALT), and the cursor keys in a
    cross in a well of their own on the right
  * the covered cartridge port in the back strip at the right; the four expansion slots
    and the sockets in the back
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import Mat, Model  # noqa: E402
from _micros_eu_msx import (Slope, back_decal, case, cross, key_wells, keyboard, profile_edge, rect,  # noqa: E402
                            rounded, rows, slope_with_wells)

SUBJECT = "Videoton TV Computer (TVC 64k, 1985), off-white with black keys"
REFS = []
VIEW = (24, 34)
FLAT = (0, 50)

WHITE = Mat('shell', (226, 225, 216))     # case
UNDER = Mat('shell', (190, 189, 182))
PLATE = Mat('trim', (78, 78, 84))         # the dark grey keyboard well
WALL = Mat('trim', (58, 58, 64))          # its walls
KEY = Mat('button', (40, 40, 44))         # black keys
LID = Mat('trim', (178, 177, 170))        # cartridge cover seam
HOLE = Mat('hole', (20, 20, 24))          # slots, sockets
LED = Mat('light', (230, 50, 40))

m = Model('tvc')

HX, HZ = 20.5, 12.5
A = (11.6, 2.9)               # front end of the keyboard slope (z, y)
B = (-4.0, 6.0)               # its back end
YT = 6.5
PROF = rounded([(-HZ, 0.0), (HZ, 0.0), (HZ, 2.2), A, B, (-HZ + 1.0, YT), (-HZ, YT - 0.4)],
               {2: 0.9, 5: 0.4}, 3)
case(m, PROF, HX, WHITE, cols={0: UNDER}, skip={profile_edge(PROF, A)})
f = Slope(A, B)

# ---------------------------------------------------------------- keyboard
P = 1.85
KEYS = rows([
    (0, 0.0, [(1.4, 'k'), (1.1, 'k'), ('gap', 0.5), (8.0, 'k'), ('gap', 0.5), (1.1, 'k'), (1.4, 'k')]),
    (1, 0.0, [(1.4, 'k')] + [1] * 11 + [(1.6, 'k')]),              # SHIFT Y X C ... SHIFT
    (2, 0.0, [(1.75, 'k')] + [1] * 11 + [(1.25, 'k')]),            # LOCK A S D ... RETURN
    (3, 0.0, [(1.5, 'k')] + [1] * 11 + [(1.5, 'k')]),              # TAB Q W E ...
    (4, 0.0, [1] * 14),                                            # ESC 1 2 ... DEL
])
KX0 = -HX + 2.4
KU0 = 1.2
CX0 = 15.75
wells = key_wells([(0, 14, 0, 5), (CX0, CX0 + 3, 1, 4)], KX0, KU0, pitch=P, margin=0.45)
slope_with_wells(m, f, -HX, HX, wells, WHITE, WALL, PLATE, 0.5)
keyboard(m, f, KEYS + cross(CX0, 1, 'k'), KX0, KU0, -0.5, 0.35, {'k': KEY}, pitch=P, inset=0.12)
f.decal(m, rect(-HX + 2.4, f.length - 1.3, -HX + 8.0, f.length - 0.5), PLATE)   # name plate (no text)
f.decal(m, rect(12.0, f.length - 1.1, 12.5, f.length - 0.6), LED, lift=0.03)

# ---------------------------------------------------------------- back strip: cartridge port
back_strip = Slope(B, (-HZ + 1.0, YT))
back_strip.decal(m, rect(6.0, 0.6, HX - 2.0, back_strip.length - 0.6), LID)
back_strip.decal(m, rect(6.2, 0.8, HX - 2.2, back_strip.length - 0.8), WHITE, lift=0.04)
back_strip.decal(m, rect(6.9, 3.2, HX - 2.9, 3.9), HOLE, lift=0.06)

# ---------------------------------------------------------------- back: expansion slots, sockets
for k in range(4):
    cx = -14.0 + k * 5.2
    back_decal(m, -HZ, rect(cx - 2.0, 2.6, cx + 2.0, 3.4), HOLE)
for cx, w in ((8.0, 2.0), (12.0, 2.0), (16.0, 1.4)):
    back_decal(m, -HZ, rect(cx - w / 2, 2.0, cx + w / 2, 4.0), HOLE)
