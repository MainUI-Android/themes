# SPDX-License-Identifier: GPL-3.0-or-later
"""Shared parts of the models built on the SNES (snes-hacks, snesmsu1, satellaview, sufami,
sgb): the console merged in, its slot, a cartridge body that fills the slot, and flat
shapes laid on a plane. Not a system itself."""
import math

from models import load, module

S = module('snes')      # the console's dimensions: W2, ZB, ZF, HP, SLOT_Z, SEAT, FLOOR ...

CART_X = 6.5            # half width of a cartridge in the slot (13.0 cm)
CART_Z = 1.0            # half depth (2.0 cm)
CART_Y0 = S.HP - S.SEAT  # a seated cartridge's bottom


def console(m, dy=0.0, flaps=True):
    """Merge the SNES into [m], raised [dy] cm. flaps=False leaves out the slot's dust
    flaps: with a cartridge in, they are folded down under it."""
    keep = None if flaps else (lambda pts, c: c != S.FLAP)
    return m.merge(load('snes'), m.move(0, dy, 0), keep=keep)


def circle(cx, cy, r, n, a0=0.0):
    return [(cx + r * math.cos(math.radians(a0 + 360.0 * i / n)),
             cy + r * math.sin(math.radians(a0 + 360.0 * i / n))) for i in range(n)]


def arc(cx, cy, r, a0, a1, seg):
    """Points on an arc from a0 to a1 degrees, both ends included."""
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / seg)),
             cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / seg))) for i in range(seg + 1)]


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def ring_xy(m, cx, cy, r0, r1, z0, z1, color, n=16, a0=0.0, inner=None):
    """A flat ring (washer) facing +Z: hole radius r0, outer radius r1, from z0 to z1."""
    i_pts = circle(cx, cy, r0, n, a0)
    o_pts = circle(cx, cy, r1, n, a0)
    ids = []
    for k in range(n):
        a, b = o_pts[k], o_pts[(k + 1) % n]
        c, d = i_pts[(k + 1) % n], i_pts[k]
        ids += m.quad((a[0], a[1], z1), (b[0], b[1], z1), (c[0], c[1], z1), (d[0], d[1], z1), color)
        ids += m.quad((d[0], d[1], z0), (c[0], c[1], z0), (b[0], b[1], z0), (a[0], a[1], z0), color)
        ids += m.quad((a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z1), (a[0], a[1], z1), color)
        ids += m.quad((c[0], c[1], z0), (d[0], d[1], z0), (d[0], d[1], z1), (c[0], c[1], z1), inner or color)
    return ids
