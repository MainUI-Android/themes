# SPDX-License-Identifier: GPL-3.0-or-later
"""EasyRPG (the RPG Maker 2000/2003 player): a sword, low-poly.

EasyRPG has no hardware; the object standing for it is the hero's sword of its
line-art icon. A chunky toy sword 1 m long, held diagonally (43 degrees off upright), its
point up and to the right as in the icon, standing on its pommel. What makes it read as an RPG sword:
  * a broad steel blade with a raised middle ridge (diamond section) and a pointed tip
  * a wide gold cross-guard with a red gem in its middle
  * a brown wrapped grip, its bands raised, and a gold pommel
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import Mat, Model  # noqa: E402
from _engines_a import arc, bevel_xy, rot_z, rounded, solid  # noqa: E402

SUBJECT = "EasyRPG: an RPG hero's sword, steel blade, gold hilt, toy-like"
REFS = ["kit/system_glyphs.py: easyrpg (no hardware)"]
VIEW = (22, 12)
FLAT = (0, 0)

BLADE = Mat('metal', (204, 212, 224))
EDGE = Mat('metal', (236, 240, 246))      # the bevelled cutting edges
GOLD = Mat('accent', (232, 178, 48))
GEM = Mat('light', (214, 30, 48))
GRIP = Mat('shell2', (120, 66, 34))       # leather wrap
WRAP = Mat('trim', (84, 44, 22))          # its bands

m = Model('easyrpg')

# built upright, point up (+Y), then turned
G0, G1 = 22.0, 26.0       # the guard
BW, BT = 6.0, 1.7         # blade half width, half thickness at the ridge
TIP0, TIP = 88.0, 100.0   # where the point starts, its end

# blade: four faces from the ridge to the edges, each a quad then the point's triangle
for sx in (-1, 1):
    for sz in (-1, 1):
        e0, e1 = (sx * BW, G1 - 0.5, 0.0), (sx * BW, TIP0, 0.0)
        r0, r1 = (0.0, G1 - 0.5, sz * BT), (0.0, TIP0, sz * BT)
        tip = (0.0, TIP, 0.0)
        c = (0.0, (G1 + TIP) / 2, 0.0)
        solid(m, [e0, e1, r1, r0, tip], [(0, 1, 2, 3), (1, 4, 2)], BLADE, inside=c)
        # the edge bevel: a thin lighter strip along each cutting edge
        f = 0.28
        q = [(sx * BW, G1 - 0.5, 0.0), (sx * BW, TIP0, 0.0),
             (sx * BW * (1 - f), TIP0, sz * BT * f), (sx * BW * (1 - f), G1 - 0.5, sz * BT * f)]
        lift = [(p[0], p[1], p[2] + sz * 0.03) for p in q]
        solid(m, lift, [(0, 1, 2, 3)], EDGE, inside=c)

# guard: flared gold bar with a gem
guard = [(-12.4, G0 - 0.6), (-4.0, G0 + 0.4), (4.0, G0 + 0.4), (12.4, G0 - 0.6),
         (13.0, G1 + 0.6), (4.0, G1), (-4.0, G1), (-13.0, G1 + 0.6)]
bevel_xy(m, guard, -2.2, 2.2, 0.6, GOLD)
bevel_xy(m, [(x, y) for x, y in arc(0, (G0 + G1) / 2, 2.0, 0, 360, 12)[:-1]], 1.8, 3.0, 0.5, GEM, back=False)

# grip: octagonal, with three raised bands
def octa(y0, y1, r, col, caps=False):
    pts = [(r * math.cos(math.radians(22.5 + 45 * i)), r * math.sin(math.radians(22.5 + 45 * i)))
           for i in range(8)]
    m.prism(pts, y0, y1, col, top=None if caps else False, bottom=None if caps else False)


octa(5.5, G0, 1.9, GRIP)
for y in (9.0, 13.5, 18.0):
    octa(y - 0.6, y + 0.6, 2.2, WRAP, caps=True)
# pommel: a gold octagonal bead
pts = []
for j, (y, r) in enumerate(((0.0, 1.4), (1.6, 3.2), (4.0, 3.2), (6.0, 1.6))):
    pts += [(r * math.cos(math.radians(22.5 + 45 * i)), y, r * math.sin(math.radians(22.5 + 45 * i)))
            for i in range(8)]
faces = [tuple(range(8)), tuple(range(24, 32))]
for j in range(3):
    for i in range(8):
        faces.append((j * 8 + i, j * 8 + (i + 1) % 8, (j + 1) * 8 + (i + 1) % 8, (j + 1) * 8 + i))
solid(m, pts, faces, GOLD, inside=(0, 3.0, 0))

# point up and to the right, 45 degrees, standing on the pommel
m.transform(range(len(m.tris)), rot_z(-43))
used = [m.verts[i] for t in m.tris for i in t[:3]]
x_mid = (min(v[0] for v in used) + max(v[0] for v in used)) / 2
m.transform(range(len(m.tris)), Model.move(-x_mid, -min(v[1] for v in used), 0))
