# SPDX-License-Identifier: GPL-3.0-or-later
"""Shared parts of the Commodore computers (c64, vic20, c16, c128, amiga): a case extruded
from its side profile with rounded ends, the keyboard well in its sloped top, key caps
laid out in rows, and the ports on the case walls."""
import math

KEY_PITCH = 1.9       # cm from one key to the next (a typewriter keyboard)
KEY_GAP = 0.2         # gap between two key bases


class Slope:
    """A frame on a straight sloped top: x across, u back along the slope from its front
    end a = (z, y) to its back end b, v up out of it."""

    def __init__(self, a, b):
        self.az, self.ay = a
        dz, dy = b[0] - a[0], b[1] - a[1]
        self.length = math.hypot(dz, dy)
        self.dz, self.dy = dz / self.length, dy / self.length
        self.nz, self.ny = self.dy, -self.dz          # up and forward

    def p(self, x, u, v):
        return (x, self.ay + u * self.dy + v * self.ny, self.az + u * self.dz + v * self.nz)

    def vec(self, x, u, v):
        return (x, u * self.dy + v * self.ny, u * self.dz + v * self.nz)

    def quad(self, m, pts, col, n):
        """A flat polygon given as (x, u, v) points, facing the local direction n."""
        return m.polygon([self.p(*q) for q in pts], col, normal=self.vec(*n))

    def rect(self, m, x0, x1, u0, u1, v, col):
        return self.quad(m, [(x0, u0, v), (x1, u0, v), (x1, u1, v), (x0, u1, v)], col, (0, 0, 1))


def _inset(prof, d):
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


def case(m, prof, hx, r, col, cols=None, skip=(), steps=2, splits=None, xsplits=None):
    """The case: a counter-clockwise side profile prof [(z, y)] (z to the front) swept
    across x, its two ends rounded with radius r in [steps] facets. cols[i] colours edge i
    (prof[i] -> prof[i + 1]) where given; the edges in [skip] are left to the caller, who
    builds them across x = -(hx - r) .. hx - r. So that the caller's pieces meet these
    vertex to vertex, splits[i] cuts edge i at fractions along it and every strip is cut
    at the x in xsplits."""
    n = len(prof)
    xi = hx - r
    cols = cols or {}
    splits = splits or {}
    xb = [-xi] + sorted(xsplits or []) + [xi]

    def ts(i):
        return [0.0] + sorted(splits.get(i, [])) + [1.0]

    def at(p, i, t):
        (za, ya), (zb, yb) = p[i], p[(i + 1) % n]
        return (za + (zb - za) * t, ya + (yb - ya) * t)

    for i in range(n):
        if i in skip:
            continue
        (za, ya), (zb, yb) = prof[i], prof[(i + 1) % n]
        tb = ts(i)
        for x0, x1 in zip(xb, xb[1:]):
            for t0, t1 in zip(tb, tb[1:]):
                (z0, y0), (z1, y1) = at(prof, i, t0), at(prof, i, t1)
                m.polygon([(x0, y0, z0), (x1, y0, z0), (x1, y1, z1), (x0, y1, z1)], cols.get(i, col),
                          normal=(0, -(zb - za), yb - ya))
    rings = [(xi + r * math.sin(math.pi / 2 * j / steps), _inset(prof, r * (1 - math.cos(math.pi / 2 * j / steps))))
             for j in range(steps + 1)]
    for s in (1, -1):
        for j in range(steps):
            (xa, pa), (xb, pb) = rings[j], rings[j + 1]
            am = math.pi / 2 * (j + 0.5) / steps
            for i in range(n):
                (za, ya), (zb, yb) = prof[i], prof[(i + 1) % n]
                ln = math.hypot(zb - za, yb - ya)
                if abs(ya) < 1e-6 and abs(yb) < 1e-6:
                    continue                                       # the floor
                nrm = (s * math.sin(am), math.cos(am) * -(zb - za) / ln, math.cos(am) * (yb - ya) / ln)
                tb = ts(i)
                for t0, t1 in zip(tb, tb[1:]):
                    a0, a1, b0, b1 = at(pa, i, t0), at(pa, i, t1), at(pb, i, t0), at(pb, i, t1)
                    m.polygon([(s * xa, a0[1], a0[0]), (s * xa, a1[1], a1[0]),
                               (s * xb, b1[1], b1[0]), (s * xb, b0[1], b0[0])], cols.get(i, col), normal=nrm)
        for i in range(n):
            if abs(prof[i][1]) < 1e-6 and abs(prof[(i + 1) % n][1]) < 1e-6:     # the floor under the end
                pts = [(s * x, 0.0, p[i][0]) for x, p in rings]
                pts += [(s * x, 0.0, p[(i + 1) % n][0]) for x, p in reversed(rings)]
                m.polygon(pts, cols.get(i, col), normal=(0, -1, 0))
        cap = []
        for i in range(n):
            cap += [at(rings[-1][1], i, t) for t in ts(i)[:-1]]
        m.polygon([(s * hx, y, z) for z, y in cap], col, normal=(s, 0, 0))
    return rings[-1][1]


