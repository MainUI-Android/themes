# SPDX-License-Identifier: GPL-3.0-or-later
"""Cocktail table arcade cabinet (Midway / Taito style, late 70s and early 80s), the
picture for MAME: a different cabinet from arcade's upright.

81 x 74 x 56 cm (the table; 105 cm long with the two control panels), the size of Midway's
Pac-Man and Galaxian cocktails, built from memory. What makes it read as a cocktail table:
  * a low woodgrain box, knee high, on a set-back black plinth, with a smoked glass top in
    a metal frame and the CRT face up under the glass in the middle, showing a maze
  * a small black control panel jutting out of each short end, opposite each other, each
    with a red ball-top joystick and a fire button (players sit at the ends)
  * the metal coin door in the middle of one long side
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import Mat, Model  # noqa: E402
from _arcade_cabinets import button, joystick, rect  # noqa: E402

SUBJECT = "Cocktail table arcade cabinet (Midway / Taito style, early 80s), woodgrain"
REFS = []
VIEW = (36, 45)
FLAT = (25, 50)

WOOD = Mat('wood', (122, 82, 48))          # woodgrain sides
BLACK = Mat('shell', (26, 26, 30))         # plinth, control panels, top frame
GLASS = Mat('trim', (34, 36, 42))          # smoked glass over the black monitor bezel
SCREEN = Mat('screen', (14, 18, 40))
MAZE = Mat('accent', (40, 70, 230))
DOT = Mat('light', (250, 200, 150))
HERO = Mat('accent', (250, 220, 30))
RED = Mat('accent', (226, 34, 34))
METAL = Mat('metal', (150, 152, 160))      # glass frame, coin door
COIN = Mat('light', (240, 60, 40))         # lit coin entries
HOLE = Mat('hole', (12, 12, 14))
STICK = Mat('button', (30, 30, 34))

m = Model('mame')

LX, LZ = 40.5, 28.0          # half length / width of the table box
PY = 8.0                     # plinth height
TY = 72.5                    # top of the box (glass frame)
GY = TY + 1.2                # glass

# ---------------------------------------------------------------- body
m.box(-LX + 4.0, 0.0, -LZ + 4.0, LX - 4.0, PY, LZ - 4.0, BLACK, faces={'bottom': None, 'top': None})
m.box(-LX, PY, -LZ, LX, TY, LZ, WOOD, faces={'top': BLACK})
m.polygon([(-LX, PY, -LZ), (LX, PY, -LZ), (LX, PY, LZ), (-LX, PY, LZ)], HOLE, normal=(0, -1, 0))
# a thin black band at the top of the sides, under the glass frame
for z, s in ((LZ, 1), (-LZ, -1)):
    m.polygon([(-LX, TY - 2.0, z + s * 0.03), (LX, TY - 2.0, z + s * 0.03), (LX, TY, z + s * 0.03),
               (-LX, TY, z + s * 0.03)], BLACK, normal=(0, 0, s))
for x, s in ((LX, 1), (-LX, -1)):
    m.polygon([(x + s * 0.03, TY - 2.0, -LZ), (x + s * 0.03, TY - 2.0, LZ), (x + s * 0.03, TY, LZ),
               (x + s * 0.03, TY, -LZ)], BLACK, normal=(s, 0, 0))

# glass top: metal frame, smoked glass, the monitor under it
m.box(-LX - 0.6, TY, -LZ - 0.6, LX + 0.6, GY, LZ + 0.6, METAL, faces={'bottom': None, 'top': None})
m.decal_xz(rect(-LX - 0.6, -LZ - 0.6, LX + 0.6, LZ + 0.6), GY - 0.02, METAL, lift=0.0)
m.decal_xz(rect(-LX + 1.6, -LZ + 1.6, LX - 1.6, LZ - 1.6), GY, GLASS, lift=0.02)
SX, SZ = 19.0, 14.5          # 19" CRT, long side between the players
m.decal_xz(rect(-SX, -SZ, SX, SZ), GY, SCREEN, lift=0.05)
# an abstract maze: outer walls, a few blocks, a row of dots, the player
walls = [(-SX + 1.0, -SZ + 1.0, SX - 1.0, -SZ + 1.6), (-SX + 1.0, SZ - 1.6, SX - 1.0, SZ - 1.0),
         (-SX + 1.0, -SZ + 1.0, -SX + 1.6, SZ - 1.0), (SX - 1.6, -SZ + 1.0, SX - 1.0, SZ - 1.0),
         (-14.0, -9.0, -8.0, -6.0), (8.0, -9.0, 14.0, -6.0), (-14.0, 6.0, -8.0, 9.0), (8.0, 6.0, 14.0, 9.0),
         (-4.0, -3.0, 4.0, 3.0), (-1.0, -12.0, 1.0, -6.0), (-1.0, 6.0, 1.0, 12.0)]
for x0, z0, x1, z1 in walls:
    m.decal_xz(rect(x0, z0, x1, z1), GY, MAZE, lift=0.09)
for k in range(9):
    x = -16.0 + 4.0 * k
    if abs(x) > 2.0:
        m.decal_xz(rect(x - 0.4, -4.4, x + 0.4, -3.6), GY, DOT, lift=0.09)
m.decal_xz([(5.0, 3.6), (7.2, 4.4), (5.6, 5.0), (7.2, 5.6), (5.0, 6.4), (4.2, 5.0)], GY, HERO, lift=0.09)

# ---------------------------------------------------------------- control panels
PX0, PX1, PY0, PY1 = LX, LX + 12.0, 70.5, 66.0      # the panel top runs from (PX0, PY0) out to (PX1, PY1)
TILT = math.atan2(PY0 - PY1, PX1 - PX0)


def panel_place(s, t):
    """Panel-local (y up) -> the sloping top of the panel at the s end, t along it."""
    c, sn = math.cos(TILT), math.sin(TILT)
    cx, cy = PX0 + (PX1 - PX0) * t, PY0 + (PY1 - PY0) * t

    def f(p):
        x, y = p[0] * c + p[1] * sn, -p[0] * sn + p[1] * c
        return (s * (cx + x), cy + y, s * p[2])      # turned round, not mirrored
    return f


# one on each short end, sloping down towards the player
for s in (1, -1):
    prof = [(PX0, 58.0), (PX1, 61.0), (PX1, PY1), (PX0, PY0)]      # (x, y), seen from +Z
    pts = [(s * x, y) for x, y in prof]
    m.extrude_xy(pts, -20.0, 20.0, BLACK)
    # the stick on the player's left, the button on the right
    ids = joystick(m, 0.0, 8.0, RED, STICK, washer=HOLE, r=2.2, h=5.4)
    ids += button(m, 0.0, -8.0, RED, r=1.8, h=0.9)
    m.transform(ids, panel_place(s, 0.5))

# ---------------------------------------------------------------- coin door
# metal, in the middle of the +Z long side: two lit coin entries, coin returns, lock
m.box(-14.0, 22.0, LZ, 14.0, 58.0, LZ + 1.0, METAL, faces={'back': None})
ZD = LZ + 1.0
m.decal_xy(rect(-14.0, 40.0, 14.0, 40.6), ZD, HOLE)
for cx in (-6.0, 6.0):
    m.decal_xy(rect(cx - 3.0, 46.0, cx + 3.0, 55.0), ZD, BLACK)
    m.decal_xy(rect(cx - 0.6, 47.5, cx + 0.6, 53.5), ZD, COIN, lift=0.06)
    m.decal_xy(rect(cx - 2.4, 33.0, cx + 2.4, 37.0), ZD, HOLE)
m.decal_xy(rect(-0.9, 26.0, 0.9, 28.4), ZD, BLACK)
