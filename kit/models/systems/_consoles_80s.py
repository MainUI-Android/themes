# SPDX-License-Identifier: GPL-3.0-or-later
"""Shared parts of the 1980s consoles (vectrex, astrocde, advision, scv, gx4000): outlines,
a case swept across x from its side profile, a frame on any flat face to put parts on
(decals, blocks, discs, turned shapes such as joystick knobs) and thin vector strokes.
Not a system itself."""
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
    r = min(r, (x1 - x0) / 2, (y1 - y0) / 2)
    return (arc(x1 - r, y0 + r, r, 270, 360, seg) + arc(x1 - r, y1 - r, r, 0, 90, seg) +
            arc(x0 + r, y1 - r, r, 90, 180, seg) + arc(x0 + r, y0 + r, r, 180, 270, seg))


def _area2(p):
    return sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p)))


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


def _unit(v):
    n = math.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2])
    return (v[0] / n, v[1] / n, v[2] / n)


class Frame:
    """A flat face to put parts on: point o, axes u (across) and v (along) in the face, n out
    of it. Local points are (a, b, c) = o + a u + b v + c n."""

    def __init__(self, o, u, v, n):
        self.o, self.u, self.v, self.n = o, _unit(u), _unit(v), _unit(n)

    @classmethod
    def slope(cls, a, b, x=0.0):
        """The face of a side profile edge from a = (z, y) to b (counter-clockwise, z right,
        y up): u = +x, v along the edge from a, n out of the case."""
        dz, dy = b[0] - a[0], b[1] - a[1]
        return cls((x, a[1], a[0]), (1, 0, 0), (0, dy, dz), (0, -dz, dy))

    def p(self, a, b, c=0.0):
        o, u, v, n = self.o, self.u, self.v, self.n
        return (o[0] + a * u[0] + b * v[0] + c * n[0], o[1] + a * u[1] + b * v[1] + c * n[1],
                o[2] + a * u[2] + b * v[2] + c * n[2])

    def vec(self, a, b, c):
        u, v, n = self.u, self.v, self.n
        return (a * u[0] + b * v[0] + c * n[0], a * u[1] + b * v[1] + c * n[1], a * u[2] + b * v[2] + c * n[2])

    def poly(self, m, pts, col, n=None):
        """A polygon of local (a, b, c) points facing out of the face, or along local n."""
        return m.polygon([self.p(*q) for q in pts], col, normal=self.vec(*(n or (0, 0, 1))))

    def decal(self, m, pts, col, lift=0.03):
        return self.poly(m, [(a, b, lift) for a, b in pts], col)

    def prism(self, m, pts, c0, c1, col, top=None, side=None, bottom=False):
        """The outline pts [(a, b)] raised from c0 to c1 off the face."""
        if _area2(pts) < 0:
            pts = pts[::-1]
        out = self.poly(m, [(a, b, c1) for a, b in pts], top or col)
        if bottom:
            out += self.poly(m, [(a, b, c0) for a, b in pts], col, n=(0, 0, -1))
        for i in range(len(pts)):
            (aa, ba), (ab, bb) = pts[i], pts[(i + 1) % len(pts)]
            out += self.poly(m, [(aa, ba, c0), (ab, bb, c0), (ab, bb, c1), (aa, ba, c1)], side or col,
                             n=(bb - ba, -(ab - aa), 0))
        return out

    def box(self, m, a0, b0, a1, b1, c0, c1, col, top=None, side=None):
        return self.prism(m, rect(a0, b0, a1, b1), c0, c1, col, top, side)

    def disc(self, m, ca, cb, r, c0, c1, col, n=12, top=None, side=None):
        return self.prism(m, ngon(ca, cb, r, n), c0, c1, col, top, side)

    def lathe(self, m, ca, cb, prof, col, n=12, cols=None, cap=True, base=False):
        """A turned shape standing on the face at (ca, cb): prof [(r, c)] from the bottom up,
        edge i in cols[i] or col; caps on the ends whose radius is not 0."""
        cols = cols or {}
        out = []
        ring = [(math.cos(2 * math.pi * k / n), math.sin(2 * math.pi * k / n)) for k in range(n)]
        for i in range(len(prof) - 1):
            (r0, c0), (r1, c1) = prof[i], prof[i + 1]
            for k in range(n):
                (ax, ay), (bx, by) = ring[k], ring[(k + 1) % n]
                mx, my = (ax + bx) / 2, (ay + by) / 2
                pts = [(ca + r0 * ax, cb + r0 * ay, c0), (ca + r0 * bx, cb + r0 * by, c0),
                       (ca + r1 * bx, cb + r1 * by, c1), (ca + r1 * ax, cb + r1 * ay, c1)]
                if r0 < 1e-9:
                    pts = pts[1:]
                elif r1 < 1e-9:
                    pts = pts[:3]
                out += self.poly(m, pts, cols.get(i, col), n=((c1 - c0) * mx, (c1 - c0) * my, -(r1 - r0)))
        if cap and prof[-1][0] > 1e-9:
            r, c = prof[-1]
            out += self.poly(m, [(ca + r * x, cb + r * y, c) for x, y in ring], cols.get(len(prof) - 1, col))
        if base and prof[0][0] > 1e-9:
            r, c = prof[0]
            out += self.poly(m, [(ca + r * x, cb + r * y, c) for x, y in ring], col, n=(0, 0, -1))
        return out

    def strokes(self, m, lines, w, col, lift=0.05, closed=True):
        """Thin lines along the face: each a polyline [(a, b)] (closed unless told not)."""
        out = []
        for pl in lines:
            k = len(pl) if closed else len(pl) - 1
            for i in range(k):
                (a0, b0), (a1, b1) = pl[i], pl[(i + 1) % len(pl)]
                L = math.hypot(a1 - a0, b1 - b0)
                ta, tb = (a1 - a0) / L, (b1 - b0) / L
                na, nb = -tb * w / 2, ta * w / 2
                ea, eb = ta * w / 2, tb * w / 2          # run past the ends: closed joints
                out += self.decal(m, [(a0 - ea - na, b0 - eb - nb), (a1 + ea - na, b1 + eb - nb),
                                      (a1 + ea + na, b1 + eb + nb), (a0 - ea + na, b0 - eb + nb)], col, lift)
        return out


