# SPDX-License-Identifier: GPL-3.0-or-later
"""Shared parts of the arcade board models (cps1, cps2, cps3, naomi, atomiswave): card
edges, chips, slots and the like. Not a system itself."""
import math

from model import Mat, Model

GOLD = Mat('metal', (224, 182, 88))        # gold-plated edge fingers
PITCH = 0.396                              # JAMMA contact pitch (cm)


def chip(m, x0, z0, x1, z1, y, h, color, top=None):
    """A chip, socket or connector body standing on a board top at height y."""
    faces = {'bottom': None}
    if top is not None:
        faces['top'] = top
    return m.box(x0, y, z0, x1, y + h, z1, color, faces=faces)


def card_edge(m, pcb, y0, y1, depth, n=28, key=(6, 7), fingers=14, gold=GOLD, fn=None):
    """A card-edge tongue of a board (PCB between y0 and y1) sticking out `depth` cm towards
    +Z from z = 0, centred on x = 0: n contacts at PITCH, the key slot between contacts
    key[0] and key[1] (counted from the left), gold fingers on top drawn as `fingers`
    strips (fewer than the contacts, so they stay legible at icon size). fn moves the
    result into place."""
    w = n * PITCH
    x0 = -w / 2
    k = x0 + key[0] * PITCH                 # left side of the key slot
    ks = 0.12                               # half width of the slot
    ids = []
    for a, b in ((x0, k - ks), (k + ks, x0 + w)):
        ids += m.box(a, y0, 0.0, b, y1, depth, pcb, faces={'back': None})
    # fingers on the top face, split by the key
    step = w / fingers
    for i in range(fingers):
        a, b = x0 + i * step + 0.07, x0 + (i + 1) * step - 0.07
        if a < k + ks + 0.05 and b > k - ks - 0.05:
            if k - a > b - k:
                b = k - ks - 0.07
            else:
                a = k + ks + 0.07
        if b - a < 0.1:
            continue
        ids += m.decal_xz([(a, 0.15), (b, 0.15), (b, depth - 0.08), (a, depth - 0.08)], y1, gold, lift=0.015)
    if fn is not None:
        m.transform(ids, fn)
    return ids


def then(*fns):
    """Compose point transforms, applied left to right."""
    def f(p):
        for g in fns:
            p = g(p)
        return p
    return f


def circle(cx, cy, r, n, a0=0.0):
    """n points round a circle (counter-clockwise), the first at angle a0 (degrees)."""
    return [(cx + r * math.cos(math.radians(a0 + 360.0 * i / n)),
             cy + r * math.sin(math.radians(a0 + 360.0 * i / n))) for i in range(n)]


def ring_quads(cx, cy, r0, r1, n):
    """The n quads of a flat ring between radii r0 and r1 (2D, counter-clockwise)."""
    a, b = circle(cx, cy, r0, n), circle(cx, cy, r1, n)
    return [[a[i], b[i], b[(i + 1) % n], a[(i + 1) % n]] for i in range(n)]


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def side_decal(m, pts_zy, x, color, lift=0.02):
    """A flat area on a side wall at x ((z, y) points), facing away from x = 0."""
    s = 1 if x > 0 else -1
    return m.polygon([(x + s * lift, y, z) for z, y in pts_zy], color, normal=(s, 0, 0))


def vga(m, cx, cy, z, metal, insert, hole):
    """A DE-15 (VGA) socket on a +Z facing wall at depth z: the metal flange, the
    trapezoid D-shell standing out of it with the coloured insert inside, and the two
    screw posts."""
    ids = m.box(cx - 1.55, cy - 0.62, z, cx + 1.55, cy + 0.62, z + 0.1, metal, faces={'back': None})
    shell = [(cx - 1.05, cy + 0.42), (cx - 0.85, cy - 0.42), (cx + 0.85, cy - 0.42), (cx + 1.05, cy + 0.42)]
    ids += m.extrude_xy(shell, z + 0.1, z + 0.6, metal, back=False)
    inner = [(cx - 0.9, cy + 0.3), (cx - 0.74, cy - 0.3), (cx + 0.74, cy - 0.3), (cx + 0.9, cy + 0.3)]
    ids += m.decal_xy(inner, z + 0.6, insert, lift=0.02)
    for sx in (-1, 1):
        ids += m.cylinder_z(cx + sx * 1.3, cy, 0.17, z + 0.1, z + 0.5, hole, segments=6, back=False)
    return ids


def slab(m, x0, z0, x1, z1, r, y0, y1, color, bevel=0.0, top=None, side=None, bottom=False, seg=3):
    """A box with rounded vertical corners (radius r) from y0 to y1, its top edge bevelled
    by `bevel` cm (in and down). Returns the top's outline (x, z) at y1."""
    out = Model.rounded_rect(x0, z0, x1, z1, r, seg)      # counter-clockwise in (x, z)
    yb = y1 - bevel
    m.prism(out, y0, yb, color, top=False, bottom=None if bottom else False, side=side)
    if bevel <= 0:
        m.polygon([(x, y1, z) for x, z in out], top or color, normal=(0, 1, 0))
        return out
    inn = Model.rounded_rect(x0 + bevel, z0 + bevel, x1 - bevel, z1 - bevel, max(0.05, r - bevel), seg)
    n = len(out)
    for i in range(n):
        a, b = out[i], out[(i + 1) % n]
        c, d = inn[(i + 1) % n], inn[i]
        m.polygon([(a[0], yb, a[1]), (b[0], yb, b[1]), (c[0], y1, c[1]), (d[0], y1, d[1])], side or color,
                  normal=_up_out(a, b))
    m.polygon([(x, y1, z) for x, z in inn], top or color, normal=(0, 1, 0))
    return inn


def _up_out(a, b):
    """The outward-and-up normal of a bevel facet over the outline edge a -> b (x, z)."""
    ex, ez = b[0] - a[0], b[1] - a[1]
    l = math.hypot(ex, ez) or 1.0
    # counter-clockwise in (x, z): outward = (ez, -ex)
    return (ez / l, 1.0, -ex / l)
