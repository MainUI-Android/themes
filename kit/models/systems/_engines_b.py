# SPDX-License-Identifier: GPL-3.0-or-later
"""Shared parts of the engine and port objects (doom, wolf, cavestory, ports): faces with
holes, bevelled slabs, lofts between outlines, ellipsoids, cones and tori, and patches
mapped onto a four-cornered face. Not a system itself."""
import math


def arc(cx, cy, r, a0, a1, seg, ry=None):
    """Points on a circle (or an ellipse with [ry]) from a0 to a1 degrees, both ends."""
    ry = r if ry is None else ry
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / seg)),
             cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / seg))) for i in range(seg + 1)]


def ccw(pts):
    """[pts] turned counter-clockwise."""
    s = sum(pts[i - 1][0] * pts[i][1] - pts[i][0] * pts[i - 1][1] for i in range(len(pts)))
    return list(pts) if s > 0 else list(pts)[::-1]


def inset(pts, d, limit=3.0):
    """A counter-clockwise outline moved [d] cm inwards (mitred corners, the miter held to
    [limit] times d), point for point."""
    n = len(pts)
    out = []
    for i in range(n):
        p0, p1, p2 = pts[i - 1], pts[i], pts[(i + 1) % n]
        e0 = (p1[0] - p0[0], p1[1] - p0[1])
        e1 = (p2[0] - p1[0], p2[1] - p1[1])
        l0 = math.hypot(*e0) or 1.0
        l1 = math.hypot(*e1) or 1.0
        n0 = (-e0[1] / l0, e0[0] / l0)              # inward normal of a CCW edge
        n1 = (-e1[1] / l1, e1[0] / l1)
        bx, by = n0[0] + n1[0], n0[1] + n1[1]
        bl = math.hypot(bx, by)
        if bl < 1e-9:
            bx, by, bl = n1[0], n1[1], 1.0
        bx, by = bx / bl, by / bl
        c = bx * n1[0] + by * n1[1]
        k = d / max(c, 1.0 / limit)
        out.append((p1[0] + bx * k, p1[1] + by * k))
    return out


def holed(m, outer, holes, put, normal, col):
    """A flat face: [outer] (2D points) less [holes], cut into trapezoids between the
    heights of their corners. put(u, v) -> (x, y, z) maps a 2D point onto the face, which
    faces [normal]."""
    polys = [outer] + list(holes)
    ys = sorted({round(p[1], 6) for poly in polys for p in poly})
    ids = []
    for ya, yb in zip(ys, ys[1:]):
        ym = (ya + yb) / 2
        cut = []
        for poly in polys:
            for i in range(len(poly)):
                p, q = poly[i - 1], poly[i]
                if (p[1] - ym) * (q[1] - ym) < 0:
                    def x_at(y):
                        return p[0] + (q[0] - p[0]) * (y - p[1]) / (q[1] - p[1])
                    cut.append((x_at(ym), x_at(ya), x_at(yb)))
        cut.sort()
        for k in range(0, len(cut) - 1, 2):
            a, b = cut[k], cut[k + 1]
            ids += m.polygon([put(a[1], ya), put(b[1], ya), put(b[2], yb), put(a[2], yb)], col, normal=normal)
    return ids


def band(m, outer, inner, put, normal, col):
    """The flat band between two outlines with as many points each."""
    ids = []
    n = len(outer)
    for i in range(n):
        j = (i + 1) % n
        ids += m.polygon([put(*outer[i]), put(*outer[j]), put(*inner[j]), put(*inner[i])], col, normal=normal)
    return ids


def walls(m, pts, put0, put1, col, inward=False):
    """Walls along a counter-clockwise outline from where put0 maps it to where put1 does,
    facing out of the outline (or into it with [inward]). [col] may be a function of the
    wall's outward 2D normal (nx, ny) returning a colour."""
    ids = []
    n = len(pts)
    for i in range(n):
        a, b = pts[i], pts[(i + 1) % n]
        ex, ey = b[0] - a[0], b[1] - a[1]
        l = math.hypot(ex, ey) or 1.0
        o2, a3 = put0(a[0] + ey / l, a[1] - ex / l), put0(*a)
        out = (o2[0] - a3[0], o2[1] - a3[1], o2[2] - a3[2])
        if inward:
            out = (-out[0], -out[1], -out[2])
        c = col(ey / l, -ex / l) if callable(col) else col
        ids += m.polygon([put0(*a), put0(*b), put1(*b), put1(*a)], c, normal=out)
    return ids


