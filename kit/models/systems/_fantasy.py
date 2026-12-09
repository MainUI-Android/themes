# SPDX-License-Identifier: GPL-3.0-or-later
"""Shared parts of the fantasy consoles (pico-8, tic80, wasm4, lowresnx, vircon32) and the
Uzebox: chamfered blocks (voxels), rounded slabs (tiles, keys, cases), pixel art laid on
a face, rounded outlines and the faces between them. Not a system itself."""
import math


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def arc(cx, cy, r, a0, a1, seg):
    """Points on a circle from a0 to a1 degrees, both ends included."""
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / seg)),
             cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / seg))) for i in range(seg + 1)]


def rounded(x0, y0, x1, y1, r, seg=4):
    """A rounded rectangle, counter-clockwise, 4 * (seg + 1) points, so two made with the
    same seg match point for point."""
    r = max(1e-3, min(r, (x1 - x0) / 2 - 1e-3, (y1 - y0) / 2 - 1e-3))
    return (arc(x1 - r, y0 + r, r, 270, 360, seg) + arc(x1 - r, y1 - r, r, 0, 90, seg) +
            arc(x0 + r, y1 - r, r, 90, 180, seg) + arc(x0 + r, y0 + r, r, 180, 270, seg))


def fan(m, pts, col, normal=(0, 1, 0)):
    """A flat convex polygon (3D points) facing [normal], as a fan round its centre: no
    long slivers, whose rounded normals would draw false edges."""
    n = len(pts)
    c = tuple(sum(p[k] for p in pts) / n for k in range(3))
    a, b = pts[0], pts[1]
    u = (a[0] - c[0], a[1] - c[1], a[2] - c[2])
    v = (b[0] - c[0], b[1] - c[1], b[2] - c[2])
    w = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
    if w[0] * normal[0] + w[1] * normal[1] + w[2] * normal[2] < 0:
        pts = pts[::-1]
    ids = []
    for i in range(n):
        ids += m.tri(c, pts[i], pts[(i + 1) % n], col)
    return ids


def ring(m, outer, inner, put, normal, col):
    """The flat band between two outlines with as many points each (counter-clockwise in
    their 2D space): put(u, v) -> (x, y, z) maps a 2D point onto the face, which faces
    [normal]."""
    n = len(outer)
    ids = []
    for i in range(n):
        j = (i + 1) % n
        ids += m.polygon([put(*outer[i]), put(*outer[j]), put(*inner[j]), put(*inner[i])], col, normal=normal)
    return ids


def tube(m, pts, put0, put1, col, inward=False):
    """The walls between one outline mapped by put0 and the same outline mapped by put1
    (e.g. a recess from a face down to its floor); facing out of the outline, or into it
    with [inward]."""
    n = len(pts)
    ids = []
    for i in range(n):
        a, b = pts[i], pts[(i + 1) % n]
        q = [put0(*a), put0(*b), put1(*b), put1(*a)]
        # the edge's outward normal in 2D (counter-clockwise outline) is (ey, -ex)
        ex, ey = b[0] - a[0], b[1] - a[1]
        o2, a3 = put0(a[0] + ey, a[1] - ex), put0(*a)
        out = (o2[0] - a3[0], o2[1] - a3[1], o2[2] - a3[2])
        if inward:
            out = (-out[0], -out[1], -out[2])
        ids += m.polygon(q, col, normal=out)
    return ids


