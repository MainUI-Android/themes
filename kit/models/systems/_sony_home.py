# SPDX-License-Identifier: GPL-3.0-or-later
"""Shared parts of the Sony home console models (psx, ps2, ps3): decals on any face, rows of
vent slots, the PlayStation controller port and memory card slot (the same on the PS1 and the
PS2), side profiles extruded across X, and circles in the top plane. Builds on _sony. Not a
system itself."""
import math

from models import module

S = module('_sony')
rect, rrect, circle, arc, pill = S.rect, S.rrect, S.circle, S.arc, S.pill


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


def top(m, pts, y, color, lift=0.02):
    """A flat area on an upward face at height y ((x, z) points)."""
    return m.polygon([(x, y + lift, z) for x, z in pts], color, normal=(0, 1, 0))


def profile_x(m, prof, x0, x1, cols, skip=(), ends=None):
    """A side profile [prof] ((z, y) points, counter-clockwise with +z to the right and +y up)
    extruded across x0..x1: one colour per edge in [cols] (or one colour); [skip] leaves
    edges out; [ends] colours the two end faces (None = cols' first colour, False = open)."""
    n = len(prof)
    if not isinstance(cols, (list, tuple)) or hasattr(cols, 'role'):
        cols = [cols] * n
    out = []
    for i in range(n):
        if i in skip:
            continue
        (za, ya), (zb, yb) = prof[i], prof[(i + 1) % n]
        out += m.polygon([(x0, ya, za), (x1, ya, za), (x1, yb, zb), (x0, yb, zb)], cols[i],
                         normal=(0, -(zb - za), yb - ya))
    if ends is not False:
        ec = ends or cols[0]
        out += m.polygon([(x1, y, z) for z, y in prof], ec, normal=(1, 0, 0))
        out += m.polygon([(x0, y, z) for z, y in prof], ec, normal=(-1, 0, 0))
    return out


def slots(n, a0, a1, w):
    """[n] slots of width [w] spread evenly over a0..a1: [(start, end)]."""
    step = (a1 - a0 - w) / max(1, n - 1)
    return [(a0 + k * step, a0 + k * step + w) for k in range(n)]


def controller_port(cx, y0, w, h, cut=0.45):
    """The PlayStation controller socket: a wide slot with its two top corners cut off."""
    return [(cx - w / 2, y0), (cx + w / 2, y0), (cx + w / 2, y0 + h - cut), (cx + w / 2 - cut, y0 + h),
            (cx - w / 2 + cut, y0 + h), (cx - w / 2, y0 + h - cut)]


def disc_xz(cx, cz, r, n, a0=0.0):
    """A circle in the top plane, (x, z) points, vertex 0 at +x."""
    return [(cx + r * math.cos(a0 + 2 * math.pi * i / n), cz + r * math.sin(a0 + 2 * math.pi * i / n))
            for i in range(n)]
