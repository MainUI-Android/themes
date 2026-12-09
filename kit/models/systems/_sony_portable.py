# SPDX-License-Identifier: GPL-3.0-or-later
"""Shared parts of the Sony handheld models (psp, pspminis, psvita): the rounded-end outlines
their bodies share, slabs lofted from inset copies of an outline (rounded front and back
edges), and the PlayStation controls (the four separate arrow keys, the diamond of face
buttons, thumbsticks, speaker grilles). Not a system itself."""
import math

from model import Model


def arc(cx, cy, r, a0, a1, seg):
    """Points on a circular arc from a0 to a1 degrees, both ends included."""
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / seg)),
             cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / seg))) for i in range(seg + 1)]


def circle(cx, cy, r, n, a0=0.0):
    return [(cx + r * math.cos(math.radians(a0 + 360.0 * i / n)),
             cy + r * math.sin(math.radians(a0 + 360.0 * i / n))) for i in range(n)]


def ellipse(cx, cy, rx, ry, n, a0=0.0):
    return [(cx + rx * math.cos(math.radians(a0 + 360.0 * i / n)),
             cy + ry * math.sin(math.radians(a0 + 360.0 * i / n))) for i in range(n)]


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def rrect(x0, y0, x1, y1, r, seg=3):
    return dedupe(Model.rounded_rect(x0, y0, x1, y1, r, seg))


def pill(cx, cy, w, h, seg=3):
    """A horizontal pill w x h centred on (cx, cy)."""
    return rrect(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, h / 2, seg)


def turned(pts, cx, cy, deg):
    """pts rotated by deg about (cx, cy)."""
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return [(cx + (x - cx) * c - (y - cy) * s, cy + (x - cx) * s + (y - cy) * c) for x, y in pts]


def mirror(pts):
    """pts mirrored in x = 0 (order reversed, so the winding stays)."""
    return [(-x, y) for x, y in reversed(pts)]


def area2(pts):
    return sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1]
               for i in range(len(pts)))


def ccw(pts):
    return list(pts) if area2(pts) > 0 else list(reversed(pts))


def dedupe(pts, eps=1e-6):
    out = []
    for p in pts:
        if not out or abs(p[0] - out[-1][0]) + abs(p[1] - out[-1][1]) > eps:
            out.append(p)
    while len(out) > 1 and abs(out[0][0] - out[-1][0]) + abs(out[0][1] - out[-1][1]) <= eps:
        out.pop()
    return out


MIN_TURN = 8.0     # degrees, the least turn between neighbouring faces of a curve


def se_arc(cx, cy, rx, ry, a0, a1, seg, n=2.0):
    """A superellipse arc (|x/rx|^n + |y/ry|^n = 1) from parameter angle a0 to a1 degrees, both
    ends included; n = 2 is an ellipse, larger n squarer. The points are spaced by turning
    angle, every face turning at least a step from the one before, the straight edges at the
    ends included: the icons draw a line between faces that are nearly but not quite parallel."""
    def at(t):
        c, s = math.cos(t), math.sin(t)
        return (cx + rx * math.copysign(abs(c) ** (2.0 / n), c),
                cy + ry * math.copysign(abs(s) ** (2.0 / n), s))
    K = 1440
    dense = [at(math.radians(a0 + (a1 - a0) * k / K)) for k in range(K + 1)]
    turn = [0.0]
    prev = None
    for k in range(K):
        (x0, y0), (x1, y1) = dense[k], dense[k + 1]
        h = math.atan2(y1 - y0, x1 - x0)
        if prev is not None:
            d = (h - prev + math.pi) % (2 * math.pi) - math.pi
            turn.append(turn[-1] + abs(d))
        prev = h
    turn.append(turn[-1])
    seg = min(seg, int(math.degrees(turn[-1]) / MIN_TURN) - 2)
    if seg < 2:
        return [dense[0], dense[-1]]
    # tangent turned by 2, 3, ... seg steps at the inner points: the end chords turn one step
    step = turn[-1] / (seg + 2)
    out, j = [dense[0]], 0
    for i in range(1, seg):
        goal = step * (i + 1)
        while j < K and turn[j] < goal:
            j += 1
        out.append(dense[j])
    out.append(dense[-1])
    return out


