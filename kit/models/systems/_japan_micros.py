# SPDX-License-Identifier: GPL-3.0-or-later
"""Shared parts of the Japanese micros (msx, msx2, pc98, x1, x68000): the MSX keyboard
layout, a keyboard on its own case, a CRT monitor. The case sweep, sloped tops, key wells
and key caps are _uk_micros's. Not a system itself."""
from model import Model
from _uk_micros import (PITCH, Slope, case, circle, key_wells, keyboard, rect, rounded, rows,  # noqa: F401
                        slope_with_wells)


def msx_keys():
    """The MSX keyboard in key units (row 0 the front): CAPS GRAPH space CODE; the SHIFT,
    CTRL and TAB rows with the tall RETURN; ESC 1 .. 0 - ^ \\ BS; F1 .. F5 (wide), SELECT
    STOP, HOME INS DEL along the back. Kinds: 'k' keys, 'm' modifiers, 'f' function keys.
    15 units wide."""
    return rows([
        (0, 1.0, [(1.5, 'm'), (1.5, 'm'), 8.5, (1.5, 'm')]),
        (1, 0.0, [(2.25, 'm')] + [1] * 11 + [(1.75, 'm')]),
        (2, 0.0, [(1.75, 'm')] + [1] * 12 + [(1.25, 'm', 2)]),
        (3, 0.0, [(1.75, 'm')] + [1] * 12),
        (4, 0.0, [(1, 'm')] + [1] * 13 + [(1, 'm')]),
        (5, 0.0, [(1.6, 'f')] * 5 + [('gap', 0.4), (1.2, 'm'), (1.2, 'm'), ('gap', 0.4)] + [(1.2, 'm')] * 3),
    ])


def cross(x, row, kind='c'):
    """Four cursor keys in a cross, its left key at x, its bottom key in row [row]."""
    return [(x + 1, row + 2, 1, 1, kind), (x, row + 1, 1, 1, kind), (x + 2, row + 1, 1, 1, kind),
            (x + 1, row, 1, 1, kind)]


def desk_keyboard(m, hx, zf, depth, h0, h1, keys, wells_k, kx0, colors, body, under, wall, floor,
                  ku0=1.0, v0=-0.6, v1=0.55, size=None, rpitch=None):
    """A keyboard on its own low case: hx half wide, front at z = zf, [depth] deep, h0 high
    at the front and h1 at the back, its top one slope. keys as keyboard(), wells_k the
    key_wells() rects in key units, kx0 the keys' left edge. Returns the slope."""
    zb = zf - depth
    a, b = (zf - 0.5, h0), (zb + 0.6, h1)
    prof = rounded([(zb, 0.0), (zf, 0.0), (zf, h0 - 0.35), a, b, (zb, h1 - 0.3)], {2: 0.3, 4: 0.3}, 2)
    k = next(i for i, p in enumerate(prof) if abs(p[0] - a[0]) < 1e-6 and abs(p[1] - a[1]) < 1e-6)
    case(m, prof, hx, body, cols={0: under}, skip={k})
    f = Slope(a, prof[k + 1])
    wells = key_wells(wells_k, kx0, ku0, rpitch=rpitch)
    slope_with_wells(m, f, -hx, hx, wells, body, wall, floor, -v0)
    keyboard(m, f, keys, kx0, ku0, v0, v1, colors, size=size, rpitch=rpitch, inset=0.1)
    return f


def crt(m, y0, zf, w, h, d, body, under, bezel, screen, sw, sh, sy, hood=(0.7, 0.75), frame=5.0,
        r=0.6, x0=0.0, bw=1.2):
    """A CRT monitor standing on y = y0, its front face at z = zf: the front frame w x h,
    [frame] deep, the hood behind it tapering to hood (fractions of w and h) at depth d. The
    picture sw x sh centred at height sy (above y0) in a bezel [bw] wide, centred on
    x = x0 of the front."""
    hw = w / 2
    fz = zf - frame
    out = rounded([(-hw, 0.0), (hw, 0.0), (hw, h), (-hw, h)], {2: r, 3: r}, 3)
    m.extrude_xy([(x, y0 + y) for x, y in out], fz, zf, body, back=False, side=body)
    # the hood: front outline (at fz) to a smaller one at the back
    bwid, bhgt = w * hood[0] / 2, h * hood[1]
    back = rounded([(-bwid, 0.0), (bwid, 0.0), (bwid, bhgt), (-bwid, bhgt)], {2: r, 3: r}, 3)
    zb = zf - d
    n = len(out)
    for i in range(n):
        j = (i + 1) % n
        pa, pb = out[i], out[j]
        qa, qb = back[i], back[j]
        col = under if (pa[1] == 0.0 and pb[1] == 0.0) else body
        m.polygon([(pb[0], y0 + pb[1], fz), (pa[0], y0 + pa[1], fz), (qa[0], y0 + qa[1], zb),
                   (qb[0], y0 + qb[1], zb)], col, normal=(pb[1] - pa[1], pa[0] - pb[0], 0.0))
    m.polygon([(x, y0 + y, zb) for x, y in back], body, normal=(0, 0, -1))
    # the bezel round the picture tube and the picture
    m.decal_xy(Model.rounded_rect(x0 - sw / 2 - bw, y0 + sy - sh / 2 - bw, x0 + sw / 2 + bw, y0 + sy + sh / 2 + bw,
                                  r + bw * 0.8, 3), zf, bezel, lift=0.03)
    m.decal_xy(Model.rounded_rect(x0 - sw / 2, y0 + sy - sh / 2, x0 + sw / 2, y0 + sy + sh / 2, 1.2, 3), zf,
               screen, lift=0.07)
