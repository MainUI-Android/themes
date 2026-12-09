# SPDX-License-Identifier: GPL-3.0-or-later
"""Atari 800 home computer (1979), beige, low-poly.

Real size 40.6 x 11.4 x 32.4 cm (W x H x D). What makes it read as the Atari 800:
  * a big, square-edged beige wedge: a low front with the keyboard sloping up across the
    front half, then the tall hood across the whole width at the back
  * the full-stroke keyboard of dark brown keys in a dark well: four rows and the space
    bar, staggered like a typewriter's
  * the four console keys (START, SELECT, OPTION, SYSTEM RESET) in a column of their own
    right of the keyboard, in their mustard yellow
  * the hood's sloping front face and the large cartridge lid on its top (it opens to the
    two cartridge slots), outlined by a seam, and the ATARI 800 nameplate on the hood's front face
  * the four joystick ports in two pairs, in a recess low on the front
  * the right side: SIO port, power socket and power switch
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import Mat, Model  # noqa: E402
from _atari import (ATARI8_KEYS, KEY_PITCH, Slope, de9, front_decal, keyboard, rect, rows,  # noqa: E402
                    side_decal, sweep)

SUBJECT = "Atari 800 home computer (1979), beige with brown keys, from the front right"
REFS = ["owner photo: Atari 800 from the front right (refs/atari800/1.png)",
        "owner photo: Atari catalog lineup, Atari 800 (refs/atari800/2.png)",
        "owner photo: computer history mural, Atari 800 (refs/atari800/4.png)"]
VIEW = (24, 32)
FLAT = (0, 48)

CASE = Mat('shell', (214, 202, 176))      # beige case
SEAM = Mat('trim', (150, 138, 114))       # lid seam, edges of the hood
WELL = Mat('trim', (96, 80, 62))          # keyboard well walls
FLOOR = Mat('hole', (36, 30, 24))         # between the keys
KEY = Mat('button', (74, 60, 46))         # dark brown keys
CONSOLE = Mat('accent', (214, 160, 58))   # START / SELECT / OPTION / SYSTEM RESET
HOLE = Mat('hole', (28, 24, 20))          # ports, sockets
BADGE = Mat('trim', (52, 48, 44))         # ATARI 800 nameplate
SWITCH = Mat('button', (60, 52, 44))
LID = Mat('shell2', (186, 176, 154))       # the textured cartridge lid

HX, HZ, R = 20.3, 16.2, 0.5                # half width, half depth, end rounding
XI = HX - R
YF = 2.6                                  # top of the front wall
DECK_A, DECK_B = (15.7, 3.4), (-1.6, 7.6)   # the keyboard slope: front and back end (z, y)
HOOD_A, HOOD_B = (-4.0, 10.4), (-15.6, 11.2)   # the hood's top: front and back end

PROF = [(-HZ, 0.0), (HZ, 0.0), (HZ, YF), DECK_A, DECK_B, HOOD_A, HOOD_B, (-HZ, 10.6)]
DECK, HOOD_FRONT, HOOD_TOP = 3, 4, 5      # edge numbers in PROF

m = Model('atari800')

sweep(m, PROF, HX, CASE, skip={DECK, HOOD_TOP}, r=R)

# ---------------------------------------------------------------- keyboard
f = Slope(DECK_A, DECK_B)
U0 = 2.9                                  # front edge of the well along the slope
WX0, WX1 = -19.0, 10.4                    # the keyboard well
CX0, CX1 = 13.2, 17.8                     # the console keys' well
W_U1 = U0 + 5 * KEY_PITCH + 0.5
f.well(m, -XI, CX0 - 0.6, 0, f.length, (WX0, WX1, U0, W_U1, 0.45), CASE, WELL, FLOOR)
f.well(m, CX0 - 0.6, XI, 0, f.length, (CX0, CX1, U0 + KEY_PITCH, W_U1, 0.45), CASE, WELL, FLOOR)

keyboard(m, f, rows(ATARI8_KEYS), WX0 + 0.25, U0 + 0.25, -0.45, 0.55, {'k': KEY})
# console keys: one per row, from START (front) to SYSTEM RESET (back)
keyboard(m, f, [(0, r, (CX1 - CX0 - 0.6) / KEY_PITCH, 'c') for r in (1, 2, 3, 4)], CX0 + 0.3, U0 + 0.25,
         -0.45, 0.45, {'c': CONSOLE})

# ---------------------------------------------------------------- the hood
h = Slope(HOOD_A, HOOD_B)
LX = 14.6                                 # cartridge lid half width
LU0, LU1 = 0.7, 8.6                       # lid front / back along the hood top
h.rect(m, -XI, XI, 0, h.length, 0, CASE)
h.decal(m, rect(-LX, LU0, LX, LU1), LID, lift=0.015)
for x0, x1, u0, u1 in ((-LX - 0.12, LX + 0.12, LU0 - 0.12, LU0), (-LX - 0.12, LX + 0.12, LU1, LU1 + 0.12),
                       (-LX - 0.12, -LX, LU0, LU1), (LX, LX + 0.12, LU0, LU1)):
    h.decal(m, rect(x0, u0, x1, u1), SEAM, lift=0.02)
# the ATARI 800 nameplate on the hood's front face
fh = Slope(DECK_B, HOOD_A)
fh.decal(m, rect(-13.0, fh.length * 0.2, -5.0, fh.length * 0.8), BADGE)
# seam where the hood's front face meets the keyboard slope
f.decal(m, rect(-XI, f.length - 0.12, XI, f.length), SEAM, lift=0.02)

# ---------------------------------------------------------------- walls
front_decal(m, HZ, rect(-11.0, 0.0, 6.0, 1.4), SEAM)
for cx in (-9.6, -5.8, 0.4, 4.2):
    front_decal(m, HZ, de9(cx, 0.5, 2.2, 0.8), HOLE, lift=0.05)
# right side: SIO port, power socket, power switch
side_decal(m, HX, rect(-12.6, 4.0, -8.4, 5.6), HOLE)
side_decal(m, HX, rect(-7.2, 4.2, -5.8, 5.4), HOLE)
side_decal(m, HX, rect(-4.6, 4.3, -3.0, 5.3), SWITCH)