def thin(pts, dmin):
    """pts without the points closer than dmin to the one before (the ends are kept)."""
    out = [pts[0]]
    for p in pts[1:-1]:
        if math.hypot(p[0] - out[-1][0], p[1] - out[-1][1]) >= dmin:
            out.append(p)
    while len(out) > 1 and math.hypot(pts[-1][0] - out[-1][0], pts[-1][1] - out[-1][1]) < dmin:
        out.pop()
    return out + [pts[-1]]


def lozenge(hw, h, yc, xt, xb, nt=2.5, nb=2.5, seg=10, flat=0):
    """The Sony handheld outline, counter-clockwise from the rightmost point: a straight top
    (|x| < xt) and bottom (|x| < xb), the ends superellipse quarters meeting at the widest
    point (x = +-hw, y = yc). [flat] extra points along the bottom edge (for cutting it later)."""
    tr = se_arc(xt, yc, hw - xt, h - yc, 0, 90, seg, nt)
    tl = se_arc(-xt, yc, hw - xt, h - yc, 90, 180, seg, nt)
    bl = se_arc(-xb, yc, hw - xb, yc, 180, 270, seg, nb)
    br = se_arc(xb, yc, hw - xb, yc, 270, 360, seg, nb)
    bottom = [(-xb + 2 * xb * (k + 1) / (flat + 1), 0.0) for k in range(flat)]
    return dedupe(tr + tl + bl + bottom + br)


def offset(pts, d):
    """A counter-clockwise outline moved inwards by d (outwards for d < 0), point by point
    along the corner bisectors; [d] may be one distance per point. A point repeated with two
    distances makes a step straight across the outline (where a part is cut out of it)."""
    n = len(pts)
    ds = list(d) if isinstance(d, (list, tuple)) else [d] * n

    def same(a, b):
        return abs(a[0] - b[0]) + abs(a[1] - b[1]) < 1e-9
    out = []
    for i in range(n):
        j = i - 1
        while j > i - n and same(pts[j % n], pts[i]):
            j -= 1
        k = i + 1
        while k < i + n and same(pts[k % n], pts[i]):
            k += 1
        (x0, y0), (x1, y1), (x2, y2) = pts[j % n], pts[i], pts[k % n]
        ax, ay = x1 - x0, y1 - y0
        bx, by = x2 - x1, y2 - y1
        la, lb = math.hypot(ax, ay) or 1.0, math.hypot(bx, by) or 1.0
        na = (-ay / la, ax / la)
        nb = (-by / lb, bx / lb)
        sx, sy = na[0] + nb[0], na[1] + nb[1]
        ls = math.hypot(sx, sy)
        if ls < 1e-9:
            sx, sy, ls = na[0], na[1], 1.0
        sx, sy = sx / ls, sy / ls
        c = max(0.35, sx * na[0] + sy * na[1])
        out.append((x1 + sx * ds[i] / c, y1 + sy * ds[i] / c))
    return out


def first_run(cuts):
    """Indices of the first run of cut points (> 0) in a cuts list (see offset())."""
    i = next(k for k, c in enumerate(cuts) if c > 0)
    j = i
    while j + 1 < len(cuts) and cuts[j + 1] > 0:
        j += 1
    return list(range(i, j + 1))


