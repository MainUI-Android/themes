# SPDX-License-Identifier: GPL-3.0-or-later
"""Shared parts of the 1990s consoles (3do, cdimono1, xbox, wonderswan, wonderswancolor):
outlines, a body lofted through horizontal sections, a case swept across x from its side
profile, ribbed outlines and a frame on any flat face to put parts on. Not a system itself."""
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
    return (arc(x1 - r, y0 + r, r, 270, 360, seg)[:-1] + arc(x1 - r, y1 - r, r, 0, 90, seg)[:-1] +
            arc(x0 + r, y1 - r, r, 90, 180, seg)[:-1] + arc(x0 + r, y0 + r, r, 180, 270, seg)[:-1])


def area2(p):
    return sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p)))


def resample(path, step):
    """Points every [step] along an open polyline (ends included)."""
    seg = [math.hypot(path[i + 1][0] - path[i][0], path[i + 1][1] - path[i][1]) for i in range(len(path) - 1)]
    total = sum(seg)
    n = max(1, int(round(total / step)))
    out, i, acc = [], 0, 0.0
    for k in range(n + 1):
        d = total * k / n
        while i < len(seg) - 1 and acc + seg[i] < d:
            acc += seg[i]
            i += 1
        t = 0.0 if seg[i] == 0 else min(1.0, (d - acc) / seg[i])
        (x0, y0), (x1, y1) = path[i], path[i + 1]
        out.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t))
    return out


def ribbed(path, pitch, depth, normal):
    """An open path with ribs: points every pitch / 2, every other one pushed [depth]
    inwards along -normal(point)."""
    pts = resample(path, pitch / 2.0)
    out = []
    for k, (x, y) in enumerate(pts):
        if k % 2:
            nx, ny = normal((x, y))
            out.append((x - nx * depth, y - ny * depth))
        else:
            out.append((x, y))
    return out


def sweep(m, prof, x0, x1, col, cols=None, skip=(), left=None, right=None):
    """A case swept across x = x0 .. x1 from its side profile prof [(z, y)] (counter-
    clockwise with z right, y up): edge i (prof[i] -> prof[i + 1]) in cols[i] or col; edges
    in [skip] are left out. The end walls in left / right (False: none)."""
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


def loft(m, sections, col, cols=None, top=True, bottom=True, top_col=None):
    """A body through horizontal cross-sections [(y, [(x, z), ...])], bottom up, each with
    the same number of points in the same order: band i in cols[i]."""
    cols = cols or {}
    secs = []
    for y, pts in sections:
        if area2([(x, -z) for x, z in pts]) < 0:
            pts = pts[::-1]
        secs.append((y, pts))
    out = []
    for i in range(len(secs) - 1):
        (ya, pa), (yb, pb) = secs[i], secs[i + 1]
        n = len(pa)
        for k in range(n):
            a0, a1, b0, b1 = pa[k], pa[(k + 1) % n], pb[k], pb[(k + 1) % n]
            out += m.polygon([(a0[0], ya, a0[1]), (a1[0], ya, a1[1]), (b1[0], yb, b1[1]), (b0[0], yb, b0[1])],
                             cols.get(i, col), normal=_side_normal(a0, a1, b0, b1, ya, yb))
    if top:
        y, pts = secs[-1]
        out += m.polygon([(x, y, z) for x, z in pts], top_col or col, normal=(0, 1, 0))
    if bottom:
        y, pts = secs[0]
        out += m.polygon([(x, y, z) for x, z in pts], col, normal=(0, -1, 0))
    return out


def _side_normal(a0, a1, b0, b1, ya, yb):
    """Outward normal of a loft band quad (CCW sections seen from above)."""
    ex, ez = (a1[0] - a0[0] + b1[0] - b0[0]) / 2, (a1[1] - a0[1] + b1[1] - b0[1]) / 2
    ux, uy, uz = (b0[0] + b1[0] - a0[0] - a1[0]) / 2, yb - ya, (b0[1] + b1[1] - a0[1] - a1[1]) / 2
    # e x u, with e along the band and u up the band
    return (-ez * uy, ez * ux - ex * uz, ex * uy)


def _unit(v):
    n = math.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2])
    return (v[0] / n, v[1] / n, v[2] / n)


class Frame:
    """A flat face to put parts on: point o, axes u (across) and v (along) in the face, n out
    of it. Local points are (a, b, c) = o + a u + b v + c n."""

    def __init__(self, o, u, v, n):
        self.o, self.u, self.v, self.n = o, _unit(u), _unit(v), _unit(n)

    def p(self, a, b, c=0.0):
        o, u, v, n = self.o, self.u, self.v, self.n
        return (o[0] + a * u[0] + b * v[0] + c * n[0], o[1] + a * u[1] + b * v[1] + c * n[1],
                o[2] + a * u[2] + b * v[2] + c * n[2])

    def vec(self, a, b, c):
        u, v, n = self.u, self.v, self.n
        return (a * u[0] + b * v[0] + c * n[0], a * u[1] + b * v[1] + c * n[1], a * u[2] + b * v[2] + c * n[2])

    def poly(self, m, pts, col, n=None):
        return m.polygon([self.p(*q) for q in pts], col, normal=self.vec(*(n or (0, 0, 1))))

    def decal(self, m, pts, col, lift=0.03):
        return self.poly(m, [(a, b, lift) for a, b in pts], col)

    def prism(self, m, pts, c0, c1, col, top=None, side=None):
        """The outline pts [(a, b)] raised from c0 to c1 off the face (c1 < c0: sunk)."""
        if area2(pts) < 0:
            pts = pts[::-1]
        out = self.poly(m, [(a, b, c1) for a, b in pts], top or col)
        s = 1 if c1 >= c0 else -1
        for i in range(len(pts)):
            (aa, ba), (ab, bb) = pts[i], pts[(i + 1) % len(pts)]
            out += self.poly(m, [(aa, ba, c0), (ab, bb, c0), (ab, bb, c1), (aa, ba, c1)], side or col,
                             n=(s * (bb - ba), -s * (ab - aa), 0))
        return out

    def box(self, m, a0, b0, a1, b1, c0, c1, col, top=None, side=None):
        return self.prism(m, rect(a0, b0, a1, b1), c0, c1, col, top, side)

    def disc(self, m, ca, cb, r, c0, c1, col, n=12, top=None, side=None, rot=0.0):
        return self.prism(m, ngon(ca, cb, r, n, rot), c0, c1, col, top, side)


def FRONT(z):
    """The face looking at +Z at depth z: a = x, b = y."""
    return Frame((0, 0, z), (1, 0, 0), (0, 1, 0), (0, 0, 1))


def TOP(y):
    """The face looking up at height y: a = x, b = -z (b grows towards the back)."""
    return Frame((0, y, 0), (1, 0, 0), (0, 0, -1), (0, 1, 0))


def SIDE(x):
    """A side wall at x looking out (+X for x > 0): a = z towards the back for x > 0, b = y."""
    s = 1 if x > 0 else -1
    return Frame((x, 0, 0), (0, 0, -s), (0, 1, 0), (s, 0, 0))
