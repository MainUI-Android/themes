# SPDX-License-Identifier: GPL-3.0-or-later
"""Shared parts of the early consoles (intellivision, coleco, channelf, odyssey2, videopac):
a case swept across x from its side profile (square or with rounded ends), wells sunk into a
top, wood-grain streaks, flat shapes on sloped faces, rubber feet, and the Odyssey 2 /
Videopac G7000 case both of those models are built from. Not a system itself."""
import math


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def ngon(cx, cy, r, n, rot=0.0):
    return [(cx + r * math.cos(math.radians(rot + 360.0 * i / n)),
             cy + r * math.sin(math.radians(rot + 360.0 * i / n))) for i in range(n)]


def arc(cx, cy, r, a0, a1, seg):
    """Points on a circle from a0 to a1 degrees, both ends included."""
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / seg)),
             cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / seg))) for i in range(seg + 1)]


def rounded(x0, y0, x1, y1, r, seg=3):
    """A rounded rectangle, counter-clockwise."""
    return (arc(x1 - r, y0 + r, r, 270, 360, seg)[:-1] + arc(x1 - r, y1 - r, r, 0, 90, seg)[:-1] +
            arc(x0 + r, y1 - r, r, 90, 180, seg)[:-1] + arc(x0 + r, y0 + r, r, 180, 270, seg)[:-1])


def sweep(m, prof, x0, x1, col, cols=None, skip=(), left=None, right=None):
    """A case swept across x = x0 .. x1 from its side profile prof [(z, y)] (counter-
    clockwise with z right, y up): edge i (prof[i] -> prof[i + 1]) in cols[i] or col; edges
    in [skip] are left to the caller. The end walls in left / right (False: none)."""
    cols = cols or {}
    n = len(prof)
    for i in range(n):
        if i in skip:
            continue
        (za, ya), (zb, yb) = prof[i], prof[(i + 1) % n]
        m.polygon([(x0, ya, za), (x1, ya, za), (x1, yb, zb), (x0, yb, zb)], cols.get(i, col),
                  normal=(0, -(zb - za), yb - ya))
    if right is not False:
        m.polygon([(x1, y, z) for z, y in prof], right or col, normal=(1, 0, 0))
    if left is not False:
        m.polygon([(x0, y, z) for z, y in prof], left or col, normal=(-1, 0, 0))


def loft(m, prof, x0, x1, col, r=1.0, seg=3, cols=None, left=None, right=None, ymax=None, skip=()):
    """Like sweep, with the ends rounded off by r: near each end the profile shrinks
    towards its middle (z) and its floor (y) along a quarter circle. Edge i in cols[i] or
    col; the end walls in left / right; the edges in [skip] are left out between
    x0 + r and x1 - r, for the caller to fill."""
    cols = cols or {}
    zs = [z for z, _ in prof]
    zc = (max(zs) + min(zs)) / 2
    hz = (max(zs) - min(zs)) / 2
    ym = ymax or max(y for _, y in prof)
    arc_ = [(r * (1 - math.sin(math.radians(90.0 * i / seg))), r * (1 - math.cos(math.radians(90.0 * i / seg))))
            for i in range(seg, -1, -1)]          # (distance from the end, inset), from the end inwards
    secs = [(x0 + e, d) for e, d in arc_] + [(x1 - e, d) for e, d in arc_[::-1]]
    def at(x, d, z, y):
        return (x, y * (ym - d) / ym, zc + (z - zc) * (hz - d) / hz)
    n = len(prof)
    for k in range(len(secs) - 1):
        (xa, da), (xb, db) = secs[k], secs[k + 1]
        for i in range(n):
            if i in skip and da == 0 and db == 0:
                continue
            (za, ya), (zb, yb) = prof[i], prof[(i + 1) % n]
            m.polygon([at(xa, da, za, ya), at(xb, db, za, ya), at(xb, db, zb, yb), at(xa, da, zb, yb)],
                      cols.get(i, col), normal=(0, -(zb - za), yb - ya))
    if left is not False:
        x, d = secs[0]
        m.polygon([at(x, d, z, y) for z, y in prof], left or col, normal=(-1, 0, 0))
    if right is not False:
        x, d = secs[-1]
        m.polygon([at(x, d, z, y) for z, y in prof], right or col, normal=(1, 0, 0))


