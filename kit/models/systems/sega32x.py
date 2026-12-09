# SPDX-License-Identifier: GPL-3.0-or-later
"""Sega 32X standing in the cartridge slot of a Genesis / Mega Drive model 1; low-poly.

The console is the megadrive model (28.0 x 21.2 x 7.0 cm), unchanged, so the family
matches; the photos show the 32X on a Genesis model 2, and the 32X itself is as there.
What makes it read as the 32X, the black "mushroom":
  * a wide, low, pillow-shaped cap (21.0 x 12.4 cm, 5.6 cm thick) on a flared dark neck,
    its underside 2.4 cm over the console's disc
  * its glossy hood's leading edge sweeps down in a wave to the front centre over the
    lower band, which tucks in under the cap; the top leans down to the front
  * the low raised ridge across the back of the top with its own cartridge slot (two dust
    flaps), right over the console's slot; vent slits at both ends; A/V jacks at the back
The "32X" badge on the top is left out.
The cartridge goes straight down into the top slot; the flaps are parts flap_f, flap_b.
"""
import math

from models import load, module
from model import Mat, Model

F = module('_sega_md')

SUBJECT = "Sega 32X in the cartridge slot of a Genesis / Mega Drive model 1, black"
REFS = ["user-supplied lineup photo: 32X on a Genesis model 2, white background",
        "user-supplied lineup photo: 32X on a Genesis model 2, dark background"]
VIEW = (25, 18)
FLAT = (18, 28)
FOV = 20

HOOD = Mat('shell', (46, 46, 52))        # glossy upper shell and top
SKIRT = Mat('shell2', (32, 32, 36))      # lower band of the cap
SEAM = Mat('trim', (12, 12, 14))         # the seam under the hood's lip
HOLE = Mat('hole', (6, 6, 8))            # slot cavity, vents, jack holes
FLAP = Mat('trim', (30, 30, 34))         # dust flaps
NECK = Mat('trim', (24, 24, 28))         # the neck under the cap
SILVER = Mat('metal', (160, 160, 168))   # jack rings

# the cap, in its own coordinates: x across, z front, y up from the console's disc
HX, HZ, R = 10.5, 6.2, 3.8     # half width, half depth, corner radius
ZC = -1.7                      # its slot (over the console's slot), from the cap's centre
Y_BOT = 2.4                    # underside of the cap
WALL = (1.3, 3.6)              # the upright band round the cap, above its underside
TILT = -0.09                   # dy / dz of the hood and top: lower at the front
IHX, IHZ, IR = 6.6, 1.6, 1.2   # the slot ridge
MX, MZ = 5.4, 0.7              # its slot mouth (half sizes)


def face(m, pts, col, ref):
    return F.face(m, pts, col, ref)


def ring(inset, seg=5):
    """The cap's outline pulled in by inset: (x, z) points round from the right end, the
    same structure for every inset (five extra points along the front edge)."""
    hx, hz, r = HX - inset, HZ - inset, max(0.0, R - inset)
    e = HX - R                                     # the straight part of the front edge
    pts = []
    for i, (ox, oz, a0) in enumerate(((hx - r, hz - r, 0), (-hx + r, hz - r, 90),
                                      (-hx + r, -hz + r, 180), (hx - r, -hz + r, 270))):
        for k in range(seg + 1):
            a = math.radians(a0 + 90 * k / seg)
            pts.append((ox + r * math.cos(a), oz + r * math.sin(a)))
        if i == 0:
            pts += [(e * f, hz) for f in (2 / 3, 1 / 3, 0.0, -1 / 3, -2 / 3)]
    return pts


def wave(x, z):
    """1 at the front centre, fading to 0 by |x| = 8.5 and z = 1."""
    w = math.cos(math.pi / 2 * min(1.0, abs(x) / 8.5)) ** 2
    return w * max(0.0, min(1.0, (z - 1.0) / (HZ - 1.0)))