def block(m, x0, y0, z0, x1, y1, z1, b, col, faces=None):
    """A box with every edge chamfered by b (a voxel, a key, a tile). [faces] may colour
    the main faces: {'front', 'back', 'left', 'right', 'top', 'bottom'} -> colour, or None
    to leave one out (its chamfers stay)."""
    faces = faces or {}
    lo, hi = (x0, y0, z0), (x1, y1, z1)
    ids = []

    def P(sx, sy, sz, ax):
        # the corner (sx, sy, sz) of the box (each -1 or 1), pulled in by b along every
        # axis except ax (the face's own axis)
        p = []
        for k, s in enumerate((sx, sy, sz)):
            v = hi[k] if s > 0 else lo[k]
            if k != ax:
                v -= s * b
            p.append(v)
        return tuple(p)

    names = {(0, 1): 'right', (0, -1): 'left', (1, 1): 'top', (1, -1): 'bottom', (2, 1): 'front', (2, -1): 'back'}
    # main faces
    for (ax, s), name in names.items():
        c = faces.get(name, col)
        if name in faces and c is None:
            continue
        o = [k for k in range(3) if k != ax]
        pts = []
        for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            sg = [0, 0, 0]
            sg[ax], sg[o[0]], sg[o[1]] = s, su, sv
            pts.append(P(sg[0], sg[1], sg[2], ax))
        n = [0, 0, 0]
        n[ax] = s
        ids += m.polygon(pts, c, normal=tuple(n))
    # edge chamfers
    for a1 in range(3):
        for a2 in range(a1 + 1, 3):
            a3 = 3 - a1 - a2
            for s1 in (-1, 1):
                for s2 in (-1, 1):
                    pts = []
                    for s3, first in ((-1, a1), (1, a1), (1, a2), (-1, a2)):
                        sg = [0, 0, 0]
                        sg[a1], sg[a2], sg[a3] = s1, s2, s3
                        pts.append(P(sg[0], sg[1], sg[2], first))
                    n = [0, 0, 0]
                    n[a1], n[a2] = s1, s2
                    ids += m.polygon(pts, col, normal=tuple(n))
    # corners
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                pts = [P(sx, sy, sz, 0), P(sx, sy, sz, 1), P(sx, sy, sz, 2)]
                ids += m.polygon(pts, col, normal=(sx, sy, sz))
    return ids


def runs(rows, chars):
    """Horizontal runs of the pixel-art [rows] (strings, the top row first) made of any of
    [chars]: (col0, col1, row, char) with col1 exclusive."""
    out = []
    for j, row in enumerate(rows):
        i = 0
        while i < len(row):
            if row[i] in chars:
                k = i
                while k < len(row) and row[k] == row[i]:
                    k += 1
                out.append((i, k, j, row[i]))
                i = k
            else:
                i += 1
    return out


def pixels_xy(m, rows, x0, y1, cell, z, colors, lift=0.03):
    """Pixel art on a +Z facing face at depth z, its top-left corner at (x0, y1): each
    character in [colors] ({char: Mat}) drawn as cell x cell squares, runs merged."""
    ids = []
    for i, k, j, ch in runs(rows, ''.join(colors)):
        ids += m.decal_xy(rect(x0 + i * cell, y1 - (j + 1) * cell, x0 + k * cell, y1 - j * cell), z,
                          colors[ch], lift=lift)
    return ids


def slab(m, x0, z0, x1, z1, r, y0, y1, col, bevel=0.0, drop=None, top=None, side=None, bottom=False, seg=3):
    """A rounded box (vertical corners of radius r) from y0 to y1 with its top edge bevelled
    [bevel] cm in and [drop] cm down (default 45 degrees; a shallow bevel under 38 degrees
    keeps a single edge line). Returns the top's outline (x, z)."""
    drop = bevel if drop is None else drop
    out = rounded(x0, z0, x1, z1, r, seg)
    yb = y1 - drop
    m.prism(out, y0, yb, col, top=False, bottom=col if bottom else False, side=side)
    if bevel <= 0:
        fan(m, [(x, y1, z) for x, z in out], top or col)
        return out
    inn = rounded(x0 + bevel, z0 + bevel, x1 - bevel, z1 - bevel, max(0.02, r - bevel), seg)
    n = len(out)
    for i in range(n):
        a, b = out[i], out[(i + 1) % n]
        ex, ez = b[0] - a[0], b[1] - a[1]
        l = math.hypot(ex, ez) or 1.0
        # outward in (x, z) for a counter-clockwise outline is (ez, -ex)
        normal = (ez / l * drop, bevel, -ex / l * drop)
        m.polygon([(a[0], yb, a[1]), (b[0], yb, b[1]), (inn[(i + 1) % n][0], y1, inn[(i + 1) % n][1]),
                   (inn[i][0], y1, inn[i][1])], side or col, normal=normal)
    fan(m, [(x, y1, z) for x, z in inn], top or col)
    return inn
