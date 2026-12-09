# SPDX-License-Identifier: GPL-3.0-or-later
"""Shared shapes for the Nintendo handheld models (nds, 3ds, virtualboy, pokemonmini,
gameandwatch): outlines, lofts, rounded slabs, buttons and the pose of an opened
clamshell. Not a system itself."""
import math

from model import Model  # noqa: E402


def arc(cx, cy, r, a0, a1, seg):
    """Points on a circle from a0 to a1 degrees, both ends included."""
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / seg)),
             cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / seg))) for i in range(seg + 1)]


def circle(cx, cy, r, n=16, a0=0.0):
    return [(cx + r * math.cos(math.radians(a0 + 360.0 * i / n)),
             cy + r * math.sin(math.radians(a0 + 360.0 * i / n))) for i in range(n)]


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def rrect(x0, y0, x1, y1, radii, seg=3):
    """A rounded rectangle, counter-clockwise from the (x1, y1) corner. radii: one radius or
    four, for the corners (x1, y1), (x0, y1), (x0, y0), (x1, y0). The point count depends
    only on seg, so insets of one outline loft together."""
    if not isinstance(radii, (tuple, list)):
        radii = (radii,) * 4
    lim = min(x1 - x0, y1 - y0) / 2
    pts = []
    for (cx, cy, sx, sy, a0), r in zip(((x1, y1, -1, -1, 0), (x0, y1, 1, -1, 90),
                                        (x0, y0, 1, 1, 180), (x1, y0, -1, 1, 270)), radii):
        r = max(0.02, min(r, lim))
        pts += arc(cx + sx * r, cy + sy * r, r, a0, a0 + 90, seg)
    return pts


