# SPDX-License-Identifier: GPL-3.0-or-later
"""Shared shapes for the small handhelds (Mega Duck, Supervision, Tiger LCD, Arduboy,
P/ECE, Microvision): rounded outlines with a different radius per corner, slabs with
bevelled edges, D-pads and pill buttons. Not a system itself."""
import math


def arc(cx, cy, r, a0, a1, seg):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / seg)),
             cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / seg))) for i in range(seg + 1)]


def rrect(x0, y0, x1, y1, r_tr, r_tl=None, r_bl=None, r_br=None, seg=4):
    """CCW rounded rectangle, a radius per corner (top-right, top-left, bottom-left,
    bottom-right; missing ones repeat the first)."""
    r_tl = r_tr if r_tl is None else r_tl
    r_bl = r_tr if r_bl is None else r_bl
    r_br = r_tr if r_br is None else r_br
    pts = []
    for (cx, cy, r, a0) in ((x1 - r_tr, y1 - r_tr, r_tr, 0), (x0 + r_tl, y1 - r_tl, r_tl, 90),
                            (x0 + r_bl, y0 + r_bl, r_bl, 180), (x1 - r_br, y0 + r_br, r_br, 270)):
        if r <= 1e-6:
            pts.append((cx, cy))
        else:
            s = max(1, int(round(seg * max(1.0, r / 1.0))))
            pts += arc(cx, cy, r, a0, a0 + 90, min(s, 2 * seg))
    out = []
    for p in pts:                                   # drop repeated points
        if not out or math.hypot(p[0] - out[-1][0], p[1] - out[-1][1]) > 1e-6:
            out.append(p)
    if math.hypot(out[0][0] - out[-1][0], out[0][1] - out[-1][1]) < 1e-6:
        out.pop()
    return out


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def ngon(cx, cy, r, n, rot=0.0):
    return [(cx + r * math.cos(math.radians(rot + 360 * i / n)),
             cy + r * math.sin(math.radians(rot + 360 * i / n))) for i in range(n)]


def turned(pts, cx, cy, deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return [(cx + x * c - y * s, cy + x * s + y * c) for x, y in pts]


def pill(cx, cy, half, r, deg=0.0, seg=3):
    """A pill [2*(half+r)] long and [2r] high, turned [deg] about its centre."""
    pts = arc(half, 0, r, -90, 90, seg) + arc(-half, 0, r, 90, 270, seg)
    return turned(pts, cx, cy, deg)


def cross(cx, cy, a, b):
    """A plus sign: arms [a] long from the centre, [b] half wide."""
    return [(cx + b, cy - a), (cx + b, cy - b), (cx + a, cy - b), (cx + a, cy + b), (cx + b, cy + b),
            (cx + b, cy + a), (cx - b, cy + a), (cx - b, cy + b), (cx - a, cy + b), (cx - a, cy - b),
            (cx - b, cy - b), (cx - b, cy - a)]


def inset(pts, d):
    """[pts] (CCW) moved [d] inwards along each corner's bisector."""
    n = len(pts)
    out = []
    for i in range(n):
        p0, p1, p2 = pts[i - 1], pts[i], pts[(i + 1) % n]
        e0 = (p1[0] - p0[0], p1[1] - p0[1])
        e1 = (p2[0] - p1[0], p2[1] - p1[1])
        l0 = math.hypot(*e0) or 1.0
        l1 = math.hypot(*e1) or 1.0
        n0 = (-e0[1] / l0, e0[0] / l0)              # inward normal of a CCW edge
        n1 = (-e1[1] / l1, e1[0] / l1)
        bx, by = n0[0] + n1[0], n0[1] + n1[1]
        bl = math.hypot(bx, by) or 1.0
        bx, by = bx / bl, by / bl
        k = d / max(0.3, bx * n1[0] + by * n1[1])
        out.append((p1[0] + bx * k, p1[1] + by * k))
    return out


def ccw(pts):
    a = 0.0
    for i in range(len(pts)):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % len(pts)]
        a += x0 * y1 - x1 * y0
    return list(pts) if a > 0 else list(reversed(pts))


def slab(m, outline, z0, z1, color, bevel=0.2, back_bevel=None, side=None, bevel_color=None,
         front=None, back=None):
    """A flat body facing +Z from z0 to z1 with its front (and back) edge bevelled 45
    degrees by [bevel]. Returns the front face's outline (inset by the bevel)."""
    pts = ccw(outline)
    bb = bevel if back_bevel is None else back_bevel
    fo = inset(pts, bevel) if bevel > 0 else pts
    bo = inset(pts, bb) if bb > 0 else pts
    zf, zb = z1 - bevel, z0 + bb
    if front is not False:
        m.polygon([(x, y, z1) for x, y in fo], front or color, normal=(0, 0, 1))
    if back is not False:
        m.polygon([(x, y, z0) for x, y in bo], back or color, normal=(0, 0, -1))
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        (xa, ya), (xb, yb) = pts[i], pts[j]
        m.quad((xa, ya, zf), (xa, ya, zb), (xb, yb, zb), (xb, yb, zf), side or color)
        if bevel > 0:
            (fa, fb) = fo[i], fo[j]
            m.quad((fa[0], fa[1], z1), (xa, ya, zf), (xb, yb, zf), (fb[0], fb[1], z1), bevel_color or side or color)
        if bb > 0:
            (ga, gb) = bo[i], bo[j]
            m.quad((xa, ya, zb), (ga[0], ga[1], z0), (gb[0], gb[1], z0), (xb, yb, zb), side or color)
    return fo


def back_decal(m, pts, z, color, lift=0.02):
    m.polygon([(x, y, z - lift) for x, y in pts], color, normal=(0, 0, -1))


def side_decal(m, pts_zy, x, color, lift=0.02):
    s = 1 if x > 0 else -1
    m.polygon([(x + s * lift, y, z) for z, y in pts_zy], color, normal=(s, 0, 0))


def top_decal(m, pts_xz, y, color, lift=0.02):
    m.polygon([(x, y + lift, z) for x, z in pts_xz], color, normal=(0, 1, 0))


def button(m, pts, z, h, color, bevel=None):
    """A raised key from the face at z, [h] high, its top edge bevelled."""
    b = min(h * 0.5, 0.06) if bevel is None else bevel
    slab(m, pts, z - 0.05, z + h, color, bevel=b, back_bevel=0, back=False)


def dome(m, cx, cy, r, z, h, color, seg=16):
    """A round button with a rounded top: a short cylinder and a bevelled cap."""
    slab(m, ngon(cx, cy, r, seg), z - 0.05, z + h, color, bevel=min(h * 0.55, r * 0.3), back_bevel=0, back=False)
