# SPDX-License-Identifier: GPL-3.0-or-later
"""PSP Minis: the Sony PSP Go (PSP-N1000), piano black, slid open; low-poly.

PSP Minis were small download-only games; as the line-art glyph does, the picture is the
download-only PSP Go rather than another PSP-1000.
Real size closed 12.8 x 6.9 x 1.65 cm; slid open it stands 10 cm tall. Stands upright,
screen facing +Z. Layout measured on the photo (rectified on the screen's corners,
the controller half moved back by its depth). What makes it read as the PSP Go:
  * two stacked halves: in front the black screen half, slid up, the screen filling it
    (the PSP-1000 has its controls beside the screen); its ends are big rounded arcs
  * below it the controller half, wider, with a silver frame round its edge and the strap
    loop at its lower left corner
  * on the controller half, the D-pad (four arrow keys) and the face buttons each inside a
    chrome ring on a round boss; between them, low down, the flat analog nub and the round
    SELECT / START pair
  * on the screen half, the PS button at the left edge and the four-hole speakers high up
    at both ends
"""
import math

from models import module
from model import Mat, Model

S = module('_sony_portable')

SUBJECT = "Sony PSP Go (PSP-N1000), piano black, slid open"
REFS = ["File:PSP-Go-FL-Open.jpg"]
VIEW = (22, 16)
FLAT = (0, 0)

GLASS = Mat('shell', (44, 44, 48))         # screen half, piano black
FACE = Mat('shell', (38, 38, 42))          # controller half's front
BACK = Mat('shell', (34, 34, 38))          # backs
FRAME = Mat('shell2', (176, 176, 174))     # the silver frame round the controller half
CHROME = Mat('metal', (190, 190, 188))     # chrome rings, strap loop
RIM = Mat('trim', (24, 24, 27))            # round bosses under the rings
INNER = Mat('trim', (40, 40, 44))          # inside the rings
BOSS = Mat('trim', (52, 52, 56))           # round bosses under the nub and SELECT / START
WELL = Mat('hole', (18, 18, 20))           # speaker holes, LEDs
BEZEL = Mat('trim', (22, 22, 25))          # line round the glass
PANEL = Mat('trim', (46, 46, 50))          # the glass round the screen
SCREEN = Mat('screen', (70, 71, 75))       # the LCD, off
KEY = Mat('button', (56, 56, 60))          # arrow keys, face buttons, SELECT / START, PS
NUB = Mat('button', (30, 30, 32))          # analog nub

# controller half
HW, H = 6.4, 6.9
ZC0, ZC1 = -0.95, 0.0
# screen half: slid up, in front
SHW, SY0, SY1 = 6.02, 3.6, 10.05
ZS0, ZS1 = 0.02, 0.7

m = Model('pspminis')

# ---------------------------------------------------------------- controller half
CTRL = S.lozenge(HW, H, 3.0, 4.4, 4.4, 2.5, 2.5, seg=10)
S.slab(m, CTRL, S.rounded(ZC0, 0.8, -0.5, 0.15, 3) + [(-0.15, 0.0), (-0.03, 0.17), (ZC1, 0.22)],
       [BACK] * 3 + [FRAME] * 2 + [FACE], back=BACK, front=FACE)


def loop(cx, cy, r0, r1, z0, z1, col, seg=14):
    """The strap loop: a flat ring standing out of the frame."""
    o, i = S.circle(cx, cy, r1, seg), S.circle(cx, cy, r0, seg)
    for k in range(seg):
        j = (k + 1) % seg
        m.quad((o[k][0], o[k][1], z1), (o[j][0], o[j][1], z1), (i[j][0], i[j][1], z1), (i[k][0], i[k][1], z1), col)
        m.quad((o[j][0], o[j][1], z0), (o[k][0], o[k][1], z0), (i[k][0], i[k][1], z0), (i[j][0], i[j][1], z0), col)
        m.quad((o[k][0], o[k][1], z1), (o[k][0], o[k][1], z0), (o[j][0], o[j][1], z0), (o[j][0], o[j][1], z1), col)
        m.quad((i[j][0], i[j][1], z1), (i[j][0], i[j][1], z0), (i[k][0], i[k][1], z0), (i[k][0], i[k][1], z1), col)