def top_with_holes(m, y, x0, x1, z0, z1, holes, col):
    """The flat top y from x0..x1, z0..z1 (z1 front) around rectangular holes
    [(hx0, hx1, hz0, hz1)] that do not overlap in x: cut into columns."""
    up = (0, 1, 0)
    xs = sorted(holes)
    cx = x0
    for hx0, hx1, hz0, hz1 in xs:
        if hx0 > cx:
            m.polygon([(cx, y, z0), (hx0, y, z0), (hx0, y, z1), (cx, y, z1)], col, normal=up)
        m.polygon([(hx0, y, hz1), (hx1, y, hz1), (hx1, y, z1), (hx0, y, z1)], col, normal=up)
        m.polygon([(hx0, y, z0), (hx1, y, z0), (hx1, y, hz0), (hx0, y, hz0)], col, normal=up)
        cx = hx1
    if x1 > cx:
        m.polygon([(cx, y, z0), (x1, y, z0), (x1, y, z1), (cx, y, z1)], col, normal=up)


def well(m, x0, x1, z0, z1, y0, y1, wall, floor=None):
    """An open box sunk into a top: walls facing in from y0 (floor) to y1, and the floor."""
    m.polygon([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], wall, normal=(0, 0, -1))
    m.polygon([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], wall, normal=(0, 0, 1))
    m.polygon([(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)], wall, normal=(1, 0, 0))
    m.polygon([(x1, y0, z0), (x1, y0, z1), (x1, y1, z1), (x1, y1, z0)], wall, normal=(-1, 0, 0))
    if floor is not False:
        m.polygon([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], floor or wall, normal=(0, 1, 0))


def grain(m, put, normal, x0, x1, v0, v1, streaks, cols, seg=10):
    """Wood-grain streaks over a panel x0..x1 by v0..v1: each streak (v, width, x from, x to,
    wave) a thin wavy band, tapered at its ends. put(x, v) maps a panel point to 3D just
    above the panel, which faces [normal]."""
    for k, (v, w, xa, xb, wave) in enumerate(streaks):
        xa, xb = max(x0, xa), min(x1, xb)
        top, bot = [], []
        for i in range(seg + 1):
            x = xa + (xb - xa) * i / seg
            d = wave * math.sin(2.3 * i / seg * math.pi + k * 1.7)
            t = w * (0.35 + 0.65 * math.sin(math.pi * i / seg))      # tapered ends
            c = min(v1 - 0.05, max(v0 + 0.05, v + d))
            top.append((x, min(v1, c + t / 2)))
            bot.append((x, max(v0, c - t / 2)))
        m.polygon([put(x, vv) for x, vv in bot + top[::-1]], cols[k % len(cols)], normal=normal)


def feet(m, spots, col, r=0.9, h=0.3):
    """Rubber feet at [(x, z)] under the case, then the whole model lifted onto them."""
    for fx, fz in spots:
        m.cylinder(fx, fz, r, -h, 0.0, col, segments=8, top=False)
    m.transform(list(range(len(m.tris))), lambda p: (p[0], p[1] + h, p[2]))


