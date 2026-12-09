# SPDX-License-Identifier: GPL-3.0-or-later
"""SNES hacks (modified games): the Super Nintendo with a spanner lying across it; low-poly.

The console is the snes model (20.0 x 24.2 x 7.2 cm). What makes it read as SNES hacks:
  * the North American SNES as the snes icon shows it: the grey box, the purple
    sliders, the slot housing, the grooved front with the controller ports
  * a chrome combination spanner, 24 cm long, lying flat on the rear top (flush with
    the slot housing, the highest part) behind the slot, from the left front to the
    right back: the open jaw at the left, the ring end at the right, both heads
    reaching a little past the sides
"""
import math

from models import module
from model import Mat, Model

F = module('_snes_family')
S = F.S

SUBJECT = "Super Nintendo (North American) with a chrome spanner lying across it, for ROM hacks"
REFS = ["user-supplied lineup photo: North American SNES with its controller, studio photo on white",
        "user-supplied lineup photo: North American SNES with its pad (small)"]
VIEW = (28, 32)
FLAT = (20, 46)
FOV = 22

STEEL = Mat('metal', (150, 158, 174))      # chrome spanner
HOLLOW = Mat('metal', (96, 102, 116))      # the walls inside the ring and the jaw

m = Model('snes-hacks')
F.console(m)

# ---------------------------------------------------------------- the spanner
# drawn flat in the XY plane (u = x along it, open jaw at -u; v = y across), then laid
# on the slot housing, turned so the jaw points to the front left
L = 24.0                     # over the two heads
RJ, RR, R0 = 2.3, 2.0, 1.2    # open head radius; ring outer and inner radius
RN = 16                      # ring segments
UJ, UR = -L / 2 + RJ, L / 2 - RR
JAW = 1.6                    # jaw opening
TJ = 15.0                    # the jaw opens at 15 degrees to the handle
HW0, HW1 = 0.8, 1.0          # half width of the handle: middle, necks
T = 0.7                      # thickness
ANG = 18.0
Y0 = S.HP                    # the rear top
CZ = -6.2                    # behind the slot, the jaw kept off the shoulder


def ring_rim():
    """Where the handle meets the ring: the ring's outer polygon between the handle's two
    edges (v = -HW1 .. HW1 on its -u side), bottom to top."""
    ring = F.circle(UR, 0.0, RR, RN)
    out = []
    for c in (-HW1, HW1):
        for i in range(RN):
            (ua, va), (ub, vb) = ring[i], ring[(i + 1) % RN]
            if (va - c) * (vb - c) < 0 and ua + ub < 2 * UR:
                t = (c - va) / (vb - va)
                out.append((ua + t * (ub - ua), c))
    between = [p for p in ring if p[0] < UR and abs(p[1]) < HW1]
    between.sort(key=lambda p: p[1])
    return [out[0]] + between + [out[1]]


def outline():
    """The open head and the handle (u, v), counter-clockwise; the handle ends in the
    ring's rim. Also returns which edges lie on that rim (no wall there)."""
    a = math.radians(TJ)
    d = (-math.cos(a), math.sin(a))             # out of the jaw
    n = (math.sin(a), math.cos(a))              # across it, to +v
    h = JAW / 2
    s = math.sqrt(RJ * RJ - h * h)
    p_hi = (UJ + s * d[0] + h * n[0], s * d[1] + h * n[1])
    p_lo = (UJ + s * d[0] - h * n[0], s * d[1] - h * n[1])
    a_hi = math.degrees(math.atan2(p_hi[1], p_hi[0] - UJ)) % 360
    a_lo = math.degrees(math.atan2(p_lo[1], p_lo[0] - UJ)) % 360
    psi = 38.0                                  # where the neck leaves the head
    lower = F.arc(UJ, 0.0, RJ, a_lo, 360 - psi, 7)
    upper = F.arc(UJ, 0.0, RJ, psi, a_hi, 6)
    neck = UJ + RJ + 1.2
    rim = ring_rim()
    um = (neck + rim[0][0]) / 2
    floor = [(UJ + h * (n[0] * math.cos(math.radians(t)) - d[0] * math.sin(math.radians(t))),
              h * (n[1] * math.cos(math.radians(t)) - d[1] * math.sin(math.radians(t))))
             for t in range(0, 181, 30)]
    pts = (lower + [(neck, -HW1), (um, -HW0)] + rim + [(um, HW0), (neck, HW1)] + upper
           + floor)
    i0 = len(lower) + 2
    on_rim = set(range(i0, i0 + len(rim) - 1))
    return pts, on_rim


OUT, ON_RIM = outline()
w = Model('spanner')
w.extrude_xy(OUT, 0.0, T, STEEL, side=False)
k = len(OUT)
jaw0 = k - 7                                    # the jaw floor's first point
for i in range(k):
    if i in ON_RIM:
        continue
    (xa, ya), (xb, yb) = OUT[i], OUT[(i + 1) % k]
    w.quad((xa, ya, T), (xa, ya, 0.0), (xb, yb, 0.0), (xb, yb, T), HOLLOW if i >= jaw0 - 1 else STEEL)
F.ring_xy(w, UR, 0.0, R0, RR, 0.0, T, STEEL, n=RN, inner=HOLLOW)

lay, turn, put = Model.rot_x(-90), Model.rot_y(ANG), Model.move(0, Y0, CZ)
m.merge(w, lambda p: put(turn(lay(p))))
