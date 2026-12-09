# SPDX-License-Identifier: GPL-3.0-or-later
"""Shared parts of the European micros and the MSX machines (thomson, tvc, msx, msx2): a
case swept from its side profile, a frame on its sloped top, key wells cut into it, key
caps in rows, the MSX keyboard layout, a round rod (cables, light pens). Not a system
itself."""
import math

from model import Model

PITCH = 1.9           # cm from one key to the next on a typewriter keyboard
GAP = 0.2             # gap between two key bases


class Slope:
    """A frame on a straight sloped top: x across, u back along the slope from its front
    end a = (z, y) to its back end b, v up out of it."""

    def __init__(self, a, b):
        self.az, self.ay = a
        dz, dy = b[0] - a[0], b[1] - a[1]
        self.length = math.hypot(dz, dy)
        self.dz, self.dy = dz / self.length, dy / self.length
        self.nz, self.ny = -self.dy, self.dz
        if self.ny < 0:
            self.nz, self.ny = -self.nz, -self.ny

    def p(self, x, u, v=0.0):
        return (x, self.ay + u * self.dy + v * self.ny, self.az + u * self.dz + v * self.nz)

    def vec(self, x, u, v):
        return (x, u * self.dy + v * self.ny, u * self.dz + v * self.nz)

    def poly(self, m, pts, col, n=(0, 0, 1)):
        """A flat polygon of (x, u, v) points facing the local direction n."""
        return m.polygon([self.p(*q) for q in pts], col, normal=self.vec(*n))

    def rect(self, m, x0, x1, u0, u1, v, col):
        return self.poly(m, [(x0, u0, v), (x1, u0, v), (x1, u1, v), (x0, u1, v)], col)

    def decal(self, m, pts, col, lift=0.02):
        """A flat area of (x, u) points lying on the slope."""
        return self.poly(m, [(x, u, lift) for x, u in pts], col)


def _edge_normal(za, ya, zb, yb, sign):
    return (0.0, -(zb - za) * sign, (yb - ya) * sign)


def _area(prof):
    return sum(prof[i][0] * prof[(i + 1) % len(prof)][1] - prof[(i + 1) % len(prof)][0] * prof[i][1]
               for i in range(len(prof))) / 2


def case(m, prof, hx, col, cols=None, skip=(), ends=None, lean=0.0):
    """The case: a side profile prof [(z, y)] swept across x from -hx to hx. cols[i]
    colours edge i (prof[i] -> prof[i + 1]); the edges in [skip] are left to the caller.
    ends: the colour of the two end walls (default col); lean: how much narrower the case
    is at its highest point than at the floor (the end walls lean in)."""
    cols = cols or {}
    sign = 1 if _area(prof) > 0 else -1
    n = len(prof)
    ytop = max(y for _, y in prof)

    def w(y):
        return hx - lean * y / ytop

    for i in range(n):
        if i in skip:
            continue
        (za, ya), (zb, yb) = prof[i], prof[(i + 1) % n]
        m.polygon([(-w(ya), ya, za), (w(ya), ya, za), (w(yb), yb, zb), (-w(yb), yb, zb)], cols.get(i, col),
                  normal=_edge_normal(za, ya, zb, yb, sign))
    for s in (1, -1):
        m.polygon([(s * w(y), y, z) for z, y in prof], ends or col, normal=(s, lean / ytop, 0))
    return w


