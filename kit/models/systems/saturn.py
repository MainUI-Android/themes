# SPDX-License-Identifier: GPL-3.0-or-later
"""Sega Saturn, the North American first model (MK-80000, 1995), black.

Real size 26 x 23 x 8.3 cm, front +Z. Fitted to the Japanese grey model 1 (the same shell)
and the North American black one. What makes it read as the Saturn:
  * a wide, low black slab, its top filled by the big round-cornered CD lid (part 'lid') with
    the shallow crease across it, and the cartridge slot behind the lid
  * the darker strip sloping down along the front-top edge, with the three oval buttons
  * the top's side bevels falling from two grooves to the side edges, like rails
  * the upper case overhanging the lower front, where the two controller ports sit; the
    seam round the case; vents high on the right side
"""
import math

from models import module
from model import Mat, Model

S = module('_sega_32bit')

SUBJECT = "Sega Saturn (North American model 1, MK-80000), black"
REFS = ["user-supplied lineup photo: Japanese Saturn model 1 (grey, same shell) with its pad, white background",
        "user-supplied lineup photo: North American Saturn model 1 with its pad, dark background"]
VIEW = (24, 32)
FLAT = (16, 48)
FOV = 20

BODY = Mat('shell', (52, 51, 54))          # black plastic, lifted so it shades
LID = Mat('shell2', (72, 71, 75))          # the CD lid
BAND = Mat('trim', (22, 22, 24))           # the sloped strip holding the buttons
SEAM = Mat('trim', (16, 16, 18))           # lid seam, case seam, grooves
PLINTH = Mat('trim', (24, 24, 27))         # the feet / base set in under the body
BUTTON = Mat('button', (90, 90, 96))       # POWER / OPEN / RESET
HOLE = Mat('hole', (8, 8, 10))             # slots, ports, vents
PIN = Mat('metal', (150, 146, 132))

HX, ZB, ZF = 13.0, -11.5, 11.5
RP = 1.0                         # plan corner radius
YP = 0.35                        # plinth top
YO = 3.0                         # underside of the upper case's overhang
YT = 8.3                         # top
ZS, YS = 8.5, 7.7                # the strip: from the top at ZS down to YS at the front
RR = 0.5                         # front-top round of the rails
RF = 0.25                        # round where the strip meets the front
RB = 0.7                         # back-top round
XR = 9.3                         # where the top's side bevels start
DROP = 0.65                      # how far the bevels fall to the edge round
XST = 9.1                        # the strip's ends (+-)
ZLF = 10.5                       # the lower front, set in under the overhang
XRL, XRR = -12.0, 3.9            # ... from XRL to XRR
NC = 4                           # points on each round corner of the profile

m = Model('saturn')


def plan_inset(x):
    d = abs(x) - (HX - RP)
    return RP - math.sqrt(max(0.0, RP * RP - d * d)) if d > 0 else 0.0


def ytop(x):
    d = abs(x) - XR
    if d <= 0:
        return YT
    if abs(x) <= HX - 0.4:
        return YT - DROP * d / (HX - 0.4 - XR)
    e = (abs(x) - (HX - 0.4)) / 0.4
    return YT - DROP - 0.3 * (1 - math.sqrt(max(0.0, 1 - e * e)))