loop(-5.85, 0.42, 0.15, 0.42, -0.5, -0.2, CHROME)

# D-pad and face buttons: chrome rings on round bosses
for sx in (-1, 1):
    cx, cy = sx * 3.5, 1.84
    S.raised(m, S.circle(cx, cy, 1.65, 28), ZC1, 0.06, RIM)
    S.front_decal(m, S.circle(cx, cy, 1.26, 24), ZC1 + 0.06, INNER, lift=0.01)
    S.ring(m, cx, cy, 1.25, 1.44, ZC1 + 0.06, CHROME, seg=24, lift=0.02)
S.arrow_keys(m, -3.5, 1.84, ZC1 + 0.06, 0.78, 0.4, 1.1, 0.14, KEY, tip=0.5)
S.face_buttons(m, 3.5, 1.84, ZC1 + 0.06, 0.8, 0.37, 0.16, KEY, seg=12)

# analog nub
NX, NY = -1.08, 1.42
S.raised(m, S.circle(NX, NY, 0.83, 20), ZC1, 0.06, BOSS)
S.raised(m, S.circle(NX, NY, 0.56, 16), ZC1 + 0.06, 0.08, NUB)

# SELECT / START: one round button split across, in a round boss
BX, BY = 1.08, 1.3
S.raised(m, S.circle(BX, BY, 0.93, 20), ZC1, 0.06, BOSS)
S.front_decal(m, S.circle(BX, BY, 0.7, 16), ZC1 + 0.06, WELL, lift=0.01)


def half_disc(cx, cy, r, gap, up):
    a = math.degrees(math.asin(gap / 2 / r))
    return S.arc(cx, cy, r, a, 180 - a, 8) if up else S.arc(cx, cy, r, 180 + a, 360 - a, 8)


for up in (True, False):
    S.raised(m, half_disc(BX, BY, 0.62, 0.08, up), ZC1 + 0.06, 0.08, KEY)

S.front_decal(m, S.pill(0.0, 0.42, 0.2, 0.09, 2), ZC1, WELL, lift=0.02)    # charge light

# ---------------------------------------------------------------- screen half
SCR = [(x, y + SY0) for x, y in S.lozenge(SHW, SY1 - SY0, 3.1, 4.9, 4.9, 2.0, 2.0, seg=10)]
S.slab(m, SCR, S.rounded(ZS0, 0.3, ZS0 + 0.28, 0.0, 3) + [(0.42, 0.0)] + S.bevel(0.48, ZS1, 0.2),
       GLASS, back=BACK, front=GLASS)

S.front_decal(m, S.rect(-4.5, 3.95, 4.5, 9.78), ZS1, BEZEL, lift=0.01)
S.front_decal(m, S.rect(-4.42, 4.03, 4.42, 9.7), ZS1, PANEL, lift=0.02)
S.front_decal(m, S.rect(-4.205, 4.7, 4.205, 9.43), ZS1, SCREEN, lift=0.03)

# PS button: a D on the left edge
S.raised(m, S.arc(-5.12, 5.4, 0.36, 90, 270, 6), ZS1, 0.06, KEY)
for sx in (-1, 1):                                                             # speakers, lights
    S.dots(m, [(sx * 5.12 + dx, 7.88 + dy) for dx, dy in ((0.14, 0), (0, 0.14), (-0.14, 0), (0, -0.14))],
           ZS1, 0.055, WELL)
    S.front_decal(m, S.pill(sx * 5.22, 8.68, 0.22, 0.1, 2), ZS1, WELL, lift=0.02)