def slope_grid(xa, xb, wells, u0, u1):
    """The x and u lines that cut a sloped top with wells into rectangles (slope_with_well)."""
    xs = sorted({xa, xb} | {w[0] for w in wells} | {w[1] for w in wells})
    us = sorted({u0, u1} | {w[2] for w in wells} | {w[3] for w in wells})
    return xs, us


def slope_case(m, prof, k, hx, r, col, wells, wall, floor, depth, cols=None):
    """case() with the sloped top edge k of prof built by slope_with_well(), the pieces
    meeting vertex to vertex. Returns the slope's frame."""
    f = Slope(prof[k], prof[(k + 1) % len(prof)])
    xi = hx - r
    xs, us = slope_grid(-xi, xi, wells, 0.0, f.length)
    case(m, prof, hx, r, col, cols=cols, skip={k}, splits={k: [u / f.length for u in us[1:-1]]},
         xsplits=xs[1:-1])
    slope_with_well(m, f, -xi, xi, wells, col, wall, floor, depth)
    return f


def slope_with_well(m, f, xa, xb, wells, col, wall, floor, depth, u0=0.0, u1=None):
    """The sloped top f from x = xa to xb (u0 .. u1 along it) with the keyboard well cut
    into it [depth] deep: wells = [(wx0, wx1, wu0, wu1)], rectangles that may share edges
    but do not overlap. Built cell by cell of slope_grid(), so every piece meets the next
    vertex to vertex (no T-junctions to crack)."""
    u1 = f.length if u1 is None else u1
    xs, us = slope_grid(xa, xb, wells, u0, u1)

    def inside(x, u):
        return any(w[0] < x < w[1] and w[2] < u < w[3] for w in wells)

    for v0, v1 in zip(us, us[1:]):
        for x0, x1 in zip(xs, xs[1:]):
            f.rect(m, x0, x1, v0, v1, -depth if inside((x0 + x1) / 2, (v0 + v1) / 2) else 0,
                   floor if inside((x0 + x1) / 2, (v0 + v1) / 2) else col)
    e = 1e-3
    for wx0, wx1, wu0, wu1 in wells:
        for x0, x1 in zip(xs, xs[1:]):
            if wx0 <= x0 and x1 <= wx1:
                if not inside((x0 + x1) / 2, wu0 - e):
                    f.quad(m, [(x0, wu0, -depth), (x1, wu0, -depth), (x1, wu0, 0), (x0, wu0, 0)], wall, (0, 1, 0))
                if not inside((x0 + x1) / 2, wu1 + e):
                    f.quad(m, [(x0, wu1, -depth), (x1, wu1, -depth), (x1, wu1, 0), (x0, wu1, 0)], wall, (0, -1, 0))
        for v0, v1 in zip(us, us[1:]):
            if wu0 <= v0 and v1 <= wu1:
                if not inside(wx0 - e, (v0 + v1) / 2):
                    f.quad(m, [(wx0, v0, -depth), (wx0, v1, -depth), (wx0, v1, 0), (wx0, v0, 0)], wall, (1, 0, 0))
                if not inside(wx1 + e, (v0 + v1) / 2):
                    f.quad(m, [(wx1, v0, -depth), (wx1, v1, -depth), (wx1, v1, 0), (wx1, v0, 0)], wall, (-1, 0, 0))


