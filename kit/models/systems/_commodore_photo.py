# SPDX-License-Identifier: GPL-3.0-or-later
"""The Commodore breadbin (VIC-20 1981, C64 1982, C16 1984): one case, 40.4 x 21.6 cm and
7.5 cm high on its feet, in three colours, fitted to the owner's photos of the three.

Side profile: a vertical front face rounding into the top, the top one slope rising to
the back, a big round back edge down to the short back face that carries the ports. The
ends are rounded in plan and where they meet the top. The keyboard opening hugs the keys:
four full rows of 16 key units, a notch at the front for the space bar (the case comes up
to the bottom row left and right of it) and the function keys in an opening of their own
at the right. The key caps stand a centimetre out of it. The right end has one long
opening low down with the joystick ports, the power switch and the power socket in it.
"""
import math

HX, HZ = 20.2, 10.8      # half width, half depth
FOOT = 0.35              # rubber feet; the case starts above them
HF = 2.9                 # top of the straight front face
RF = 1.4                 # front edge radius
RB = 4.0                 # back edge radius
TOP = 7.5                # height at the top of the back curve
R_END = 1.3              # the rounded ends (no more than RF)
PITCH = 1.9              # key pitch
GAP = 0.2                # gap between two key bases
WELL = 0.9               # keyboard base below the top surface
KEY_TOP = 1.0            # key tops above the top surface
MARGIN = 0.25            # opening around the keys


