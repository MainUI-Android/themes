# SPDX-License-Identifier: GPL-3.0-or-later
"""Shared parts of atari800, atarist, atarijaguar and atarilynx: triangles turned to face
a given way, and a body whose top is a height field over a plan with a curved front."""
import math


def smooth(e0, e1, x):
    """0 below e0, 1 above e1, a smooth step between."""
    if e1 == e0:
        return 1.0 if x >= e1 else 0.0
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


def tri_to(m, a, b, c, col, out):
    """Triangle a, b, c wound to face the direction out."""
    u = (b[0] - a[0], b[1] - a[1], b[2] - a[2])
    v = (c[0] - a[0], c[1] - a[1], c[2] - a[2])
    n = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
    if n[0] * out[0] + n[1] * out[1] + n[2] * out[2] < 0:
        b, c = c, b
    return m.tri(a, b, c, col)


def quad_to(m, a, b, c, d, col, out):
    return tri_to(m, a, b, c, col, out) + tri_to(m, a, c, d, col, out)


def heightfield(m, xs, zs, zf, h, col, colfn=None, wall=None, base=0.0, nfront=6):
    """A body standing on y = base: its plan runs x = xs[0] .. xs[-1], from the back
    z = zs[0] to the front zf(x); rows zs (increasing) are fixed depths, then nfront
    rows share the rest out to zf(x). Its top is y = h(x, z), its walls drop straight
    from the top's edge. colfn(x, z) colours a top cell (None = col); wall colours the
    walls. Returns the grid of top points [row][column]."""
    zl = zs[-1]
    grid = []
    for k in range(len(zs) + nfront):
        row = []
        for x in xs:
            if k < len(zs):
                z = zs[k]
            else:
                z = zl + (zf(x) - zl) * (k - len(zs) + 1) / nfront
            row.append((x, h(x, z), z))
        grid.append(row)
    up = (0, 1, 0)
    for k in range(len(grid) - 1):
        for i in range(len(xs) - 1):
            a, b, c, d = grid[k][i], grid[k][i + 1], grid[k + 1][i + 1], grid[k + 1][i]
            cx, cz = (a[0] + c[0]) / 2, (a[2] + c[2]) / 2
            cc = (colfn(cx, cz) if colfn else None) or col
            # split along the flatter diagonal
            if abs(a[1] - c[1]) <= abs(b[1] - d[1]):
                quad_to(m, a, b, c, d, cc, up)
            else:
                quad_to(m, b, c, d, a, cc, up)
    wc = wall or col
    edge = ([(grid[0][i], (0, 0, -1)) for i in range(len(xs))] +
            [(grid[k][-1], (1, 0, 0)) for k in range(len(grid))] +
            [(grid[-1][i], (0, 0, 1)) for i in range(len(xs) - 1, -1, -1)] +
            [(grid[k][0], (-1, 0, 0)) for k in range(len(grid) - 1, -1, -1)])
    for (p, n), (q, _) in zip(edge, edge[1:]):
        if p == q:
            continue
        mx, mz = (p[0] + q[0]) / 2, (p[2] + q[2]) / 2
        # outwards: away from the plan's middle
        out = (q[2] - p[2], 0, -(q[0] - p[0]))
        if out[0] * mx + out[2] * (mz - (zs[0] + zf(0)) / 2) < 0:
            out = (-out[0], 0, -out[2])
        quad_to(m, (p[0], base, p[2]), (q[0], base, q[2]), (q[0], q[1], q[2]), (p[0], p[1], p[2]), wc, out)
    pts = [(p[0], base, p[2]) for p, _ in edge[:-1]]
    clean = [p for i, p in enumerate(pts) if p != pts[i - 1]]
    m.polygon(clean, wc, normal=(0, -1, 0))
    return grid


def superellipse_front(hx, zs, depth, p):
    """zf(x) for a front that bulges [depth] cm forward of zs, as a superellipse of
    power p across the half width hx."""
    def zf(x):
        t = min(1.0, abs(x) / hx)
        return zs + depth * (1 - t ** p) ** (1.0 / p)
    return zf


def ngon(cx, cy, r, n, rot=0.0):
    return [(cx + r * math.cos(math.radians(rot + 360.0 * i / n)),
             cy + r * math.sin(math.radians(rot + 360.0 * i / n))) for i in range(n)]
