# SPDX-License-Identifier: GPL-3.0-or-later
"""Commodore Amiga 500 (1987), low-poly.

Real size 47.2 x 6.2 x 33.0 cm (W x H x D), fitted to the owner's tiny lineup photo (from
the front right, with its mouse). What makes it read as the Amiga 500:
  * the wide, deep wedge in warm grey-beige: a thin front edge, the keyboard on a low slope
    over the front half, a step up behind it to a long raised deck
  * the beige keys in four blocks: the main keyboard with the wide L-shaped RETURN, the
    inverted-T cursor keys under DEL and HELP, the numeric keypad, and along the top ESC
    and the ten wide function keys in two groups of five; the function keys, the
    modifiers and the cursor keys a darker grey-beige
  * rows of short vent slits across the left of the deck
  * the power and drive lights and the badge on the slope above the numeric keypad
  * the built-in 3.5" floppy drive in the right side: the dark slot in its bezel with the
    eject button, behind the keypad
  * the side expansion door on the left, the ports along the back
"""
import math
import os
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))  # for _commodore
from model import Mat, Model  # noqa: E402
from _commodore import (KEY_PITCH, arc, back_decal, de9, key_wells, keyboard, rows,  # noqa: E402
                        side_decal, Slope, slope_case)

SUBJECT = "Commodore Amiga 500 (1987), grey-beige"
REFS = ["user-supplied lineup photo: Amiga 500 with its mouse, from the front right (tiny, from a poster)"]
VIEW = (24, 30)
FLAT = (16, 50)

BODY = Mat('shell', (214, 204, 184))       # warm grey-beige case
WELL = Mat('hole', (128, 126, 118))        # keyboard well walls
FLOOR = Mat('hole', (52, 51, 48))          # between the keys
KEY = Mat('button', (192, 180, 160))       # beige keys
MOD = Mat('button', (122, 112, 98))        # function, modifier and cursor keys
VENT = Mat('hole', (70, 64, 56))           # vent slits
POWER = Mat('light', (60, 220, 80))        # power light
DRIVE = Mat('light', (60, 220, 80))        # drive light
BEZEL = Mat('trim', (78, 78, 80))          # floppy drive front
SLOT = Mat('hole', (16, 16, 18))           # floppy slot, ports
EJECT = Mat('button', (196, 194, 184))
SEAM = Mat('trim', (150, 148, 138))        # the expansion door's outline, the badge

HX, HZ = 23.6, 16.5
TILT = 6.5                  # keyboard slope, degrees
RF, HF = 0.6, 1.8           # front edge radius, straight front face height
SLOPE = 15.2                # length of the keyboard slope
RB = 1.0                    # back edge radius
R = 0.6                     # rounded ends (no more than the front edge radius)

th = math.radians(TILT)
front = arc(HZ - RF, HF, RF, 0, 90 - TILT, 3)
s0 = front[-1]
s1 = (s0[0] - SLOPE * math.cos(th), s0[1] + SLOPE * math.sin(th))
step = (s1[0] - 1.0, s1[1] + 1.45)                     # top of the step to the deck
deck = math.radians(2.0)
cb = (-HZ + RB, step[1] + (step[0] + HZ - RB) * math.tan(deck) - RB)
back = arc(cb[0], cb[1], RB, 90 - 2.0, 180, 3)
K = 2 + len(front) - 1          # the keyboard slope
PROF = [(-HZ, 0.0), (HZ, 0.0)] + front + [s1, step] + back

# keys (key units), front row 0
M = 'm'
KEYS = rows([
    (0, 1.0, [(1, M), (1.25, M), 9, (1.25, M), (1, M), ('gap', 1.0), (1, M), (1, M), (1, M), ('gap', 0.5), 2, 1]),
    (1, 0.0, [(2.25, M)] + [1] * 10 + [(2.75, M), ('gap', 1.5), (1, M), ('gap', 1.5), 1, 1, 1]),
    (2, 0.0, [(1, M), (1.25, M)] + [1] * 11 + [('gap', 5.75), 1, 1, 1, 1]),
    (3, 0.0, [(1.5, M)] + [1] * 12 + [('gap', 5.5), 1, 1, 1, 1]),
    (4, 0.0, [1] * 14 + [(1, M), ('gap', 4.0), 1, 1, 1, 1]),
    (5.4, 0.0, [(1, M), ('gap', 0.4)] + [(1.3, M)] * 5 + [('gap', 0.3)] + [(1.3, M)] * 5
     + [('gap', 0.8), (1.5, M), (1.5, M)]),
]) + [(13.5, 2, 1.5, 2, M), (22, 0, 1, 2, M)]
UNITS = 23.0

m = Model('amiga')
kx0, ku0 = -UNITS * KEY_PITCH / 2, 1.3
wells = key_wells([(0, 15, 0, 6.4), (15.5, 18.5, 0, 1), (16.5, 17.5, 1, 2), (15.5, 18.5, 5.4, 6.4),
                   (19, 23, 0, 5)], kx0, ku0)
f = slope_case(m, PROF, K, HX, R, BODY, wells, WELL, FLOOR, 0.9)
keyboard(m, f, KEYS, kx0, ku0, -0.9, 0.7, {'k': KEY, 'm': MOD})

# the deck: rows of vent slits at the left
d = Slope(step, back[0])
for j in range(6):
    u = d.length * 0.42 + j * 1.25
    for i in range(12):
        x = -20.0 + i * 1.8
        d.rect(m, x, x + 1.15, u, u + 0.3, 0.03, VENT)

# power and drive lights, then the badge's place, above the keypad
u = ku0 + 5.75 * KEY_PITCH
f.rect(m, kx0 + 19.3 * KEY_PITCH, kx0 + 20.0 * KEY_PITCH, u, u + 0.3, 0.05, POWER)
f.rect(m, kx0 + 20.4 * KEY_PITCH, kx0 + 21.1 * KEY_PITCH, u, u + 0.3, 0.05, DRIVE)
f.rect(m, kx0 + 21.6 * KEY_PITCH, kx0 + 22.6 * KEY_PITCH, u - 0.35, u + 0.65, 0.05, SEAM)

# right side: the floppy drive (slot, bezel, eject button) behind the keypad
ZD0, ZD1, YD0, YD1 = -14.4, -4.2, 1.3, 3.9
side_decal(m, HX, [(ZD0, YD0), (ZD1, YD0), (ZD1, YD1), (ZD0, YD1)], BEZEL)
side_decal(m, HX, [(ZD0 + 0.9, 2.75), (ZD1 - 0.9, 2.75), (ZD1 - 0.9, 3.3), (ZD0 + 0.9, 3.3)], SLOT, lift=0.05)
m.box(HX, 1.65, ZD0 + 0.6, HX + 0.15, 2.25, ZD0 + 2.0, EJECT, faces={'left': None})

# left side: the expansion door
side_decal(m, -HX, [(1.0, 0.7), (12.0, 0.7), (12.0, 2.1), (1.0, 2.1)], SEAM)
side_decal(m, -HX, [(1.15, 0.85), (11.85, 0.85), (11.85, 1.95), (1.15, 1.95)], BODY, lift=0.05)

# back: the two game ports at the right, then power, the D-sub ports, audio and video
for cx in (20.0, 16.6):
    back_decal(m, -HZ, de9(cx, 2.2), SLOT)
for x0, x1 in ((10.0, 14.2), (3.0, 8.0), (-3.6, 1.4), (-10.2, -5.2), (-16.4, -12.0)):
    back_decal(m, -HZ, [(x0, 1.6), (x1, 1.6), (x1, 2.8), (x0, 2.8)], SLOT)