def loft(m, rings, side, back=None, front=None):
    """A solid along Z from rings [(z, outline)] (back to front, outlines counter-clockwise
    seen from +Z, all with the same number of points). [side] colours the bands between rings
    (one colour, or one per band); [back] / [front] close the ends (False = leave open)."""
    rings = [(z, list(p)) for z, p in rings]
    n = len(rings[0][1])
    out = []
    for k in range(len(rings) - 1):
        (za, pa), (zb, pb) = rings[k], rings[k + 1]
        col = side[k] if isinstance(side, (list, tuple)) and not hasattr(side, 'role') else side
        for i in range(n):
            j = (i + 1) % n
            out += m.quad((pb[i][0], pb[i][1], zb), (pa[i][0], pa[i][1], za),
                          (pa[j][0], pa[j][1], za), (pb[j][0], pb[j][1], zb), col)
    if back is not False:
        z, p = rings[0]
        out += m.polygon([(x, y, z) for x, y in p], back or side, normal=(0, 0, -1))
    if front is not False:
        z, p = rings[-1]
        out += m.polygon([(x, y, z) for x, y in p], front or side, normal=(0, 0, 1))
    return out


def slab(m, outline, profile, side, back=None, front=None, extra=None):
    """loft() of one outline: [profile] is [(z, inset)] back to front, each ring the outline
    moved in by inset (rounded or bevelled edges). [extra] (one distance per point) moves
    some points further in on every ring: parts cut out of the outline (see offset())."""
    pts = list(outline)
    extra = list(extra) if extra is not None else [0.0] * len(pts)
    if area2(pts) < 0:
        pts.reverse()
        extra.reverse()
    rings = [(z, offset(pts, [d + e for e in extra])) for z, d in profile]
    return loft(m, rings, side, back, front)


def front_decal(m, pts, z, color, lift=0.02):
    return m.polygon([(x, y, z + lift) for x, y in pts], color, normal=(0, 0, 1))


def back_decal(m, pts, z, color, lift=0.02):
    return m.polygon([(x, y, z - lift) for x, y in pts], color, normal=(0, 0, -1))


def raised(m, pts, z, h, top, side=None):
    """A flat-topped button [h] proud of a front face at z (no back face)."""
    return m.extrude_xy(pts, z, z + h, top, front=top, back=False, side=side or top)


def domed(m, pts, z, h, top, side=None, bevel=0.35):
    """A button [h] proud of a front face at z whose top edge is bevelled in by [bevel] of its
    height: reads as a rounded key."""
    pts = ccw(dedupe(pts))
    return loft(m, [(z, pts), (z + h * 0.6, pts), (z + h, offset(pts, h * bevel))], side or top,
                back=False, front=top)


def arrow_key(cx, cy, w, r0, r1, deg, tip=0.5):
    """One PlayStation D-pad key: a bar [w] wide from [r0] to [r1] out from the centre, its
    inner end pointed ([tip] of the width long); turned to [deg] (90 = up)."""
    h = w / 2
    pts = [(r0, 0.0), (r0 + w * tip, -h), (r1, -h), (r1, h), (r0 + w * tip, h)]
    return turned([(cx + x, cy + y) for x, y in pts], cx, cy, deg)


def arrow_keys(m, cx, cy, z, w, r0, r1, h, key, side=None, tip=0.5):
    for deg in (0, 90, 180, 270):
        raised(m, arrow_key(cx, cy, w, r0, r1, deg, tip), z, h, key, side)


def face_buttons(m, cx, cy, z, spread, r, h, key, side=None, seg=14):
    """The diamond of four round face buttons."""
    for dx, dy in ((0, spread), (spread, 0), (0, -spread), (-spread, 0)):
        raised(m, circle(cx + dx, cy + dy, r, seg), z, h, key, side)


def ring(m, cx, cy, r0, r1, z, color, seg=24, lift=0.02):
    """A flat ring (annulus) on a front face."""
    out = []
    for i in range(seg):
        a0, a1 = 2 * math.pi * i / seg, 2 * math.pi * (i + 1) / seg
        q = [(cx + r0 * math.cos(a0), cy + r0 * math.sin(a0)), (cx + r1 * math.cos(a0), cy + r1 * math.sin(a0)),
             (cx + r1 * math.cos(a1), cy + r1 * math.sin(a1)), (cx + r0 * math.cos(a1), cy + r0 * math.sin(a1))]
        out += m.quad(*[(x, y, z + lift) for x, y in q], color)
    return out


