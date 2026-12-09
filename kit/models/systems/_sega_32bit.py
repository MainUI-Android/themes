# SPDX-License-Identifier: GPL-3.0-or-later
"""Shared shapes for the Sega Saturn, Dreamcast and VMU models: outlines, rounded slabs lofted
along Y or Z, a flat top with the round recess of a disc lid cut out of it, and decals on any
face. Not a system itself."""
import math


def arc(cx, cy, r, a0, a1, seg):
    """Points on a circle from a0 to a1 degrees, both ends included."""
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / seg)),
             cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / seg))) for i in range(seg + 1)]


def circle(cx, cy, r, n=16, a0=0.0):
    """n points, vertex 0 at angle a0 (degrees) from +x."""
    return [(cx + r * math.cos(math.radians(a0 + 360.0 * i / n)),
             cy + r * math.sin(math.radians(a0 + 360.0 * i / n))) for i in range(n)]


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def oval(cx, cy, w, h, seg=4):
    """A stadium w x h (long axis along the first coordinate) centred on (cx, cy)."""
    r = min(w, h) / 2
    if w >= h:
        return arc(cx + w / 2 - r, cy, r, -90, 90, seg) + arc(cx - w / 2 + r, cy, r, 90, 270, seg)
    return arc(cx, cy + h / 2 - r, r, 0, 180, seg) + arc(cx, cy - h / 2 + r, r, 180, 360, seg)


def rrect(x0, a0, x1, a1, r_hi, r_lo, seg=4):
    """A rounded rectangle: radius r_hi on the two corners at a1, r_lo on those at a0 (in the
    plan, a = z: r_hi is the front). The point count depends only on seg, so outlines inset
    from each other loft together."""
    lim = min(x1 - x0, a1 - a0) / 2
    r_hi = max(0.03, min(r_hi, lim))
    r_lo = max(0.03, min(r_lo, lim))
    pts = []
    for cx, ca, r, deg in ((x1 - r_hi, a1 - r_hi, r_hi, 0), (x0 + r_hi, a1 - r_hi, r_hi, 90),
                           (x0 + r_lo, a0 + r_lo, r_lo, 180), (x1 - r_lo, a0 + r_lo, r_lo, 270)):
        pts += arc(cx, ca, r, deg, deg + 90, seg)
    return pts


def round_levels(y0, y1, rv, rs, rf, rb, steps=3):
    """Levels for slab(): straight walls from y0, then a quarter round [rv] tall to the top
    y1, [rs] in at the sides, [rf] at the front and [rb] at the back (rf > rs: a broad
    rounded front edge)."""
    out = [(y0, 0.0, 0.0, 0.0), (y1 - rv, 0.0, 0.0, 0.0)]
    for k in range(1, steps + 1):
        t = math.radians(90.0 * k / steps)
        c = 1 - math.cos(t)
        out.append((y1 - rv + rv * math.sin(t), rs * c, rf * c, rb * c))
    return out


def slab(m, x0, z0, x1, z1, r_front, r_back, levels, side, seg=4, bottom=None, top=None):
    """A solid lofted up Y through [levels] [(y, inset_side, inset_front, inset_back)] of the
    plan rrect(x0, z0, x1, z1, r_front, r_back). [side] one colour or one per band;
    bottom / top close the ends (None: the side colour, False: open). Returns the top
    outline ((x, z) points) for a top with holes (top=False)."""
    rings = []
    for y, ds, df, db in levels:
        d = min(ds, df, db)
        rings.append((y, rrect(x0 + ds, z0 + db, x1 - ds, z1 - df,
                               r_front - d, r_back - d, seg)))
    n = len(rings[0][1])
    for k in range(len(rings) - 1):
        (ya, pa), (yb, pb) = rings[k], rings[k + 1]
        col = side[k] if isinstance(side, (list, tuple)) and not hasattr(side, 'role') else side
        for i in range(n):
            j = (i + 1) % n
            # rrect runs counter-clockwise in (x, z), which is clockwise seen from +Y
            m.quad((pa[j][0], ya, pa[j][1]), (pa[i][0], ya, pa[i][1]),
                   (pb[i][0], yb, pb[i][1]), (pb[j][0], yb, pb[j][1]), col)
    first = side[0] if isinstance(side, (list, tuple)) and not hasattr(side, 'role') else side
    last = side[-1] if isinstance(side, (list, tuple)) and not hasattr(side, 'role') else side
    if bottom is not False:
        y, p = rings[0]
        m.polygon([(x, y, z) for x, z in p], bottom or first, normal=(0, -1, 0))
    if top is not False:
        y, p = rings[-1]
        m.polygon([(x, y, z) for x, z in p], top or last, normal=(0, 1, 0))
    return rings[-1][1]