def FRONT(z):
    """The face looking at +Z at depth z: a = x, b = y."""
    return Frame((0, 0, z), (1, 0, 0), (0, 1, 0), (0, 0, 1))


def SIDE(x):
    """A side wall at x looking out (+X for x > 0): a = z, b = y."""
    return Frame((x, 0, 0), (0, 0, 1), (0, 1, 0), (1 if x > 0 else -1, 0, 0))


def face_with_hole(fr, m, outer, hole, col):
    """A face on frame [fr]: the convex outline outer [(a, b)] with the convex hole cut out
    of it, in quads between rays from the hole's centre through every corner of both."""
    ca = sum(a for a, b in hole) / len(hole)
    cb = sum(b for a, b in hole) / len(hole)
    angs = sorted({round(math.atan2(b - cb, a - ca), 9) for a, b in list(hole) + list(outer)})
    out = []
    for i in range(len(angs)):
        a0, a1 = angs[i], angs[(i + 1) % len(angs)]
        out += fr.decal(m, [_ray(hole, ca, cb, a0), _ray(outer, ca, cb, a0), _ray(outer, ca, cb, a1),
                            _ray(hole, ca, cb, a1)], col, lift=0.0)
    return out


def _ray(poly, ca, cb, ang):
    """Where the ray from (ca, cb) at [ang] radians leaves the polygon."""
    da, db = math.cos(ang), math.sin(ang)
    best = None
    for i in range(len(poly)):
        (a0, b0), (a1, b1) = poly[i], poly[(i + 1) % len(poly)]
        ea, eb = a1 - a0, b1 - b0
        den = da * eb - db * ea
        if abs(den) < 1e-12:
            continue
        t = ((a0 - ca) * eb - (b0 - cb) * ea) / den
        s = ((a0 - ca) * db - (b0 - cb) * da) / den
        if t > 0 and -1e-9 <= s <= 1 + 1e-9 and (best is None or t < best):
            best = t
    return (ca + best * da, cb + best * db)


def loft(m, sections, col, cols=None, top=True, bottom=True):
    """A body through horizontal cross-sections [(y, [(x, z), ...])], bottom up, each with
    the same number of points in the same order (a handle, a grip): band i in cols[i]."""
    cols = cols or {}
    secs = []
    for y, pts in sections:
        if _area2([(x, -z) for x, z in pts]) < 0:
            pts = pts[::-1]
        secs.append((y, pts))
    out = []
    for i in range(len(secs) - 1):
        (ya, pa), (yb, pb) = secs[i], secs[i + 1]
        n = len(pa)
        for k in range(n):
            a0, a1, b0, b1 = pa[k], pa[(k + 1) % n], pb[k], pb[(k + 1) % n]
            dx = (a1[0] - a0[0] + b1[0] - b0[0]) / 2
            dz = (a1[1] - a0[1] + b1[1] - b0[1]) / 2
            out += m.polygon([(a0[0], ya, a0[1]), (a1[0], ya, a1[1]), (b1[0], yb, b1[1]), (b0[0], yb, b0[1])],
                             cols.get(i, col), normal=(-dz, 0, dx))
    if top:
        y, pts = secs[-1]
        out += m.polygon([(x, y, z) for x, z in pts], col, normal=(0, 1, 0))
    if bottom:
        y, pts = secs[0]
        out += m.polygon([(x, y, z) for x, z in pts], col, normal=(0, -1, 0))
    return out
