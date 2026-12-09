# SPDX-License-Identifier: GPL-3.0-or-later
"""Shared parts of the PDA, phones and personal computers (palm, j2me, android, dos, vmac):
rounded slabs with bevelled edges for the pocket devices, raised keys, a stylus, a flat face
with a framed opening sunk into it. The slab lofts are _nintendo_handheld's, the keyboards
and CRTs _uk_micros's and _japan_micros's. Not a system itself."""
import math

from model import Model
from _nintendo_handheld import band, button, decal, loft, offset, ring_face, rrect, slab  # noqa: F401
from _micros_world import rod  # noqa: F401


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def circle(cx, cy, r, n=16, a0=0.0):
    return [(cx + r * math.cos(math.radians(a0 + 360.0 * i / n)),
             cy + r * math.sin(math.radians(a0 + 360.0 * i / n))) for i in range(n)]


def rr(x0, y0, x1, y1, r, seg=4):
    return Model.rounded_rect(x0, y0, x1, y1, r, seg)


def pill(cx, cy, w, h, seg=4):
    return rr(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, min(w, h) / 2, seg)


def rr_shape(x0, y0, x1, y1, r, seg=4):
    """outline(inset) of a rounded rectangle for slab(): the same point count at any inset."""
    return lambda i: rr(x0 + i, y0 + i, x1 - i, y1 - i, max(0.02, r - i), seg)


def key(m, pts_at, z, h, top, side=None, bevel=0.06):
    """A raised key on a +Z face at depth z: pts_at(inset) its outline, [h] tall, the top's
    edge bevelled by [bevel]."""
    rings = [[(x, y, z - 0.01) for x, y in pts_at(0.0)], [(x, y, z + h - bevel) for x, y in pts_at(0.0)],
             [(x, y, z + h) for x, y in pts_at(bevel)]]
    return loft(m, rings, side or top, cap0=False, cap1=top, bands=[side or top, side or top])


def round_key(m, cx, cy, r, z, h, top, side=None, seg=16, bevel=0.06):
    return key(m, lambda i: circle(cx, cy, r - i, seg), z, h, top, side, bevel)


def rr_key(m, x0, y0, x1, y1, r, z, h, top, side=None, seg=3, bevel=0.06):
    return key(m, lambda i: rr(x0 + i, y0 + i, x1 - i, y1 - i, max(0.02, r - i), seg), z, h, top, side, bevel)


def face_with_opening(m, outer, inner, z, col):
    """A flat +Z face at depth z: the outline [outer] with the opening [inner] cut out of
    it. Both 2D, counter-clockwise, the same point count, the opening inside."""
    return ring_face(m, [(x, y, z) for x, y in outer], [(x, y, z) for x, y in inner], col, (0, 0, 1))


def sunk_frame(m, outlines, col, cols=None):
    """The walls of an opening sunk into a +Z face: outlines [(z, pts)] from the face inwards,
    each the same point count; the walls face the opening's middle."""
    rings = [[(x, y, z) for x, y in pts] for z, pts in outlines]
    out = []
    for k in range(len(rings) - 1):
        out += band(m, rings[k], rings[k + 1], (cols or {}).get(k, col), inward=True)
    return out


def crt(m, y0, zf, w, h, d, body, under, wall, glass, opening, sink, frame=6.0, hood=(0.7, 0.75),
        r=0.8, x0=0.0, seg=4):
    """A CRT monitor standing on y = y0, its front face at z = zf: the front frame w x h,
    [frame] deep (its top corners rounded by r), the hood behind it tapering to [hood]
    (fractions of w and h) at depth d. opening = (x0, y0, x1, y1, r) of the screen's opening
    (y above the monitor's foot); its walls ([wall]) sink [sink] deep to the glass, 0.8 cm
    smaller all round. Returns the depth of the glass."""
    hw = w / 2
    out = [(x0 + x, y0 + y) for x, y in rrect(-hw, 0.0, hw, h, (r, r, 0.02, 0.02), seg)]
    ox0, oy0, ox1, oy1, orr = opening
    hole = [(x0 + x, y0 + y) for x, y in rrect(ox0, oy0, ox1, oy1, orr, seg)]
    inner = [(x0 + x, y0 + y) for x, y in rrect(ox0 + 0.8, oy0 + 0.8, ox1 - 0.8, oy1 - 0.8, max(0.2, orr - 0.6), seg)]
    fz = zf - frame
    face_with_opening(m, out, hole, zf, body)
    m.extrude_xy(out, fz, zf, body, front=False, back=False)
    bw, bh = w * hood[0] / 2, h * hood[1]
    back = [(x0 + x, y0 + y) for x, y in rrect(-bw, 0.0, bw, bh, (r, r, 0.02, 0.02), seg)]
    zb = zf - d
    rings = [[(x, y, fz) for x, y in out], [(x, y, zb) for x, y in back]]
    n = len(out)
    for i in range(n):
        j = (i + 1) % n
        a, b = rings[0], rings[1]
        col = under if max(out[i][1], out[j][1]) < y0 + 1e-6 else body
        m.polygon([a[j], a[i], b[i], b[j]], col, normal=(out[j][1] - out[i][1], out[i][0] - out[j][0], 0.0))
    m.polygon([(x, y, zb) for x, y in back], body, normal=(0, 0, -1))
    zg = zf - sink
    sunk_frame(m, [(zf, hole), (zg, inner)], wall)
    m.polygon([(x, y, zg) for x, y in inner], glass, normal=(0, 0, 1))
    return zg