def loft_z(m, rings, side, back=None, front=None):
    """A solid along Z from rings [(z, outline)] (back to front, (x, y) outlines with the same
    number of points). [side] one colour or one per band; back / front close the ends (None:
    the side colour, False: open)."""
    def ccw(p):
        s = sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p)))
        return list(p) if s > 0 else list(reversed(p))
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
    first = side[0] if isinstance(side, (list, tuple)) and not hasattr(side, 'role') else side
    last = side[-1] if isinstance(side, (list, tuple)) and not hasattr(side, 'role') else side
    if back is not False:
        z, p = rings[0]
        out += m.polygon([(x, y, z) for x, y in p], back or first, normal=(0, 0, -1))
    if front is not False:
        z, p = rings[-1]
        out += m.polygon([(x, y, z) for x, y in p], front or last, normal=(0, 0, 1))
    return out


def top_with_hole(m, outline, cx, cz, r, n, y, color):
    """A flat top at height y: the (x, z) [outline] (star-shaped around the hole's centre)
    with the round hole (centre cx, cz, radius r, n points) cut out of it. The two rings are
    stitched by angle, which keeps the triangles well shaped (slivers shade with false
    edges)."""
    def ang(p):
        return math.atan2(p[1] - cz, p[0] - cx) % (2 * math.pi)
    hole = sorted(circle(cx, cz, r, n), key=ang)
    outer = sorted(outline, key=ang)
    ah = [ang(p) for p in hole]
    ah.append(ah[0] + 2 * math.pi)
    ao = [ang(p) for p in outer]
    ao.append(ao[0] + 2 * math.pi)
    no = len(outer)
    i = j = 0
    while i < n or j < no:
        o, h = outer[j % no], hole[i % n]
        if j >= no or (i < n and ah[i + 1] <= ao[j + 1]):
            tri = (o, h, hole[(i + 1) % n])
            i += 1
        else:
            tri = (o, h, outer[(j + 1) % no])
            j += 1
        m.polygon([(x, y, z) for x, z in tri], color, normal=(0, 1, 0))


def recess(m, cx, cz, r, n, y_top, y_seat, wall, seat, r_in=None):
    """The round recess a lid sits in: its wall from y_seat up to y_top (facing in), and the
    seat ring from r down to r_in at y_seat."""
    hole = circle(cx, cz, r, n)
    for i in range(n):
        (xa, za), (xb, zb) = hole[i], hole[(i + 1) % n]
        mx, mz = (xa + xb) / 2 - cx, (za + zb) / 2 - cz
        m.polygon([(xa, y_seat, za), (xb, y_seat, zb), (xb, y_top, zb), (xa, y_top, za)], wall,
                  normal=(-mx, 0, -mz))
    if r_in is not None:
        ring_top(m, cx, cz, r_in, r, n, y_seat, seat, lift=0.0)


def ring_top(m, cx, cz, r0, r1, n, y, color, lift=0.02):
    """A flat ring facing up (r0 inner, r1 outer)."""
    a, b = circle(cx, cz, r0, n), circle(cx, cz, r1, n)
    for i in range(n):
        j = (i + 1) % n
        m.polygon([(a[i][0], y + lift, a[i][1]), (b[i][0], y + lift, b[i][1]),
                   (b[j][0], y + lift, b[j][1]), (a[j][0], y + lift, a[j][1])], color, normal=(0, 1, 0))


