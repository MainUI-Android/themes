# SPDX-License-Identifier: GPL-3.0-or-later
"""Shared parts of the Atari models (atari800, atarist, atarixegs, atari5200, atarijaguar):
a case swept across x from its side profile, frames on sloped tops, key caps laid out in
rows, joystick ports and flat areas on the walls."""
import math

KEY_PITCH = 1.9       # cm from one key to the next (a typewriter keyboard)
KEY_GAP = 0.2         # gap between two key bases


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def arc(cx, cy, r, a0, a1, seg):
    """Points on a circle from a0 to a1 degrees, both ends included."""
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / seg)),
             cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / seg))) for i in range(seg + 1)]


def ngon(cx, cy, r, n, rot=0.0):
    return [(cx + r * math.cos(math.radians(rot + 360.0 * i / n)),
             cy + r * math.sin(math.radians(rot + 360.0 * i / n))) for i in range(n)]


def ccw_zy(prof):
    """[prof] ((z, y) points, z to the front) counter-clockwise with z right, y up."""
    s = sum(prof[i][0] * prof[(i + 1) % len(prof)][1] - prof[(i + 1) % len(prof)][0] * prof[i][1]
            for i in range(len(prof)))
    return list(prof) if s > 0 else list(reversed(prof))


def inset(prof, d):
    """[prof] (a counter-clockwise (z, y) outline) moved in by d, but not off the floor."""
    n = len(prof)
    out = []
    for i in range(n):
        p0, p1, p2 = prof[i - 1], prof[i], prof[(i + 1) % n]
        dists, norms = [], []
        for a, b in ((p0, p1), (p1, p2)):
            ez, ey = b[0] - a[0], b[1] - a[1]
            ln = math.hypot(ez, ey)
            norms.append((-ey / ln, ez / ln))                  # inward (left of the edge)
            dists.append(0.0 if abs(a[1]) < 1e-6 and abs(b[1]) < 1e-6 else d)
        (n1z, n1y), (n2z, n2y) = norms
        det = n1z * n2y - n1y * n2z
        if abs(det) < 1e-6:
            out.append((p1[0] + n1z * dists[0], p1[1] + n1y * dists[0]))
        else:
            dz = (dists[0] * n2y - n1y * dists[1]) / det
            dy = (n1z * dists[1] - dists[0] * n2z) / det
            out.append((p1[0] + dz, p1[1] + dy))
    return out


def sweep(m, prof, hx, col, cols=None, skip=(), r=0.0, steps=2, end_col=None):
    """A case swept across x = -hx .. hx from its side profile prof [(z, y)], counter-
    clockwise (z right, y up), its two ends rounded with radius r in [steps] facets.
    cols[i] colours edge i (prof[i] -> prof[i + 1]); the flat part of the edges in [skip]
    (x = -(hx - r) .. hx - r) is left to the caller. Returns the end walls' outline."""
    cols = cols or {}
    n = len(prof)
    xi = hx - r
    for i in range(n):
        if i in skip:
            continue
        (za, ya), (zb, yb) = prof[i], prof[(i + 1) % n]
        m.polygon([(-xi, ya, za), (xi, ya, za), (xi, yb, zb), (-xi, yb, zb)], cols.get(i, col),
                  normal=(0, -(zb - za), yb - ya))
    if r <= 0:
        rings = [(hx, list(prof))]
        steps = 0
    else:
        rings = [(xi + r * math.sin(math.pi / 2 * j / steps), inset(prof, r * (1 - math.cos(math.pi / 2 * j / steps))))
                 for j in range(steps + 1)]
    for s in (1, -1):
        for j in range(steps):
            (xa, pa), (xb, pb) = rings[j], rings[j + 1]
            am = math.pi / 2 * (j + 0.5) / steps
            for i in range(n):
                (za, ya), (zb, yb) = prof[i], prof[(i + 1) % n]
                if abs(ya) < 1e-6 and abs(yb) < 1e-6:                # the floor
                    m.polygon([(s * xa, 0, pa[i][0]), (s * xa, 0, pa[(i + 1) % n][0]),
                               (s * xb, 0, pb[(i + 1) % n][0]), (s * xb, 0, pb[i][0])], cols.get(i, col),
                              normal=(0, -1, 0))
                    continue
                ln = math.hypot(zb - za, yb - ya)
                nrm = (s * math.sin(am), math.cos(am) * -(zb - za) / ln, math.cos(am) * (yb - ya) / ln)
                q = [(s * xa, pa[i][1], pa[i][0]), (s * xa, pa[(i + 1) % n][1], pa[(i + 1) % n][0]),
                     (s * xb, pb[(i + 1) % n][1], pb[(i + 1) % n][0]), (s * xb, pb[i][1], pb[i][0])]
                m.polygon(q, cols.get(i, col), normal=nrm)
        m.polygon([(s * hx, y, z) for z, y in rings[-1][1]], end_col or col, normal=(s, 0, 0))
    return rings[-1][1]


