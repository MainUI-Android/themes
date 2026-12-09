# SPDX-License-Identifier: GPL-3.0-or-later
"""PuzzleScript (Stephen Lavelle's puzzle game engine): a Sokoban crate, low-poly.

PuzzleScript has no hardware; the object standing for it is the crate of its line-art
icon, the box every Sokoban-style puzzle pushes about. A toy wooden crate 40 cm a side.
What makes it read as that crate:
  * a cube with its edges chamfered, every face framed by a flat plank border 5.5 cm wide
  * inside each frame the boards sunk 1.4 cm, crossed corner to corner by an X brace
    flush with the frame, as in the icon
  * nail heads at the frame's corners; warm brown planks over lighter boards
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import Mat, Model  # noqa: E402
from _engines_a import cube_faces, rect, tube  # noqa: E402
from _fantasy import block  # noqa: E402

SUBJECT = "PuzzleScript: a Sokoban crate (wooden, X-braced), toy-like"
REFS = ["kit/system_glyphs.py: puzzlescript (no hardware)"]
VIEW = (32, 24)
FLAT = (0, 0)

PLANK = Mat('wood', (172, 106, 48))       # frame and brace planks
BOARD = Mat('shell', (214, 160, 92))      # the sunk boards
WALL = Mat('trim', (118, 70, 30))         # the recess walls
SEAM = Mat('trim', (150, 98, 50))         # joints between the boards
NAIL = Mat('metal', (92, 90, 88))

S = 20.0          # half size
B = 0.9           # edge chamfer
F = 5.5           # frame width
D = 1.4           # how deep the boards are sunk
W = 2.6           # half width of a brace plank

m = Model('puzzlescript')

block(m, -S, 0, -S, S, 2 * S, S, B, PLANK,
      faces={k: None for k in ('front', 'back', 'left', 'right', 'top', 'bottom')})

a = S - F
d = W * math.sqrt(2)
X = [(d, 0), (a, a - d), (a, a), (a - d, a), (0, d), (-a + d, a), (-a, a), (-a, a - d),
     (-d, 0), (-a, -a + d), (-a, -a), (-a + d, -a), (0, -d), (a - d, -a), (a, -a), (a, -a + d)]
GAPS = [[(d, 0), (a, -a + d), (a, a - d)], [(0, d), (a - d, a), (-a + d, a)],
        [(-d, 0), (-a, a - d), (-a, -a + d)], [(0, -d), (-a + d, -a), (a - d, -a)]]

for name, (put, n) in cube_faces(S).items():
    outer = rect(-S + B, -S + B, S - B, S - B)
    inner = rect(-a, -a, a, a)
    for i in range(4):
        j = (i + 1) % 4
        m.polygon([put(*outer[i]), put(*outer[j]), put(*inner[j]), put(*inner[i])], PLANK, normal=n)
    tube(m, inner, lambda u, v: put(u, v, 0.0), lambda u, v: put(u, v, -D), WALL, inward=True)
    for g in GAPS:
        m.polygon([put(u, v, -D) for u, v in g], BOARD, normal=n)
    # board joints: two lines across the sunk boards, cut by the brace
    for v in (-a / 3, a / 3):
        for u0, u1 in ((-a, -abs(v) - d), (-abs(v) + d, abs(v) - d), (abs(v) + d, a)):
            m.polygon([put(u0, v - 0.18, -D + 0.02), put(u1, v - 0.18, -D + 0.02),
                       put(u1, v + 0.18, -D + 0.02), put(u0, v + 0.18, -D + 0.02)], SEAM, normal=n)
    m.polygon([put(u, v, 0.0) for u, v in X], PLANK, normal=n)
    tube(m, X, lambda u, v: put(u, v, 0.0), lambda u, v: put(u, v, -D), WALL)
    for su in (-1, 1) if name != 'bottom' else ():
        for sv in (-1, 1):
            cu, cv = su * (S - F / 2), sv * (S - F / 2)
            m.polygon([put(cu - 0.55, cv - 0.55, 0.03), put(cu + 0.55, cv - 0.55, 0.03),
                       put(cu + 0.55, cv + 0.55, 0.03), put(cu - 0.55, cv + 0.55, 0.03)], NAIL, normal=n)
