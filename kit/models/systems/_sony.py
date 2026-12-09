# SPDX-License-Identifier: GPL-3.0-or-later
"""Shared parts of the Sony models (psp, pspminis, psvita, ps2, ps3): 2D outlines, bevelled
slabs built from rings, and the PlayStation controls (the four-arrow D-pad, the diamond of
face buttons, thumbsticks, shoulder buttons). Not a system itself."""
import math

from model import Model


def arc(cx, cy, r, a0, a1, seg):
    """Points on a circular arc from a0 to a1 degrees, both ends included."""
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / seg)),
             cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / seg))) for i in range(seg + 1)]


def circle(cx, cy, r, n, a0=0.0):
    return [(cx + r * math.cos(math.radians(a0 + 360.0 * i / n)),
             cy + r * math.sin(math.radians(a0 + 360.0 * i / n))) for i in range(n)]


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def rrect(x0, y0, x1, y1, r, seg=3):
    return Model.rounded_rect(x0, y0, x1, y1, r, seg)


def pill(cx, cy, w, h, seg=3):
    """A horizontal pill w x h centred on (cx, cy)."""
    pts = rrect(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, h / 2, seg)
    # the end arcs meet: drop the repeated points, which stop the triangulator
    return [p for i, p in enumerate(pts)
            if abs(p[0] - pts[i - 1][0]) + abs(p[1] - pts[i - 1][1]) > 1e-9]


def turned(pts, cx, cy, deg):
    """pts rotated by deg about (cx, cy)."""
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return [(cx + (x - cx) * c - (y - cy) * s, cy + (x - cx) * s + (y - cy) * c) for x, y in pts]


def ccw(pts):
    s = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1]
            for i in range(len(pts)))
    return list(pts) if s > 0 else list(reversed(pts))


def loft(m, rings, side, back=None, front=None):
    """A solid along Z from rings [(z, outline)] (back to front, each outline counter-clockwise
    seen from +Z, all with the same number of points). [side] colours the bands between rings
    (one colour, or one per band); [back] / [front] close the ends (False = leave open)."""
    rings = [(z, ccw(p)) for z, p in rings]
    n = len(rings[0][1])
    out = []
    for k in range(len(rings) - 1):
        (za, pa), (zb, pb) = rings[k], rings[k + 1]
        col = side[k] if isinstance(side, (list, tuple)) and not hasattr(side, 'role') else side
        for i in range(n):
            j = (i + 1) % n
            out += m.quad((pb[i][0], pb[i][1], zb), (pa[i][0], pa[i][1], za),
                          (pa[j][0], pa[j][1], za), (pb[j][0], pb[j][1], zb), col)
    if back is not False:
        z, p = rings[0]
        out += m.polygon([(x, y, z) for x, y in p], back or side, normal=(0, 0, -1))
    if front is not False:
        z, p = rings[-1]
        out += m.polygon([(x, y, z) for x, y in p], front or side, normal=(0, 0, 1))
    return out


def loft_y(m, rings, side, bottom=None, top=None):
    """A solid along Y from rings [(y, outline)] (bottom to top, each outline (x, z) points,
    all with the same number of points), like loft(): [side] one colour or one per band."""
    out = []
    rr = []
    for y, p in rings:
        s = sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p)))
        rr.append((y, list(p) if s < 0 else list(reversed(p))))     # counter-clockwise seen from +Y
    n = len(rr[0][1])
    for k in range(len(rr) - 1):
        (ya, pa), (yb, pb) = rr[k], rr[k + 1]
        col = side[k] if isinstance(side, (list, tuple)) and not hasattr(side, 'role') else side
        for i in range(n):
            j = (i + 1) % n
            out += m.quad((pa[i][0], ya, pa[i][1]), (pa[j][0], ya, pa[j][1]),
                          (pb[j][0], yb, pb[j][1]), (pb[i][0], yb, pb[i][1]), col)
    if bottom is not False:
        y, p = rr[0]
        out += m.polygon([(x, y, z) for x, z in p], bottom or side, normal=(0, -1, 0))
    if top is not False:
        y, p = rr[-1]
        out += m.polygon([(x, y, z) for x, z in p], top or side, normal=(0, 1, 0))
    return out


def front_decal(m, pts, z, color, lift=0.02):
    return m.polygon([(x, y, z + lift) for x, y in pts], color, normal=(0, 0, 1))


def back_decal(m, pts, z, color, lift=0.02):
    return m.polygon([(x, y, z - lift) for x, y in pts], color, normal=(0, 0, -1))


def raised(m, pts, z, h, top, side=None):
    """A flat-topped button [h] proud of a front face at z (no back face)."""
    return m.extrude_xy(pts, z, z + h, top, front=top, back=False, side=side or top)


def arrow_key(cx, cy, w, r0, r1, deg):
    """One PlayStation D-pad key: a bar [w] wide from [r0] to [r1] out from the centre,
    its inner end pointed; turned to [deg] (90 = up)."""
    h = w / 2
    pts = [(r0, 0.0), (r0 + h, -h), (r1, -h), (r1, h), (r0 + h, h)]
    return turned([(cx + x, cy + y) for x, y in pts], cx, cy, deg)


def dpad(m, cx, cy, z, size, key, well, h=0.16):
    """The four separate arrow keys in a cross-shaped well, [size] = centre to key tip."""
    w = size * 0.56
    a, b = size + 0.1, w / 2 + 0.1
    cross = [(b, -a), (b, -b), (a, -b), (a, b), (b, b), (b, a), (-b, a), (-b, b), (-a, b),
             (-a, -b), (-b, -b), (-b, -a)]
    front_decal(m, [(cx + x, cy + y) for x, y in cross], z, well, lift=0.02)
    for deg in (0, 90, 180, 270):
        raised(m, arrow_key(cx, cy, w, size * 0.22, size, deg), z, h, key)


def face_buttons(m, cx, cy, z, spread, r, key, seg=10, h=0.18):
    """The diamond of four round face buttons."""
    for dx, dy in ((0, spread), (spread, 0), (0, -spread), (-spread, 0)):
        m.cylinder_z(cx + dx, cy + dy, r, z, z + h, key, segments=seg, back=False)


def stick(m, cx, cy, z, r, cap, side, well, seg=16, h=0.4, dimple=None):
    """A thumbstick: a dark ring in the face, the round cap standing out of it (its dished
    centre in [dimple])."""
    front_decal(m, circle(cx, cy, r * 1.3, seg), z, well, lift=0.02)
    m.cylinder_z(cx, cy, r, z, z + h, side, segments=seg, back=False, front=cap)
    if dimple is not None:
        front_decal(m, circle(cx, cy, r * 0.6, seg), z + h, dimple, lift=0.02)


def shoulder(m, pts, z0, z1, t, color):
    """A shoulder button along the outline points [pts] (a run along the top edge, in
    order), [t] thick outwards, from z0 to z1."""
    outer = []
    for i, (x, y) in enumerate(pts):
        a = pts[max(0, i - 1)]
        b = pts[min(len(pts) - 1, i + 1)]
        ex, ey = b[0] - a[0], b[1] - a[1]
        l = math.hypot(ex, ey) or 1.0
        nx, ny = ey / l, -ex / l                  # right of the direction of travel
        outer.append((x + nx * t, y + ny * t))
    poly = list(pts) + list(reversed(outer))
    return m.extrude_xy(poly, z0, z1, color)
