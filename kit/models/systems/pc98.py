# SPDX-License-Identifier: GPL-3.0-or-later
"""NEC PC-9801VM (1985) with its 14-inch colour monitor on top and its keyboard in front,
ivory, low-poly.

Real size of the system unit about 42 x 15 x 38 cm (W x H x D), the monitor about
35 x 32 x 36 cm, the keyboard about 45 x 3.6 x 16.5 cm. What makes it read as a PC-98:
  * the flat, wide ivory desktop box with the monitor standing on it
  * the two half-height 5.25-inch floppy drives side by side in one framed bay across
    the right of its front, each with its dark bezel, the slot and the turn lever across
    it, the busy light; the power light, and the RESET button on the plain
    left of the front
  * the monitor raised on its low tilt-swivel stand
  * the big rocker power switch in the right side
  * the ivory keyboard: the row of ten grey function keys (f.1 to f.5, f.6 to f.10) with
    STOP and COPY along the back, the grey editing and cursor block (ROLL UP, ROLL DOWN,
    INS, DEL, the wide up and down arrows) between the main keys and the numeric pad
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import Mat, Model  # noqa: E402
from _japan_micros import crt, desk_keyboard, rect, rows  # noqa: E402
from _uk_micros import back_decal, side_decal  # noqa: E402

SUBJECT = "NEC PC-9801VM (1985) with monitor and keyboard, ivory"
REFS = []  # no photos: built from the real dimensions
VIEW = (28, 22)
FLAT = (0, 14)

IVORY = Mat('shell', (218, 214, 198))     # system unit, monitor, keyboard
UNDER = Mat('shell', (180, 176, 162))
SEAM = Mat('trim', (160, 156, 142))
BAY = Mat('trim', (120, 116, 104))         # the drive bay's recessed frame
BEZEL = Mat('trim', (70, 70, 72))         # drive bezels, the bezel round the tube
SLOT = Mat('hole', (20, 20, 22))
LEVER = Mat('button', (44, 44, 46))
SCREEN = Mat('screen', (40, 54, 58))
KEY = Mat('button', (232, 228, 214))      # ivory keys
GREY = Mat('button', (132, 132, 130))     # function, editing and cursor keys
WALL = Mat('trim', (150, 146, 134))
FLOOR = Mat('hole', (60, 58, 54))
GREEN = Mat('light', (70, 220, 90))
RED = Mat('light', (230, 60, 40))
SWITCH = Mat('button', (196, 192, 178))
PORT = Mat('hole', (30, 30, 32))

m = Model('pc98')

# ---------------------------------------------------------------- system unit
SX, SH = 21.0, 15.0
ZB, ZF = -30.5, 7.5              # back and front of the system unit
m.box(-SX, 0.0, ZB, SX, SH, ZF, IVORY, faces={'bottom': UNDER})
m.decal_xy(rect(-SX, SH - 1.6, SX, SH - 1.45), ZF, SEAM)            # the top cover's seam
m.decal_xy(rect(-11.5, 4.0, 20.6, 10.6), ZF, BAY)                 # the drive bay's frame
for x0 in (-10.2, 5.0):          # two half-height 5.25-inch drives
    x1 = x0 + 14.6
    m.decal_xy(rect(x0, 5.0, x1, 9.6), ZF, BEZEL, lift=0.04)
    m.decal_xy(rect(x0 + 1.4, 7.0, x1 - 1.4, 7.7), ZF, SLOT, lift=0.06)
    cx = (x0 + x1) / 2
    m.box(cx - 0.4, 5.7, ZF, cx + 0.4, 9.0, ZF + 0.5, LEVER, faces={'back': None})
    m.decal_xy(rect(x0 + 0.9, 5.5, x0 + 1.7, 5.9), ZF, RED, lift=0.06)
# the left of the front: power light, RESET
m.decal_xy(rect(-19.4, 5.0, -18.4, 5.5), ZF, GREEN)
m.box(-17.4, 4.8, ZF, -16.2, 5.7, ZF + 0.3, LEVER, faces={'back': None})
# rocker switch in the right side, sockets on the back
m.box(SX, 4.5, ZF - 5.5, SX + 0.4, 7.5, ZF - 3.0, SWITCH, faces={'left': None})
side_decal(m, SX, rect(ZF - 5.8, 4.2, ZF - 2.7, 7.8), SEAM, lift=0.02)
for x0, x1, y0, y1 in ((-17, -11, 4, 5.5), (-9, -4, 4, 5.5), (-1, 3, 4, 5.5), (6, 18, 2, 12)):
    back_decal(m, ZB, rect(x0, y0, x1, y1), PORT)

# ---------------------------------------------------------------- monitor on top
# the monitor's tilt-swivel stand
PB = 1.8
m.box(-11.0, SH, ZF - 30.0, 11.0, SH + PB, ZF - 3.0, UNDER)
crt(m, SH + PB, ZF - 1.0, 35.0, 32.0, 36.0, IVORY, UNDER, BEZEL, SCREEN, 25.0, 19.0, 18.0,
    hood=(0.72, 0.8), frame=6.0, r=0.8, bw=1.0)
m.decal_xy(rect(13.0, SH + PB + 2.4, 15.2, SH + PB + 3.6), ZF - 1.0, SEAM)     # power button
m.decal_xy(rect(11.6, SH + PB + 2.8, 12.3, SH + PB + 3.2), ZF - 1.0, GREEN, lift=0.04)

# ---------------------------------------------------------------- keyboard in front
KX0 = -20.9
FR = 5.25                        # the function key row
KEYS = rows([
    (0, 1.5, [(1, 'm'), (1, 'm'), (1.25, 'm'), 7.0, (1.25, 'm')]),        # KANA GRPH NFER space XFER
    (1, 0.0, [(2, 'm')] + [1] * 11 + [(2, 'm')]),                           # SHIFT .. SHIFT
    (2, 0.0, [(1.5, 'm')] + [1] * 12 + [(1.5, 'm', 2)]),                    # CTRL .. RETURN
    (3, 0.0, [(1.5, 'm')] + [1] * 12),                                      # TAB ..
    (4, 0.0, [(1, 'm')] + [1] * 13 + [(1, 'm')]),                           # ESC .. BS
    (0, 15.5, [(2, 'g')]), (1, 15.5, [(1, 'g'), (1, 'g')]), (2, 15.5, [(2, 'g')]),   # cursor keys
    (3, 15.5, [(1, 'g'), (1, 'g')]), (4, 15.5, [(1, 'g'), (1, 'g')]),       # INS DEL, ROLL UP / DOWN
    (FR, 15.5, [(1, 'g'), (1, 'g')]),                                       # HOME CLR, HELP
    (FR, 0.0, [(1, 'g'), (1, 'g'), ('gap', 0.5)] + [(1.2, 'g')] * 5 + [('gap', 0.5)] + [(1.2, 'g')] * 5),
] + [(r, 18.0, [1, 1, 1, 1]) for r in range(5)] + [(FR, 18.0, [1, 1, 1, 1])])
KM = {'k': KEY, 'm': KEY, 'g': GREY}
desk_keyboard(m, 22.5, 27.5, 16.5, 2.0, 3.6, KEYS, [(0, 22, 0, FR + 1)], KX0, KM,
              IVORY, UNDER, WALL, FLOOR, ku0=1.0)
