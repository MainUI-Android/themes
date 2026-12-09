# SPDX-License-Identifier: GPL-3.0-or-later
"""Solarus (the free action-RPG engine): a sun, low-poly.

Solarus has no hardware; the object standing for it is the sun of its name and of its
line-art icon. A chunky toy sun 32 cm across, standing on the tip of its lowest ray, leaning
back 12 degrees.
What makes it read as a sun:
  * a thick yellow disc (r 8.4 cm) with a bevelled face, a raised ring round its rim and
    an orange boss in the middle: the icon's ring and dot
  * eight orange rays, four-sided pyramids from the rim out to r 16, one every 45
    degrees as in the icon
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import Mat, Model  # noqa: E402
from _engines_a import arc, bevel_xy, offset, solid  # noqa: E402

SUBJECT = "Solarus: a sun with eight rays, toy-like"
REFS = ["kit/system_glyphs.py: solarus (no hardware)"]
VIEW = (24, 14)
FLAT = (0, 0)

DISC = Mat('shell', (255, 202, 40))
RIM = Mat('shell2', (250, 178, 30))      # the raised ring
RAY = Mat('accent', (252, 138, 24))
BOSS = Mat('button', (240, 104, 22))     # the middle

R = 8.4          # disc
RT = 16.0        # ray tips
CY = RT          # the centre: the lowest ray stands on the floor
T = 2.2          # half thickness of the disc

m = Model('solarus')


def circle(r, seg=32, cx=0.0, cy=CY):
    return [(x, y) for x, y in arc(cx, cy, r, 0, 360, seg)[:-1]]


bevel_xy(m, circle(R), -T, T, 0.9, DISC)
# the raised ring round the rim
ring_o, ring_i = circle(R - 1.3), circle(R - 2.7)
for i in range(32):
    j = (i + 1) % 32
    a0, a1 = ring_o[i], ring_o[j]
    b0, b1 = ring_i[i], ring_i[j]
    for p, q, n in ((a0, a1, 1), (b1, b0, -1)):
        mx, my = (p[0] + q[0]) / 2 - 0, (p[1] + q[1]) / 2 - CY
        m.polygon([(p[0], p[1], T), (q[0], q[1], T), (q[0], q[1], T + 0.7), (p[0], p[1], T + 0.7)], RIM,
                  normal=(n * mx, n * my, 0))
    m.polygon([(a0[0], a0[1], T + 0.7), (a1[0], a1[1], T + 0.7), (b1[0], b1[1], T + 0.7),
               (b0[0], b0[1], T + 0.7)], RIM, normal=(0, 0, 1))
# the boss
bevel_xy(m, circle(3.1, 24), T - 0.2, T + 1.6, 0.8, BOSS, back=False)

# rays
for k in range(8):
    a = math.radians(90 + 45 * k)
    c, s = math.cos(a), math.sin(a)
    px, py = -s, c                       # across the ray

    def P(r, w, z):
        return (r * c + w * px, CY + r * s + w * py, z)
    r0 = R - 3.9
    pts = [P(r0, -3.6, 0), P(r0, 0, 2.0), P(r0, 3.6, 0), P(r0, 0, -2.0), P(RT, 0, 0)]
    solid(m, pts, [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (0, 1, 2, 3)], RAY)

# leaning back a little, on the lowest ray's tip, to face the sky
m.transform(range(len(m.tris)), Model.rot_x(-12))