class Slope:
    """A frame on a straight sloped face: x across, u along it from its first end a = (z, y)
    towards b, v out of it (to the side the profile's outside is on when a -> b runs
    counter-clockwise)."""

    def __init__(self, a, b):
        self.az, self.ay = a
        dz, dy = b[0] - a[0], b[1] - a[1]
        self.length = math.hypot(dz, dy)
        self.dz, self.dy = dz / self.length, dy / self.length
        self.nz, self.ny = self.dy, -self.dz

    def p(self, x, u, v=0.0):
        return (x, self.ay + u * self.dy + v * self.ny, self.az + u * self.dz + v * self.nz)

    def normal(self):
        return (0, self.ny, self.nz)

    def poly(self, m, pts, col, n=None):
        """A polygon of (x, u, v) points facing out of the slope, or along local n."""
        if n is None:
            nn = self.normal()
        else:
            nn = (n[0], n[1] * self.dy + n[2] * self.ny, n[1] * self.dz + n[2] * self.nz)
        return m.polygon([self.p(*q) for q in pts], col, normal=nn)

    def decal(self, m, pts_xu, col, lift=0.03):
        return self.poly(m, [(x, u, lift) for x, u in pts_xu], col)

    def disc(self, m, cx, cu, r, v0, v1, col, n=12, side=None):
        """A short cylinder standing on the slope (no bottom)."""
        pts = ngon(cx, cu, r, n)
        self.poly(m, [(x, u, v1) for x, u in pts], col)
        for i in range(n):
            (xa, ua), (xb, ub) = pts[i], pts[(i + 1) % n]
            a = math.radians(360.0 * (i + 0.5) / n)
            self.poly(m, [(xa, ua, v0), (xb, ub, v0), (xb, ub, v1), (xa, ua, v1)], side or col,
                      (math.cos(a), math.sin(a), 0))

    def block(self, m, x0, x1, u0, u1, v0, v1, col, top=None):
        """A box standing on the slope (no bottom)."""
        self.poly(m, [(x0, u0, v1), (x1, u0, v1), (x1, u1, v1), (x0, u1, v1)], top or col)
        self.poly(m, [(x0, u0, v0), (x1, u0, v0), (x1, u0, v1), (x0, u0, v1)], col, (0, -1, 0))
        self.poly(m, [(x0, u1, v0), (x1, u1, v0), (x1, u1, v1), (x0, u1, v1)], col, (0, 1, 0))
        self.poly(m, [(x0, u0, v0), (x0, u1, v0), (x0, u1, v1), (x0, u0, v1)], col, (-1, 0, 0))
        self.poly(m, [(x1, u0, v0), (x1, u1, v0), (x1, u1, v1), (x1, u0, v1)], col, (1, 0, 0))


# ---------------------------------------------------------------- Odyssey 2 / Videopac G7000
# The case both share, about 42 x 9 x 34 cm: a black base under the silver top shell, whose
# deck slopes up from the low front lip to the hood across the back. The flat membrane
# keyboard sits in the deck right of centre (a wide plain margin on its left); the hood's
# sloping front carries the black plate with the cartridge slot.
OHX, OHZ = 21.0, 17.0
OYB = 1.4                          # top of the black base at the front
OYF = 3.2                          # front lip of the deck
ODK = ((OHZ - 1.0, OYF + 0.3), (-4.0, 6.2))   # the deck slope: front, back (z, y)
OYH, OZH = 9.4, -12.6               # hood top, where its sloping front meets it
O_PROF = [(-OHZ, 0.0), (OHZ, 0.0), (OHZ, OYF - 0.4), (OHZ - 0.4, OYF), ODK[0], ODK[1], (OZH, OYH),
          (-OHZ + 0.8, OYH), (-OHZ, OYH - 0.8)]
O_DECK, O_HOOD = 4, 5
OKX0, OKX1 = -9.8, 18.6            # the keyboard across the deck


