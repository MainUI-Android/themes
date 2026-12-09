# SPDX-License-Identifier: GPL-3.0-or-later
"""Sharp X1 (CZ-800C, 1982) in Mars Red, with its display TV (CZ-800D) on top and its
keyboard in front, low-poly.

Real size of the computer about 38 x 11 x 30 cm (W x H x D), the display TV about
37 x 33 x 30 cm, the keyboard about 44 x 3.6 x 17 cm. What makes it read as the X1, and
not as the PC-98 (pc98):
  * all red: the low computer, the display TV standing on it, the keyboard
  * the computer's black front panel with the built-in cassette deck at its right: the
    deck's door with its window onto the tape's two reels, the row of deck keys beside
    it; the power switch and RESET at the left
  * the display TV's black front: the picture tube left of centre and, at its right,
    the column of TV controls (channel buttons and knobs) that let the X1 lay its
    picture over a TV programme
  * the keyboard: dark keys on the red case, the five wide grey function keys along the
    back, the numeric pad at the right
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import Mat, Model  # noqa: E402
from _japan_micros import circle, crt, desk_keyboard, rect, rows  # noqa: E402
from _uk_micros import back_decal  # noqa: E402

SUBJECT = "Sharp X1 (CZ-800C, 1982), Mars Red, with display TV and keyboard"
REFS = []  # no photos: built from the real dimensions
VIEW = (28, 22)
FLAT = (0, 14)

RED = Mat('shell', (196, 34, 40))         # Mars Red case, display TV, keyboard
UNDER = Mat('shell', (150, 26, 32))
PANEL = Mat('shell2', (36, 36, 40))       # black front panels
BEZEL = Mat('trim', (22, 22, 26))         # round the picture tube
SCREEN = Mat('screen', (40, 48, 58))
DOOR = Mat('trim', (64, 64, 70))          # cassette door
GLASS = Mat('screen', (90, 96, 108))      # its smoked window
REEL = Mat('metal', (196, 196, 202))      # the tape's hubs through it
DKEY = Mat('button', (176, 176, 182))     # deck keys, TV buttons
KEY = Mat('button', (50, 50, 56))         # dark keys
GREY = Mat('button', (156, 156, 162))     # function keys
WALL = Mat('trim', (120, 20, 26))
FLOOR = Mat('hole', (24, 18, 18))
LED = Mat('light', (240, 60, 40))
GREEN = Mat('light', (80, 230, 90))
PORT = Mat('hole', (20, 20, 22))

m = Model('x1')

# ---------------------------------------------------------------- the computer
SX, SH = 19.0, 11.0
ZB, ZF = -25.0, 5.0
m.box(-SX, 0.0, ZB, SX, SH, ZF, RED, faces={'bottom': UNDER})
m.decal_xy(rect(-SX + 0.6, 0.9, SX - 0.6, SH - 1.4), ZF, PANEL)
# cassette deck: door, window, reels; the deck keys beside it
DX0, DX1 = 2.0, 13.8
m.box(DX0, 1.6, ZF, DX1, 8.8, ZF + 0.3, DOOR, faces={'back': None})
m.decal_xy(rect(DX0 + 1.4, 3.4, DX1 - 1.4, 7.4), ZF + 0.3, GLASS)
for rx in (DX0 + 3.6, DX1 - 3.6):
    m.decal_xy(circle(rx, 5.4, 0.8, 16), ZF + 0.3, REEL, lift=0.04)
for i in range(5):
    y = 7.6 - 1.45 * i
    m.box(14.6, y - 0.95, ZF, 17.6, y, ZF + 0.35, DKEY, faces={'back': None})
# power switch and RESET at the left, the power light
m.box(-17.4, 6.0, ZF, -14.0, 8.4, ZF + 0.45, DKEY, faces={'back': None})
m.box(-12.6, 6.6, ZF, -11.4, 7.8, ZF + 0.3, DKEY, faces={'back': None})
m.decal_xy(rect(-17.4, 4.6, -16.6, 5.1), ZF, LED, lift=0.05)
for x0, x1, y0, y1 in ((-15, -9, 3, 5), (-7, -2, 3, 5), (1, 6, 3, 5), (9, 15, 2, 8)):
    back_decal(m, ZB, rect(x0, y0, x1, y1), PORT)

# ---------------------------------------------------------------- display TV on top
TW, TH, TZ = 37.0, 33.0, ZF - 0.5
crt(m, SH, TZ, TW, TH, 29.5, RED, UNDER, BEZEL, SCREEN, 25.0, 19.0, 18.5, hood=(0.72, 0.8),
    frame=6.0, r=0.8, bw=1.2, x0=-3.6)
# the black front panel round the tube, the TV controls in its right
m.decal_xy(Model.rounded_rect(-TW / 2 + 1.0, SH + 1.0, TW / 2 - 1.0, SH + TH - 1.0, 0.6, 2), TZ, PANEL,
           lift=0.015)
CX = 13.8
for i in range(6):
    y = SH + 27.0 - 1.7 * i
    m.box(CX - 1.5, y - 1.1, TZ, CX + 1.5, y, TZ + 0.3, DKEY, faces={'back': None})
for i, y in enumerate((SH + 13.0, SH + 9.0)):
    m.cylinder_z(CX, y, 1.15, TZ, TZ + 0.7, DKEY, segments=16, back=False)
m.decal_xy(rect(CX - 0.4, SH + 4.0, CX + 0.4, SH + 4.6), TZ, GREEN, lift=0.05)

# ---------------------------------------------------------------- keyboard in front
KX0 = -20.4
KEYS = rows([
    (0, 1.5, [(1.5, 'm'), (1.5, 'm'), 8.0, (1.5, 'm')]),
    (1, 0.0, [(2.25, 'm')] + [1] * 11 + [(1.75, 'm')]),
    (2, 0.0, [(1.75, 'm')] + [1] * 12 + [(1.25, 'm', 2)]),
    (3, 0.0, [(1.75, 'm')] + [1] * 12),
    (4, 0.0, [(1, 'm')] + [1] * 13 + [(1, 'm')]),
    (5.2, 0.0, [(1.8, 'g')] * 5 + [('gap', 1.0)] + [(1, 'm')] * 5),
] + [(r, 16.5, [1, 1, 1, 1]) for r in range(6)])
desk_keyboard(m, 22.0, 26.0, 17.0, 2.0, 3.6, KEYS, [(0, 20.5, 0, 6.2)], KX0,
              {'k': KEY, 'm': KEY, 'g': GREY}, RED, UNDER, WALL, FLOOR, ku0=1.0)