class Slope:
    """A frame on a straight sloped top: x across, u back along the slope from its front
    end a = (z, y) to its back end b, v up out of it."""

    def __init__(self, a, b):
        self.az, self.ay = a
        dz, dy = b[0] - a[0], b[1] - a[1]
        self.length = math.hypot(dz, dy)
        self.dz, self.dy = dz / self.length, dy / self.length
        self.nz, self.ny = self.dy, -self.dz          # up and forward

    def p(self, x, u, v=0.0):
        return (x, self.ay + u * self.dy + v * self.ny, self.az + u * self.dz + v * self.nz)

    def vec(self, x, u, v):
        return (x, u * self.dy + v * self.ny, u * self.dz + v * self.nz)

    def u_at(self, z):
        """u of the point of the slope at depth z."""
        return (z - self.az) / self.dz

    def poly(self, m, pts, col, n=(0, 0, 1)):
        """A flat polygon given as (x, u, v) points, facing the local direction n."""
        return m.polygon([self.p(*q) for q in pts], col, normal=self.vec(*n))

    def rect(self, m, x0, x1, u0, u1, v, col):
        return self.poly(m, [(x0, u0, v), (x1, u0, v), (x1, u1, v), (x0, u1, v)], col)

    def decal(self, m, pts_xu, col, lift=0.03):
        return self.poly(m, [(x, u, lift) for x, u in pts_xu], col)

    def block(self, m, x0, x1, u0, u1, v0, v1, col, top=None):
        """A box standing on the slope: its four walls from v0 to v1 and its top."""
        out = rect(x0, u0, x1, u1)
        for (xa, ua), (xb, ub) in zip(out, out[1:] + out[:1]):
            self.poly(m, [(xa, ua, v0), (xb, ub, v0), (xb, ub, v1), (xa, ua, v1)], col, (ub - ua, -(xb - xa), 0))
        self.poly(m, [(x, u, v1) for x, u in out], top or col)

    def well(self, m, xa, xb, ua, ub, well, col, wall, floor):
        """The slope's surface from x = xa to xb, u = ua to ub, with a rectangular well
        (wx0, wx1, wu0, wu1, depth) cut into it."""
        wx0, wx1, wu0, wu1, dep = well
        self.rect(m, xa, xb, ua, wu0, 0, col)
        self.rect(m, xa, xb, wu1, ub, 0, col)
        self.rect(m, xa, wx0, wu0, wu1, 0, col)
        self.rect(m, wx1, xb, wu0, wu1, 0, col)
        self.poly(m, [(wx0, wu0, -dep), (wx1, wu0, -dep), (wx1, wu0, 0), (wx0, wu0, 0)], wall, (0, 1, 0))
        self.poly(m, [(wx0, wu1, -dep), (wx1, wu1, -dep), (wx1, wu1, 0), (wx0, wu1, 0)], wall, (0, -1, 0))
        self.poly(m, [(wx0, wu0, -dep), (wx0, wu1, -dep), (wx0, wu1, 0), (wx0, wu0, 0)], wall, (1, 0, 0))
        self.poly(m, [(wx1, wu0, -dep), (wx1, wu1, -dep), (wx1, wu1, 0), (wx1, wu0, 0)], wall, (-1, 0, 0))
        self.rect(m, wx0, wx1, wu0, wu1, -dep, floor)