def dome(m, cx, cz, rings, color, n=32):
    """A round lid: rings [(r, y)] from the outer edge inwards, the last one capped flat."""
    pts = [circle(cx, cz, r, n) for r, _ in rings]
    for k in range(len(rings) - 1):
        ya, yb = rings[k][1], rings[k + 1][1]
        pa, pb = pts[k], pts[k + 1]
        for i in range(n):
            j = (i + 1) % n
            m.quad((pa[i][0], ya, pa[i][1]), (pb[i][0], yb, pb[i][1]),
                   (pb[j][0], yb, pb[j][1]), (pa[j][0], ya, pa[j][1]), color)
    m.polygon([(x, rings[-1][1], z) for x, z in pts[-1]], color, normal=(0, 1, 0))


def top(m, pts, y, color, lift=0.02):
    """A flat area on an upward face at height y ((x, z) points)."""
    return m.polygon([(x, y + lift, z) for x, z in pts], color, normal=(0, 1, 0))


def front(m, pts, z, color, lift=0.02):
    """A flat area on a +Z face at depth z ((x, y) points)."""
    return m.polygon([(x, y, z + lift) for x, y in pts], color, normal=(0, 0, 1))


def back(m, pts, z, color, lift=0.02):
    """A flat area on a -Z face at depth z ((x, y) points as seen from the front)."""
    return m.polygon([(x, y, z - lift) for x, y in pts], color, normal=(0, 0, -1))


def side(m, pts, x, color, lift=0.02):
    """A flat area on a side wall at x ((z, y) points); faces away from the centre."""
    s = 1 if x > 0 else -1
    return m.polygon([(x + s * lift, y, z) for z, y in pts], color, normal=(s, 0, 0))


def cross(cx, cy, arm, hw):
    """A D-pad's plus outline: arms reaching [arm] from the centre, [hw] half wide."""
    p = [(hw, -arm), (hw, -hw), (arm, -hw), (arm, hw), (hw, hw), (hw, arm),
         (-hw, arm), (-hw, hw), (-arm, hw), (-arm, -hw), (-hw, -hw), (-hw, -arm)]
    return [(cx + x, cy + y) for x, y in p]


def slots(n, a0, a1, w):
    """[n] slots of width [w] spread evenly over a0..a1: [(start, end)]."""
    step = (a1 - a0 - w) / max(1, n - 1)
    return [(a0 + k * step, a0 + k * step + w) for k in range(n)]


def loft_x(m, rings, side, left=None, right=None):
    """A solid along X from rings [(x, outline)] (left to right, (z, y) outlines with the same
    number of points, repeated points allowed). [side] one colour or a function (k, i) ->
    colour of the band between rings k and k + 1 and points i and i + 1; left / right close the
    ends (None: the side colour, False: open)."""
    def ccw(p):
        q = [(-z, y) for z, y in p]
        s = sum(q[i][0] * q[(i + 1) % len(q)][1] - q[(i + 1) % len(q)][0] * q[i][1] for i in range(len(q)))
        return list(p) if s > 0 else list(reversed(p))
    rev = ccw(rings[0][1]) != list(rings[0][1])
    rings = [(x, ccw(p)) for x, p in rings]
    n = len(rings[0][1])
    if callable(side):
        def col(k, i):
            return side(k, (n - 2 - i) % n if rev else i)
    else:
        def col(k, i):
            return side
    out = []
    for k in range(len(rings) - 1):
        (xa, pa), (xb, pb) = rings[k], rings[k + 1]
        for i in range(n):
            j = (i + 1) % n
            out += m.quad((xb, pb[i][1], pb[i][0]), (xa, pa[i][1], pa[i][0]),
                          (xa, pa[j][1], pa[j][0]), (xb, pb[j][1], pb[j][0]), col(k, i))

    def cap(x, p, c, nx):
        q = [pt for t, pt in enumerate(p) if abs(pt[0] - p[t - 1][0]) + abs(pt[1] - p[t - 1][1]) > 1e-6]
        return m.polygon([(x, y, z) for z, y in q], c, normal=(nx, 0, 0))
    if left is not False:
        out += cap(rings[0][0], rings[0][1], left or col(0, 0), -1)
    if right is not False:
        out += cap(rings[-1][0], rings[-1][1], right or col(len(rings) - 2, 0), 1)
    return out


