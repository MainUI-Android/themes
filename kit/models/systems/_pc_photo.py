# SPDX-License-Identifier: GPL-3.0-or-later
"""Shared parts of the desktop computers fitted to the owner's photos (dos, vmac): a
keyboard on its own case with a rounded front edge and its keys in wells, a row of slots
on a front face, a box without a top for feet and plinths. The sweep, slopes, wells and
key caps are _uk_micros's. Not a system itself."""
from _uk_micros import Slope, case, key_wells, keyboard, rect, rounded, rows, slope_with_wells  # noqa: F401


def kb_case(m, hx, zf, depth, h0, h1, keys, wells_k, kx0, ku0, colors, body, under, wall, floor,
            nose=1.0, back=0.5, v0=-0.6, v1=0.55, well=0.6, sides=None):
    """A keyboard on its own case: hx half wide, front at z = zf, [depth] deep, h0 high at
    the front and h1 at the back, the top one slope from a front edge rounded by [nose] to
    a back edge rounded by [back]. keys as keyboard() (key units, row 0 at the front),
    wells_k the key_wells() rects, the keys' front-left corner at kx0, ku0 cm along the
    slope from the end of the nose. Returns the slope."""
    zb = zf - depth
    prof = rounded([(zb, 0.0), (zf, 0.0), (zf, h0), (zb, h1)], {2: nose, 3: back}, 4)
    k = 2 + 4                                  # the top edge starts where the nose's arc ends
    case(m, prof, hx, body, cols={0: under}, skip={k})
    f = Slope(prof[k], prof[k + 1])
    wells = key_wells(wells_k, kx0, ku0)
    slope_with_wells(m, f, -hx, hx, wells, body, wall, floor, well)
    keyboard(m, f, keys, kx0, ku0, v0, v1, colors, inset=0.1, sides=sides)
    return f


def slots(m, x0, x1, y0, y1, z, n, col, frac=0.5, lift=0.03):
    """n upright slots evenly across x0..x1, y0..y1 on a +Z face at z, each [frac] of its
    pitch wide."""
    p = (x1 - x0) / n
    w = p * frac
    for i in range(n):
        a = x0 + i * p + (p - w) / 2
        m.decal_xy(rect(a, y0, a + w, y1), z, col, lift=lift)


def plinth(m, x0, x1, z0, z1, y0, y1, col, under=None):
    """A box with no top (it stands under something): a foot or a recessed base."""
    return m.box(x0, y0, z0, x1, y1, z1, col, faces={'top': None, 'bottom': under or col})