def keycap(m, f, pts, v0, v1, col, inset=0.12):
    """A key cap on the slope f: base outline pts [(x, u)] (convex, any winding) at v0, the
    top the same outline moved in by [inset] at v1 (a little more at the back, as cap
    tops lean forward)."""
    cx = sum(p[0] for p in pts) / len(pts)
    cu = sum(p[1] for p in pts) / len(pts)
    s = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1]
            for i in range(len(pts)))
    if s < 0:
        pts = list(reversed(pts))
    top = []
    for x, u in pts:
        dx, du = x - cx, u - cu
        top.append((x - math.copysign(inset, dx) if abs(dx) > 1e-9 else x,
                    u - math.copysign(inset * (1.2 if du > 0 else 0.8), du) if abs(du) > 1e-9 else u))
    f.poly(m, [(x, u, v1) for x, u in top], col)
    n = len(pts)
    for i in range(n):
        (xa, ua), (xb, ub) = pts[i], pts[(i + 1) % n]
        (ta, sa), (tb, sb) = top[i], top[(i + 1) % n]
        # outward in the slope's plane: (du, -dx) for a counter-clockwise outline
        f.poly(m, [(xa, ua, v0), (xb, ub, v0), (tb, sb, v1), (ta, sa, v1)], col, (ub - ua, -(xb - xa), 0.3))


def rows(spec):
    """Keys from rows of widths: spec = [(row, x_start, [w or (w, kind) or ('gap', w)]), ...]
    in key units; row 0 is the front row. Returns [(x, row, w, kind)]."""
    out = []
    for row, x, items in spec:
        for it in items:
            if isinstance(it, tuple) and it[0] == 'gap':
                x += it[1]
                continue
            w, kind = it if isinstance(it, tuple) else (it, 'k')
            out.append((x, row, w, kind))
            x += w
    return out


# the Atari 8-bit computers' keyboard (400/800, XL, XE, XEGS), front row first in rows()
ATARI8_KEYS = [
    (4, 0, [1] * 15),                                   # Esc 1 .. 0 < > Delete Break
    (3, 0, [1.5] + [1] * 12 + [1.5]),                    # Tab Q .. P - = Return
    (2, 0, [1.75] + [1] * 12 + [1.25]),                  # Control A .. L ; + * Caps
    (1, 0, [2.25] + [1] * 10 + [1.75, 1]),               # Shift Z .. M , . / Shift, Atari key
    (0, 3.0, [8.5]),                                     # space bar
]


def keyboard(m, f, keys, x0, u0, v0, v1, colors, pitch=KEY_PITCH, gap=KEY_GAP, inset=0.12, depth=1.0):
    """Key caps keys [(x, row, w, kind)] (key units, row 0 at the front) with their
    front-left corner at x0, u0 of the slope f, standing from v0 up to v1; [depth] (key
    units) is each row's key depth."""
    for x, row, w, kind in keys:
        xa, xb = x0 + x * pitch + gap / 2, x0 + (x + w) * pitch - gap / 2
        ua, ub = u0 + row * pitch + gap / 2, u0 + (row + depth) * pitch - gap / 2
        keycap(m, f, [(xa, ua), (xb, ua), (xb, ub), (xa, ub)], v0, v1, colors[kind], inset)


def de9(cx, cy, w=3.0, h=1.15):
    """A D-sub joystick port seen from the front: a trapezoid, wide side up."""
    k = h * 0.28
    return [(cx - w / 2, cy + h / 2), (cx - w / 2 + k, cy - h / 2), (cx + w / 2 - k, cy - h / 2),
            (cx + w / 2, cy + h / 2)]


def front_decal(m, z, pts_xy, col, lift=0.03):
    """A flat area on a front wall at z (x, y points), facing +Z."""
    return m.polygon([(x, y, z + lift) for x, y in pts_xy], col, normal=(0, 0, 1))


def back_decal(m, z, pts_xy, col, lift=0.03):
    """A flat area on a back wall at z (x, y points), facing -Z."""
    return m.polygon([(x, y, z - lift) for x, y in pts_xy], col, normal=(0, 0, -1))


def side_decal(m, x, pts_zy, col, lift=0.03):
    """A flat area on a side wall at x (z, y points), facing out."""
    s = 1 if x > 0 else -1
    return m.polygon([(x + s * lift, y, z) for z, y in pts_zy], col, normal=(s, 0, 0))