def keycap(m, f, x0, x1, u0, u1, v0, v1, col, inset=0.12):
    """A key cap standing in the well: base x0..x1, u0..u1 at v0, a smaller top at v1."""
    t = (x0 + inset, x1 - inset, u0 + inset * 0.8, u1 - inset * 1.2)
    f.rect(m, t[0], t[1], t[2], t[3], v1, col)
    f.quad(m, [(x0, u0, v0), (x1, u0, v0), (t[1], t[2], v1), (t[0], t[2], v1)], col, (0, -1, 0.3))
    f.quad(m, [(x1, u1, v0), (x0, u1, v0), (t[0], t[3], v1), (t[1], t[3], v1)], col, (0, 1, 0.3))
    f.quad(m, [(x0, u1, v0), (x0, u0, v0), (t[0], t[2], v1), (t[0], t[3], v1)], col, (-1, 0, 0.3))
    f.quad(m, [(x1, u0, v0), (x1, u1, v0), (t[1], t[3], v1), (t[1], t[2], v1)], col, (1, 0, 0.3))


def rows(spec):
    """Keys from rows of widths: spec = [(row, x_start, [w or (w, kind) or ('gap', w)]), ...]
    in key units; row 0 is the front row. Returns [(x, row, w, h, kind)]."""
    out = []
    for row, x, items in spec:
        for it in items:
            if isinstance(it, tuple) and it[0] == 'gap':
                x += it[1]
                continue
            w, kind = it if isinstance(it, tuple) else (it, 'k')
            out.append((x, row, w, 1, kind))
            x += w
    return out


def keyboard(m, f, keys, x0, u0, v0, v1, colors, pitch=KEY_PITCH, gap=KEY_GAP, inset=0.12):
    """Key caps keys [(x, row, w, h, kind)] (key units, row 0 at the front) with their
    front-left corner at x0, u0 of the slope f, standing from v0 up to v1."""
    for x, row, w, h, kind in keys:
        keycap(m, f, x0 + x * pitch + gap / 2, x0 + (x + w) * pitch - gap / 2,
               u0 + row * pitch + gap / 2, u0 + (row + h) * pitch - gap / 2, v0, v1, colors[kind], inset)


def key_wells(rects, x0, u0, pitch=KEY_PITCH, margin=0.25):
    """The well around keys placed like keyboard(): rects [(x0, x1, row0, row1)] in key
    units, the first at the front, each widened by [margin] cm; a later rect starts where
    an earlier one it overlaps ends (an L-shaped well)."""
    out = []
    for a, b, r0, r1 in rects:
        w = [x0 + a * pitch - margin, x0 + b * pitch + margin, u0 + r0 * pitch - margin, u0 + r1 * pitch + margin]
        for o in out:
            if w[0] < o[1] and o[0] < w[1] and w[2] < o[3] and o[2] < w[3]:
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


