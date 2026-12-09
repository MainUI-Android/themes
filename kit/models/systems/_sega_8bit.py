# SPDX-License-Identifier: GPL-3.0-or-later
"""Shared helpers of the Sega 8-bit family models (mastersystem, sg-1000, gamegear, pico).
Not a system itself."""
import math


def face(m, pts, col, out):
    """A planar polygon (3D points, simple) wound to face the [out] direction."""
    nx = ny = nz = 0.0
    for i in range(len(pts)):
        p, q = pts[i], pts[(i + 1) % len(pts)]
        nx += (p[1] - q[1]) * (p[2] + q[2])
        ny += (p[2] - q[2]) * (p[0] + q[0])
        nz += (p[0] - q[0]) * (p[1] + q[1])
    if nx * out[0] + ny * out[1] + nz * out[2] < 0:
        nx, ny, nz = -nx, -ny, -nz
    return m.polygon(pts, col, normal=(nx, ny, nz))


def arc(cx, cy, r, a0, a1, seg):
    """Points on a circular arc from angle a0 to a1 (degrees), both ends included."""
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / seg)),
             cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / seg))) for i in range(seg + 1)]


def circle(cx, cy, r, seg=16):
    return [(cx + r * math.cos(2 * math.pi * i / seg), cy + r * math.sin(2 * math.pi * i / seg)) for i in range(seg)]


class Plane:
    """A sloped flat surface: the plane through the line (y0 at z0) and (y1 at z1), level in x.
    pt(x, z, lift) is the point on it above (x, z), lifted [lift] cm along its normal."""

    def __init__(self, z0, y0, z1, y1):
        self.z0, self.y0 = z0, y0
        self.k = (y1 - y0) / (z1 - z0)          # rise per cm in z
        l = math.sqrt(1 + self.k * self.k)
        self.n = (0.0, 1.0 / l, -self.k / l)

    def y(self, z):
        return self.y0 + (z - self.z0) * self.k

    def pt(self, x, z, lift=0.0):
        return (x, self.y(z) + lift * self.n[1], z + lift * self.n[2])

    def poly(self, m, pts, col, lift=0.02):
        """a flat (x, z) outline on the plane, lifted"""
        return face(m, [self.pt(x, z, lift) for x, z in pts], col, self.n)

    def rect(self, m, x0, z0, x1, z1, col, lift=0.02):
        return self.poly(m, [(x0, z0), (x1, z0), (x1, z1), (x0, z1)], col, lift)

    def block(self, m, pts, h, col, top=None, lift=0.0):
        """a raised block standing on the plane: the (x, z) outline, [h] cm high along the normal"""
        top_pts = [self.pt(x, z, lift + h) for x, z in pts]
        bot_pts = [self.pt(x, z, lift) for x, z in pts]
        out = face(m, top_pts, top or col, self.n)
        n = len(pts)
        cx = sum(p[0] for p in pts) / n
        cz = sum(p[1] for p in pts) / n
        for i in range(n):
            a, b = i, (i + 1) % n
            mx = (pts[a][0] + pts[b][0]) / 2 - cx
            mz = (pts[a][1] + pts[b][1]) / 2 - cz
            out += face(m, [bot_pts[a], bot_pts[b], top_pts[b], top_pts[a]], col, (mx, 0.0, mz))
        return out
