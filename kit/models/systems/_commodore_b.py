# SPDX-License-Identifier: GPL-3.0-or-later
"""Shared parts of the C128, the Amiga 500 and the Amiga CD32: a box body with a chamfered
top edge, a domed round lid, a stadium-shaped button on a front face, and a wedge
computer case (side profile with a keyboard slope and a deck behind it, built with
_commodore's slope_case and keyboard)."""
import math

from model import Model


def stadium(cx, cy, hw, hh, n=6):
    """A 2D pill (or a circle when hw == hh) centred on (cx, cy), counter-clockwise."""
    r = min(hw, hh)
    pts = []
    for sx, a0 in ((1, -90), (-1, 90)):
        ox = cx + sx * (hw - r)
        for i in range(n + 1):
            a = math.radians(a0 + 180 * i / n)
            pts.append((ox + r * math.cos(a), cy + r * math.sin(a)))
    out = []
    for p in pts:
        if not out or abs(p[0] - out[-1][0]) + abs(p[1] - out[-1][1]) > 1e-6:
            out.append(p)
    return out


def box_body(m, hx, hz, h, r, ch, col):
    """A box x +-hx, z +-hz, 0..h with vertical corners rounded r and the top edge
    chamfered ch."""
    lo = Model.rounded_rect(-hx, -hz, hx, hz, r, 2)
    hi = Model.rounded_rect(-hx + ch, -hz + ch, hx - ch, hz - ch, max(0.05, r - ch * 0.5), 2)
    m.prism(lo, 0.0, h - ch, col, top=False)
    n = len(lo)
    for i in range(n):
        a0, a1 = lo[i], lo[(i + 1) % n]
        b0, b1 = hi[i], hi[(i + 1) % n]
        mx, mz = (a0[0] + a1[0]) / 2 - (b0[0] + b1[0]) / 2, (a0[1] + a1[1]) / 2 - (b0[1] + b1[1]) / 2
        m.polygon([(a0[0], h - ch, a0[1]), (a1[0], h - ch, a1[1]), (b1[0], h, b1[1]), (b0[0], h, b0[1])], col,
                  normal=(mx, ch, mz))
    m.polygon([(x, h, z) for x, z in hi], col, normal=(0, 1, 0))


def _band(cx, cz, r, z0, z1, n):
    """The part of the circle (cx, cz, r) between z0 and z1 (z0 < z1): its right edge
    from z0 to z1, then its left edge back, as (x, z) points."""
    def hw(z):
        return math.sqrt(max(0.0, r * r - (z - cz) ** 2))
    zs = [z0 + (z1 - z0) * i / n for i in range(n + 1)]
    right = [(cx + hw(z), z) for z in zs]
    left = [(cx - hw(z), z) for z in reversed(zs)]
    pts = right + left
    out = []
    for p in pts:
        if not out or abs(p[0] - out[-1][0]) + abs(p[1] - out[-1][1]) > 1e-6:
            out.append(p)
    if len(out) > 2 and abs(out[0][0] - out[-1][0]) + abs(out[0][1] - out[-1][1]) < 1e-6:
        out.pop()
    return out


def domed_lid(m, cx, cz, r, y0, prof, col, win, win_t, gap, segments=32, inset=0.7, creases=()):
    """A round lid (centre cx, cz, radius r) standing on a top at y0. prof = [(t, h)]:
    its height above y0 from the back (t 0) to the front (t 1) of the circle, linear
    between. From t = win_t forward a window of colour [win] fills it, [inset] in from
    the edge. [gap] colours a thin ring around it on the top and a line at each t in
    [creases]."""
    zb = cz - r

    def height(z):
        t = (z - zb) / (2 * r)
        for (ta, ha), (tb, hb) in zip(prof, prof[1:]):
            if ta <= t <= tb:
                return y0 + ha + (hb - ha) * (t - ta) / (tb - ta)
        return y0 + prof[-1][1]

    # top, strip by strip (each a plane)
    for (ta, _), (tb, _) in zip(prof, prof[1:]):
        z0, z1 = zb + ta * 2 * r, zb + tb * 2 * r
        pts = _band(cx, cz, r, z0, z1, max(2, int(round(16 * (tb - ta)))))
        nrm = (0.0, z1 - z0, -(height(z1) - height(z0)))
        m.polygon([(x, height(z), z) for x, z in pts], col, normal=nrm)
        if any(abs(ta - c) < 1e-9 for c in creases):
            w = _band(cx, cz, r - 0.3, z0, z0 + 0.14, 2)
            m.polygon([(x, height(z) + 0.03, z) for x, z in w], gap, normal=nrm)
        if ta >= win_t - 1e-9:
            wz0, wz1 = max(z0, zb + inset), min(z1, cz + r - inset * 0.6)
            if wz1 > wz0:
                w = _band(cx, cz, r - inset, wz0, wz1, max(2, int(round(16 * (tb - ta)))))
                m.polygon([(x, height(z) + 0.04, z) for x, z in w], win, normal=nrm)
    # side wall
    ring = [(cx + r * math.cos(2 * math.pi * i / segments), cz + r * math.sin(2 * math.pi * i / segments))
            for i in range(segments)]
    for i in range(segments):
        (xa, za), (xb, zb_) = ring[i], ring[(i + 1) % segments]
        m.polygon([(xa, y0, za), (xb, y0, zb_), (xb, height(zb_), zb_), (xa, height(za), za)], col,
                  normal=((xa + xb) / 2 - cx, 0.0, (za + zb_) / 2 - cz))
    # the gap around it
    ro = r + 0.18
    for i in range(segments):
        a0, a1 = 2 * math.pi * i / segments, 2 * math.pi * (i + 1) / segments
        m.polygon([(cx + ro * math.cos(a0), y0 + 0.02, cz + ro * math.sin(a0)),
                   (cx + r * math.cos(a0), y0 + 0.02, cz + r * math.sin(a0)),
                   (cx + r * math.cos(a1), y0 + 0.02, cz + r * math.sin(a1)),
                   (cx + ro * math.cos(a1), y0 + 0.02, cz + ro * math.sin(a1))], gap, normal=(0, 1, 0))


def front_pill(m, cx, cy, hw, hh, z, depth, col, ring, segments=6):
    """A pill-shaped button (or a round socket when depth is 0) on a front face at z:
    a dark ring around it when [ring] is given, the cap standing [depth] out."""
    if ring is not None:
        m.decal_xy(stadium(cx, cy, hw + 0.15, hh + 0.15, segments), z, ring, lift=0.02)
    if depth > 0:
        m.extrude_xy(stadium(cx, cy, hw, hh, segments), z, z + depth, col, back=False)
    else:
        m.decal_xy(stadium(cx, cy, hw, hh, segments), z, col, lift=0.04)