def seam(x, z):
    """Height (above the underside) of the hood's lower edge on the upright band: high at
    the ends and the back, dipping in a wave to the front centre."""
    return WALL[1] - 0.3 - 1.5 * wave(x, z)


def lift(y, z):
    """The hood and the top lean down to the front."""
    return y + TILT * z


def mushroom(m):
    """The 32X into Model m, in its own coordinates (its slot at x = 0, z = ZC)."""
    def level(inset, h, tilt=False, dip=0.0):
        return [(x, Y_BOT + (lift(h, z) if tilt else h) - dip * wave(x, z), z) for x, z in ring(inset)]

    def bands(rings, cols, up=0.0):
        for (lo, hi), col in zip(zip(rings, rings[1:]), cols):
            n = len(lo)
            for k in range(n):
                j = (k + 1) % n
                q = [lo[k], lo[j], hi[j], hi[k]]
                face(m, q, col(k) if callable(col) else col,
                     (sum(p[0] for p in q) / 4, up, sum(p[2] for p in q) / 4))

    # underside and skirt, tapering in to the bottom
    r0, r1, r2 = level(2.2, 0.0), level(0.7, 0.65), level(0.0, WALL[0])
    m.polygon(r0, SKIRT, normal=(0, -1, 0))
    bands([r0, r1, r2], [SKIRT, SKIRT])
    # the upright band: skirt below the wave, a dark seam, the glossy hood above
    base = ring(0.0)
    ws = [(x, Y_BOT + seam(x, z) - 0.22, z) for x, z in base]
    wh = [(x, Y_BOT + seam(x, z), z) for x, z in base]
    w3 = level(0.0, WALL[1], tilt=True, dip=0.8)
    bands([r2, ws, wh, w3], [SKIRT, SEAM, HOOD])
    # the hood rounding over into the top
    r4, r5, r6 = level(0.5, WALL[1] + 0.8, True, 0.8), level(1.4, WALL[1] + 1.55, True), level(2.4, WALL[1] + 2.0, True)
    bands([w3, r4, r5, r6], [HOOD, HOOD, HOOD], up=1.0)
    y_top = Y_BOT + WALL[1] + 2.0

    # the top, and the ridge with the slot at its back
    top = [(x, z) for x, _, z in r6]
    isl = Model.rounded_rect(-IHX, ZC - IHZ, IHX, ZC + IHZ, IR, segments=3)

    def on_top(poly, col, dy=0.0):
        m.polygon([(x, lift(y_top - Y_BOT, z) + Y_BOT + dy, z) for x, z in poly], col, normal=(0, 1, -TILT))
    behind = F.clip(top, lambda p: (ZC + IHZ) - p[1])            # the top round the island
    front = F.clip(top, lambda p: p[1] - (ZC + IHZ))
    on_top(front, HOOD)
    for side in (lambda p: -IHX - p[0], lambda p: p[0] - IHX):
        on_top(F.clip(behind, side), HOOD)
    mid = F.clip(F.clip(behind, lambda p: p[0] + IHX), lambda p: IHX - p[0])
    on_top(F.clip(mid, lambda p: (ZC - IHZ) - p[1]), HOOD)
    for sx, sz in ((1, 1), (-1, 1), (-1, -1), (1, -1)):             # round the ridge's corners
        cx, cz = sx * IHX, ZC + sz * IHZ
        arc = [(x, z) for x, z in isl if abs(x - cx) < IR + 1e-6 and abs(z - cz) < IR + 1e-6]
        on_top([(cx, cz)] + arc, HOOD)
    y_it = y_top + 0.5 + TILT * ZC
    for i in range(len(isl)):                                       # island walls
        (xa, za), (xb, zb) = isl[i], isl[(i + 1) % len(isl)]
        face(m, [(xa, lift(y_top - Y_BOT, za) + Y_BOT - 0.05, za), (xb, lift(y_top - Y_BOT, zb) + Y_BOT - 0.05, zb),
                 (xb, y_it, zb), (xa, y_it, za)], HOOD, ((xa + xb) / 2, 0, (za + zb) / 2 - ZC))
    m.polygon([(x, y_it, z) for x, z in F.clip(isl, lambda p: p[1] - (ZC + MZ))], HOOD, normal=(0, 1, 0))
    m.polygon([(x, y_it, z) for x, z in F.clip(isl, lambda p: (ZC - MZ) - p[1])], HOOD, normal=(0, 1, 0))
    midi = F.clip(F.clip(isl, lambda p: p[1] - (ZC - MZ)), lambda p: (ZC + MZ) - p[1])
    m.polygon([(x, y_it, z) for x, z in F.clip(midi, lambda p: -MX - p[0])], HOOD, normal=(0, 1, 0))
    m.polygon([(x, y_it, z) for x, z in F.clip(midi, lambda p: p[0] - MX)], HOOD, normal=(0, 1, 0))
    y_floor = Y_BOT + 0.6
    cx0, cx1, cz0, cz1 = -MX, MX, ZC - MZ, ZC + MZ
    face(m, [(cx0, y_floor, cz1), (cx1, y_floor, cz1), (cx1, y_it, cz1), (cx0, y_it, cz1)], HOLE, (0, 0, -1))
    face(m, [(cx0, y_floor, cz0), (cx1, y_floor, cz0), (cx1, y_it, cz0), (cx0, y_it, cz0)], HOLE, (0, 0, 1))
    face(m, [(cx0, y_floor, cz0), (cx0, y_floor, cz1), (cx0, y_it, cz1), (cx0, y_it, cz0)], HOLE, (1, 0, 0))
    face(m, [(cx1, y_floor, cz0), (cx1, y_floor, cz1), (cx1, y_it, cz1), (cx1, y_it, cz0)], HOLE, (-1, 0, 0))
    face(m, [(cx0, y_floor, cz0), (cx1, y_floor, cz0), (cx1, y_floor, cz1), (cx0, y_floor, cz1)], HOLE, (0, 1, 0))
    fy = y_it - 0.35
    with m.part('flap_f'):
        m.box(-MX + 0.05, fy, ZC + 0.02, MX - 0.05, fy + 0.1, ZC + MZ, FLAP)
    with m.part('flap_b'):
        m.box(-MX + 0.05, fy, ZC - MZ, MX - 0.05, fy + 0.1, ZC - 0.02, FLAP)

    # vent slits on both ends of the upright band, towards the back
    for sx in (-1, 1):
        for i in range(4):
            y0 = Y_BOT + WALL[0] + 0.35 + i * 0.5
            m.polygon([(sx * (HX + 0.02), y, z) for z, y in F.rect(-1.9, y0, 0.6, y0 + 0.22)], HOLE,
                      normal=(sx, 0, 0))

    # A/V jacks on the back of the upright band
    for x in (-3.0, 3.0):
        for rad, col, dz in ((0.5, SILVER, 0.02), (0.24, HOLE, 0.04)):
            m.polygon([(x + rad * math.cos(2 * math.pi * i / 8), Y_BOT + 2.3 + rad * math.sin(2 * math.pi * i / 8),
                        -HZ - dz) for i in range(8)], col, normal=(0, 0, -1))

    # the neck under the cap, down to the console (its plug is in the slot)
    lo = [(x, -0.4, z) for x, z in Model.rounded_rect(-5.9, ZC - 1.5, 5.9, ZC + 1.5, 1.2, segments=3)]
    hi = [(x, Y_BOT + 0.05, z) for x, z in Model.rounded_rect(-6.8, ZC - 1.8, 6.8, ZC + 2.8, 1.6, segments=3)]
    bands([lo, hi], [NECK])
    return m


m = Model('sega32x')
m.merge(load('megadrive'))
x = Model('x32')
mushroom(x)
m.merge(x, Model.move(F.DCX, F.DISC_TOP, F.SZ - ZC))
