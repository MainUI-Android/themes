# SPDX-License-Identifier: GPL-3.0-or-later
"""Shared shapes for the Game Boy family models (gbc, gba, pokemonmini). Not a system itself."""
import math


def arc(cx, cy, r, a0, a1, seg):
    """Points on a circle from a0 to a1 degrees, both ends included."""
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / seg)),
             cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / seg))) for i in range(seg + 1)]


def circle(cx, cy, r, n=12, a0=0.0):
    return [(cx + r * math.cos(math.radians(a0 + 360.0 * i / n)),
             cy + r * math.sin(math.radians(a0 + 360.0 * i / n))) for i in range(n)]


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def turned(pts, cx, cy, deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return [(cx + x * c - y * s, cy + x * s + y * c) for x, y in pts]


def pill(cx, cy, length, thick, deg=0.0, seg=3):
    """A rounded bar [length] long, [thick] thick, centred on (cx, cy), turned [deg]."""
    r, half = thick / 2, length / 2 - thick / 2
    pts = arc(half, 0, r, -90, 90, seg) + arc(-half, 0, r, 90, 270, seg)
    return turned(pts, cx, cy, deg)


def clip_y(poly, y, above=True):
    """The part of a convex polygon above (or below) the line at height y."""
    out = []
    n = len(poly)
    for i in range(n):
        a, b = poly[i], poly[(i + 1) % n]
        ina = a[1] >= y if above else a[1] <= y
        inb = b[1] >= y if above else b[1] <= y
        if ina:
            out.append(a)
        if ina != inb:
            t = (y - a[1]) / (b[1] - a[1])
            out.append((a[0] + t * (b[0] - a[0]), y))
    return out


def rolled_front(m, outline, zf, zb, y_roll, drop, color, side=None):
    """A flat body facing +Z from zb to zf whose front face turns back below y_roll,
    reaching zf - drop at the bottom edge (y = 0): the outline's top part flat, the band
    below it a sloped plane, the side walls following both. [outline]: convex,
    counter-clockwise seen from +Z, standing on y = 0."""
    def zf_at(y):
        return zf if y >= y_roll else zf - drop * (y_roll - y) / y_roll
    up = clip_y(outline, y_roll, True)
    lo = clip_y(outline, y_roll, False)
    m.polygon([(x, y, zf) for x, y in up], color, normal=(0, 0, 1))
    n = (0.0, drop / y_roll, 1.0)
    m.polygon([(x, y, zf_at(y)) for x, y in lo], color, normal=n)
    pts = sorted_ring(outline, y_roll)
    k = len(pts)
    for i in range(k):
        (xa, ya), (xb, yb) = pts[i], pts[(i + 1) % k]
        m.quad((xa, ya, zf_at(ya)), (xa, ya, zb), (xb, yb, zb), (xb, yb, zf_at(yb)), side or color)


def sorted_ring(outline, y):
    """[outline] with the two points where it crosses height y added, in order."""
    out = []
    n = len(outline)
    for i in range(n):
        a, b = outline[i], outline[(i + 1) % n]
        out.append(a)
        if (a[1] - y) * (b[1] - y) < 0:
            t = (y - a[1]) / (b[1] - a[1])
            out.append((a[0] + t * (b[0] - a[0]), y))
    return out


def hex_holes(cx, cy, radius, pitch):
    """Centres of a hexagonal grid of holes inside a circle."""
    out = []
    rows = int(radius / (pitch * 0.866)) + 1
    for j in range(-rows, rows + 1):
        yy = j * pitch * 0.866
        off = pitch / 2 if j % 2 else 0.0
        for i in range(-rows - 1, rows + 2):
            xx = i * pitch + off
            if math.hypot(xx, yy) <= radius + 1e-6:
                out.append((cx + xx, cy + yy))
    return out
