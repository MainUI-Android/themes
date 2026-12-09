# SPDX-License-Identifier: GPL-3.0-or-later
"""Epoch Super Cassette Vision (1984), low-poly.

Real size about 34 x 7.4 x 25 cm (W x H x D); layout measured from Evan Amos's photos (top
front and front left). What makes it read as the Super Cassette Vision:
  * the wide, light grey wedge, its top one plane falling gently to the front, an upper
    shell with a lip round it over a lower base that tucks in
  * the top almost all black: the upper panel under a thin green stripe, with the cassette
    slot in its white frame on a dark grey plate at the left, the POWER slide and the
    RESET / PAUSE keys in the middle and the grey 12-key keypad at the right; a thin light
    line, then the big glossy black lower panel down to the front
  * the plain grey band across the back with its vent slits, the two cable notches in
    the front lip

The two controllers are separate (not modelled). Front faces +Z, origin at the bottom centre.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import Mat, Model  # noqa: E402
from _consoles_80s import Frame, rect, rounded, sweep  # noqa: E402

SUBJECT = "Epoch Super Cassette Vision (1984), light grey"
REFS = ["File:Super-Cassette-Vision-FL.jpg", "File:Super-Cassette-Vision-Console-L.jpg"]
VIEW = (-24, 30)
FLAT = (0, 55)

BODY = Mat('shell', (206, 206, 203))     # light grey case
BASE = Mat('shell', (200, 200, 197))     # the lower base
SEAM = Mat('trim', (128, 128, 126))
BLACK = Mat('shell2', (22, 22, 22))      # upper panel
GLOSS = Mat('shell2', (36, 36, 36))      # glossy lower panel
LINE = Mat('trim', (176, 176, 174))      # the light line between the panels
GREEN = Mat('accent', (118, 168, 70))     # stripe
PLATE = Mat('trim', (70, 70, 70))        # dark grey plate round the cassette slot
FRAME = Mat('shell', (226, 226, 223))    # white slot frame
SLOT = Mat('hole', (14, 14, 14))
PAD = Mat('trim', (212, 212, 210))       # keypad surround
KEY = Mat('button', (132, 132, 130))        # keypad keys
SW = Mat('button', (96, 96, 94))         # POWER / RESET / PAUSE
VENT = Mat('hole', (168, 168, 166))

m = Model('scv')

HX = 17.0
ZB, ZF = -12.5, 12.5
YF, YB = 3.5, 7.4          # top at the front / back edge
YL = 2.4                   # the lip's underside
IN = 0.45                  # the base sits this far in from the lip
B = 0.35                   # bevel of the top edges
PROF = [(ZB + IN, 0.0), (ZF - IN - 0.9, 0.0), (ZF - IN, YL), (ZF, YL), (ZF, YF - B), (ZF - B, YF),
        (ZB + B, YB), (ZB, YB - B), (ZB, YL), (ZB + IN, YL)]
TOP = 5                    # the edge from the front bevel to the back bevel

sweep(m, PROF, -HX, HX, BODY, cols={0: SEAM, 1: BASE, 2: SEAM, 9: SEAM})
# the base tucks in at the sides too: its walls inside the lip
for sx in (-1, 1):
    x = sx * (HX - IN)
    m.polygon([(x, 0.0, ZB + IN), (x, 0.0, ZF - IN - 0.9), (x, YL, ZF - IN), (x, YL, ZB + IN)], BASE,
              normal=(sx, 0, 0))
    m.polygon([(sx * HX, YL, z) for z in (ZB, ZF)] + [(x, YL, z) for z in (ZF - IN, ZB + IN)], SEAM,
              normal=(0, -1, 0))

# the top: a = x, b = cm from the back edge towards the front (the frame runs the other way)
top = Frame.slope(PROF[TOP], PROF[TOP + 1])
LT = ((PROF[TOP + 1][0] - PROF[TOP][0]) ** 2 + (PROF[TOP + 1][1] - PROF[TOP][1]) ** 2) ** 0.5


def R(a0, b0, a1, b1):
    return rect(a0, LT - b1, a1, LT - b0)


PX = HX - 1.3              # panel half width
top.decal(m, R(-PX, 3.85, PX - 1.4, 4.28), GREEN)
top.decal(m, R(-PX, 4.28, PX - 1.4, 11.5), BLACK)
top.decal(m, R(-PX, 11.5, PX, 11.65), LINE)
top.decal(m, R(-PX, 11.65, PX, LT - 0.5), GLOSS)

# cassette slot: dark plate, white frame, the slot
top.decal(m, R(-14.2, 6.45, 1.6, 11.0), PLATE, lift=0.05)
top.prism(m, R(-13.8, 6.9, -3.8, 10.1), 0.0, 0.25, FRAME)
top.decal(m, R(-13.4, 7.35, -4.2, 9.65), SLOT, lift=0.27)
# POWER slide, RESET, PAUSE
top.decal(m, R(2.6, 5.0, 5.8, 6.2), FRAME, lift=0.05)
top.decal(m, R(2.8, 5.2, 5.6, 6.0), SLOT, lift=0.07)
top.prism(m, R(3.6, 5.15, 4.4, 6.05), 0.0, 0.3, SW)
for b0 in (7.5, 9.25):
    top.decal(m, R(2.8, b0, 5.9, b0 + 1.15), FRAME, lift=0.05)
    top.prism(m, R(2.95, b0 + 0.13, 5.75, b0 + 1.02), 0.0, 0.2, SW)
# keypad: light surround, 4 rows of 3 dark keys
top.prism(m, rounded(7.4, LT - 10.8, 13.0, LT - 4.6, 0.2, 1), 0.0, 0.15, PAD)
for r in range(4):
    for c in range(3):
        a = 8.7 + c * 1.62
        b = 5.72 + r * 1.4
        top.prism(m, rounded(a - 0.56, LT - (b + 0.45), a + 0.56, LT - (b - 0.45), 0.12, 1), 0.15, 0.4, KEY)

# vent slits across the back band, left and right
for x0, x1 in ((-15.4, -2.8), (6.0, 15.6)):
    for k in range(7):
        b = 0.5 + k * 0.25
        top.decal(m, R(x0, b, x1, b + 0.1), VENT)

# the two cable notches in the front lip
for x in (-3.2, 2.8):
    m.box(x - 0.5, YL, ZF - 0.02, x + 0.5, YL + 0.45, ZF + 0.02, SEAM, faces={'back': None})
