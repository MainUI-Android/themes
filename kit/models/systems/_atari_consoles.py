# SPDX-License-Identifier: GPL-3.0-or-later
"""Shared parts of the Atari console models (atari2600, atari5200, atari7800, atarixegs):
flat areas on a level top, rows of vent slits, a cartridge well cut into a level top,
the silver band with its rainbow line and a few profile helpers."""
import math

from model import Mat

RAINBOW = [Mat('accent', c) for c in ((228, 176, 40), (232, 120, 34), (214, 52, 40), (150, 40, 120),
                                      (70, 60, 170), (40, 120, 200), (60, 170, 90), (200, 200, 60))]


def arc_zy(cz, cy, r, a0, a1, seg):
    """Points (z, y) on a circle from a0 to a1 degrees (0 = +z, 90 = up), both ends included."""
    return [(cz + r * math.cos(math.radians(a0 + (a1 - a0) * i / seg)),
             cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / seg))) for i in range(seg + 1)]


def top_rect(m, x0, z0, x1, z1, y, col, lift=0.03):
    """A flat area on a level top at height y, facing up."""
    yy = y + lift
    return m.polygon([(x0, yy, z0), (x1, yy, z0), (x1, yy, z1), (x0, yy, z1)], col, normal=(0, 1, 0))


def top_poly(m, pts_xz, y, col, lift=0.03):
    return m.polygon([(x, y + lift, z) for x, z in pts_xz], col, normal=(0, 1, 0))


def top_with_well(m, x0, x1, z0, z1, y, well, col, wall, floor):
    """The level top x0..x1, z0..z1 (z0 at the back) at height y with a rectangular well
    (wx0, wx1, wz0, wz1, depth) cut into it."""
    wx0, wx1, wz0, wz1, dep = well
    for a, b, c, d in ((x0, z0, x1, wz0), (x0, wz1, x1, z1), (x0, wz0, wx0, wz1), (wx1, wz0, x1, wz1)):
        m.polygon([(a, y, b), (c, y, b), (c, y, d), (a, y, d)], col, normal=(0, 1, 0))
    yb = y - dep
    m.polygon([(wx0, yb, wz1), (wx1, yb, wz1), (wx1, y, wz1), (wx0, y, wz1)], wall, normal=(0, 0, -1))
    m.polygon([(wx0, yb, wz0), (wx1, yb, wz0), (wx1, y, wz0), (wx0, y, wz0)], wall, normal=(0, 0, 1))
    m.polygon([(wx0, yb, wz0), (wx0, yb, wz1), (wx0, y, wz1), (wx0, y, wz0)], wall, normal=(1, 0, 0))
    m.polygon([(wx1, yb, wz0), (wx1, yb, wz1), (wx1, y, wz1), (wx1, y, wz0)], wall, normal=(-1, 0, 0))
    m.polygon([(wx0, yb, wz0), (wx1, yb, wz0), (wx1, yb, wz1), (wx0, yb, wz1)], floor, normal=(0, 1, 0))


def vents_top(m, x0, x1, n, z0, z1, y, col, w=0.45):
    """n slits across x0..x1 on a level top, each running from z0 to z1."""
    step = (x1 - x0 - w) / (n - 1)
    for k in range(n):
        x = x0 + k * step
        top_rect(m, x, z0, x + w, z1, y, col)


def rainbow_line(m, x0, x1, z, y, h=0.16, lift=0.05, colors=RAINBOW):
    """A thin line across x0..x1 at depth z on a level top, in the rainbow's colours."""
    k = len(colors)
    for i, c in enumerate(colors):
        top_rect(m, x0 + (x1 - x0) * i / k, z - h / 2, x0 + (x1 - x0) * (i + 1) / k, z + h / 2, y, c, lift)
