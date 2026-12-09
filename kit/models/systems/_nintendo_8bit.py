# SPDX-License-Identifier: GPL-3.0-or-later
"""Shared helpers for the Nintendo 8-bit models (nes, fds): flat areas on the side and back
walls, inward-facing wells and rows of ribs. Not a system itself."""


def side(m, x, sgn, z0, y0, z1, y1, color, lift=0.02):
    """A flat area on a side wall at x facing sgn (+1 right, -1 left), z0..z1, y0..y1."""
    x += sgn * lift
    return m.polygon([(x, y0, z0), (x, y0, z1), (x, y1, z1), (x, y1, z0)], color, normal=(sgn, 0, 0))


def back(m, z, x0, y0, x1, y1, color, lift=0.02):
    """A flat area on a back wall at z (facing -Z), x0..x1, y0..y1."""
    z -= lift
    return m.polygon([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], color, normal=(0, 0, -1))


def inward(m, ids):
    """Turn these triangles to face the other way: a box seen from inside (a slot's well)."""
    for t in ids:
        i0, i1, i2, c = m.tris[t]
        m.tris[t] = (i1, i0, i2, c)
    return ids


def ribs_xz(m, x0, x1, z0, z1, n, y, h, rib, gap, fill=0.5):
    """n ribs across x0..x1, spread over z0 (front) .. z1, standing h above a floor at y:
    the floor between them [gap], the ribs [rib], each [fill] of the pitch deep."""
    out = m.decal_xz([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], y, gap, lift=0)
    pitch = (z0 - z1) / n
    for i in range(n):
        za = z0 - i * pitch - pitch * (1 - fill) / 2
        out += m.box(x0, y, za - pitch * fill, x1, y + h, za, rib, faces={'bottom': None})
    return out
