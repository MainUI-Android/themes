# SPDX-License-Identifier: GPL-3.0-or-later
"""Atari Jaguar (1993), black, low-poly.

Real size 24.5 x 6.6 x 25.0 cm (W x H x D). What makes it read as the Jaguar:
  * a low, black body, near square in plan with a broad curved front; a crease runs
    round the front, the red power button on the nose behind it, in the middle
  * the top rising from the nose to the high back, where the wide cartridge slot opens
  * raised rims along both sides, falling to the low front, with ribbed cooling fins
    over their outer slopes along the back half
  * the large shallow round dish in the middle of the top
  * the two controller ports low in the front band
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import Mat, Model  # noqa: E402
from _atari_other import heightfield, ngon, smooth, superellipse_front  # noqa: E402

SUBJECT = "Atari Jaguar (1993), black, from the front right"
REFS = ["File:Atari-Jaguar-Console-Set.png",
        "owner photo: Atari catalog lineup, Jaguar (refs/atarijaguar/2.png)"]
VIEW = (34, 32)
FLAT = (20, 50)

BODY = Mat('shell', (66, 67, 70))         # black-grey case
DISH = Mat('shell2', (74, 75, 78))        # the round dish
FIN = Mat('trim', (50, 51, 54))           # cooling fins
HOLE = Mat('hole', (12, 12, 14))          # cartridge slot, ports, the recessed foot
POWER = Mat('accent', (206, 40, 38))      # red power button

HX, ZB = 12.25, -12.5
ZS, NOSE = 3.0, 9.5          # the sides run straight to z = ZS, the front bulges to ZS + NOSE
zf = superellipse_front(HX, ZS, NOSE, 2.4)
YF = 2.6                      # the crease round the front and the sides
RX = 10.2                     # the rims' crest along both sides
YR = 6.3                      # the rims' crest at the back
YM = 5.8                      # the top round the slot
SX0, SX1, SZ0, SZ1 = -7.0, 7.0, -11.6, -7.2    # the cartridge slot
DZ, DR = 0.6, 6.4            # the dish: centre z, radius


YN = 3.9                      # the top just behind the nose
ZP = -5.5                     # the top slopes down to the nose from here


def lerp(a, b, t):
    return a + (b - a) * max(0.0, min(1.0, t))


def h(x, z):
    """Planar pieces: the sloping middle, the side rims, the bevels round the edges."""
    ax = abs(x)
    zfx = zf(x)
    bevel = min(YF + 0.4 + 1.1 * (zfx - z), YF + 0.4 + 2.0 * (z - ZB))
    mid = lerp(YM, YN, (z - ZP) / (zf(0) - 1.6 - ZP))
    crest = lerp(YR, YF + 1.3, (z - ZP) / (ZS + 2.0 - ZP))
    if ax <= RX:
        y = max(mid, crest - 1.1 * (RX - ax))
    else:
        y = lerp(crest, YF + 0.4, (ax - RX) / (HX - RX))
    y = min(y, bevel)
    if SX0 < x < SX1 and SZ0 < z < SZ1:
        y = YM - 2.4
    return y


def colfn(x, z):
    if SX0 < x < SX1 and SZ0 < z < SZ1:
        return HOLE
    return None


m = Model('atarijaguar')

E = 0.04
XS = [-HX, -11.2, -RX, -9.6, -9.0, -8.4, -7.8, SX0 - E, SX0, -3.2, 0.0,
      3.2, SX1, SX1 + E, 7.8, 8.4, 9.0, 9.6, RX, 11.2, HX]
ZSR = [ZB, -12.1, SZ0 - E, SZ0, SZ1, SZ1 + E, ZP, -3.0, -0.5, 1.5, ZS]
heightfield(m, XS, ZSR, zf, h, BODY, colfn, base=0.7, nfront=6)

# the recessed foot under the walls
FOOT = 0.7
pts = []
for i in range(25):
    x = -HX + 1.0 + (2 * HX - 2.0) * i / 24
    pts.append((x, zf(x) - 0.9))
outline = [(HX - 1.0, ZB + 0.8)] + list(reversed(pts)) + [(-HX + 1.0, ZB + 0.8)]
outline = list(reversed(outline))
m.prism([(x, z) for x, z in outline], 0.0, FOOT, HOLE, bottom=False, top=False)

# ribbed cooling fins over the rims' outer slopes, the back half
N = 12
for sx in (-1, 1):
    for i in range(N):
        z0 = ZB + 0.3 + i * 0.8
        zc = z0 + 0.2
        top = h(RX, zc) + 0.45
        low = h(HX - 0.5, zc)
        prof = [(RX - 0.9, h(RX - 0.9, zc) - 0.1), (RX - 0.3, top), (RX + 0.3, top), (HX - 0.15, low + 0.4),
                (HX - 0.6, low - 0.2)]
        if sx < 0:
            prof = [(-x, y) for x, y in reversed(prof)]
        m.extrude_xy(prof, z0, z0 + 0.4, FIN)

# the red power button on the nose, behind the crease
zb = zf(0) - 3.0
m.cylinder(0.0, zb, 0.95, h(0, zb) - 0.1, h(0, zb) + 0.35, POWER, segments=14, bottom=False)

# the controller ports low in the front band
for cx in (-3.6, 3.6):
    z = zf(cx) + 0.03
    ang = math.atan2(zf(cx + 0.1) - zf(cx - 0.1), 0.2)
    c, s = math.cos(ang), math.sin(ang)
    q = [(cx - 1.0 * c, 0.95, z - 1.0 * s), (cx + 1.0 * c, 0.95, z + 1.0 * s),
         (cx + 1.0 * c, 1.85, z + 1.0 * s), (cx - 1.0 * c, 1.85, z - 1.0 * s)]
    m.polygon(q, HOLE, normal=(-s, 0, c))

# the round dish: a flat disc on the sloping top, its rim a darker ring
for r, col, lift in ((DR, FIN, 0.03), (DR - 0.35, DISH, 0.06)):
    m.polygon([(x, h(x, z) + lift, z) for x, z in ngon(0.0, DZ, r, 28)], col, normal=(0, 1, 0.3))
