# SPDX-License-Identifier: GPL-3.0-or-later
"""Shared parts of the NEC models: lofted solids with rounded corners (the
TurboGrafx-16 and SuperGrafx bodies), arcs, n-gons and slope strips."""
import math


def arc(cx, cz, rx, rz, a0, a1, seg):
    """Points on an elliptical arc from angle a0 to a1 (degrees), seg + 1 points."""
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / seg)),
             cz + rz * math.sin(math.radians(a0 + (a1 - a0) * i / seg))) for i in range(seg + 1)]


def ngon(cx, cy, r, n, rot=0.0, ry=None):
    ry = r if ry is None else ry
    return [(cx + r * math.cos(math.radians(rot + 360.0 * i / n)),
             cy + ry * math.sin(math.radians(rot + 360.0 * i / n))) for i in range(n)]


def rrect(x0, z0, x1, z1, r, seg=3, rf=None):
    """Plan outline (x, z) of a rounded rectangle, CCW seen from above; [rf]
    is the radius of the two front (+z) corners when it differs."""
    rf = r if rf is None else rf
    return (arc(x1 - rf, z1 - rf, rf, rf, 90, 0, seg) + arc(x1 - r, z0 + r, r, r, 0, -90, seg)
            + arc(x0 + r, z0 + r, r, r, 270, 180, seg) + arc(x0 + rf, z1 - rf, rf, rf, 180, 90, seg))


def end_ring(side, xin, xout, z0, z1, r, seg=3, rf=None):
    """Plan outline of one end of a body cut square at x = xin (open there);
    the outer end at xout has rounded corners. side -1: left end, +1: right."""
    rf = r if rf is None else rf
    if side < 0:
        return ([(xin, z0)] + arc(xout + r, z0 + r, r, r, 270, 180, seg)
                + arc(xout + rf, z1 - rf, rf, rf, 180, 90, seg) + [(xin, z1)])
    return ([(xin, z1)] + arc(xout - rf, z1 - rf, rf, rf, 90, 0, seg)
            + arc(xout - r, z0 + r, r, r, 0, -90, seg) + [(xin, z0)])


def loft(m, rings, color, closed=True, top=None, bottom=None, skip=None, band_colors=None):
    """Side bands between rings [(y, [(x, z)...])...] of equal point count,
    plus the top cap (and the bottom cap unless bottom is False). Faces point
    away from the ring's centre. [band_colors] gives a colour per band."""
    n = len(rings[0][1])
    cx = sum(p[0] for p in rings[0][1]) / n
    cz = sum(p[1] for p in rings[0][1]) / n
    for k, ((ya, ra), (yb, rb)) in enumerate(zip(rings, rings[1:])):
        col = band_colors[k] if band_colors else color
        for i in range(n if closed else n - 1):
            j = (i + 1) % n
            pts = [(ra[i][0], ya, ra[i][1]), (ra[j][0], ya, ra[j][1]), (rb[j][0], yb, rb[j][1]),
                   (rb[i][0], yb, rb[i][1])]
            if skip and skip(pts):
                continue
            if ra[i] == ra[j] and rb[i] == rb[j]:
                continue
            mx = sum(p[0] for p in pts) / 4 - cx
            mz = sum(p[2] for p in pts) / 4 - cz
            ex, ez = (ra[j][0] - ra[i][0]) or (rb[j][0] - rb[i][0]), (ra[j][1] - ra[i][1]) or (rb[j][1] - rb[i][1])
            nx, nz = ez, -ex
            if nx * mx + nz * mz < 0:
                nx, nz = -nx, -nz
            m.polygon(pts, col, normal=(nx, 0, nz))
    if top is not False:
        m.polygon([(x, rings[-1][0], z) for x, z in rings[-1][1]], top or color, normal=(0, 1, 0))
    if bottom is not False:
        m.polygon([(x, rings[0][0], z) for x, z in rings[0][1]], bottom or color, normal=(0, -1, 0))


def strip(m, a, b, t0, t1, x0, x1, color, normal, lift=0.03):
    """A strip across a slope from point a = (y, z) to b = (y, z), fractions
    t0..t1 of the way, from x0 to x1, lifted along [normal] (ny, nz)."""
    ny, nz = normal
    l = math.hypot(ny, nz)
    ny, nz = ny / l * lift, nz / l * lift
    (ya, za), (yb, zb) = [(a[0] + (b[0] - a[0]) * t + ny, a[1] + (b[1] - a[1]) * t + nz) for t in (t0, t1)]
    return m.polygon([(x0, ya, za), (x1, ya, za), (x1, yb, zb), (x0, yb, zb)], color, normal=(0, normal[0], normal[1]))
