# SPDX-License-Identifier: GPL-3.0-or-later
"""Enterprise 64 / 128 (1985), low-poly.

Real size 39.0 x 6.8 x 24.5 cm (W x H x D). What makes it read as the Enterprise:
  * the long dark wedge: a rounded front edge, the keyboard on one slope rising to the
    back, a rounded ridge across the back
  * the grey keys in a dark well: five typewriter rows with the long space bar and the big
    ENTER key, the row of eight light function keys above them
  * the joystick built in at the right of the keyboard: a round dished base in a raised
    ring with a short black stick in its middle
  * the back: the row of ports (joysticks, serial, printer, monitor, expansion)
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import Mat, Model  # noqa: E402
from _uk_micros import (PITCH, Slope, back_decal, case, key_wells, keyboard, post, rect,  # noqa: E402
                        rounded, rows, slope_with_wells)

SUBJECT = "Enterprise 64 (1985), dark grey with the built-in joystick"
REFS = []
VIEW = (28, 36)
FLAT = (15, 45)

BODY = Mat('shell', (40, 40, 46))         # the case
UNDER = Mat('shell', (28, 28, 32))
WALL = Mat('hole', (26, 26, 30))          # keyboard well walls
FLOOR = Mat('hole', (12, 12, 14))         # between the keys
KEY = Mat('button', (116, 118, 128))      # grey keys
FKEY = Mat('button', (188, 190, 198))     # function keys
RING = Mat('trim', (70, 70, 78))          # the joystick's ring
DISH = Mat('shell2', (54, 54, 60))        # its base
STICK = Mat('button', (20, 20, 22))       # the stick
PORT = Mat('hole', (12, 12, 14))

HX, HZ = 19.5, 12.25
A = (10.6, 2.6)                  # front end of the top slope
B = (-7.6, 5.8)                  # its back end
C = (-8.4, 6.8)                  # the ridge across the back

m = Model('enterprise')

prof = rounded([(-HZ, 0.0), (HZ, 0.0), (HZ, 1.6), A, B, C, (-HZ, 6.8)],
               {2: 1.2, 4: 0.5, 5: 0.6, 6: 1.6}, 4)
k = next(i for i, p in enumerate(prof) if abs(p[0] - A[0]) < 1e-6 and abs(p[1] - A[1]) < 1e-6)
w = case(m, prof, HX, BODY, cols={0: UNDER}, skip={k}, lean=0.5)
f = Slope(A, prof[k + 1])
xi = w(prof[k + 1][1])           # the case's width at the slope's back end

KX0 = -HX + 1.6
KU0 = 2.4
KEYS = rows([
    (0, 0.0, [(1.5, 'k'), (1.5, 'k'), 9.0, (1.5, 'k'), (1.5, 'k')]),     # ALT CTRL space ..
    (1, 0.0, [2.25] + [1] * 10 + [2.75]),                                 # SHIFT .. SHIFT
    (2, 0.0, [1.5] + [1] * 12 + [(1.5, 'k', 2)]),                         # CTRL .. ENTER
    (3, 0.0, [1.25] + [1] * 12),                                          # TAB .. ]
    (4, 0.0, [1] * 15),                                                   # ESC .. DEL
    (5.3, 1.0, [(1.5, 'f')] * 4 + [('gap', 1.0)] + [(1.5, 'f')] * 4),     # F1 .. F8
])
wells = key_wells([(0, 15, 0, 5.3), (0.8, 14.2, 5.3, 6.3)], KX0, KU0)
slope_with_wells(m, f, -xi, xi, wells, BODY, WALL, FLOOR, 0.9)
xa = w(A[1])                     # the case leans in, so the slope's front end is a little wider
for s in (1, -1):
    f.poly(m, [(s * xi, 0, 0), (s * xa, 0, 0), (s * xi, f.length, 0)], BODY)
keyboard(m, f, KEYS, KX0, KU0, -0.9, 0.8, {'k': KEY, 'f': FKEY}, r=0.22, seg=1, inset=0.14)

# the joystick at the right
JX, JU = KX0 + 15 * PITCH + (HX - (KX0 + 15 * PITCH)) / 2 - 0.2, KU0 + 2.6 * PITCH
JR, JD = 3.1, 2.5               # the ring's outer radius, the dish's radius
N = 28
ring = [(math.cos(2 * math.pi * i / N), math.sin(2 * math.pi * i / N)) for i in range(N)]
post(m, f, JX, JU, JR, 0.0, 0.45, RING, seg=N, top=False)
for i in range(N):
    (ca, sa), (cb, sb) = ring[i], ring[(i + 1) % N]
    f.poly(m, [(JX + JD * ca, JU + JD * sa, 0.45), (JX + JR * ca, JU + JR * sa, 0.45),
               (JX + JR * cb, JU + JR * sb, 0.45), (JX + JD * cb, JU + JD * sb, 0.45)], RING)
    am = 2 * math.pi * (i + 0.5) / N
    f.poly(m, [(JX + JD * ca, JU + JD * sa, 0.1), (JX + JD * cb, JU + JD * sb, 0.1),
               (JX + JD * cb, JU + JD * sb, 0.45), (JX + JD * ca, JU + JD * sa, 0.45)], RING,
           (-math.cos(am), -math.sin(am), 0))
f.poly(m, [(JX + JD * c, JU + JD * s_, 0.1) for c, s_ in ring], DISH)
post(m, f, JX, JU, 0.55, 0.1, 1.5, STICK, seg=14, r1=0.45, top=False)
post(m, f, JX, JU, 0.95, 1.5, 1.95, STICK, seg=18, r1=0.85)

# the back: ports in a row
z = -HZ
for x0, x1, y0, y1 in ((-16.5, -12.0, 2.0, 3.2), (-10.5, -7.6, 2.0, 3.1), (-6.0, -3.1, 2.0, 3.1),
                       (-1.5, 4.5, 2.0, 3.3), (6.5, 9.4, 2.0, 3.1), (11.0, 16.5, 2.0, 3.3)):
    back_decal(m, z, rect(x0, y0, x1, y1), PORT)