def dots(m, pts, z, r, color, seg=6):
    """Small round holes (speaker grilles) at [pts] on a front face."""
    for x, y in pts:
        front_decal(m, circle(x, y, r, seg), z, color, lift=0.03)


def grid(x0, y0, dx, dy, nx, ny):
    return [(x0 + i * dx, y0 + j * dy) for j in range(ny) for i in range(nx)]


def rounded(z0, i0, z1, i1, steps=4):
    """Profile points [(z, inset)] for a rounded edge: a quarter ellipse from (z0, i0) to
    (z1, i1); from the side wall to a face when i0 < i1. Steps of 90 / steps degrees leave no
    crease for the line icons to draw."""
    out = []
    for k in range(steps + 1):
        a = math.radians(90.0 * k / steps)
        if i1 > i0:     # side wall (z0, i0) -> face (z1, i1)
            out.append((z0 + (z1 - z0) * math.sin(a), i0 + (i1 - i0) * (1 - math.cos(a))))
        else:           # face (z0, i0) -> side wall (z1, i1)
            out.append((z0 + (z1 - z0) * (1 - math.cos(a)), i1 + (i0 - i1) * (1 - math.sin(a))))
    return out


def bevel(z0, z1, inset):
    """Profile points [(z, inset)] for a rounded front edge from the side wall at z0 to the face
    at z1, [inset] in: two faces turned 65 and 30 degrees from the face, so the line icons draw
    no crease, and no line between neighbouring faces round a curve."""
    a1, a2 = math.radians(65), math.radians(30)
    dz, di = z1 - z0, inset
    det = math.cos(a1) * math.sin(a2) - math.cos(a2) * math.sin(a1)
    l1 = (di * math.sin(a2) - math.cos(a2) * dz) / det
    return [(z0, 0.0), (z0 + l1 * math.sin(a1), l1 * math.cos(a1)), (z1, inset)]


def blob(circles, k=0.8, n=40):
    """The smooth union of circles [(cx, cy, r)] (a peanut for two): the outline, counter-
    clockwise, sampled on rays from the centres' mean ([k] = how wide the blend is)."""
    ox = sum(c[0] for c in circles) / len(circles)
    oy = sum(c[1] for c in circles) / len(circles)

    def f(x, y):
        d = None
        for cx, cy, r in circles:
            e = math.hypot(x - cx, y - cy) - r
            if d is None:
                d = e
            else:
                h = max(k - abs(d - e), 0.0) / k
                d = min(d, e) - h * h * k / 4
        return d
    out = []
    reach = max(math.hypot(cx - ox, cy - oy) + r for cx, cy, r in circles) + k
    for i in range(n):
        a = 2 * math.pi * i / n
        dx, dy = math.cos(a), math.sin(a)
        lo, hi = 0.0, reach
        for _ in range(40):
            mid = (lo + hi) / 2
            if f(ox + dx * mid, oy + dy * mid) < 0:
                lo = mid
            else:
                hi = mid
        out.append((ox + dx * lo, oy + dy * lo))
    return out


def stick(m, cx, cy, z, r, h, cap, well, rim=None, dimple=None, seg=16):
    """A thumbstick: a dark well round the cap ([rim] a thin ring at its edge), the round cap
    [h] proud with a rounded top edge, its dished middle in [dimple]."""
    front_decal(m, circle(cx, cy, r * 1.27, seg + 4), z, well, lift=0.02)
    if rim is not None:
        ring(m, cx, cy, r * 1.26, r * 1.36, z, rim, seg=seg + 4, lift=0.03)
    pts = circle(cx, cy, r, seg)
    prof = [(z, 0.0)] + bevel(z + h * 0.6, z + h, r * 0.3)
    loft(m, [(zz, offset(pts, d) if d else pts) for zz, d in prof], cap, back=False, front=cap)
    if dimple is not None:
        front_decal(m, circle(cx, cy, r * 0.55, seg), z + h, dimple, lift=0.01)
