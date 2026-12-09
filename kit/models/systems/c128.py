# SPDX-License-Identifier: GPL-3.0-or-later
"""Commodore 128 (1985), low-poly.

Real size 43.2 x 6.4 x 27.2 cm (W x H x D), fitted to the owner's tiny lineup photo (from
the front left). What makes it read as the C128 rather than a C64:
  * the flat, wide wedge in light beige: a thin front edge, the keyboard on a slope over
    the front two thirds, a long flat deck behind it that bevels down to the back edge,
    square-cut corners
  * light beige keys in two blocks, the C64's main keyboard and the numeric keypad at its
    right (with the tall ENTER)
  * above both, the row of extra keys in dark grey, four groups of four: ESC TAB ALT CAPS
    at the left end, HELP LINE FEED 40/80 NO SCROLL, the four cursor keys over the right
    end of the main block, F1 F3 F5 F7 over the keypad
  * the red power light at the left end of that row
  * the right side: two joystick ports, the reset button, the power switch and socket
"""
import math
import os
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))  # for _commodore
from model import Mat, Model  # noqa: E402
from _commodore import (KEY_PITCH, arc, back_decal, circle, de9, key_wells, keyboard, rows,  # noqa: E402
                        side_decal, Slope, slope_case)

SUBJECT = "Commodore 128 (1985), light beige wedge"
REFS = ["user-supplied lineup photo: C128 from the front left (tiny, from a poster)"]
VIEW = (-26, 32)
FLAT = (-14, 50)

BODY = Mat('shell', (218, 211, 194))       # light beige case
WELL = Mat('hole', (120, 112, 100))        # keyboard well walls
FLOOR = Mat('hole', (52, 46, 40))          # between the keys
KEY = Mat('button', (170, 152, 122))       # light beige keys
TOP = Mat('button', (112, 102, 92))        # the dark row of extra keys
LED = Mat('light', (232, 40, 32))
PORT = Mat('hole', (30, 28, 26))
SWITCH = Mat('button', (40, 38, 36))

HX, HZ = 21.6, 13.6
TILT = 11.0                 # keyboard slope, degrees
RF, HF = 0.8, 2.4           # front edge radius, straight front face height
SLOPE = 14.6                # length of the keyboard slope
DECK = 2.5                  # the deck's rise, degrees
BEVEL, DROP = 3.2, 0.8      # the back bevel: depth, drop
RB = 0.6                    # back edge radius
R = 0.6                     # rounded ends

th = math.radians(TILT)
front = arc(HZ - RF, HF, RF, 0, 90 - TILT, 3)
s0 = front[-1]
s1 = (s0[0] - SLOPE * math.cos(th), s0[1] + SLOPE * math.sin(th))
zb = -HZ + BEVEL
s2 = (zb, s1[1] + (s1[0] - zb) * math.tan(math.radians(DECK)))
cb = (-HZ + RB, s2[1] - DROP - RB)
back = arc(cb[0], cb[1], RB, 90, 180, 3)
PROF = [(-HZ, 0.0), (HZ, 0.0)] + front + [s1, s2] + back
K = 2 + len(front) - 1          # the keyboard slope: from the front arc to the deck
K_DECK = K + 1

# keys (key units), front row 0; the main block is the C64's
T = 't'
KEYS = rows([
    (0, 3.0, [9.0]),
    (1, 0.0, [1, 1.75] + [1] * 10 + [1.25, 1, 1]),
    (2, 0.25, [1, 1] + [1] * 12 + [1.75]),
    (3, 0.0, [1.5] + [1] * 13 + [1.5]),
    (4, 0.0, [1] * 16),
    (5.4, 0.0, [(1, T)] * 4 + [('gap', 2.0)] + [(1, T)] * 4 + [('gap', 2.0)] + [(1, T)] * 4
     + [('gap', 0.5)] + [(1, T)] * 4),
    # numeric keypad
    (4, 16.5, [1] * 4),
    (3, 16.5, [1] * 4),
    (2, 16.5, [1] * 3),
    (1, 16.5, [2, 1]),
]) + [(19.5, 1, 1, 2, 'k')]
UNITS = 20.5

m = Model('c128')
kx0, ku0 = -UNITS * KEY_PITCH / 2, 1.4
wells = key_wells([(0, 16, 0, 5), (16.5, 20.5, 1, 5)] + [(x, x + 4, 5.4, 6.4) for x in (0, 6, 12, 16.5)],
                  kx0, ku0)
f = slope_case(m, PROF, K, HX, R, BODY, wells, WELL, FLOOR, 1.0)
keyboard(m, f, KEYS, kx0, ku0, -1.0, 0.85, {'k': KEY, 't': TOP})

# the power light at the left end of the top row
u = ku0 + 5.4 * KEY_PITCH
f.rect(m, kx0 - 1.05, kx0 - 0.5, u + 0.55, u + 1.25, 0.05, LED)

# right side: joystick ports, reset, power switch, power socket
side_decal(m, HX, de9(8.4, 1.5), PORT)
side_decal(m, HX, de9(4.8, 1.5), PORT)
side_decal(m, HX, circle(1.9, 1.6, 0.4, 10), PORT)
m.cylinder_x(1.9, 1.6, 0.28, HX, HX + 0.12, SWITCH, segments=10, left=False)
side_decal(m, HX, [(-3.6, 0.9), (-1.6, 0.9), (-1.6, 2.4), (-3.6, 2.4)], PORT)
m.box(HX, 1.1, -3.3, HX + 0.12, 2.2, -2.5, SWITCH, faces={'left': None})
side_decal(m, HX, circle(-6.8, 1.9, 0.75, 12), PORT)
side_decal(m, HX, circle(-6.8, 1.9, 0.35, 8), BODY, lift=0.05)

# back: expansion port at the right, user port at the left, sockets between
for x0, x1, y0, y1 in ((12.0, 18.6, 1.2, 2.3), (-18.6, -10.4, 1.2, 2.2), (-8.8, -4.6, 1.2, 2.1),
                       (6.4, 9.8, 1.4, 2.6)):
    back_decal(m, -HZ, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], PORT)
for cx in (-2.4, 0.8, 4.0):
    back_decal(m, -HZ, circle(cx, 1.8, 0.75, 12), PORT)