def slab_xy(m, outline, z0, z1, b, col, front=None, back=True, holes=(), side=None):
    """An outline (x, y) extruded from z0 to z1 with its front edges bevelled [b] cm (45
    degrees), and its back too if [back] is 'bevel'. [holes] are cut out of the front
    face (their walls are left to the caller). Returns the front face's outline."""
    out = ccw(outline)
    inn = inset(out, b) if b > 0 else out
    zf = z1 - b
    holed(m, inn, holes, lambda u, v: (u, v, z1), (0, 0, 1), front or col)
    if b > 0:
        for i in range(len(out)):
            j = (i + 1) % len(out)
            ex, ey = out[j][0] - out[i][0], out[j][1] - out[i][1]
            l = math.hypot(ex, ey) or 1.0
            m.polygon([(out[i][0], out[i][1], zf), (out[j][0], out[j][1], zf),
                       (inn[j][0], inn[j][1], z1), (inn[i][0], inn[i][1], z1)], side or col,
                      normal=(ey / l, -ex / l, 1.0))
    zb = z0 + b if back == 'bevel' else z0
    walls(m, out, lambda u, v: (u, v, zf), lambda u, v: (u, v, zb), side or col)
    if back == 'bevel':
        for i in range(len(out)):
            j = (i + 1) % len(out)
            ex, ey = out[j][0] - out[i][0], out[j][1] - out[i][1]
            l = math.hypot(ex, ey) or 1.0
            m.polygon([(out[i][0], out[i][1], zb), (out[j][0], out[j][1], zb),
                       (inn[j][0], inn[j][1], z0), (inn[i][0], inn[i][1], z0)], side or col,
                      normal=(ey / l, -ex / l, -1.0))
        m.polygon([(x, y, z0) for x, y in inn], col, normal=(0, 0, -1))
    elif back:
        m.polygon([(x, y, z0) for x, y in out], col, normal=(0, 0, -1))
    return inn


def loft(m, rings, col, cap0=None, cap1=None):
    """Quads between consecutive rings of 3D points (as many points each, all wound the same
    way); [col] a colour or a function of the quad's centre and normal. [cap0] / [cap1]
    close the first / last ring with that colour (a fan round its centre)."""
    ids = []
    centre = [sum(p[k] for r in rings for p in r) / sum(len(r) for r in rings) for k in range(3)]
    for r0, r1 in zip(rings, rings[1:]):
        n = len(r0)
        for i in range(n):
            j = (i + 1) % n
            q = [r0[i], r0[j], r1[j], r1[i]]
            c = [sum(p[k] for p in q) / 4 for k in range(3)]
            nrm = _newell(q)
            # face away from the loft's centre line (the axis through the ring centres)
            rc = [sum(p[k] for p in r0 + r1) / (2 * n) for k in range(3)]
            if sum(nrm[k] * (c[k] - rc[k]) for k in range(3)) < 0:
                nrm = tuple(-v for v in nrm)
            cc = col(c, nrm) if callable(col) else col
            ids += _quad(m, q, cc, nrm)
    for ring, cap, sgn in ((rings[0], cap0, -1), (rings[-1], cap1, 1)):
        if cap is None:
            continue
        n = len(ring)
        c = tuple(sum(p[k] for p in ring) / n for k in range(3))
        other = rings[1] if sgn < 0 else rings[-2]
        oc = [sum(p[k] for p in other) / n for k in range(3)]
        out = (c[0] - oc[0], c[1] - oc[1], c[2] - oc[2])
        for i in range(n):
            ids += m.polygon([c, ring[i], ring[(i + 1) % n]], cap, normal=out)
    del centre
    return ids


def _newell(q):
    nx = ny = nz = 0.0
    for i in range(len(q)):
        p, r = q[i], q[(i + 1) % len(q)]
        nx += (p[1] - r[1]) * (p[2] + r[2])
        ny += (p[2] - r[2]) * (p[0] + r[0])
        nz += (p[0] - r[0]) * (p[1] + r[1])
    l = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
    return (nx / l, ny / l, nz / l)


def _quad(m, q, col, nrm):
    """A possibly bent quad as two triangles, each wound to face [nrm]."""
    ids = []
    for a, b, c in ((q[0], q[1], q[2]), (q[0], q[2], q[3])):
        u = (b[0] - a[0], b[1] - a[1], b[2] - a[2])
        v = (c[0] - a[0], c[1] - a[1], c[2] - a[2])
        w = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
        if w[0] * nrm[0] + w[1] * nrm[1] + w[2] * nrm[2] < 0:
            b, c = c, b
        ids += m.tri(a, b, c, col)
    return ids


