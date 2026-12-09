# SPDX-License-Identifier: GPL-3.0-or-later
"""NEC PC Engine SuperGrafx (1989), dark grey.

Real size about 30 x 25 x 8 cm. Plan and layout measured from the owner's
photo straight from above (the 14 cm wide spine sets the scale); heights
from knowledge of the real console. What makes it read as the SuperGrafx:
the big dark grey body in three parts, a tall central spine with vertical
ribs down both edges, four round screw caps and the card slot at its rear,
two low side wings each with a raised hatch at the back (the green power
switch on the left one) and three long horizontal ribs ending in round
knobs at the outer edge, and the flat tongue behind the spine.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import Mat, Model  # noqa: E402
from _nec import loft, ngon, rrect  # noqa: E402

SUBJECT = "NEC PC Engine SuperGrafx (PI-TG4, 1989), dark grey"
REFS = ["user-supplied photo: SuperGrafx from above on a wooden table"]
VIEW = (-22, 50)
FLAT = (0, 58)

BODY = Mat('shell', (80, 80, 85))
SPINE = Mat('shell2', (88, 88, 94))
RIBC = Mat('trim', (98, 98, 104))
GROOVE = Mat('trim', (36, 36, 40))
UNDER = Mat('trim', (40, 40, 44))
HOLE = Mat('hole', (14, 14, 16))
POCKET = Mat('hole', (44, 44, 48))
SCREW = Mat('trim', (50, 50, 54))
SWITCH = Mat('accent', (20, 160, 100))
PORT = Mat('trim', (56, 56, 60))

m = Model('supergrafx')

XW = 15.1                 # wings' half width
WZ0, WZ1 = -5.4, 10.6     # wings back / front
HW = 4.6                  # wing deck
HATCH_Z1 = -1.4           # hatches: from the wings' back to here
HHATCH = 5.9
SX = 7.0                  # spine half width
SZ0, SZ1 = -6.4, 12.5     # spine back / front
HS = 8.0                  # spine top
TZ0 = -12.5               # tongue back
HT0, HT1 = 2.6, 4.2       # tongue height at its back / at the spine

# ---------------------------------------------------------------- wings
for s in (-1, 1):
    xo, xi = s * XW, s * (SX - 0.2)
    x0, x1 = min(xo, xi), max(xo, xi)
    plan = rrect(x0, WZ0, x1, WZ1, 1.2, seg=2)
    base = rrect(x0 + 0.4, WZ0 + 0.4, x1 - 0.4, WZ1 - 0.4, 0.8, seg=2)
    loft(m, [(0.0, base), (0.5, base), (0.7, plan), (HW - 0.4, plan),
             (HW, rrect(x0 + 0.3, WZ0 + 0.3, x1 - 0.3, WZ1 - 0.3, 0.9, seg=2))], BODY,
         band_colors=[UNDER, UNDER, BODY, BODY], bottom=UNDER)
    # the hatch at the back, a little wider than the wing
    hx0, hx1 = (min(s * 16.2, s * 7.4), max(s * 16.2, s * 7.4))
    hp0 = rrect(hx0, WZ0 - 0.3, hx1, HATCH_Z1, 0.8, seg=2)
    hp1 = rrect(hx0 + 0.25, WZ0 - 0.05, hx1 - 0.25, HATCH_Z1 - 0.25, 0.6, seg=2)
    loft(m, [(HW - 1.2, hp0), (HHATCH - 0.25, hp0), (HHATCH, hp1)], BODY, bottom=UNDER)
    for hx in (hx0 + 0.6, hx1 - 0.6):
        for hz in (WZ0 + 0.3, HATCH_Z1 - 0.6):
            m.decal_xz(ngon(hx, hz, 0.14, 6), HHATCH, GROOVE)
    # three ribs ending in round knobs at the outer edge
    gx0, gx1 = (min(s * (XW - 0.3), s * SX), max(s * (XW - 0.3), s * SX))
    for gz in (-0.95, 2.65, 5.95, 9.25):
        m.decal_xz([(gx0, gz - 0.45), (gx1, gz - 0.45), (gx1, gz + 0.45), (gx0, gz + 0.45)], HW, GROOVE)
    for rz in (1.0, 4.3, 7.6):
        kx = s * (XW - 1.5)
        rx0, rx1 = (min(kx, s * SX), max(kx, s * SX))
        m.box(rx0, HW, rz - 0.85, rx1, HW + 0.55, rz + 0.85, RIBC, faces={'bottom': None})
        m.cylinder(kx, rz, 1.3, HW, HW + 0.8, RIBC, segments=14, bottom=False)
        m.decal_xz(ngon(kx, rz, 0.85, 14), HW + 0.8, GROOVE)
        m.decal_xz(ngon(kx, rz, 0.75, 14), HW + 0.8, RIBC, lift=0.04)
# power switch on the left hatch
m.decal_xz([(-11.7, -4.2), (-10.3, -4.2), (-10.3, -2.6), (-11.7, -2.6)], HHATCH, HOLE)
m.box(-11.6, HHATCH, -4.1, -10.9, HHATCH + 0.35, -3.0, SWITCH, faces={'bottom': None})
# controller port on the front of the right wing
m.decal_xy(ngon(10.0, 2.0, 0.8, 10), WZ1, PORT)
m.decal_xy(ngon(10.0, 2.0, 0.55, 10), WZ1, HOLE, lift=0.04)

# ---------------------------------------------------------------- tongue
tongue = [(TZ0, 0.0), (TZ0, HT0), (TZ0 + 0.6, HT0 + 0.2), (SZ0, HT1), (SZ0, 0.0)]
m.extrude_yz(tongue, -6.8, 6.8, BODY, side=None)
m.decal_xz([(-6.7, -10.2), (6.7, -10.2), (6.7, -9.9), (-6.7, -9.9)], HT0 + 0.2 + (HT1 - HT0 - 0.2) * 0.4, GROOVE,
           lift=0.05)

# ---------------------------------------------------------------- spine
sp0 = rrect(-SX, SZ0, SX, SZ1, 0.9, seg=2)
sp1 = rrect(-SX + 0.35, SZ0 + 0.35, SX - 0.35, SZ1 - 0.35, 0.6, seg=2)
loft(m, [(0.0, sp0), (HS - 0.35, sp0), (HS, sp1)], SPINE, bottom=UNDER)
# vertical ribs down both edges of the top
for s in (-1, 1):
    for k in range(5):
        x = s * (SX - 0.75 - 0.32 * k)
        m.decal_xz([(x - 0.08, SZ0 + 2.0), (x + 0.08, SZ0 + 2.0), (x + 0.08, SZ1 - 1.2), (x - 0.08, SZ1 - 1.2)], HS,
                   GROOVE)
# screw caps
for cx in (-4.3, 4.3):
    for cz in (-0.7, 8.3):
        m.cylinder(cx, cz, 0.85, HS, HS + 0.12, SCREW, segments=12, bottom=False)
        m.decal_xz(ngon(cx, cz, 0.45, 8), HS + 0.12, HOLE)
# the card slot at the rear of the top: a dark pocket with the slot in its floor
m.decal_xz([(-3.1, SZ0 + 0.6), (3.1, SZ0 + 0.6), (3.1, 1.0), (-3.1, 1.0)], HS, GROOVE)
m.decal_xz([(-2.8, SZ0 + 0.9), (2.8, SZ0 + 0.9), (2.8, 0.7), (-2.8, 0.7)], HS, POCKET, lift=0.04)
m.decal_xz([(-2.8, -4.4), (2.8, -4.4), (2.8, -3.9), (-2.8, -3.9)], HS, HOLE, lift=0.06)
