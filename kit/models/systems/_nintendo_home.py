# SPDX-License-Identifier: GPL-3.0-or-later
"""Shared shapes for the Nintendo home console models (n64, n64dd, gc, wii, switch):
rounded outlines and lofts (rings of points joined into a closed, outward-facing skin).
Not a system itself."""
import math


def arc(cx, cy, r, a0, a1, seg):
    """Points on a circle from a0 to a1 degrees, both ends included."""
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / seg)),
             cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / seg))) for i in range(seg + 1)]


def circle(cx, cy, r, n=16, a0=0.0):
    return [(cx + r * math.cos(math.radians(a0 + 360.0 * i / n)),
             cy + r * math.sin(math.radians(a0 + 360.0 * i / n))) for i in range(n)]


def rrect(x0, y0, x1, y1, radii, seg=3):
    """A rounded rectangle, counter-clockwise from the (x1, y1) corner. radii: one radius or
    four, for the corners (x1, y1), (x0, y1), (x0, y0), (x1, y0); seg: one count or four.
    The point count depends only on seg, so insets of one outline loft together."""
    if not isinstance(radii, (tuple, list)):
        radii = (radii,) * 4
    if not isinstance(seg, (tuple, list)):
        seg = (seg,) * 4
    lim = min(x1 - x0, y1 - y0) / 2
    pts = []
    for (cx, cy, sx, sy, a0), r, s in zip(((x1, y1, -1, -1, 0), (x0, y1, 1, -1, 90),
                                           (x0, y0, 1, 1, 180), (x1, y0, -1, 1, 270)), radii, seg):
        r = max(0.05, min(r, lim))
        pts += arc(cx + sx * r, cy + sy * r, r, a0, a0 + 90, s)
    return pts


def ring_xz(outline, y):
    return [(x, y, z) for x, z in outline]


def ring_xy(outline, z):
    return [(x, y, z) for x, y in outline]


def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _newell(pts):
    nx = ny = nz = 0.0
    for i in range(len(pts)):
        p, q = pts[i], pts[(i + 1) % len(pts)]
        nx += (p[1] - q[1]) * (p[2] + q[2])
        ny += (p[2] - q[2]) * (p[0] + q[0])
        nz += (p[0] - q[0]) * (p[1] + q[1])
    return (nx, ny, nz)


def _centre(pts):
    n = float(len(pts))
    return (sum(p[0] for p in pts) / n, sum(p[1] for p in pts) / n, sum(p[2] for p in pts) / n)


def loft(m, rings, color, cap0=True, cap1=True, bands=None):
    """Join rings (equal-length lists of 3D points, each flat) into one skin facing outwards,
    the first ring to the last. cap0 / cap1 close the ends (True: [color], a Mat: that colour,
    False: open). bands: a colour per band between rings (None = [color])."""
    d = _sub(_centre(rings[-1]), _centre(rings[0]))
    nr = _newell(rings[0])
    if nr[0] * d[0] + nr[1] * d[1] + nr[2] * d[2] < 0:
        rings = [list(reversed(r)) for r in rings]
    out = []
    n = len(rings[0])
    for k in range(len(rings) - 1):
        a, b = rings[k], rings[k + 1]
        col = bands[k] if bands and bands[k] is not None else color
        for i in range(n):
            j = (i + 1) % n
            out += m.quad(a[i], a[j], b[j], b[i], col)
    for ring, cap, sgn in ((rings[0], cap0, -1), (rings[-1], cap1, 1)):
        if cap is not False:
            out += m.polygon(ring, color if cap is True else cap, normal=(sgn * d[0], sgn * d[1], sgn * d[2]))
    return out


def bevel_rings(outline, y0, y1, r, steps=3, base=None):
    """Rings (bottom to top) of an upright slab from y0 to y1 whose top edge is rounded with
    radius r; outline(inset) gives the plan (x, z) shrunk by inset. base: inset at y0."""
    rings = [ring_xz(outline(base or 0.0), y0)]
    for k in range(steps + 1):
        a = math.radians(90.0 * k / steps)
        rings.append(ring_xz(outline(r * (1 - math.cos(a))), y1 - r + r * math.sin(a)))
    return rings


def turned(pts, cx, cy, deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return [(cx + (x - cx) * c - (y - cy) * s, cy + (x - cx) * s + (y - cy) * c) for x, y in pts]


def strip(outer, inner):
    """The quads (2D) of the thin ring between two outlines of equal length, e.g. an outline
    and its inset: a seam or a rim drawn as decals."""
    n = len(outer)
    return [[outer[i], outer[(i + 1) % n], inner[(i + 1) % n], inner[i]] for i in range(n)]



def sag_plan(hx, zb, zf, rf, rb, sag=0.0, inset=0.0, seg=(5, 2), nf=10):
    """A plan (x, z) like rrect, but its front edge (z = zf) dips back by [sag] in the middle
    (a smooth, concave front, sampled in [nf] pieces); shrunk by [inset]. The point count
    depends only on seg and nf, so insets loft together."""
    hx, zb, zf = hx - inset, zb + inset, zf - inset
    rf, rb = max(0.05, rf - inset), max(0.05, rb - inset)
    xs = hx - rf
    ring = [(xs - 2.0 * xs * i / nf, sag_z(xs - 2.0 * xs * i / nf, hx, zf, rf, sag)) for i in range(nf + 1)]
    ring += arc(-xs, zf - rf, rf, 90, 180, seg[0])[1:]
    ring += arc(-hx + rb, zb + rb, rb, 180, 270, seg[1])
    ring += arc(hx - rb, zb + rb, rb, 270, 360, seg[1])
    ring += arc(xs, zf - rf, rf, 0, 90, seg[0])[:-1]
    return ring


def sag_z(x, hx, zf, rf, sag):
    """z of sag_plan's front edge (the corner arcs included) at x."""
    xs = hx - rf
    if abs(x) >= xs:
        dx = abs(x) - xs
        return zf - rf + math.sqrt(max(0.0, rf * rf - dx * dx))
    return zf - sag * math.cos(math.pi / 2 * x / xs) ** 2