def plate(m, o, u, v, pts, h, color, side=None):
    """A raised shape on any flat face: [pts] (a, b) in the face's frame (point o, unit
    vectors u and v along it, the face's normal u x v), lifted [h] off it."""
    n = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])

    def at(a, b, c):
        return tuple(o[t] + a * u[t] + b * v[t] + c * n[t] for t in range(3))
    s = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1]
            for i in range(len(pts)))
    p = list(pts) if s > 0 else list(reversed(pts))
    out = m.polygon([at(a, b, h) for a, b in p], color, normal=n)
    for i in range(len(p)):
        (a0, b0), (a1, b1) = p[i], p[(i + 1) % len(p)]
        out += m.quad(at(a0, b0, 0), at(a1, b1, 0), at(a1, b1, h), at(a0, b0, h), side or color)
    return out


def surface_at(m, x, z, y_from=100.0):
    """The highest point of [m] straight below (x, y_from, z) and the normal of its triangle
    ((x, y, z), (nx, ny, nz)), for setting a part onto a curved top; None if nothing is there."""
    best = None
    for ia, ib, ic, _ in m.tris:
        a, b, c = m.verts[ia], m.verts[ib], m.verts[ic]
        d = (b[0] - a[0]) * (c[2] - a[2]) - (c[0] - a[0]) * (b[2] - a[2])
        if abs(d) < 1e-12:
            continue
        u = ((x - a[0]) * (c[2] - a[2]) - (c[0] - a[0]) * (z - a[2])) / d
        v = ((b[0] - a[0]) * (z - a[2]) - (x - a[0]) * (b[2] - a[2])) / d
        if u < -1e-9 or v < -1e-9 or u + v > 1 + 1e-9:
            continue
        y = a[1] + u * (b[1] - a[1]) + v * (c[1] - a[1])
        if y < y_from and (best is None or y > best[0][1]):
            n = (((b[1] - a[1]) * (c[2] - a[2]) - (b[2] - a[2]) * (c[1] - a[1])),
                 ((b[2] - a[2]) * (c[0] - a[0]) - (b[0] - a[0]) * (c[2] - a[2])),
                 ((b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])))
            ln = math.sqrt(n[0] ** 2 + n[1] ** 2 + n[2] ** 2)
            n = (n[0] / ln, n[1] / ln, n[2] / ln)
            if n[1] > 0:
                best = ((x, y, z), n)
    return best


def frame(n):
    """Unit vectors (u, v) along a face with normal [n]: u level and to the right as seen from
    the front, v up the face (u x v = n)."""
    ux, uz = n[2], -n[0]
    if abs(ux) + abs(uz) < 1e-9 or n[1] > 0.999:
        ux, uz = 1.0, 0.0
    ln = math.hypot(ux, uz)
    u = (ux / ln, 0.0, uz / ln)
    if u[0] < 0:
        u = (-u[0], 0.0, -u[2])
    v = (n[1] * u[2] - n[2] * u[1], n[2] * u[0] - n[0] * u[2], n[0] * u[1] - n[1] * u[0])
    return u, v


def drape(m, rows, color, lift=0.04, y_from=100.0):
    """A coloured area laid over a curved top: [rows] [(z, x_left, x_right)] from back to front,
    each row's ends dropped onto the surface below (surface_at) and lifted [lift]. Call it
    before adding anything else above that spot."""
    pts = []
    for z, xa, xb in rows:
        row = []
        for x in (xa, xb):
            hit = surface_at(m, x, z, y_from)
            row.append((x, hit[0][1] + lift, z))
        pts.append(row)
    out = []
    for k in range(len(pts) - 1):
        (a0, b0), (a1, b1) = pts[k], pts[k + 1]
        out += m.tri(a1, b1, b0, color) + m.tri(a1, b0, a0, color)
    return out
