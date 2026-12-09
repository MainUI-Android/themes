# SPDX-License-Identifier: GPL-3.0-or-later
"""Shared parts of the "micros-world" home computers (apple2, coco3, dragon32, thomson,
ti99, tvc): cases built from a side profile, keyboards laid out in key units on a sloped
deck, small 2D helpers. Not a system itself."""
import math

from model import Model


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def ngon(cx, cy, r, n, a0=0.0):
    return [(cx + r * math.cos(math.radians(a0 + 360.0 * i / n)),
             cy + r * math.sin(math.radians(a0 + 360.0 * i / n))) for i in range(n)]


def case(m, prof, x0, x1, cols, sides=None):
    """A case from its side profile: prof (z, y) points (any winding), extruded across
    x0..x1. cols: one colour per profile edge (edge i runs from point i to i + 1), or one
    colour for all; sides: the colour of the two side walls (default cols[0])."""
    pts = list(prof)
    if not isinstance(cols, (list, tuple)) or not isinstance(cols[0], tuple):
        cols = [cols] * len(pts)
    area = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1]
               for i in range(len(pts)))
    side = sides or cols[0]
    m.polygon([(x1, y, z) for z, y in pts], side, normal=(1, 0, 0))
    m.polygon([(x0, y, z) for z, y in pts], side, normal=(-1, 0, 0))
    n = len(pts)
    for i in range(n):
        (za, ya), (zb, yb) = pts[i], pts[(i + 1) % n]
        # outward normal of a counter-clockwise (z, y) polygon: (dy, -dz)
        s = 1 if area >= 0 else -1
        nrm = (0, -s * (zb - za), s * (yb - ya))
        m.polygon([(x0, ya, za), (x1, ya, za), (x1, yb, zb), (x0, yb, zb)], cols[i], normal=nrm)


def slope(p, q):
    """The angle (degrees, rising toward -z) of the profile edge p -> q, both (z, y)."""
    return math.degrees(math.atan2(q[1] - p[1], p[0] - q[0]))


def along(p, q, s):
    """The point s cm along the profile edge p -> q, as (z, y)."""
    L = math.hypot(q[0] - p[0], q[1] - p[1])
    return (p[0] + (q[0] - p[0]) * s / L, p[1] + (q[1] - p[1]) * s / L)


def placed(m, build, angle=0.0, at=(0.0, 0.0)):
    """Build with build() on the local plane y = 0 (front +z), then tilt it [angle] degrees
    (its back up) and move its origin to at = (z, y). x stays as built."""
    n0 = len(m.tris)
    build()
    ids = list(range(n0, len(m.tris)))
    rx = Model.rot_x(angle)
    m.transform(ids, lambda p: (lambda r: (r[0], r[1] + at[1], r[2] + at[0]))(rx(p)))
    return ids


def keycap(m, x0, z0, x1, z1, h, inset, color, top=None):
    """A key standing on y = 0 (z0 back, z1 front): h tall, its top inset by [inset]."""
    t = [(x0 + inset, h, z1 - inset), (x1 - inset, h, z1 - inset),
         (x1 - inset, h, z0 + inset), (x0 + inset, h, z0 + inset)]
    b = [(x0, 0.0, z1), (x1, 0.0, z1), (x1, 0.0, z0), (x0, 0.0, z0)]
    m.polygon(t, top or color, normal=(0, 1, 0))
    m.polygon([b[0], b[1], t[1], t[0]], color, normal=(0, inset, h))
    m.polygon([b[2], b[3], t[3], t[2]], color, normal=(0, inset, -h))
    m.polygon([b[3], b[0], t[0], t[3]], color, normal=(-h, inset, 0))
    m.polygon([b[1], b[2], t[2], t[1]], color, normal=(h, inset, 0))


def keyboard(m, rows, pitch, x0, color, h=0.55, gap=0.36, inset=0.08, top=None):
    """Rows of keys on y = 0, the last row's front edge at z = 0, rows going back (-z).
    A row is (offset, keys) in key units from x0; a key is a width, a negative width a
    gap, or (width, colour[, depth]) for a key of its own colour (depth in rows, for a tall
    key that hangs down into the rows in front). Returns the keyboard's (width, depth) in cm."""
    n = len(rows)
    wmax = 0.0
    for r, (off, keys) in enumerate(rows):
        z0 = -(n - r) * pitch
        x = x0 + off * pitch
        for k in keys:
            col, rows_down = color, 1
            if isinstance(k, tuple):
                col = k[1]
                rows_down = k[2] if len(k) > 2 else 1
                k = k[0]
            if k < 0:
                x += -k * pitch
                continue
            keycap(m, x + gap / 2, z0 + gap / 2, x + k * pitch - gap / 2, z0 + rows_down * pitch - gap / 2,
                   h, inset, col, top=None if col is not color else top)
            x += k * pitch
        wmax = max(wmax, x - x0)
    return wmax, n * pitch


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