def ellipsoid(m, c, r, col, seg=16, rings=10, y_min=None):
    """An ellipsoid at [c] with semi-axes [r]; [col] a colour or a function of a face's
    centre and normal. With [y_min] it is cut flat there (closed by a floor)."""
    rows = []
    for j in range(rings + 1):
        t = math.pi * j / rings - math.pi / 2          # -90 .. 90
        y = c[1] + r[1] * math.sin(t)
        if y_min is not None and y < y_min:
            continue
        rows.append(t)
    if y_min is not None and rows[0] > -math.pi / 2 + 1e-9:
        rows.insert(0, math.asin(max(-1.0, (y_min - c[1]) / r[1])))
    rr = []
    for t in rows:
        ring = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            ring.append((c[0] + r[0] * math.cos(t) * math.cos(a), c[1] + r[1] * math.sin(t),
                         c[2] + r[2] * math.cos(t) * math.sin(a)))
        rr.append(ring)
    ids = []
    for r0, r1 in zip(rr, rr[1:]):
        for i in range(seg):
            j = (i + 1) % seg
            q = [r0[i], r0[j], r1[j], r1[i]]
            ce = [sum(p[k] for p in q) / 4 for k in range(3)]
            nrm = ((ce[0] - c[0]) / r[0] ** 2, (ce[1] - c[1]) / r[1] ** 2, (ce[2] - c[2]) / r[2] ** 2)
            cc = col(ce, nrm) if callable(col) else col
            ids += _quad(m, q, cc, nrm)
    if y_min is not None:
        ids += m.polygon(rr[0], col((c[0], y_min, c[2]), (0, -1, 0)) if callable(col) else col, normal=(0, -1, 0))
    return ids


def cone_down(m, x, y, z, r, h, col, seg=6, rot=0.0):
    """A cone (a stalactite) with its base at height y and its tip [h] lower."""
    base = [(x + r * math.cos(math.radians(rot + 360 * i / seg)), y,
             z + r * math.sin(math.radians(rot + 360 * i / seg))) for i in range(seg)]
    tip = (x, y - h, z)
    ids = []
    for i in range(seg):
        a, b = base[i], base[(i + 1) % seg]
        ce = ((a[0] + b[0]) / 2 - x, 0, (a[2] + b[2]) / 2 - z)
        nrm = (ce[0], r / h * math.hypot(ce[0], ce[2]) * -1, ce[2])
        ids += m.polygon([a, b, tip], col, normal=nrm)
    ids += m.polygon(base, col, normal=(0, 1, 0))
    return ids


def torus_z(m, cx, cy, z, R, r, col, seg=16, tube=6):
    """A ring in the XY plane round (cx, cy) at depth z: radius R, tube radius r."""
    rings = []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        ring = []
        for k in range(tube):
            b = 2 * math.pi * k / tube
            rad = R + r * math.cos(b)
            ring.append((cx + rad * math.cos(a), cy + rad * math.sin(a), z + r * math.sin(b)))
        rings.append(ring)
    ids = []
    for i in range(seg):
        r0, r1 = rings[i], rings[(i + 1) % seg]
        a = 2 * math.pi * (i + 0.5) / seg
        for k in range(tube):
            j = (k + 1) % tube
            q = [r0[k], r1[k], r1[j], r0[j]]
            ce = [sum(p[t] for p in q) / 4 for t in range(3)]
            core = (cx + R * math.cos(a), cy + R * math.sin(a), z)
            nrm = tuple(ce[t] - core[t] for t in range(3))
            ids += _quad(m, q, col, nrm)
    return ids


def bilerp(c, u, v):
    """The point at (u, v) (0..1 each) of the four-cornered face c = (p00, p10, p11, p01)."""
    p00, p10, p11, p01 = c
    return tuple((1 - u) * (1 - v) * p00[k] + u * (1 - v) * p10[k] + u * v * p11[k] + (1 - u) * v * p01[k]
                 for k in range(3))


def patch(m, c, u0, v0, u1, v1, col, lift=0.03, normal=None):
    """A flat patch u0..u1 x v0..v1 of the face c (see bilerp), lifted [lift] cm off it
    along its normal."""
    if normal is None:
        normal = _newell(list(c))
    pts = [bilerp(c, u0, v0), bilerp(c, u1, v0), bilerp(c, u1, v1), bilerp(c, u0, v1)]
    pts = [tuple(p[k] + normal[k] * lift for k in range(3)) for p in pts]
    return m.polygon(pts, col, normal=normal)


def stones(m, c, rows, cols, col, gap=0.05, lift=0.03, seed=0, offset=0.5, normal=None):
    """Stone blocks laid in courses on the face c (see bilerp): [rows] courses of about
    [cols] blocks, every other course shifted by [offset] block, [gap] the joint as a
    fraction of a block; [normal] the face's outward normal (else from c's winding)."""
    ids = []
    if normal is None:
        normal = _newell(list(c))
    rnd = seed
    for j in range(rows):
        v0, v1 = j / rows, (j + 1) / rows
        sh = offset if j % 2 else 0.0
        edges = [0.0]
        k = 1
        while True:
            rnd = (rnd * 1103515245 + 12345) & 0x7fffffff
            u = (k - sh + ((rnd % 100) / 100.0 - 0.5) * 0.3) / cols
            if u >= 1.0 - 0.3 / cols:
                break
            if u > 0.3 / cols:
                edges.append(u)
            k += 1
        edges.append(1.0)
        gu, gv = gap / cols, gap / rows
        for a, b in zip(edges, edges[1:]):
            ids += patch(m, c, a + gu, v0 + gv, b - gu, v1 - gv, col, lift=lift, normal=normal)
    return ids