def ss(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def strip(x):
    """1 where the strip cuts the front-top edge, 0 on the rails."""
    return ss((XST - abs(x)) / 0.6)


def profile(x):
    dz = plan_inset(x)
    zf, zb, yt = ZF - dz, ZB + dz, ytop(x)
    zl = min(zf, ZLF if XRL < x < XRR else ZF)
    b = strip(x)
    pts = [(zb, YP), (zl, YP), (zl, YO), (zf, YO)]
    # rails: a round front-top corner; strip: the round into the front, then the strip
    for k in range(NC + 1):
        a = math.radians(90.0 * k / NC)
        rz, ry = zf - RR + RR * math.cos(a), yt - RR + RR * math.sin(a)
        bz, by = zf - RF + RF * math.cos(a), YS - RF + RF * math.sin(a)
        pts.append((rz + (bz - rz) * b, ry + (by - ry) * b))
    pts.append((zf - RR + (ZS + 0.6 - (zf - RR)) * b, yt + (YS + (yt - YS) * 0.2 - yt) * b))
    pts.append((zf - RR - 0.01 + (ZS - (zf - RR - 0.01)) * b, yt))
    for k in range(NC + 1):
        a = math.radians(90.0 * k / NC)
        pts.append((zb + RB - RB * math.sin(a), yt - RB + RB * math.cos(a)))
    return pts


stations = set()
for k in range(5):
    t = math.radians(90.0 * k / 4)
    for sg in (-1, 1):
        stations.add(sg * (HX - RP + RP * math.sin(t)))
for x in (XR, HX - 0.4, HX - 0.2, XST, XST - 0.15, XST - 0.3, XST - 0.45, XST - 0.6):
    stations.update((round(x, 4), round(-x, 4)))
for x in (XRL, XRR):
    stations.update((x - 0.01, x + 0.01))
stations = sorted(stations)
rings = [(x, profile(x)) for x in stations]
STRIP = range(4 + NC, 4 + NC + 2)


def colour(k, i):
    if i in STRIP and strip(stations[k]) > 0.5 and strip(stations[k + 1]) > 0.5:
        return BAND
    return BODY


S.slab(m, -HX + 0.8, ZB + 0.8, HX - 0.8, ZLF - 0.6, 0.6, 0.6, [(0.0, 0, 0, 0), (YP, 0, 0, 0)], PLINTH)
S.loft_x(m, rings, colour)

# ---------------------------------------------------------------- the CD lid
LX, LZ0, LZ1, LR = 8.0, -5.6, 8.35, 3.6
lid = S.rrect(-LX, LZ0, LX, LZ1, LR, LR, 5)
S.top(m, S.rrect(-LX - 0.18, LZ0 - 0.18, LX + 0.18, LZ1 + 0.12, LR + 0.18, LR + 0.18, 5), YT, SEAM, lift=0.01)
with m.part('lid'):
    m.prism(lid, YT, YT + 0.12, LID, bottom=False, side=SEAM)
    # the crease across the lid, bowed back in the middle
    us = [-1 + 2 * i / 10 for i in range(11)]
    mid = [(6.3 * u, 0.3 + 1.5 * u * u + 0.8 * u, 0.09 + 0.07 * (u + 1)) for u in us]
    S.top(m, [(x, z - w) for x, z, w in mid] + [(x, z + w) for x, z, w in reversed(mid)], YT + 0.12, SEAM)

# ---------------------------------------------------------------- cartridge slot behind the lid
S.top(m, S.rrect(-5.5, -9.9, 5.5, -7.6, 0.3, 0.3, 2), YT, SEAM, lift=0.01)
m.prism(S.rrect(-5.3, -9.7, 5.3, -7.8, 0.25, 0.25, 2), YT, YT + 0.15, BAND, bottom=False, side=SEAM)
S.top(m, S.rect(-4.6, -9.15, 4.6, -8.45), YT + 0.15, HOLE)

# ---------------------------------------------------------------- the oval buttons on the strip
v = (0.0, 0.12, -2.15)
vl = math.hypot(v[1], v[2])
v = (0.0, v[1] / vl, v[2] / vl)
for bx, w, h in ((-7.8, 1.8, 1.1), (-0.8, 3.0, 1.35), (6.0, 1.5, 0.9)):
    bz = 10.2
    by = YS + 0.12 * (ZF - RF - bz) / 2.15
    S.plate(m, (bx, by, bz), (1.0, 0.0, 0.0), v, S.oval(0, 0, w, h, 5), 0.22, BUTTON)

# ---------------------------------------------------------------- the grooves where the side bevels start
for sg in (-1, 1):
    S.top(m, S.rect(sg * XR - 0.06, ZB + RB, sg * XR + 0.06, ZF - RR), YT, SEAM, lift=0.01)

# ---------------------------------------------------------------- vents high on the right side
for k in range(6):
    z = 3.0 - 1.88 * k
    S.side(m, S.rect(z - 0.4, 6.3, z + 0.4, 7.0), HX, HOLE)

# ---------------------------------------------------------------- the seam between the upper and lower case
for sg in (-1, 1):
    S.side(m, S.rect(ZB + RP, 2.55, ZF - RP, 2.68), sg * HX, SEAM)
seam = [(XRR + (HX - RP - XRR) * t, 2.1 + 0.5 * math.sqrt(t)) for t in [i / 8 for i in range(9)]]
S.front(m, [(x, y - 0.07) for x, y in seam] + [(x, y + 0.07) for x, y in reversed(seam)], ZF, SEAM)
S.front(m, S.rect(-HX + RP, 2.55, XRL, 2.68), ZF, SEAM)

# ---------------------------------------------------------------- the two controller ports under the overhang
for px in (-3.6, 0.7):
    S.front(m, S.rrect(px - 1.45, 0.75, px + 1.45, 2.05, 0.3, 0.3, 2), ZLF, SEAM)
    S.front(m, [(px - 1.2, 1.85), (px - 1.0, 0.95), (px + 1.0, 0.95), (px + 1.2, 1.85)], ZLF, HOLE, lift=0.04)
    S.front(m, S.rect(px - 0.85, 1.35, px + 0.85, 1.5), ZLF, PIN, lift=0.06)

# ---------------------------------------------------------------- back
S.back(m, S.rect(-3.5, 3.6, 5.5, 6.6), ZB, SEAM)                     # CD expansion cover
S.back(m, S.rect(-3.3, 3.8, 5.3, 6.4), ZB, BODY, lift=0.04)
S.back(m, S.rect(7.4, 3.9, 11.2, 5.9), ZB, SEAM)                     # communication port cover
S.back(m, S.rect(-6.4, 4.4, -4.2, 5.4), ZB, HOLE)                    # AV out
S.back(m, S.circle(-7.6, 4.9, 0.35, 8), ZB, PIN)                     # RF
S.back(m, S.oval(-10.4, 4.9, 1.6, 1.0, 2), ZB, HOLE)                 # AC in
