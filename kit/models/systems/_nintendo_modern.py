# SPDX-License-Identifier: GPL-3.0-or-later
"""Shared shapes for the modern Nintendo models (wii, switch, nds, 3ds): outlines, lofts,
rounded slabs and bars, buttons, grilles and the pose of an opened clamshell. Not a system
itself."""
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
        r = max(0.02, min(r, lim))
        pts += arc(cx + sx * r, cy + sy * r, r, a0, a0 + 90, s)
    return pts


def pill(cx, cy, w, hgt, seg=4):
    """A capsule w wide and hgt high centred on (cx, cy)."""
    return rrect(cx - w / 2, cy - hgt / 2, cx + w / 2, cy + hgt / 2, min(w, hgt) / 2 - 0.001, seg)


def turned(pts, cx, cy, deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return [(cx + (x - cx) * c - (y - cy) * s, cy + (x - cx) * s + (y - cy) * c) for x, y in pts]


def cross(cx, cy, arm, hw):
    """A D-pad's plus outline: arms reaching [arm] from the centre, [hw] half wide."""
    p = [(hw, -arm), (hw, -hw), (arm, -hw), (arm, hw), (hw, hw), (hw, arm),
         (-hw, arm), (-hw, hw), (-arm, hw), (-arm, -hw), (-hw, -hw), (-hw, -arm)]
    return [(cx + x, cy + y) for x, y in p]


def strip(outer, inner):
    """The quads (2D) of the thin ring between two outlines of equal length."""
    n = len(outer)
    return [[outer[i], outer[(i + 1) % n], inner[(i + 1) % n], inner[i]] for i in range(n)]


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


def round_steps(z0, z1, back_bevel, front_bevel, steps=2, splits=()):
    """[(z, inset)] from z0 to z1 for a body whose two ends are rounded by the bevels."""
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
        out.append((z, ins))
    return out


def slab(m, outline, z0, z1, color, back_bevel=0.0, front_bevel=0.0, steps=2, back=None,
         front=None, side_colors=None):
    """A flat body facing +Z: outline(inset) gives the 2D outline (x, y) shrunk by inset
    (the same point count for every inset), from z0 to z1, its back and front edges rounded
    by the bevels. back / front: colours of the two faces (None = [color]); side_colors:
    [(z, colour)], the side's colour from each depth up to the next."""
    splits = [z for z, _ in (side_colors or [])[1:]]
    steps_ = round_steps(z0, z1, back_bevel, front_bevel, steps, splits)
    rings = [[(x, y, z) for x, y in outline(ins)] for z, ins in steps_]
    bands = []
    for k in range(len(steps_) - 1):
        zm = (steps_[k][0] + steps_[k + 1][0]) / 2
        col = color
        for z, c in (side_colors or []):
            if zm >= z:
                col = c
        bands.append(col)
    return loft(m, rings, color, cap0=back or color, cap1=front or color, bands=bands)


def upright(m, plan, y0, y1, color, bottom_bevel=0.0, top_bevel=0.0, steps=2, top=None,
            bottom=None):
    """A body standing on y0 up to y1: plan(inset) gives its plan (x, z) shrunk by inset;
    its bottom and top edges rounded by the bevels."""
    steps_ = round_steps(y0, y1, bottom_bevel, top_bevel, steps)
    rings = [[(x, y, z) for x, z in plan(ins)] for y, ins in steps_]
    return loft(m, rings, color, cap0=bottom or color, cap1=top or color)


def decal(m, pts, z, color, lift=0.02):
    """A flat coloured area on a +Z face at depth z."""
    return m.polygon([(x, y, z + lift) for x, y in pts], color, normal=(0, 0, 1))


def side_decal(m, pts_zy, x, color, lift=0.02):
    """A flat area on a side wall at x (z, y points), facing outwards."""
    s = 1 if x > 0 else -1
    return m.polygon([(x + s * lift, y, z) for z, y in pts_zy], color, normal=(s, 0, 0))


def seam(m, outer, inner, z, color, lift=0.02):
    """A thin ring (seam, rim, frame) on a +Z face between two outlines of equal length."""
    out = []
    for q in strip(outer, inner):
        out += decal(m, q, z, color, lift)
    return out


def button(m, cx, cy, r, z, height, color, segments=12, top=None):
    """A round button standing [height] out of the +Z face at depth z."""
    return m.cylinder_z(cx, cy, r, z - 0.01, z + height, color, segments=segments, back=False, front=top)


def key(m, pts, z, height, color, top=None):
    """A key of any outline standing [height] out of the +Z face at depth z."""
    return m.extrude_xy(pts, z - 0.01, z + height, color, back=False, front=top)


def dome(m, cx, cy, r, z, height, color, segments=16, rings=2, top=None):
    """A low rounded cap (stick top, Circle Pad) on the +Z face at depth z."""
    rs = []
    for k in range(rings + 1):
        a = math.radians(90.0 * k / (rings + 1))
        rr = r * math.cos(a) if k else r
        rs.append([(x, y, z + height * (0.45 + 0.55 * math.sin(a))) for x, y in circle(cx, cy, rr, segments)])
    rs.insert(0, [(x, y, z - 0.01) for x, y in circle(cx, cy, r, segments)])
    return loft(m, rs, color, cap0=False, cap1=top or color)


def dot_grid(m, cx, cy, cols, rows, pitch, r, z, color, skip=(), lift=0.03):
    """A grille of small holes on a +Z face."""
    out = []
    for i in range(cols):
        for j in range(rows):
            if (i, j) in skip:
                continue
            x = cx + (i - (cols - 1) / 2) * pitch
            y = cy + (j - (rows - 1) / 2) * pitch
            out += decal(m, rect(x - r, y - r, x + r, y + r), z, color, lift)
    return out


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
