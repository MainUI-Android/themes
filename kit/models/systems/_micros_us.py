# SPDX-License-Identifier: GPL-3.0-or-later
"""Shared parts of the "micros-us" home computers (apple2, coco3, dragon32, ti99): cases
lofted through cross-sections (rounded or chamfered top edges, sloped decks), keyboards laid
out in key units on a tilted deck, small 2D helpers. Not a system itself."""
import math

from model import Model


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def ngon(cx, cy, r, n, a0=0.0):
    return [(cx + r * math.cos(math.radians(a0 + 360.0 * i / n)),
             cy + r * math.sin(math.radians(a0 + 360.0 * i / n))) for i in range(n)]


def slope(p, q):
    """The angle (degrees, rising toward -z) of the profile edge p -> q, both (z, y)."""
    return math.degrees(math.atan2(q[1] - p[1], p[0] - q[0]))


def along(p, q, s):
    """The point s cm along the profile edge p -> q, as (z, y)."""
    L = math.hypot(q[0] - p[0], q[1] - p[1])
    return (p[0] + (q[0] - p[0]) * s / L, p[1] + (q[1] - p[1]) * s / L)


def placed(m, build, angle=0.0, at=(0.0, 0.0)):
    """Build with build() on the local plane y = 0 (front +z), then tilt it [angle] degrees
    (its back up) and move its origin to at = (z, y)."""
    n0 = len(m.tris)
    build()
    ids = list(range(n0, len(m.tris)))
    rx = Model.rot_x(angle)
    m.transform(ids, lambda p: (lambda r: (r[0], r[1] + at[1], r[2] + at[0]))(rx(p)))
    return ids


def section(X, z_bot, top, r=0.0, seg=3, splits=(), chamfer=None):
    """A cross-section of a case, CCW seen from the front: the bottom corners at (+-X, 0,
    z_bot), the top at (z_top, y_top) = top. The front may lean: z runs linearly from z_bot
    at y = 0 to z_top at the top. r rounds the two top edges (seg steps), chamfer = (c, d)
    cuts them instead (c across, d down); splits: extra points up the side walls (heights),
    so the walls can take two colours."""
    zt, yt = top

    def z(y):
        return z_bot + (zt - z_bot) * (y / yt if yt else 0.0)
    right = [(X, 0.0)] + [(X, s) for s in splits]
    if chamfer:
        c, d = chamfer
        corner = [(X, yt - d), (X - c, yt)]
    elif r > 0:
        corner = [(X - r + r * math.cos(math.radians(90.0 * i / seg)),
                   yt - r + r * math.sin(math.radians(90.0 * i / seg))) for i in range(seg + 1)]
    else:
        corner = [(X, yt)]
    right += corner
    left = [(-x, y) for x, y in reversed(right)]
    return [(x, y, z(y)) for x, y in right + left]


def loft(m, secs, col, front=None, back=None):
    """A solid through cross-sections secs (front to back, each a CCW list of 3D points
    of the same length). col(i, k): the colour of the band between sections i, i + 1 along
    section edge k (k from point k to k + 1), or one colour. front / back: the end caps
    (False leaves one out)."""
    colf = col if callable(col) else (lambda i, k, c=col: c)
    n = len(secs[0])
    for i in range(len(secs) - 1):
        A, B = secs[i], secs[i + 1]
        cx = sum(p[0] for p in A + B) / (2 * n)
        cy = sum(p[1] for p in A + B) / (2 * n)
        for k in range(n):
            q = [A[k], A[(k + 1) % n], B[(k + 1) % n], B[k]]
            e = [q[1][j] - q[0][j] for j in range(3)]
            f = [q[3][j] - q[0][j] for j in range(3)]
            if sum(v * v for v in e) < 1e-10:
                e = [q[2][j] - q[3][j] for j in range(3)]
            if sum(v * v for v in f) < 1e-10:
                f = [q[2][j] - q[1][j] for j in range(3)]
            nrm = [e[1] * f[2] - e[2] * f[1], e[2] * f[0] - e[0] * f[2], e[0] * f[1] - e[1] * f[0]]
            mx = sum(p[0] for p in q) / 4 - cx
            my = sum(p[1] for p in q) / 4 - cy
            if nrm[0] * mx + nrm[1] * my < 0:
                nrm = [-v for v in nrm]
            pts = [p for j, p in enumerate(q) if j == 0 or abs(p[0] - q[j - 1][0]) + abs(p[1] - q[j - 1][1]) + abs(p[2] - q[j - 1][2]) > 1e-9]
            if len(pts) >= 3:
                m.polygon(pts, colf(i, k), normal=nrm)
    for S, c, s in ((secs[0], front, 1), (secs[-1], back, -1)):
        if c is not False:
            m.polygon(S, c or colf(0, 0), normal=(0, 0, s))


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
    A row is (offset, keys) in key units from x0; a key is a width, a negative width a gap,
    or (width, colour) for a key of its own colour."""
    n = len(rows)
    for r, (off, keys) in enumerate(rows):
        z0 = -(n - r) * pitch
        x = x0 + off * pitch
        for k in keys:
            col = color
            if isinstance(k, tuple):
                k, col = k[0], k[1]
            if k < 0:
                x += -k * pitch
                continue
            keycap(m, x + gap / 2, z0 + gap / 2, x + k * pitch - gap / 2, z0 + pitch - gap / 2,
                   h, inset, col, top=None if col is not color else top)
            x += k * pitch


def side_decal(m, pts_zy, x, color, lift=0.02):
    """A flat area on a side wall at x ((z, y) points); faces outwards."""
    s = 1 if x > 0 else -1
    m.polygon([(x + s * lift, y, z) for z, y in pts_zy], color, normal=(s, 0, 0))


def back_decal(m, pts, z, color, lift=0.02):
    """A flat area on a back wall (facing -z) at depth z."""
    m.polygon([(x, y, z - lift) for x, y in pts], color, normal=(0, 0, -1))