def turned(pts, cx, cy, deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return [(cx + (x - cx) * c - (y - cy) * s, cy + (x - cx) * s + (y - cy) * c) for x, y in pts]


def cross(cx, cy, arm, hw):
    """A D-pad's plus outline: arms reaching [arm] from the centre, [hw] half wide."""
    p = [(hw, -arm), (hw, -hw), (arm, -hw), (arm, hw), (hw, hw), (hw, arm),
         (-hw, arm), (-hw, hw), (-arm, hw), (-arm, -hw), (-hw, -hw), (-hw, -arm)]
    return [(cx + x, cy + y) for x, y in p]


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
    """Join rings (equal-length lists of 3D points, each flat) into one skin facing
    outwards, the first ring to the last. cap0 / cap1 close the ends (True: [color], a Mat:
    that colour, False: open). bands: a colour per band between rings (None = [color])."""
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


def offset(pts, d):
    """The outline [pts] (counter-clockwise) moved outwards by d at every vertex (inwards if
    d < 0), along the bisector of its two edges."""
    out = []
    n = len(pts)
    for i in range(n):
        p0, p1, p2 = pts[i - 1], pts[i], pts[(i + 1) % n]
        e1 = (p1[0] - p0[0], p1[1] - p0[1])
        e2 = (p2[0] - p1[0], p2[1] - p1[1])
        l1, l2 = math.hypot(*e1), math.hypot(*e2)
        n1 = (e1[1] / l1, -e1[0] / l1)
        n2 = (e2[1] / l2, -e2[0] / l2)
        b = (n1[0] + n2[0], n1[1] + n2[1])
        bl = math.hypot(*b) or 1.0
        b = (b[0] / bl, b[1] / bl)
        k = d / max(0.35, b[0] * n1[0] + b[1] * n1[1])
        out.append((p1[0] + b[0] * k, p1[1] + b[1] * k))
    return out


def band(m, a, b, color, inward=False):
    """Quads joining ring a to ring b (equal length, 3D), facing away from the rings' axis
    (towards it if [inward])."""
    d = _sub(_centre(b), _centre(a))
    nr = _newell(a)
    if (nr[0] * d[0] + nr[1] * d[1] + nr[2] * d[2] < 0) != inward:
        a, b = list(reversed(a)), list(reversed(b))
    out = []
    n = len(a)
    for i in range(n):
        j = (i + 1) % n
        out += m.quad(a[i], a[j], b[j], b[i], color)
    return out


def ring_face(m, outer, inner, color, normal):
    """The flat ring between two outlines (3D, equal length, in one plane) facing [normal]."""
    out = []
    n = len(outer)
    for i in range(n):
        j = (i + 1) % n
        out += m.polygon([outer[i], outer[j], inner[j], inner[i]], color, normal=normal)
    return out


def slab_rings(outline, z0, z1, back_bevel=0.0, front_bevel=0.0, steps=2, splits=()):
    """Rings (back to front) of a flat body facing +Z: outline(inset) gives the 2D outline
    (x, y) shrunk by inset (the same point count for every inset), from z0 to z1, the back
    and front edges rounded by the bevels. [splits] adds plain rings at those depths (where
    the side changes colour). Returns [(z, ring)]."""
    zs = []
    if back_bevel > 0:
        for k in range(steps + 1):
            a = math.radians(90.0 * k / steps)
            zs.append((z0 + back_bevel * (1 - math.cos(a)), back_bevel * (1 - math.sin(a))))
    else:
        zs.append((z0, 0.0))
    for s in sorted(splits):
        if zs[-1][0] < s < z1 - front_bevel:
            zs.append((s, 0.0))
    if front_bevel > 0:
        for k in range(steps + 1):
            a = math.radians(90.0 * k / steps)
            zs.append((z1 - front_bevel + front_bevel * math.sin(a), front_bevel * (1 - math.cos(a))))
    else:
        zs.append((z1, 0.0))
    out = []
    for z, ins in zs:
        if out and abs(out[-1][0] - z) < 1e-6:
            continue
        out.append((z, [(x, y, z) for x, y in outline(ins)]))
    return out


def slab(m, outline, z0, z1, color, back_bevel=0.0, front_bevel=0.0, steps=2, back=None,
         front=None, side_colors=None):
    """A flat body facing +Z (see slab_rings). back / front: colours of the two faces
    (None = [color]); side_colors: [(z, colour)], the side's colour from each depth up to
    the next (the first entry from z0)."""
    splits = [z for z, _ in (side_colors or [])[1:]]
    rings = slab_rings(outline, z0, z1, back_bevel, front_bevel, steps, splits)
    bands = []
    for k in range(len(rings) - 1):
        zm = (rings[k][0] + rings[k + 1][0]) / 2
        col = color
        for z, c in (side_colors or []):
            if zm >= z:
                col = c
        bands.append(col)
    return loft(m, [r for _, r in rings], color, cap0=back or color, cap1=front or color, bands=bands)


def decal(m, pts, z, color, lift=0.02):
    """A flat coloured area on a +Z face at depth z."""
    return m.polygon([(x, y, z + lift) for x, y in pts], color, normal=(0, 0, 1))


def back_decal(m, pts, z, color, lift=0.02):
    """A flat coloured area on a -Z face at depth z."""
    return m.polygon([(x, y, z - lift) for x, y in pts], color, normal=(0, 0, -1))


def button(m, cx, cy, r, z, height, color, segments=12, base=None, top=None):
    """A round button standing [height] out of the +Z face at depth z (its top [top] if given)."""
    return m.cylinder_z(cx, cy, r, z - 0.01, z + height, color, segments=segments, back=False, front=top)


def dpad(m, cx, cy, arm, hw, z, height, color, top=None):
    return m.extrude_xy(cross(cx, cy, arm, hw), z - 0.01, z + height, color, back=False, front=top)


def speaker(m, cx, cy, z, ring_r, hole_r, color, n=6, lift=0.03):
    """A round speaker grille: one hole in the middle, [n] round it."""
    out = decal(m, circle(cx, cy, hole_r, 6), z, color, lift)
    for k in range(n):
        a = math.radians(90 + 360.0 * k / n)
        out += decal(m, circle(cx + ring_r * math.cos(a), cy + ring_r * math.sin(a), hole_r, 6), z, color, lift)
    return out


def beam(m, p0, p1, w, d, color, side=(1.0, 0.0, 0.0), caps=True):
    """A straight bar of w x d cross-section from p0 to p1; [side] gives the direction of
    its width (made square to the bar)."""
    a = _sub(p1, p0)
    la = math.sqrt(a[0] ** 2 + a[1] ** 2 + a[2] ** 2)
    a = (a[0] / la, a[1] / la, a[2] / la)
    k = side[0] * a[0] + side[1] * a[1] + side[2] * a[2]
    u = (side[0] - k * a[0], side[1] - k * a[1], side[2] - k * a[2])
    lu = math.sqrt(u[0] ** 2 + u[1] ** 2 + u[2] ** 2)
    u = (u[0] / lu, u[1] / lu, u[2] / lu)
    v = (a[1] * u[2] - a[2] * u[1], a[2] * u[0] - a[0] * u[2], a[0] * u[1] - a[1] * u[0])

    def ring(p):
        return [(p[0] + su * u[0] * w / 2 + sv * v[0] * d / 2, p[1] + su * u[1] * w / 2 + sv * v[1] * d / 2,
                 p[2] + su * u[2] * w / 2 + sv * v[2] * d / 2) for su, sv in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
    return loft(m, [ring(p0), ring(p1)], color, cap0=caps, cap1=caps)


def lower_pose(front_z, back_z):
    """A clamshell's lower half, built upright (front face +Z, y from its front edge to the
    hinge, z from back_z to the face), laid on the table: face up, front edge at z = front_z."""
    return lambda p: (p[0], p[2] - back_z, front_z - p[1])


def upper_pose(axis_y, axis_z, lift_deg, gap, mid_z=0.0):
    """A clamshell's upper half, built upright (screen +Z, y from its hinge end), opened on
    the hinge axis (along x at axis_y, axis_z): its hinge end [gap] from the axis, its middle
    plane (z = mid_z) through it, raised [lift_deg] degrees from the table."""
    b = math.radians(lift_deg)
    sb, cb = math.sin(b), math.cos(b)

    def f(p):
        d = p[1] + gap
        h = p[2] - mid_z
        return (p[0], axis_y + d * sb + h * cb, axis_z - d * cb + h * sb)
    return f


def recentre(m):
    """Move the whole model so it stands on y = 0, centred on x = 0, z = 0."""
    used = {i for t in m.tris for i in t[:3]}
    xs = [m.verts[i][0] for i in used]
    ys = [m.verts[i][1] for i in used]
    zs = [m.verts[i][2] for i in used]
    m.transform(range(len(m.tris)), Model.move(-(min(xs) + max(xs)) / 2, -min(ys), -(min(zs) + max(zs)) / 2))