def _arc(cz, cy, r, a0, a1, n):
    return [(cz + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def profile():
    """The side profile, counter-clockwise in (z, y), the index of its sloped top edge and
    the slope angle (degrees), found so that the back curve tops out at TOP."""
    def build(tilt):
        th = math.radians(tilt)
        cf = (HZ - RF, HF)
        s0 = (cf[0] + RF * math.sin(th), cf[1] + RF * math.cos(th))
        zb = -HZ + RB
        t = (s0[0] - zb - RB * math.sin(th)) / math.cos(th)
        yb = s0[1] + t * math.sin(th) - RB * math.cos(th)
        return cf, (zb, yb)

    lo, hi = 0.0, 30.0
    for _ in range(60):
        tilt = (lo + hi) / 2
        if build(tilt)[1][1] + RB < TOP:
            lo = tilt
        else:
            hi = tilt
    cf, cb = build(tilt)
    front = _arc(cf[0], cf[1], RF, 0, 90 - tilt, 4)
    back = _arc(cb[0], cb[1], RB, 90 - tilt, 180, 10)
    prof = [(-HZ, FOOT), (HZ, FOOT)] + front + back
    return prof, 2 + len(front) - 1, tilt


class Slope:
    """A frame on the sloped top: x across, u back along the slope from its front end a
    = (z, y), v out of it."""

    def __init__(self, a, b):
        self.az, self.ay = a
        dz, dy = b[0] - a[0], b[1] - a[1]
        self.length = math.hypot(dz, dy)
        self.dz, self.dy = dz / self.length, dy / self.length
        self.nz, self.ny = self.dy, -self.dz

    def p(self, x, u, v):
        return (x, self.ay + u * self.dy + v * self.ny, self.az + u * self.dz + v * self.nz)

    def vec(self, x, u, v):
        return (x, u * self.dy + v * self.ny, u * self.dz + v * self.nz)

    def poly(self, m, pts, col, n=(0, 0, 1)):
        return m.polygon([self.p(*q) for q in pts], col, normal=self.vec(*n))

    def rect(self, m, x0, x1, u0, u1, v, col):
        return self.poly(m, [(x0, u0, v), (x1, u0, v), (x1, u1, v), (x0, u1, v)], col)


def _inset(prof, d):
    """[prof] moved in by d, except along the floor."""
    n = len(prof)
    out = []
    for i in range(n):
        p0, p1, p2 = prof[i - 1], prof[i], prof[(i + 1) % n]
        dists, norms = [], []
        for a, b in ((p0, p1), (p1, p2)):
            ez, ey = b[0] - a[0], b[1] - a[1]
            ln = math.hypot(ez, ey)
            norms.append((-ey / ln, ez / ln))
            dists.append(0.0 if abs(a[1] - FOOT) < 1e-6 and abs(b[1] - FOOT) < 1e-6 else d)
        (n1z, n1y), (n2z, n2y) = norms
        det = n1z * n2y - n1y * n2z
        if abs(det) < 1e-6:
            out.append((p1[0] + n1z * dists[0], p1[1] + n1y * dists[0]))
        else:
            dz = (dists[0] * n2y - n1y * dists[1]) / det
            dy = (n1z * dists[1] - dists[0] * n2z) / det
            out.append((p1[0] + dz, p1[1] + dy))
    return out


def _floor(prof, i):
    return abs(prof[i][1] - FOOT) < 1e-6 and abs(prof[(i + 1) % len(prof)][1] - FOOT) < 1e-6


def case(m, prof, k, col, xs, us, steps=3):
    """The case swept across x from its profile, the ends rounded with R_END; edge k (the
    slope) is left to the caller, cut at the fractions [us] along it, every strip cut at
    the x in [xs] so that the pieces meet vertex to vertex."""
    n = len(prof)
    xi = HX - R_END

    def ts(i):
        return [0.0] + (list(us) if i == k else []) + [1.0]

    def at(p, i, t):
        (za, ya), (zb, yb) = p[i], p[(i + 1) % n]
        return (za + (zb - za) * t, ya + (yb - ya) * t)

    xb = [-xi] + list(xs) + [xi]
    for i in range(n):
        if i == k:
            continue
        (za, ya), (zb, yb) = prof[i], prof[(i + 1) % n]
        for x0, x1 in zip(xb, xb[1:]):
            m.polygon([(x0, ya, za), (x1, ya, za), (x1, yb, zb), (x0, yb, zb)], col, normal=(0, -(zb - za), yb - ya))
    rings = [(xi + R_END * math.sin(math.pi / 2 * j / steps), _inset(prof, R_END * (1 - math.cos(math.pi / 2 * j / steps))))
             for j in range(steps + 1)]
    for s in (1, -1):
        for j in range(steps):
            (xa, pa), (xc, pc) = rings[j], rings[j + 1]
            am = math.pi / 2 * (j + 0.5) / steps
            for i in range(n):
                if _floor(prof, i):
                    continue
                (za, ya), (zb, yb) = prof[i], prof[(i + 1) % n]
                ln = math.hypot(zb - za, yb - ya)
                nrm = (s * math.sin(am), math.cos(am) * -(zb - za) / ln, math.cos(am) * (yb - ya) / ln)
                tb = ts(i)
                for t0, t1 in zip(tb, tb[1:]):
                    a0, a1, b0, b1 = at(pa, i, t0), at(pa, i, t1), at(pc, i, t0), at(pc, i, t1)
                    m.polygon([(s * xa, a0[1], a0[0]), (s * xa, a1[1], a1[0]),
                               (s * xc, b1[1], b1[0]), (s * xc, b0[1], b0[0])], col, normal=nrm)
        for i in range(n):
            if _floor(prof, i):
                pts = [(s * x, FOOT, p[i][0]) for x, p in rings]
                pts += [(s * x, FOOT, p[(i + 1) % n][0]) for x, p in reversed(rings)]
                m.polygon(pts, col, normal=(0, -1, 0))
        cap = []
        for i in range(n):
            cap += [at(rings[-1][1], i, t) for t in ts(i)[:-1]]
        m.polygon([(s * HX, y, z) for z, y in cap], col, normal=(s, 0, 0))
    return rings[-1][1]


def top_with_wells(m, f, xs, us, wells, col, wall, floor):
    """The sloped top between x = xs[0] and xs[-1], cut into cells on the grid xs x us,
    with the keyboard openings [wells] = [(x0, x1, u0, u1)] WELL deep."""
    def inside(x, u):
        return any(w[0] < x < w[1] and w[2] < u < w[3] for w in wells)

    for u0, u1 in zip(us, us[1:]):
        for x0, x1 in zip(xs, xs[1:]):
            if inside((x0 + x1) / 2, (u0 + u1) / 2):
                f.rect(m, x0, x1, u0, u1, -WELL, floor)
            else:
                f.rect(m, x0, x1, u0, u1, 0.0, col)
    e = 1e-3
    for wx0, wx1, wu0, wu1 in wells:
        for x0, x1 in zip(xs, xs[1:]):
            if wx0 <= x0 and x1 <= wx1:
                if not inside((x0 + x1) / 2, wu0 - e):
                    f.poly(m, [(x0, wu0, -WELL), (x1, wu0, -WELL), (x1, wu0, 0), (x0, wu0, 0)], wall, (0, 1, 0))
                if not inside((x0 + x1) / 2, wu1 + e):
                    f.poly(m, [(x0, wu1, -WELL), (x1, wu1, -WELL), (x1, wu1, 0), (x0, wu1, 0)], wall, (0, -1, 0))
        for u0, u1 in zip(us, us[1:]):
            if wu0 <= u0 and u1 <= wu1:
                if not inside(wx0 - e, (u0 + u1) / 2):
                    f.poly(m, [(wx0, u0, -WELL), (wx0, u1, -WELL), (wx0, u1, 0), (wx0, u0, 0)], wall, (1, 0, 0))
                if not inside(wx1 + e, (u0 + u1) / 2):
                    f.poly(m, [(wx1, u0, -WELL), (wx1, u1, -WELL), (wx1, u1, 0), (wx1, u0, 0)], wall, (-1, 0, 0))


def keycap(m, f, x0, x1, u0, u1, col, side=0.2, front=0.18, back=0.3, top=KEY_TOP):
    """A key cap from the keyboard base up to [top], its top smaller than its base."""
    v0, v1 = -WELL, top
    t0, t1, s0, s1 = x0 + side, x1 - side, u0 + front, u1 - back
    f.rect(m, t0, t1, s0, s1, v1, col)
    f.poly(m, [(x0, u0, v0), (x1, u0, v0), (t1, s0, v1), (t0, s0, v1)], col, (0, -1, 0.4))
    f.poly(m, [(x1, u1, v0), (x0, u1, v0), (t0, s1, v1), (t1, s1, v1)], col, (0, 1, 0.4))
    f.poly(m, [(x0, u1, v0), (x0, u0, v0), (t0, s0, v1), (t0, s1, v1)], col, (-1, 0, 0.4))
    f.poly(m, [(x1, u0, v0), (x1, u1, v0), (t1, s1, v1), (t1, s0, v1)], col, (1, 0, 0.4))


def rows(spec):
    """Keys from rows of widths: [(row, x_start, [w or (w, kind)])], key units, row 0 at
    the front. Returns [(x, row, w, kind)]."""
    out = []
    for row, x, items in spec:
        for it in items:
            w, kind = it if isinstance(it, tuple) else (it, 'k')
            out.append((x, row, w, kind))
            x += w
    return out


# The 66 keys of the VIC-20 and C64 (and the C16's 66 in the same blocks): the space bar
# from 3 to 12 key units, four rows of 16 and the four wide function keys in a column of
# their own at the right. Openings in key units (x0, x1, row0, row1).
VIC_KEYS = rows([
    (0, 3.0, [9.0]),
    (1, 0.0, [1, 1.5] + [1] * 10 + [1.5, 1, 1]),
    (2, 0.0, [1, 1] + [1] * 12 + [2]),
    (3, 0.0, [1.5] + [1] * 13 + [1.5]),
    (4, 0.0, [1] * 16),
]) + [(16.75, r, 1.9, 'f') for r in (1, 2, 3, 4)]
VIC_WELLS = [(0, 16, 1, 5), (3, 12, 0, 1), (16.75, 18.65, 1, 5)]


def _path(prof, k):
    """The top from the slope's front end back over the back curve: points (z, y), their
    distance along it and the outward normal at each."""
    pts = prof[k:]
    s, ns = [0.0], []
    for a, b in zip(pts, pts[1:]):
        s.append(s[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    en = []
    for a, b in zip(pts, pts[1:]):
        ln = math.hypot(b[0] - a[0], b[1] - a[1])
        en.append(((b[1] - a[1]) / ln, -(b[0] - a[0]) / ln))
    for i in range(len(pts)):
        e = [en[j] for j in (i - 1, i) if 0 <= j < len(en)]
        nz, ny = sum(q[0] for q in e), sum(q[1] for q in e)
        ln = math.hypot(nz, ny)
        ns.append((nz / ln, ny / ln))
    return pts, s, ns


def _at(path, t):
    """(z, y), tangent (back along the top) and normal at distance t along the path."""
    pts, s, ns = path
    i = max(0, min(len(s) - 2, next((j for j in range(len(s) - 1) if t <= s[j + 1]), len(s) - 2)))
    f = (t - s[i]) / (s[i + 1] - s[i])
    (za, ya), (zb, yb) = pts[i], pts[i + 1]
    ln = s[i + 1] - s[i]
    nz = ns[i][0] + (ns[i + 1][0] - ns[i][0]) * f
    ny = ns[i][1] + (ns[i + 1][1] - ns[i][1]) * f
    nl = math.hypot(nz, ny)
    return (za + (zb - za) * f, ya + (yb - ya) * f), ((zb - za) / ln, (yb - ya) / ln), (nz / nl, ny / nl)


def strip(m, path, x0, x1, t0, t1, col, lift=0.04):
    """A flat band from x0 to x1 lying on the top between distances t0 and t1 along it,
    bending with the back curve."""
    ts = [t0] + [t for t in path[1] if t0 < t < t1] + [t1]
    ids = []
    for a, b in zip(ts, ts[1:]):
        (pa, _, na), (pb, _, nb) = _at(path, a), _at(path, b)
        qa = (pa[0] + na[0] * lift, pa[1] + na[1] * lift)
        qb = (pb[0] + nb[0] * lift, pb[1] + nb[1] * lift)
        ids += m.polygon([(x0, qa[1], qa[0]), (x1, qa[1], qa[0]), (x1, qb[1], qb[0]), (x0, qb[1], qb[0])], col,
                         normal=(0, na[1] + nb[1], na[0] + nb[0]))
    return ids


def dot(m, path, x, t, r, col, lift=0.05, n=10):
    """A round spot of radius r on the top at x, distance t along it."""
    (z, y), (tz, ty), (nz, ny) = _at(path, t)
    pts = [(x + r * math.cos(2 * math.pi * i / n), y + ty * r * math.sin(2 * math.pi * i / n) + ny * lift,
            z + tz * r * math.sin(2 * math.pi * i / n) + nz * lift) for i in range(n)]
    return m.polygon(pts, col, normal=(0, ny, nz))


def circle(cx, cy, r, n=12):
    return [(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def side_decal(m, pts_zy, col, lift=0.03):
    """A flat area on the right end wall (z, y points), facing +X."""
    return m.polygon([(HX + lift, y, z) for z, y in pts_zy], col, normal=(1, 0, 0))


def back_decal(m, pts_xy, col, lift=0.03):
    """A flat area on the back face (x, y points), facing -Z."""
    return m.polygon([(x, y, -HZ - lift) for x, y in pts_xy], col, normal=(0, 0, -1))


def _rect(cx, cy, w, h):
    return [(cx - w / 2, cy - h / 2), (cx + w / 2, cy - h / 2), (cx + w / 2, cy + h / 2), (cx - w / 2, cy + h / 2)]


def _rrect(z0, y0, z1, y1, r, n=3):
    pts = []
    for cz, cy, a0 in ((z1 - r, y1 - r, 0), (z0 + r, y1 - r, 90), (z0 + r, y0 + r, 180), (z1 - r, y0 + r, 270)):
        pts += [(cz + r * math.cos(math.radians(a0 + 90 * i / n)), cy + r * math.sin(math.radians(a0 + 90 * i / n)))
                for i in range(n + 1)]
    return pts


def _de9(z, y, w, h):
    """A D-sub shell's outline (z, y): wider at the top, facing +X."""
    return [(z - w / 2, y + h / 2), (z - w / 2 + 0.22 * h, y - h / 2), (z + w / 2 - 0.22 * h, y - h / 2), (z + w / 2, y + h / 2)]


def breadbin(m, pal, keys, wells, x0, badge, led, slot, side, back):
    """A breadbin computer.
    pal     colours by name: body, wall, floor, badge, led, port, recess (inside a
            socket), metal, switch, foot and one per key kind ('k', 'f', ...)
    keys    rows() of the keyboard; wells = the openings in key units [(x0, x1, row0, row1)];
            x0 = the left edge of key unit 0, cm
    badge   (x0, x1, t0, t1) of the name plate behind the keyboard: x in cm, t along the
            top from the end of the slope (where the back curve starts); led = (x, t)
    slot    (z0, z1, y0, y1) of the opening in the right end; the sockets sit in it
    side    [(kind, z)] on the right end: 'joy', 'switch', 'power', 'reset'
    back    [(kind, x)] on the back face: 'expansion', 'user', 'cassette', 'din', 'minidin',
            'rf', 'channel'; ('expansion', x, width) for a wider cartridge slot"""
    prof, k, tilt = profile()
    f = Slope(prof[k], prof[k + 1])
    ku0 = 1.4                       # the space bar's front edge, along the slope
    mg = MARGIN
    holes = [(x0 + a * PITCH - mg, x0 + b * PITCH + mg, ku0 + r0 * PITCH - mg, ku0 + r1 * PITCH + mg)
             for a, b, r0, r1 in wells]
    xi = HX - R_END
    xs = sorted({-xi, xi} | {w[0] for w in holes} | {w[1] for w in holes})
    us = sorted({0.0, f.length} | {w[2] for w in holes} | {w[3] for w in holes})
    case(m, prof, k, pal['body'], xs[1:-1], [u / f.length for u in us[1:-1]])
    top_with_wells(m, f, xs, us, holes, pal['body'], pal['wall'], pal['floor'])
    for x, row, w, kind in keys:
        keycap(m, f, x0 + x * PITCH + GAP / 2, x0 + (x + w) * PITCH - GAP / 2,
               ku0 + row * PITCH + GAP / 2, ku0 + (row + 1) * PITCH - GAP / 2, pal[kind])
    # name plate and power light where the top starts curving down at the back
    ub = max(w[3] for w in holes)
    path = _path(prof, k)
    L = f.length
    if badge:
        strip(m, path, badge[0], badge[1], L + badge[2], L + badge[3], pal['badge'])
    dot(m, path, led[0], L + led[1], 0.32, pal['led'])
    # rubber feet
    for sx in (-1, 1):
        for sz in (-1, 1):
            m.cylinder(sx * (HX - 2.6), sz * (HZ - 2.0), 0.75, 0.0, FOOT, pal['foot'], segments=8, top=False)
    # the right end: one long opening low down, the sockets in it
    z0, z1, y0, y1 = slot
    yc = (y0 + y1) / 2
    side_decal(m, _rrect(z0, y0, z1, y1, 0.35), pal['port'])
    for kind, z in side:
        if kind == 'joy':
            side_decal(m, _de9(z, yc, 2.9, 1.2), pal['metal'], 0.06)
            side_decal(m, _de9(z, yc, 2.2, 0.75), pal['recess'], 0.09)
        elif kind == 'switch':
            m.box(HX, yc - 0.5, z - 0.55, HX + 0.14, yc + 0.5, z + 0.55, pal['switch'], faces={'left': None})
        elif kind == 'power':
            side_decal(m, circle(z, yc, 0.8, 14), pal['metal'], 0.06)
            side_decal(m, circle(z, yc, 0.55, 12), pal['recess'], 0.09)
        elif kind == 'reset':
            m.cylinder_x(z, yc, 0.38, HX, HX + 0.2, pal['switch'], segments=10, left=False)
    # the back face
    for kind, x, *opt in back:
        if kind == 'expansion':
            w = opt[0] if opt else 7.6
            back_decal(m, _rect(x, 1.55, w, 1.3), pal['port'])
            back_decal(m, _rect(x, 1.55, w - 1.2, 0.25), pal['metal'], 0.05)
        elif kind == 'user':
            back_decal(m, _rect(x, 1.45, 6.0, 1.1), pal['port'])
            back_decal(m, _rect(x, 1.45, 5.2, 0.22), pal['metal'], 0.05)
        elif kind == 'cassette':
            back_decal(m, _rect(x, 1.45, 3.2, 1.1), pal['port'])
            back_decal(m, _rect(x, 1.45, 2.5, 0.22), pal['metal'], 0.05)
        elif kind == 'din':
            back_decal(m, circle(x, 1.75, 0.8, 14), pal['port'])
            back_decal(m, circle(x, 1.75, 0.55, 12), pal['metal'], 0.05)
        elif kind == 'minidin':
            back_decal(m, circle(x, 1.75, 0.55, 12), pal['port'])
        elif kind == 'rf':
            back_decal(m, circle(x, 1.75, 0.45, 10), pal['metal'])
            back_decal(m, circle(x, 1.75, 0.2, 8), pal['port'], 0.05)
        elif kind == 'channel':
            back_decal(m, _rect(x, 1.75, 0.9, 0.5), pal['port'])
    return f, holes, ub