def arc(cz, cy, r, a0, a1, n):
    """Points on a circular arc (degrees, a0 -> a1) in the (z, y) plane, both ends included."""
    return [(cz + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def fillet(p0, p1, p2, r, n=3):
    """The corner p1 between the lines p0-p1 and p1-p2 rounded with radius r: its points."""
    ax, ay = p0[0] - p1[0], p0[1] - p1[1]
    bx, by = p2[0] - p1[0], p2[1] - p1[1]
    la, lb = math.hypot(ax, ay), math.hypot(bx, by)
    ax, ay, bx, by = ax / la, ay / la, bx / lb, by / lb
    half = math.acos(max(-1.0, min(1.0, ax * bx + ay * by))) / 2
    d = r / math.tan(half)
    t0 = (p1[0] + ax * d, p1[1] + ay * d)
    t1 = (p1[0] + bx * d, p1[1] + by * d)
    hx, hy = ax + bx, ay + by
    hl = math.hypot(hx, hy)
    c = (p1[0] + hx / hl * r / math.sin(half), p1[1] + hy / hl * r / math.sin(half))
    a0 = math.atan2(t0[1] - c[1], t0[0] - c[0])
    a1 = math.atan2(t1[1] - c[1], t1[0] - c[0])
    da = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
    return [(c[0] + r * math.cos(a0 + da * i / n), c[1] + r * math.sin(a0 + da * i / n)) for i in range(n + 1)]


def rounded(pts, radii, n=3):
    """A closed outline with corner i rounded by radii.get(i) (cm)."""
    out = []
    for i, p in enumerate(pts):
        r = radii.get(i)
        if r:
            out += fillet(pts[i - 1], p, pts[(i + 1) % len(pts)], r, n)
        else:
            out.append(p)
    return out


def slope_with_wells(m, f, xa, xb, wells, col, wall, floor, depth, u0=0.0, u1=None):
    """The sloped top f from x = xa to xb (u0 .. u1 along it) with wells [depth] deep cut
    into it: wells = [(wx0, wx1, wu0, wu1)], rectangles that may touch but not overlap."""
    u1 = f.length if u1 is None else u1
    xs = sorted({xa, xb} | {w[0] for w in wells} | {w[1] for w in wells})
    us = sorted({u0, u1} | {w[2] for w in wells} | {w[3] for w in wells})

    def inside(x, u):
        return any(w[0] < x < w[1] and w[2] < u < w[3] for w in wells)

    for j in range(len(us) - 1):
        um = (us[j] + us[j + 1]) / 2
        i = 0
        while i < len(xs) - 1:
            if inside((xs[i] + xs[i + 1]) / 2, um):
                i += 1
                continue
            k = i
            while k < len(xs) - 1 and not inside((xs[k] + xs[k + 1]) / 2, um):
                k += 1
            f.rect(m, xs[i], xs[k], us[j], us[j + 1], 0, col)
            i = k
    e = 1e-3
    for wx0, wx1, wu0, wu1 in wells:
        f.rect(m, wx0, wx1, wu0, wu1, -depth, floor)
        for x0, x1 in zip(xs, xs[1:]):
            if wx0 <= x0 and x1 <= wx1:
                if not inside((x0 + x1) / 2, wu0 - e):
                    f.poly(m, [(x0, wu0, -depth), (x1, wu0, -depth), (x1, wu0, 0), (x0, wu0, 0)], wall, (0, 1, 0))
                if not inside((x0 + x1) / 2, wu1 + e):
                    f.poly(m, [(x0, wu1, -depth), (x1, wu1, -depth), (x1, wu1, 0), (x0, wu1, 0)], wall, (0, -1, 0))
        for v0, v1 in zip(us, us[1:]):
            if wu0 <= v0 and v1 <= wu1:
                if not inside(wx0 - e, (v0 + v1) / 2):
                    f.poly(m, [(wx0, v0, -depth), (wx0, v1, -depth), (wx0, v1, 0), (wx0, v0, 0)], wall, (1, 0, 0))
                if not inside(wx1 + e, (v0 + v1) / 2):
                    f.poly(m, [(wx1, v0, -depth), (wx1, v1, -depth), (wx1, v1, 0), (wx1, v0, 0)], wall, (-1, 0, 0))


def keycap(m, f, x0, x1, u0, u1, v0, v1, col, inset=0.12, r=0.0, seg=2, side=None):
    """A key cap on the slope f: base x0..x1, u0..u1 at height v0, a smaller top at v1 (its
    corners rounded by r when given); the sides in [side] (default col)."""
    t = (x0 + inset, u0 + inset * 0.8, x1 - inset, u1 - inset * 1.2)
    if r > 0:
        base = Model.rounded_rect(x0, u0, x1, u1, r, seg)
        top = Model.rounded_rect(t[0], t[1], t[2], t[3], max(0.04, r - inset * 0.5), seg)
    else:
        base = [(x0, u0), (x1, u0), (x1, u1), (x0, u1)]
        top = [(t[0], t[1]), (t[2], t[1]), (t[2], t[3]), (t[0], t[3])]
    f.poly(m, [(x, u, v1) for x, u in top], col)
    cx, cu = (x0 + x1) / 2, (u0 + u1) / 2
    n = len(base)
    for i in range(n):
        j = (i + 1) % n
        mx = (base[i][0] + base[j][0]) / 2 - cx
        mu = (base[i][1] + base[j][1]) / 2 - cu
        ln = math.hypot(mx, mu) or 1.0
        f.poly(m, [(base[i][0], base[i][1], v0), (base[j][0], base[j][1], v0),
                   (top[j][0], top[j][1], v1), (top[i][0], top[i][1], v1)], side or col,
               (mx / ln, mu / ln, 0.3))


def post(m, f, x, u, r, v0, v1, col, seg=16, top=None, side=None, r1=None):
    """A round post standing out of the slope f at (x, u) from v0 to v1, radius r (r1 at
    the top when it tapers); no bottom."""
    r1 = r if r1 is None else r1
    ring0 = [(x + r * math.cos(2 * math.pi * i / seg), u + r * math.sin(2 * math.pi * i / seg)) for i in range(seg)]
    ring1 = [(x + r1 * math.cos(2 * math.pi * i / seg), u + r1 * math.sin(2 * math.pi * i / seg)) for i in range(seg)]
    if top is not False:
        f.poly(m, [(a, b, v1) for a, b in ring1], top or col)
    if side is not False:
        for i in range(seg):
            j = (i + 1) % seg
            a = 2 * math.pi * (i + 0.5) / seg
            f.poly(m, [(ring0[i][0], ring0[i][1], v0), (ring0[j][0], ring0[j][1], v0),
                       (ring1[j][0], ring1[j][1], v1), (ring1[i][0], ring1[i][1], v1)], side or col,
                   (math.cos(a), math.sin(a), (r - r1) / max(1e-6, v1 - v0)))


def rows(spec):
    """Keys from rows of widths: spec = [(row, x_start, [w, (w, kind), (w, kind, h) or
    ('gap', w)]), ...] in key units; row 0 is the front row, a key h rows deep reaches back
    from its row. Returns [(x, row, w, h, kind)]."""
    out = []
    for row, x, items in spec:
        for it in items:
            if isinstance(it, tuple) and it[0] == 'gap':
                x += it[1]
                continue
            if not isinstance(it, tuple):
                it = (it, 'k')
            w, kind, h = (it + (1,))[:3]
            out.append((x, row, w, h, kind))
            x += w
    return out


def keyboard(m, f, keys, x0, u0, v0, v1, colors, pitch=PITCH, rpitch=None, gap=GAP, size=None,
             inset=0.12, r=0.0, seg=2, sides=None):
    """Key caps keys [(x, row, w, h, kind)] (key units, row 0 at the front) with their
    front-left corner at x0, u0 of the slope f, from v0 up to v1. rpitch: cm from one row
    to the next (default pitch); size (w, d): a 1 x 1 key's base when it is not the pitch
    less the gap; sides: {kind: colour} of the key sides."""
    rp = rpitch or pitch
    for x, row, w, h, kind in keys:
        kx0, kx1 = x0 + x * pitch, x0 + (x + w) * pitch
        ku0, ku1 = u0 + row * rp, u0 + (row + h) * rp
        if size:
            dx = (pitch - size[0]) / 2
            du = (rp - size[1]) / 2
        else:
            dx = du = gap / 2
        keycap(m, f, kx0 + dx, kx1 - dx, ku0 + du, ku1 - du, v0, v1, colors[kind], inset, r, seg,
               side=(sides or {}).get(kind))


def key_wells(rects, x0, u0, pitch=PITCH, margin=0.25, rpitch=None):
    """The well around keys placed like keyboard(): rects [(x0, x1, row0, row1)] in key
    units, the first at the front, each widened by [margin] cm; a later rect starts where
    an earlier one it overlaps ends."""
    rp = rpitch or pitch
    out = []
    for a, b, r0, r1 in rects:
        w = [x0 + a * pitch - margin, x0 + b * pitch + margin, u0 + r0 * rp - margin, u0 + r1 * rp + margin]
        for o in out:
            if w[0] < o[1] and o[0] < w[1] and w[2] < o[3]:
                w[2] = o[3]
        out.append(tuple(w))
    return out


def side_decal(m, x, pts_zy, col, lift=0.03):
    """A flat area on the side wall at x (z, y points), facing out."""
    s = 1 if x > 0 else -1
    return m.polygon([(x + s * lift, y, z) for z, y in pts_zy], col, normal=(s, 0, 0))


def back_decal(m, z, pts_xy, col, lift=0.03):
    """A flat area on the back wall at z (x, y points), facing -Z."""
    return m.polygon([(x, y, z - lift) for x, y in pts_xy], col, normal=(0, 0, -1))


def front_decal(m, z, pts_xy, col, lift=0.03):
    """A flat area on a front wall at z (x, y points), facing +Z."""
    return m.polygon([(x, y, z + lift) for x, y in pts_xy], col, normal=(0, 0, 1))


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def circle(cx, cy, r, n=12):
    return [(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def profile_edge(prof, a):
    """The index of the profile point a (z, y)."""
    return next(i for i, p in enumerate(prof) if abs(p[0] - a[0]) < 1e-6 and abs(p[1] - a[1]) < 1e-6)


def msx_keys():
    """The MSX keyboard in key units (row 0 the front): CAPS GRAPH space CODE; the SHIFT,
    CTRL and TAB rows with the tall RETURN; ESC 1 .. 0 - ^ \\ BS; F1 .. F5 (wide), SELECT
    STOP, HOME INS DEL along the back. Kinds: 'k' keys, 'm' modifiers, 'f' function keys,
    's' the space bar, 'e' the five editing keys. 15 units wide."""
    return rows([
        (0, 1.0, [(1.5, 'm'), (1.5, 'm'), (8.5, 's'), (1.5, 'm')]),
        (1, 0.0, [(2.25, 'm')] + [1] * 11 + [(1.75, 'm')]),
        (2, 0.0, [(1.75, 'm')] + [1] * 12 + [(1.25, 'm', 2)]),
        (3, 0.0, [(1.75, 'm')] + [1] * 12),
        (4, 0.0, [(1, 'm')] + [1] * 13 + [(1, 'm')]),
        (5, 0.0, [(1.6, 'f')] * 5 + [('gap', 0.4), (1.2, 'e'), (1.2, 'e'), ('gap', 0.4)] + [(1.2, 'e')] * 3),
    ])


def cross(x, row, kind='c'):
    """Four cursor keys in a cross, its left key at x, its bottom key in row [row]."""
    return [(x + 1, row + 2, 1, 1, kind), (x, row + 1, 1, 1, kind), (x + 2, row + 1, 1, 1, kind),
            (x + 1, row, 1, 1, kind)]


def rod(m, a, b, ra, rb, color, n=8, cap_a=True, cap_b=True):
    """A round rod from point a to point b, radius ra at a and rb at b (0 = a point)."""
    d = (b[0] - a[0], b[1] - a[1], b[2] - a[2])
    L = math.sqrt(d[0] ** 2 + d[1] ** 2 + d[2] ** 2)
    t = (d[0] / L, d[1] / L, d[2] / L)
    ref = (0.0, 1.0, 0.0) if abs(t[1]) < 0.9 else (1.0, 0.0, 0.0)
    u = (t[1] * ref[2] - t[2] * ref[1], t[2] * ref[0] - t[0] * ref[2], t[0] * ref[1] - t[1] * ref[0])
    lu = math.sqrt(sum(c * c for c in u))
    u = tuple(c / lu for c in u)
    v = (t[1] * u[2] - t[2] * u[1], t[2] * u[0] - t[0] * u[2], t[0] * u[1] - t[1] * u[0])

    def ring(c, r):
        return [tuple(c[k] + r * (math.cos(2 * math.pi * i / n) * u[k] + math.sin(2 * math.pi * i / n) * v[k])
                      for k in range(3)) for i in range(n)]
    A, B = ring(a, ra), ring(b, rb)
    for i in range(n):
        j = (i + 1) % n
        am = math.pi * (2 * i + 1) / n
        nrm = tuple(math.cos(am) * u[k] + math.sin(am) * v[k] for k in range(3))
        if rb > 0:
            m.polygon([A[i], A[j], B[j], B[i]], color, normal=nrm)
        else:
            m.polygon([A[i], A[j], b], color, normal=nrm)
    if cap_a and ra > 0:
        m.polygon(A, color, normal=(-t[0], -t[1], -t[2]))
    if cap_b and rb > 0:
        m.polygon(B, color, normal=t)