def circle(cx, cy, r, n=12):
    return [(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def de9(cz, cy, w=2.6, h=1.1):
    """A DE-9 joystick port's outline, wider at the top, centred at (cz, cy) on a side wall."""
    return [(cz - w / 2, cy + h / 2), (cz + w / 2, cy + h / 2), (cz + w / 2 - 0.3, cy - h / 2),
            (cz - w / 2 + 0.3, cy - h / 2)]


def arc(cz, cy, r, a0, a1, n):
    """Points on a circular arc (degrees, a0 -> a1) in the (z, y) plane, both ends included."""
    return [(cz + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


# ------------------------------------------------------------------ the breadbin case
# The VIC-20, C64 and C16 share it: 40.4 x 21.6 cm, a low rounded front, the top one slope
# rising to the back (the keyboard well in its front part), a big round back edge.
BB_HX, BB_HZ = 20.2, 10.8
BB_TILT = 10.0          # slope of the top, degrees
BB_RF, BB_HF = 1.2, 2.5  # front edge radius, height of the straight front face
BB_RB = 3.0              # back edge radius
BB_R = 1.2               # the rounded ends


def breadbin_profile():
    """The side profile (counter-clockwise, (z, y)) and the index of its sloped top edge,
    with that edge's front and back ends."""
    th = math.radians(BB_TILT)
    cf = (BB_HZ - BB_RF, BB_HF)
    s0 = (cf[0] + BB_RF * math.sin(th), cf[1] + BB_RF * math.cos(th))
    zr = -BB_HZ + BB_RB
    t = (s0[0] - zr - BB_RB * math.sin(th)) / math.cos(th)
    yr = s0[1] + t * math.sin(th) - BB_RB * math.cos(th)
    front = arc(cf[0], cf[1], BB_RF, 0, 90 - BB_TILT, 3)
    back = arc(zr, yr, BB_RB, 90 - BB_TILT, 180, 7)
    prof = [(-BB_HZ, 0.0), (BB_HZ, 0.0)] + front + back
    k = 2 + len(front) - 1                  # edge from the front arc's end to the back arc's start
    return prof, k, front[-1], back[0]


# the back's ports by kind: slots (width, y0, y1) and round sockets (radius), centred on x
BB_SLOTS = {'expansion': (6.6, 1.0, 2.0), 'user': (7.8, 1.0, 1.9), 'cassette': (4.2, 1.0, 1.8)}
BB_SOCKETS = {'din': 0.75, 'minidin': 0.5}


def breadbin(m, pal, keys, kb_units, kb_wells, badge, led, ports, back):
    """A breadbin computer. pal: colours by name (body, well, floor, badge, led, port,
    switch and the key kinds); keys: rows() of the keyboard, kb_units wide, in the well
    kb_wells (key units, see key_wells); badge = (x0, x1) of the name plate behind the
    keyboard; led = x of the power light; ports = [(kind, z)] on the right side ('joy',
    'switch', 'power', 'reset'); back = [(kind, x)] on the back (BB_SLOTS, BB_SOCKETS)."""
    prof, k, a, b = breadbin_profile()
    kx0, ku0 = -kb_units * KEY_PITCH / 2, 1.7
    wells = key_wells(kb_wells, kx0, ku0)
    f = slope_case(m, prof, k, BB_HX, BB_R, pal['body'], wells, pal['well'], pal['floor'], 1.0)
    keyboard(m, f, keys, kx0, ku0, -1.0, 1.0, pal)
    # name plate and power light behind the keyboard
    ub = max(w[3] for w in wells) + 0.9
    f.rect(m, badge[0], badge[1], ub, ub + 1.7, 0.03, pal['badge'])
    f.rect(m, led - 0.35, led + 0.35, ub + 0.55, ub + 0.95, 0.05, pal['led'])
    # right side: joystick ports, power switch, power socket, reset
    x = BB_HX
    for kind, z in ports:
        if kind == 'joy':
            side_decal(m, x, de9(z, 1.7), pal['port'])
        elif kind == 'switch':
            side_decal(m, x, [(z - 1.0, 1.1), (z + 1.0, 1.1), (z + 1.0, 2.5), (z - 1.0, 2.5)], pal['port'])
            m.box(x, 1.3, z - 0.75, x + 0.12, 2.3, z + 0.1, pal['switch'], faces={'left': None})
        elif kind == 'power':
            side_decal(m, x, circle(z, 1.8, 0.75, 12), pal['port'])
            side_decal(m, x, circle(z, 1.8, 0.35, 8), pal['body'], lift=0.05)
        elif kind == 'reset':
            side_decal(m, x, circle(z, 1.8, 0.45, 10), pal['port'])
            m.cylinder_x(z, 1.8, 0.3, x, x + 0.12, pal['switch'], segments=10, left=False)
    # back: edge connector slots and round sockets
    z = -BB_HZ
    for kind, x in back:
        if kind in BB_SLOTS:
            w, y0, y1 = BB_SLOTS[kind]
            back_decal(m, z, [(x - w / 2, y0), (x + w / 2, y0), (x + w / 2, y1), (x - w / 2, y1)], pal['port'])
        else:
            back_decal(m, z, circle(x, 1.5, BB_SOCKETS[kind], 12), pal['port'])
    return f, wells
