# SPDX-License-Identifier: GPL-3.0-or-later
"""PICO-8 (Lexaloffle's fantasy console): a pixel heart built of chunky voxels, low-poly.

PICO-8 has no hardware; the object standing for it is the heart its line-art icon draws,
the heart of its font and of its game carts, made solid. About 11.2 x 9.6 x 3.2 cm.
What makes it read as PICO-8:
  * a 7 x 6 pixel heart, two lobes and a one-pixel point, every pixel a chamfered cube so
    the pixel grid shows as grooves
  * puffed out like voxel art: the inner pixels a second layer in front of the outline
  * PICO-8's own palette: the hot red (#FF004D), a white highlight pixel on the left
    lobe with pink beside it, a one-pixel dark purple rim at the lower right
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import Mat, Model  # noqa: E402
from _fantasy import block  # noqa: E402

SUBJECT = "PICO-8 fantasy console: a pixel heart in voxels, PICO-8 palette"
REFS = ["search: PICO-8 Lexaloffle fantasy console",
        "search: PICO-8 heart pixel"]
VIEW = (28, 18)
FLAT = (0, 0)

RED = Mat('shell', (255, 0, 77))           # PICO-8 colour 8
SHADE = Mat('shell2', (126, 37, 83))       # colour 2, dark purple
PINK = Mat('accent', (255, 119, 168))      # colour 14
WHITE = Mat('accent', (255, 241, 232))     # colour 7

# the back layer: the whole heart; the front layer: the pixels with all four neighbours
BACK = [".XX.XX.",
        "XXXXXXX",
        "XXXXXXs",
        ".XXXXs.",
        "..XXs..",
        "...s..."]
FRONT = [".......",
         ".wp.XX.",
         ".pXXXX.",
         "..XXX..",
         "...X...",
         "......."]
COLS = {'X': RED, 'w': WHITE, 'p': PINK, 's': SHADE}

S = 1.6                      # pixel size
B = 0.09                     # chamfer
NR, NC = len(BACK), len(BACK[0])

m = Model('pico-8')

for j in range(NR):
    for i in range(NC):
        x0, y0 = (i - NC / 2) * S, (NR - 1 - j) * S
        for layer, z0 in ((BACK, -S), (FRONT, 0.0)):
            c = layer[j][i]
            if c in COLS:
                dz = 0.3 if c == 'w' else 0.0      # the highlight stands out to catch the light
                block(m, x0, y0, z0 + dz, x0 + S, y0 + S, z0 + S + dz, B, COLS[c])