def odyssey_case(m, case, base, plate, key, frame, hole, power, foot, style):
    """The Odyssey 2 / G7000 case in its colours: case = the silver top shell, base = the
    black base and sides, plate = the keyboard membrane and the hood plate, key = keys,
    frame = the keyboard's bevel, power = the power button. style 'odyssey2' draws the
    hood plate's striped graphics and the logo's place on the hood's left; 'videopac' the
    plain plate with the logo's place at its left end."""
    r = 1.6
    loft(m, O_PROF, -OHX, OHX, case, r=r, seg=3, cols={0: base, 1: base}, left=base, right=base)
    # black sides under the silver top's edge
    for x, nx in ((OHX + 0.01, 1), (-OHX - 0.01, -1)):
        pts = [(OHZ - r, 0.0), (-OHZ + r, 0.0), (-OHZ + r, OYH - 1.6), (OZH, OYH - 1.6),
               (ODK[1][0], ODK[1][1] - 1.6), (ODK[0][0] - 0.4, ODK[0][1] - 1.6), (OHZ - r, OYF - 1.6)]
        m.polygon([(x, y, z) for z, y in pts], base, normal=(nx, 0, 0))
    m.decal_xy([(x, y) for x, y in rect(-OHX + r, 0.0, OHX - r, OYB)], OHZ, base)

    # keyboard: black membrane in a bevelled frame, 2 rows of 10, then 3 rows and the space bar
    deck = Slope(*ODK)
    L = deck.length
    u0, u1 = 0.9, L - 1.2
    deck.decal(m, rect(OKX0 - 0.5, u0 - 0.5, OKX1 + 0.5, u1 + 0.5), frame, lift=0.02)
    deck.decal(m, rect(OKX0, u0, OKX1, u1), plate, lift=0.04)
    kw = (OKX1 - OKX0 - 1.2) / 10.6
    ks = kw * 0.66
    rows = [(10, 0.0, 9.3), (10, 0.2, 7.9), (10, 0.0, 5.9), (10, 0.45, 4.5), (9, 0.9, 3.1)]
    for n, off, uu in rows:
        u = u0 + uu * (u1 - u0) / 10.6
        for c in range(n):
            x = OKX0 + 0.6 + (c + off) * kw
            deck.block(m, x, x + ks, u, u + 0.75, 0.04, 0.2, key)
    # RESET, the red key at the end of the Q row
    u = u0 + 5.9 * (u1 - u0) / 10.6
    x = OKX0 + 0.6 + 10.0 * kw
    deck.block(m, x, x + ks * 1.2, u, u + 0.75, 0.04, 0.2, power)
    # the space bar and the striped pieces either side of it
    u = u0 + 1.6 * (u1 - u0) / 10.6
    deck.block(m, OKX0 + 3.2 * kw, OKX0 + 6.4 * kw, u, u + 0.7, 0.04, 0.2, key)
    for xa, xb in ((OKX0 + 0.6, OKX0 + 3.0 * kw), (OKX0 + 6.6 * kw, OKX1 - 0.6)):
        for k in range(int((xb - xa) / 0.5)):
            deck.decal(m, rect(xa + k * 0.5, u + 0.1, xa + k * 0.5 + 0.22, u + 0.6), frame, lift=0.06)

    # the hood: its black plate with the cartridge slot
    hood = Slope(ODK[1], (OZH, OYH))
    H = hood.length
    px0, px1 = -9.6, OHX - 1.6
    hood.decal(m, rect(px0, 1.0, px1, H - 1.0), frame, lift=0.02)
    hood.decal(m, rect(px0 + 0.25, 1.25, px1 - 0.25, H - 1.25), plate, lift=0.04)
    sx0, sx1 = -3.4, 5.6
    hood.decal(m, rect(sx0, 1.9, sx1, H - 1.9), hole, lift=0.06)
    hood.block(m, 12.9, 14.5, 1.7, 3.3, 0.0, 0.5, power)
    if style == 'odyssey2':
        for xa, xb in ((px0 + 1.6, sx0 - 0.4), (sx1 + 0.4, 8.6), (11.0, 12.5), (14.9, 16.6)):
            for k in range(int((xb - xa) / 0.32)):
                hood.decal(m, rect(xa + k * 0.32, 1.7, xa + k * 0.32 + 0.12, H - 1.7), case, lift=0.06)
        m.decal_xz(rect(-17.6, OZH - 2.4, -12.6, OZH - 0.6), OYH, frame)      # the logo's place
    else:
        hood.decal(m, rect(px0 + 0.9, 1.4, px0 + 5.4, H - 1.4), case, lift=0.06)

    feet(m, [(x, z) for x in (-18.0, 18.0) for z in (-14.0, 14.0)], foot)
