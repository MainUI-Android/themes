# SPDX-License-Identifier: GPL-3.0-or-later
"""Amstrad CPC 464 (1984), low-poly.

Real size 56.6 x 6.1 x 17.2 cm (W x H x D). What makes it read as the CPC 464:
  * the long, shallow, near-black wedge, far wider than it is deep
  * the built-in cassette deck at the right end: the lid with its smoked window showing
    the tape's two reels, the row of six piano keys in front of it
  * the dark keyboard at the left end, its control keys (ESC, TAB, CAPS LOCK, SHIFT,
    CTRL, COPY, ENTER, RETURN, CLR, DEL) in green
  * the keypad between the keyboard and the deck: the blue function keys f0 to f9 and .,
    the four dark cursor keys at its front
  * the silver name strip behind the keyboard with its red, green and blue lines; the red
    RECORD key at the left of the deck keys
  * the back: expansion, printer, joystick, monitor and power sockets
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import Mat, Model  # noqa: E402
from _uk_micros import (PITCH, Slope, back_decal, case, circle, key_wells, keyboard, keycap,  # noqa: E402
                        rect, rounded, rows, slope_with_wells)

SUBJECT = "Amstrad CPC 464 (1984), black with blue function keys and the built-in tape deck"
REFS = []
VIEW = (24, 36)
FLAT = (20, 48)

BODY = Mat('shell', (46, 46, 50))         # the case
UNDER = Mat('shell', (34, 34, 37))        # underside
WALL = Mat('hole', (30, 30, 33))          # keyboard well walls
FLOOR = Mat('hole', (14, 14, 16))         # between the keys
KEY = Mat('button', (66, 66, 72))         # dark grey letter keys
GREEN = Mat('accent', (74, 150, 98))      # control keys (ESC, TAB, SHIFT, RETURN, ...)
BLUE = Mat('accent', (48, 112, 206))      # function keys
BADGE = Mat('label', (184, 184, 190))     # silver name strip (no text)
RGB_R = Mat('accent', (214, 46, 40))
RGB_G = Mat('accent', (60, 170, 80))
RGB_B = Mat('accent', (40, 100, 210))
RECORD = Mat('accent', (200, 40, 36))     # the deck's RECORD key
LID = Mat('shell2', (36, 36, 40))         # cassette lid
GLASS = Mat('screen', (62, 66, 76))       # its smoked window
REEL = Mat('metal', (200, 200, 206))      # the tape's hubs seen through it
TAPE = Mat('trim', (96, 70, 50))          # tape wound on the reels
PIANO = Mat('button', (176, 176, 182))    # deck keys
PORT = Mat('hole', (16, 16, 18))

HX, HZ = 28.3, 8.6
TILT = 10.0
YF = 2.3
A = (7.8, 3.2)                   # front end of the top slope
SLOPE = 15.4

m = Model('amstradcpc')

th = math.radians(TILT)
B = (A[0] - SLOPE * math.cos(th), A[1] + SLOPE * math.sin(th))
prof = rounded([(-HZ, 0.0), (HZ, 0.0), (HZ, YF + 0.4), A, B, (-HZ, B[1] - 0.3)],
               {2: 0.6, 4: 0.6, 5: 0.4}, 3)
k = next(i for i, p in enumerate(prof) if abs(p[0] - A[0]) < 1e-6 and abs(p[1] - A[1]) < 1e-6)
f = Slope(A, prof[k + 1])
case(m, prof, HX, BODY, cols={0: UNDER}, skip={k})

KX0 = -HX + 1.5
KU0 = 1.3
KEYS = rows([
    (0, 0.0, [(1.5, 'g'), (1.5, 'g'), 9.0, (3.0, 'g')]),                 # CTRL COPY space ENTER
    (1, 0.0, [(2.0, 'g')] + [1] * 11 + [(2.0, 'g')]),                    # SHIFT .. SHIFT
    (2, 0.0, [(1.5, 'g')] + [1] * 12 + [(1.5, 'g', 2)]),                 # CAPS LOCK .. RETURN
    (3, 0.0, [(1.25, 'g')] + [1] * 12),                                  # TAB .. [
    (4, 0.0, [(1, 'g')] + [1] * 12 + [(1, 'g'), (1, 'g')]),              # ESC .. CLR DEL
    # the keypad: f7 .. f1 in the top three rows, then f0 up-arrow ., then the other arrows
    (4, 15.5, [(1, 'f')] * 3), (3, 15.5, [(1, 'f')] * 3), (2, 15.5, [(1, 'f')] * 3),
    (1, 15.5, [(1, 'f'), 1, (1, 'f')]), (0, 15.5, [1] * 3),
])
wells = key_wells([(0, 15, 0, 5), (15.5, 18.5, 0, 5)], KX0, KU0)
# the cassette lid stands on the slope; the deck keys sit in a slot in front of it
DX0, DX1 = 10.6, 26.6            # the deck's lid
DU0, DU1 = 4.1, 13.9
PU0, PU1 = 1.0, 3.5              # the deck keys' slot
slot = (DX0 + 0.6, DX1 - 0.6, PU0, PU1)
slope_with_wells(m, f, -HX, HX, wells + [slot], BODY, WALL, FLOOR, 0.9, u1=f.length)
keyboard(m, f, KEYS, KX0, KU0, -0.9, 0.75, {'k': KEY, 'g': GREEN, 'f': BLUE})

# silver name strip behind the keyboard, its red, green and blue lines
ub = wells[0][3]
f.rect(m, KX0, KX0 + 15 * PITCH, ub + 0.6, ub + 2.0, 0.03, BADGE)
for i, col in enumerate((RGB_R, RGB_G, RGB_B)):
    f.rect(m, KX0 + 9.0 * PITCH, KX0 + 15 * PITCH - 0.3, ub + 0.85 + 0.32 * i, ub + 1.05 + 0.32 * i, 0.05, col)

# ---------------------------------------------------------------- the cassette deck
LH = 0.5                         # the lid stands this far out of the slope
f.poly(m, [(DX0, DU0, 0), (DX1, DU0, 0), (DX1, DU0, LH), (DX0, DU0, LH)], LID, (0, -1, 0))
f.poly(m, [(DX1, DU1, 0), (DX0, DU1, 0), (DX0, DU1, LH), (DX1, DU1, LH)], LID, (0, 1, 0))
f.poly(m, [(DX0, DU1, 0), (DX0, DU0, 0), (DX0, DU0, LH), (DX0, DU1, LH)], LID, (-1, 0, 0))
f.poly(m, [(DX1, DU0, 0), (DX1, DU1, 0), (DX1, DU1, LH), (DX1, DU0, LH)], LID, (1, 0, 0))
f.rect(m, DX0, DX1, DU0, DU1, LH, LID)
WX0, WX1, WU0, WU1 = DX0 + 1.6, DX1 - 1.6, DU0 + 1.4, DU1 - 1.3
f.rect(m, WX0, WX1, WU0, WU1, LH + 0.02, GLASS)
cxm, cum = (WX0 + WX1) / 2, (WU0 + WU1) / 2
for rx in (cxm - 2.9, cxm + 2.9):
    f.decal(m, [(rx + x, cum + u) for x, u in circle(0, 0, 2.0, 20)], TAPE, LH + 0.04)
    f.decal(m, [(rx + x, cum + u) for x, u in circle(0, 0, 0.9, 16)], REEL, LH + 0.06)
    f.decal(m, [(rx + x, cum + u) for x, u in circle(0, 0, 0.45, 12)], FLOOR, LH + 0.08)
# six piano keys in front of the lid
pw = (slot[1] - slot[0] - 0.3) / 6
for i in range(6):
    x0 = slot[0] + 0.15 + i * pw
    keycap(m, f, x0 + 0.08, x0 + pw - 0.08, PU0 + 0.15, PU1 - 0.1, -0.9, 0.45, RECORD if i == 0 else PIANO,
           inset=0.08)

# ---------------------------------------------------------------- back sockets
z = -HZ
for x0, x1, y0, y1 in ((-24.0, -16.0, 1.4, 2.6), (-13.5, -7.5, 1.4, 2.5), (-1.0, 2.4, 1.5, 2.6)):
    back_decal(m, z, rect(x0, y0, x1, y1), PORT)
for cx in (6.0, 9.4):
    back_decal(m, z, circle(cx, 2.1, 0.75, 12), PORT)
