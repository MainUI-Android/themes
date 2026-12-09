# SPDX-License-Identifier: GPL-3.0-or-later
"""Atari 1040ST (1986; the 520ST's case with the floppy drive built in), light grey,
low-poly.

Real size 47.0 x 6.2 x 24.0 cm (W x H x D). What makes it read as the Atari ST:
  * a long, thin, light grey slab: the keyboard on a gentle slope across the front half,
    a step up behind it to the broad flat top that fills the back 40 %
  * the keyboard spread across nearly the whole width: the main block, the cursor block
    (Help and Undo over the inverted T of the arrow keys) and the numeric keypad
  * the ten slanted, parallelogram function keys in their own row above the main block
  * the floppy drive slot and its eject button in the right side
  * the cartridge slot in the left side, the ports along the back
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import Mat, Model  # noqa: E402
from _atari import (KEY_GAP, KEY_PITCH, Slope, back_decal, keyboard, keycap, ngon, rect, rows,  # noqa: E402
                    side_decal, sweep)

SUBJECT = "Atari 1040STF (1986), light grey, from the front right"
REFS = ["owner photo: Atari catalog lineup, 1040ST with monitor and mouse (refs/atarist/1.png)",
        "owner photo: Atari catalog lineup, 520ST, the same case (refs/atarist/2.png)"]
VIEW = (32, 40)
FLAT = (0, 55)

CASE = Mat('shell', (210, 208, 200))      # light grey case
WALL = Mat('trim', (160, 160, 156))       # keyboard well walls
FLOOR = Mat('hole', (160, 160, 156))         # between the keys
KEY = Mat('button', (196, 195, 189))      # light grey keys
MOD = Mat('button', (176, 175, 169))      # modifier keys, a shade darker
HOLE = Mat('hole', (30, 30, 32))          # drive slot, ports
EJECT = Mat('button', (120, 120, 118))

HX, HZ, R = 23.5, 12.0, 0.8
XI = HX - R
DECK_A, DECK_B = (11.2, 2.9), (-1.8, 4.75)      # the keyboard slope (z, y)
PROF = [(-HZ, 0.0), (HZ, 0.0), (HZ, 2.4), DECK_A, DECK_B, (-3.0, 5.85), (-11.6, 6.0), (-HZ, 5.7)]
DECK = 3

m = Model('atarist')
sweep(m, PROF, HX, CASE, skip={DECK}, r=R)

# ---------------------------------------------------------------- keyboard
f = Slope(DECK_A, DECK_B)
P = KEY_PITCH
U0 = 0.4
X0 = -22.3                                   # main block's left edge
NROWS = 5.8                                  # five rows and the function key row
f.well(m, -XI, XI, 0, f.length, (X0 - 0.3, 22.1, U0, U0 + NROWS * P + 0.4, 0.35), CASE, WALL, FLOOR)

MAIN = rows([
    (4, 0, [(1, 'm')] + [1] * 13 + [(1, 'm')]),                       # Esc 1 .. ` Backspace
    (3, 0, [(1.5, 'm')] + [1] * 12 + [(1.5, 'm')]),                   # Tab Q .. ] Delete
    (2, 0, [(1.75, 'm')] + [1] * 11 + [(2.25, 'm')]),                 # Control A .. ' Return
    (1, 0, [(2.25, 'm')] + [1] * 10 + [(2.75, 'm')]),                 # Shift Z .. / Shift
    (0, 1.25, [(1.5, 'm'), 9.0, (1.5, 'm')]),                         # Alternate, space, Caps Lock
])
COLS = {'k': KEY, 'm': MOD}
V0, V1 = -0.35, 0.6
keyboard(m, f, MAIN, X0, U0 + 0.2, V0, V1, COLS)

# cursor block: Help, Undo / Insert, up, Clr Home / left, down, right
XC = X0 + 15.4 * P
keyboard(m, f, rows([(4, 0, [(1.5, 'm'), (1.5, 'm')]), (3, 0, [1] * 3), (2, 0, [1] * 3)]),
         XC, U0 + 0.2, V0, V1, COLS)

# numeric keypad; Enter is two rows tall
XK = XC + 3.4 * P
keyboard(m, f, rows([(4, 0, [1] * 4), (3, 0, [1] * 4), (2, 0, [1] * 4), (1, 0, [1] * 3), (0, 0, [2, 1])]),
         XK, U0 + 0.2, V0, V1, COLS)
g = KEY_GAP / 2
keycap(m, f, rect(XK + 3 * P + g, U0 + 0.2 + g, XK + 4 * P - g, U0 + 0.2 + 2 * P - g), V0, V1, KEY)

# the ten parallelogram function keys over the main block
UF0, UF1 = U0 + 0.2 + 5 * P + 0.15, U0 + 0.2 + 5.75 * P
for i in range(10):
    xa = X0 + (0.55 + 1.42 * i) * P
    w, lean = 1.28 * P, 0.42 * P
    keycap(m, f, [(xa, UF0), (xa + w, UF0), (xa + w + lean, UF1), (xa + lean, UF1)], V0, V1, KEY)

# ---------------------------------------------------------------- sides and back
# right side: the floppy drive slot and its eject button
side_decal(m, HX, rect(-9.8, 2.9, -0.6, 3.5), HOLE)
side_decal(m, HX, rect(0.2, 2.75, 1.9, 3.65), EJECT)
# left side: the cartridge slot
side_decal(m, -HX, rect(-3.0, 1.2, 3.0, 1.75), HOLE)
# back: MIDI in / out, monitor, printer, serial, floppy, hard disk
for x in (-17.0, -13.6):
    back_decal(m, -HZ, ngon(x, 2.7, 0.75, 10), HOLE)
back_decal(m, -HZ, ngon(-8.0, 2.7, 0.75, 10), HOLE)
for x0, x1 in ((-4.8, 0.2), (1.6, 6.0), (11.4, 15.4)):
    back_decal(m, -HZ, rect(x0, 2.2, x1, 3.2), HOLE)
back_decal(m, -HZ, ngon(8.5, 2.7, 0.75, 10), HOLE)
