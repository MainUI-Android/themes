# SPDX-License-Identifier: GPL-3.0-or-later
"""Shared parts of the arcade cabinet models (arcade, mame, mame2003) and their neighbours
(daphne, alg): ball tops, joysticks, buttons, profile clipping. Not a system itself."""
import math

from model import Model


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def circle(cx, cy, r, n, a0=0.0):
    """n points round a circle (counter-clockwise), the first at angle a0 (degrees)."""
    return [(cx + r * math.cos(math.radians(a0 + 360.0 * i / n)),
             cy + r * math.sin(math.radians(a0 + 360.0 * i / n))) for i in range(n)]


def arc(cx, cy, r, a0, a1, seg):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / seg)),
             cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / seg))) for i in range(seg + 1)]


def clip(poly, a, b, c):
    """Keep the part of a 2D polygon where a*u + b*v <= c (Sutherland-Hodgman)."""
    out = []
    n = len(poly)
    for i in range(n):
        p, q = poly[i], poly[(i + 1) % n]
        fp, fq = a * p[0] + b * p[1] - c, a * q[0] + b * q[1] - c
        if fp <= 0:
            out.append(p)
        if (fp < 0 < fq) or (fq < 0 < fp):
            t = fp / (fp - fq)
            out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
    return out


def then(*fns):
    """Compose point transforms, applied left to right."""
    def f(p):
        for g in fns:
            p = g(p)
        return p
    return f


def ball(m, cx, cy, cz, r, color, lon=8, lat=4):
    """A low-poly sphere (a joystick's ball top)."""
    out = []
    rings = []
    for j in range(1, lat):
        a = math.pi * j / lat
        rings.append([(cx + r * math.sin(a) * math.cos(2 * math.pi * (i + 0.5 * j) / lon),
                       cy + r * math.cos(a),
                       cz + r * math.sin(a) * math.sin(2 * math.pi * (i + 0.5 * j) / lon)) for i in range(lon)])
    top, bot = (cx, cy + r, cz), (cx, cy - r, cz)

    def face(a, b, c):
        nrm = ((b[1] - a[1]) * (c[2] - a[2]) - (b[2] - a[2]) * (c[1] - a[1]),
               (b[2] - a[2]) * (c[0] - a[0]) - (b[0] - a[0]) * (c[2] - a[2]),
               (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]))
        g = [(a[k] + b[k] + c[k]) / 3 - (cx, cy, cz)[k] for k in range(3)]
        if nrm[0] * g[0] + nrm[1] * g[1] + nrm[2] * g[2] < 0:
            b, c = c, b
        return m.tri(a, b, c, color)
    for i in range(lon):
        k = (i + 1) % lon
        out += face(top, rings[0][i], rings[0][k])
        out += face(bot, rings[-1][k], rings[-1][i])
        for j in range(len(rings) - 1):
            out += face(rings[j][i], rings[j + 1][i], rings[j + 1][k])
            out += face(rings[j][i], rings[j + 1][k], rings[j][k])
    return out


def joystick(m, x, z, top, shaft, washer=None, r=1.9, h=6.0, y=0.0):
    """A ball-top joystick standing on a panel at height y (panel-local: y up)."""
    out = []
    if washer is not None:
        out += m.cylinder(x, z, r * 1.15, y, y + 0.25, washer, segments=8, bottom=False)
    out += m.cylinder(x, z, 0.5, y, y + h - r * 0.7, shaft, segments=6, top=False, bottom=False)
    out += ball(m, x, y + h, z, r, top)
    return out


def button(m, x, z, color, r=1.5, h=0.9, y=0.0, seg=10):
    """A round push button standing on a panel at height y (panel-local)."""
    return m.cylinder(x, z, r, y, y + h, color, segments=seg, bottom=False)


def panel(m, build, cy, cz, tilt, turn=0.0):
    """Build panel-local geometry (`build()` returns triangle ids, y up, centred on
    0, 0, 0), tip it back by `tilt` degrees about X, turn it by `turn` about Y and
    move it to (0, cy, cz)."""
    ids = build()
    m.transform(ids, then(Model.rot_x(tilt), Model.rot_y(turn), Model.move(0.0, cy, cz)))
    return ids


def side_profile(m, prof, x0, x1, color, edge=None):
    """A cabinet side panel: the (z, y) profile extruded from x0 to x1, its edge
    (T-molding) in `edge`."""
    return m.extrude_yz(prof, x0, x1, color, side=edge)


def slanted(m, p0, p1, pts, color, lift):
    """A flat area on the plane through the profile edge p0 -> p1 ((z, y), seen
    from the front): pts are (x, t), t 0 at p0 .. 1 at p1."""
    (za, ya), (zb, yb) = p0, p1
    ln = math.hypot(zb - za, yb - ya)
    n = (0.0, (za - zb) / ln, (yb - ya) / ln)
    if n[2] < 0 or (abs(n[2]) < 1e-9 and n[1] < 0):
        n = (0.0, -n[1], -n[2])
    return m.polygon([(x, ya + (yb - ya) * t + n[1] * lift, za + (zb - za) * t + n[2] * lift)
                      for x, t in pts], color, normal=n)


def srect(m, p0, p1, x0, t0, x1, t1, color, lift):
    return slanted(m, p0, p1, [(x0, t0), (x1, t0), (x1, t1), (x0, t1)], color, lift)
