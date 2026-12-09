# SPDX-License-Identifier: GPL-3.0-or-later
"""Shared parts of the engine stand-ins puzzlescript, solarus, openbor, onscripter, scummvm
and easyrpg: bevelled extrusions, mitred outline offsets, solid pieces given by their
corner points, square faces of a box mapped to 2D, a rotation about Z. Not a system
itself."""
import math

from _fantasy import arc, fan, rect, rounded, tube  # noqa: F401


def area2(pts):
    return sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1]
               for i in range(len(pts)))


def ccw(pts):
    pts = list(pts)
    return pts if area2(pts) > 0 else pts[::-1]


def offset(pts, d, limit=2.5):
    """A counter-clockwise outline moved [d] inwards (d < 0: outwards), corners mitred,
    a mitre never longer than [limit] * |d|."""
    n = len(pts)
    out = []
    for i in range(n):
        p, a, b = pts[i], pts[i - 1], pts[(i + 1) % n]
        e1 = (p[0] - a[0], p[1] - a[1])
        e2 = (b[0] - p[0], b[1] - p[1])
        l1, l2 = math.hypot(*e1) or 1.0, math.hypot(*e2) or 1.0
        n1 = (-e1[1] / l1, e1[0] / l1)
        n2 = (-e2[1] / l2, e2[0] / l2)
        bx, by = n1[0] + n2[0], n1[1] + n2[1]
        bl = math.hypot(bx, by)
        if bl < 1e-6:
            bx, by, bl = n1[0], n1[1], 1.0
        bx, by = bx / bl, by / bl
        c = bx * n1[0] + by * n1[1]
        k = min(abs(d) / max(c, 1e-6), limit * abs(d)) * (1 if d > 0 else -1)
        out.append((p[0] + bx * k, p[1] + by * k))
    return out


def convex(pts):
    """Whether a counter-clockwise outline is convex."""
    n = len(pts)
    for i in range(n):
        a, b, c = pts[i - 1], pts[i], pts[(i + 1) % n]
        if (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0]) < -1e-9:
            return False
    return True


def face_xy(m, pts, z, col, normal=1):
    """A flat face at depth z facing +Z (normal 1) or -Z (-1): a fan when convex."""
    p3 = [(x, y, z) for x, y in pts]
    if convex(pts):
        return fan(m, p3, col, normal=(0, 0, normal))
    return m.polygon(p3, col, normal=(0, 0, normal))


def bevel_xy(m, outline, z0, z1, bev, col, front=None, side=None, back=True, edge=None):
    """[outline] (x, y) extruded from z0 to z1 with its front edge bevelled [bev] cm in
    and back at 45 degrees; [edge] colours the bevel. Returns the front face's outline."""
    pts = ccw(outline)
    zb = z1 - bev
    m.extrude_xy(pts, z0, zb, col, front=False, back=False, side=side)
    if back:
        face_xy(m, pts, z0, col, normal=-1)
    if bev <= 0:
        face_xy(m, pts, z1, front or col)
        return pts
    inn = offset(pts, bev)
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        a, b = pts[i], pts[j]
        ex, ey = b[0] - a[0], b[1] - a[1]
        l = math.hypot(ex, ey) or 1.0
        m.polygon([(a[0], a[1], zb), (b[0], b[1], zb), (inn[j][0], inn[j][1], z1), (inn[i][0], inn[i][1], z1)],
                  edge or side or col, normal=(ey / l, -ex / l, 1.0))
    face_xy(m, inn, z1, front or col)
    return inn


def solid(m, pts, faces, col, inside=None):
    """A convex solid from its corner points: [faces] lists point indices per face, each
    turned to face away from [inside] (default: the centre of the points)."""
    if inside is None:
        inside = tuple(sum(p[k] for p in pts) / len(pts) for k in range(3))
    ids = []
    for f in faces:
        q = [pts[i] for i in f]
        c = tuple(sum(p[k] for p in q) / len(q) for k in range(3))
        ids += m.polygon(q, col, normal=(c[0] - inside[0], c[1] - inside[1], c[2] - inside[2]))
    return ids


def rot_z(deg, cx=0.0, cy=0.0):
    """Rotation about the Z axis through (cx, cy), counter-clockwise seen from the front."""
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return lambda p: (cx + (p[0] - cx) * c - (p[1] - cy) * s, cy + (p[0] - cx) * s + (p[1] - cy) * c, p[2])


# The six faces of a cube of half size s whose bottom stands on y = 0, as (u, v) maps:
# put(u, v, h) is the point (u, v) of the face, h cm out along its normal.
def cube_faces(s):
    U = {'front': ((1, 0, 0), (0, 1, 0), (0, 0, 1)),
         'right': ((0, 0, -1), (0, 1, 0), (1, 0, 0)),
         'back': ((-1, 0, 0), (0, 1, 0), (0, 0, -1)),
         'left': ((0, 0, 1), (0, 1, 0), (-1, 0, 0)),
         'top': ((1, 0, 0), (0, 0, -1), (0, 1, 0)),
         'bottom': ((1, 0, 0), (0, 0, 1), (0, -1, 0))}
    out = {}
    for name, (u, v, n) in U.items():
        def put(a, b, h=0.0, u=u, v=v, n=n):
            return tuple(a * u[k] + b * v[k] + (s + h) * n[k] + (s if k == 1 else 0.0) for k in range(3))
        out[name] = (put, n)
    return out
