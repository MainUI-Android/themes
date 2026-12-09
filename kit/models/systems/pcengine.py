# SPDX-License-Identifier: GPL-3.0-or-later
"""NEC TurboGrafx-16 (1989, the North American PC Engine), black.

Real size about 36 x 23 x 7.5 cm. Shape and layout follow the studio photo of
the console with its TurboPad (front right) and the small lineup crop. What
makes it read as the TurboGrafx-16: the long, low black slab with a short
vertical front face and a grooved slope above it (four grooves left and
right of the card slot), the HuCard pocket cut into the front right of
centre, ribbed floor and round finger scoop, the broad hump the card slides
under, the raised rear deck in three panels with chamfered ends, the orange
badge stripe and red disc on the left of the top, the power slide on the
front face left of the pocket and the controller port right of it.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import Mat, Model  # noqa: E402
from _nec import arc, end_ring, loft, ngon, rrect, strip  # noqa: E402

SUBJECT = "NEC TurboGrafx-16 (1989), black"
REFS = ["user-supplied studio photo: TurboGrafx-16 with its TurboPad, from the front right",
        "user-supplied lineup crop: TurboGrafx-16 with its pad (tiny)"]
VIEW = (28, 26)
FLAT = (14, 42)

BODY = Mat('shell', (60, 59, 62))
DECK = Mat('shell2', (70, 68, 70))      # raised rear deck (catches more light)
GROOVE = Mat('trim', (22, 22, 24))
UNDER = Mat('trim', (30, 30, 32))
FLOOR = Mat('hole', (34, 37, 35))       # pocket floor
RIB = Mat('trim', (50, 52, 50))
SLOT = Mat('hole', (28, 46, 32))        # the slot, the green board showing in it
SCOOP = Mat('hole', (24, 24, 26))
KNOB = Mat('button', (44, 44, 48))
PORT = Mat('trim', (40, 40, 44))
HOLE = Mat('hole', (8, 8, 10))
ORANGE = Mat('accent', (226, 92, 40))
RED = Mat('accent', (206, 72, 48))
LED = Mat('light', (236, 168, 40))

W = 36.0
XL, XR = -W / 2, W / 2
ZF, ZB = 11.5, -11.5
H1 = 4.0                  # top of the vertical front face
H1B, Z1B = 4.45, ZF - 0.45  # rounded front edge
H2, Z2 = 5.5, ZF - 3.0    # top of the grooved slope = the front deck
H3 = 7.6                  # raised rear deck
ZR0, ZR1 = -2.4, -3.6     # its front edge at the deck / at its top
R = 2.6                   # plan corner radius

SX0, SX1 = 2.6, 10.8      # HuCard pocket
SCX = (SX0 + SX1) / 2
HP = H1 - 0.45            # pocket floor
ZH = ZF - 5.4             # back wall of the pocket = front of the hump
HH = H2 + 0.9            # hump top

m = Model('pcengine')


def block(side, xin, xout):
    rings = [(0.0, end_ring(side, xin, xout - side * 0.5, ZB + 0.5, ZF - 0.5, R - 0.5)),
             (0.6, end_ring(side, xin, xout - side * 0.5, ZB + 0.5, ZF - 0.5, R - 0.5)),
             (0.8, end_ring(side, xin, xout, ZB, ZF, R)),
             (H1, end_ring(side, xin, xout, ZB, ZF, R)),
             (H1B, end_ring(side, xin, xout - side * 0.15, ZB, Z1B, R)),
             (H2, end_ring(side, xin, xout - side * 0.5, ZB, Z2, R))]
    loft(m, rings, BODY, closed=False, bottom=UNDER, band_colors=[UNDER, UNDER, BODY, BODY, BODY])
    prof = [(ZF - 0.5, 0.0), (ZF - 0.5, 0.6), (ZF, 0.8), (ZF, H1), (Z1B, H1B), (Z2, H2), (ZB, H2), (ZB, 0.8), (ZB + 0.5, 0.6), (ZB + 0.5, 0.0)]
    m.polygon([(xin, y, z) for z, y in prof], BODY, normal=(-side, 0, 0))


# ---------------------------------------------------------------- lower body
block(-1, SX0, XL)
block(+1, SX1, XR)
mid = [(ZF - 0.5, 0.0), (ZF - 0.5, 0.6), (ZF, 0.8), (ZF, HP), (ZH, HP), (ZH, H2), (ZB, H2), (ZB, 0.8), (ZB + 0.5, 0.6), (ZB + 0.5, 0.0)]
m.extrude_yz(mid, SX0, SX1, BODY, right=False, left=False)
m.polygon([(SX0, 0, ZB + 0.5), (SX1, 0, ZB + 0.5), (SX1, 0, ZF - 0.5), (SX0, 0, ZF - 0.5)], UNDER, normal=(0, -1, 0))

# ---------------------------------------------------------------- raised rear deck
inset = 0.5
deck0 = rrect(XL + inset, ZB, XR - inset, ZR0, R - inset, rf=1.2)
deck1 = rrect(XL + 1.4, ZB + 0.7, XR - 1.4, ZR1, 1.4, rf=0.6)
loft(m, [(H2, deck0), (H3, deck1)], BODY, top=DECK, bottom=False)
# seams between the three panels, across the top and down the front slope
for sx in (-8.6, 9.4):
    m.decal_xz([(sx - 0.08, ZB + 0.7), (sx + 0.08, ZB + 0.7), (sx + 0.08, ZR1), (sx - 0.08, ZR1)], H3, GROOVE)
    strip(m, (H2, ZR0), (H3, ZR1), 0.0, 1.0, sx - 0.08, sx + 0.08, GROOVE, (ZR0 - ZR1, H3 - H2))

# ---------------------------------------------------------------- the hump over the slot
HX0, HX1 = SX0 - 0.4, SX1 + 0.4
hump = [(ZH, H2 - 0.01), (ZH, HH), (ZR1 + 0.3, H3 - 0.02), (ZR1 - 0.5, H3 - 0.02), (ZR1 - 0.5, H2 - 0.01)]
m.extrude_yz(hump, HX0, HX1, BODY, right=False, left=False)
# sloping flanks down to the deck
for s_, xs in ((-1, HX0), (1, HX1)):
    a_, b_ = (xs, HH, ZH), (xs, H3 - 0.02, ZR1 + 0.3)
    c_, d_ = (xs + s_ * 0.5, H2, ZH), (xs + s_ * 1.0, H2, ZR0 + 0.2)
    e_ = (xs + s_ * 0.9, H3 - 0.4, ZR1 + 0.2)
    for tri in ((c_, d_, b_), (c_, b_, a_), (d_, e_, b_)):
        m.polygon(list(tri), BODY, normal=(s_ * 0.6, 0.8, 0.25))
# the expansion bus opening across the back
m.polygon([(x, y, ZB - 0.02) for x, y in ((7.0, 2.4), (-7.0, 2.4), (-7.0, 3.6), (7.0, 3.6))], HOLE, normal=(0, 0, -1))
# the slot in the hump's front wall
m.decal_xy([(SCX - 2.9, H2 - 0.15), (SCX + 2.9, H2 - 0.15), (SCX + 2.9, H2 + 0.45), (SCX - 2.9, H2 + 0.45)], ZH, SLOT)

# ---------------------------------------------------------------- pocket
for z0, z1 in ((ZH, ZF),):
    m.decal_xz([(SX0, z0), (SX1, z0), (SX1, z1), (SX0, z1)], HP, FLOOR, lift=0.01)
for k in range(9):
    x = SX0 + 0.8 + k * (SX1 - SX0 - 1.6) / 8
    m.decal_xz([(x - 0.07, ZH + 0.2), (x + 0.07, ZH + 0.2), (x + 0.07, ZF - 2.6), (x - 0.07, ZF - 2.6)], HP, RIB,
               lift=0.025)
m.decal_xz([(SCX, ZF)] + arc(SCX, ZF, 1.9, 2.1, 0, -180, 8), HP, SCOOP, lift=0.03)
m.decal_xy([(SCX, HP)] + arc(SCX, HP, 1.9, 1.2, 180, 360, 8), ZF, SCOOP)

# ---------------------------------------------------------------- slope grooves, badge, lights
for k in range(4):
    t0 = 0.16 + 0.2 * k
    for x0, x1 in ((XL + 1.6, SX0 - 1.0), (SX1 + 1.2, XR - 1.6)):
        strip(m, (H1B, Z1B), (H2, Z2), t0, t0 + 0.09, x0, x1, GROOVE, (Z1B - Z2, H2 - H1B))
BZ = Z2 - 1.6
m.decal_xz([(-11.2, BZ - 0.28), (-4.4, BZ - 0.28), (-4.4, BZ + 0.28), (-11.2, BZ + 0.28)], H2, ORANGE)
m.decal_xz(ngon(-3.6, BZ, 0.5, 10), H2, RED)
for lx in (XL + 4.0, SX1 + 2.0):
    m.decal_xz(ngon(lx, Z2 - 0.4, 0.12, 6), H2, LED)

# power slide (moving part) on the front face left of the pocket
SWX, SWY = SX0 - 3.2, 2.3
m.decal_xy([(SWX - 0.55, SWY - 0.9), (SWX + 0.55, SWY - 0.9), (SWX + 0.55, SWY + 0.9), (SWX - 0.55, SWY + 0.9)],
           ZF, HOLE)
with m.part('switch'):
    m.box(SWX - 0.4, SWY - 0.75, ZF, SWX + 0.1, SWY + 0.75, ZF + 0.4, KNOB, faces={'back': None})

# controller port low on the front face right of the pocket
PX, PY = SX1 - 1.0, 1.9
m.cylinder_z(PX, PY, 0.85, ZF - 0.02, ZF + 0.12, PORT, segments=10, back=False)
m.decal_xy(ngon(PX, PY, 0.55, 8), ZF + 0.12, HOLE)
