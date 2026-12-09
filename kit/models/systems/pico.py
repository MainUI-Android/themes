# SPDX-License-Identifier: GPL-3.0-or-later
"""Sega Pico (1993), open: the turquoise book-shaped case with its purple lid lining,
about 31 x 4.5 x 21 cm closed (W x H x D, the base); the lid open to 105 degrees.

What makes it read as the Pico (open, as it is always shown and as the owner's photo of
it open shows it; the closed case is a plain turquoise slab that reads as nothing):
  * a turquoise base, narrower at the hinge and flaring out into two rounded grips at the
    front, on a purple bottom shell
  * the big yellow drawing pad filling the middle of the base, a little right of centre,
    with the yellow Magic Pen lying across it and its white cable
  * the big red button high on the left grip and the four small coloured direction
    buttons in a diamond below it; the red pen holder on the right grip
  * the lid standing up behind on a purple hinge, purple inside, holding the Storyware
    book: an illustrated left page with a red balloon, an illustrated right page with a
    yellow lower part; the small red page sensor on the lid's right edge
Layout measured on the owner's photo of it open (from the front, about 42 degrees above);
the closed photo gives the colours of the turquoise and the purple. No logos.
"""
import math

from models import module
from model import Mat, Model

S = module('_sega_8bit')
face = S.face

SUBJECT = "Sega Pico (1993), open with its Storyware book and Magic Pen"
REFS = ["user-supplied lineup photo: Sega Pico open with its pen and drawing pad, dark background",
        "user-supplied lineup photo: Sega Pico closed (the book-shaped case), white background"]
VIEW = (10, 44)
FLAT = (0, 42)
FOV = 24

TEAL = Mat('shell', (0, 146, 172))         # turquoise case
PURPLE = Mat('shell2', (60, 48, 140))      # lid lining and sides, hinge, bottom shell
PAD = Mat('accent', (240, 206, 54))        # the yellow drawing pad (frame)
PAD_IN = Mat('label', (248, 222, 92))      # its writing area
RED = Mat('button', (222, 38, 46))         # big red button, pen holder, page sensor
RED_DK = Mat('accent', (160, 24, 34))
BTN_W = Mat('button', (226, 236, 232))     # direction buttons
BTN_B = Mat('button', (40, 80, 190))
BTN_G = Mat('button', (60, 160, 80))
BTN_R = Mat('button', (210, 90, 50))
PEN = Mat('button', (236, 214, 60))        # Magic Pen
PEN_TIP = Mat('trim', (40, 90, 60))
CABLE = Mat('trim', (214, 226, 222))       # the pen's cable
PAGE_L = Mat('label', (240, 222, 110))      # Storyware: left page picture
PAGE_R = Mat('label', (196, 170, 200))     # right page picture
PAGE_Y = Mat('label', (250, 220, 90))      # yellow lower part of the right page, page edges
ART_G = Mat('label', (96, 150, 70))        # green in the pictures
ART_R = Mat('label', (214, 50, 56))        # the red balloon

YT = 4.5                   # top of the base
YP = 0.8                   # top of the purple bottom shell
ZH = -10.3                 # hinge line (back of the base)

m = Model('pico')


def base_outline(inset=0.0):
    """(x, z) outline of the base: narrow at the hinge, flaring into the two front grips."""
    half = [(0, 10.5)] + S.arc(12.0, 7.0, 3.5, 90, 0, 5) + [(15.5, 1.0), (14.9, -2.6), (13.8, -5.4)] + \
        S.arc(11.5, -8.5, 2.0, 0, -90, 3) + [(0, -10.5)]
    pts = half[:-1] + [(-x, z) for x, z in reversed(half[1:])]
    return [(x * (1 - inset / 15.5), z * (1 - inset / 10.5)) for x, z in pts]


# ------------------------------------------------------------------ base
m.prism(base_outline(0.25), 0, YP, PURPLE)
m.prism(base_outline(), YP, YT, TEAL, bottom=False)

# drawing pad: a yellow frame with the writing area, a little right of centre
m.decal_xz([(-7.3, -6.4), (8.3, -6.4), (8.3, 7.0), (-7.3, 7.0)], YT, PAD, lift=0.03)
m.decal_xz([(-6.5, -5.6), (7.5, -5.6), (7.5, 6.2), (-6.5, 6.2)], YT, PAD_IN, lift=0.06)

# big red button and the coloured direction buttons below it
m.cylinder(-12.2, -1.5, 1.3, YT, YT + 0.5, RED, segments=14, side=RED_DK, bottom=False)
for (ox, oz), col in (((0, -0.95), BTN_W), ((-0.95, 0), BTN_B), ((0.95, 0), BTN_G), ((0, 0.95), BTN_R)):
    m.cylinder(-12.9 + ox, 3.4 + oz, 0.5, YT, YT + 0.35, col, segments=8, bottom=False)

# red pen holder on the right grip
m.cylinder_z(12.2, YT + 0.45, 0.55, -3.6, 0.6, RED, segments=8)

# the Magic Pen lying across the pad (built along +Z, cable end first, then turned):
# the tip at the front right
PL, PA = 10.6, 54.0        # length, angle from +Z
p0 = len(m.tris)
m.cylinder_z(0, YT + 0.5, 0.5, 0.0, PL - 1.4, PEN, segments=8, front=False)
m.cylinder_z(0, YT + 0.5, 0.42, PL - 1.4, PL, PEN_TIP, segments=8, back=False)
m.transform(list(range(p0, len(m.tris))), lambda p: Model.move(1.3, 0, -3.5)(Model.rot_y(PA)(p)))
# its cable: a loop back and left from the pen's end, round over the pad to the hinge
cable = [(1.3, -3.5), (-1.5, -5.0), (-0.5, -8.0), (6.0, -9.3), (12.8, -9.8)]
for (xa, za), (xb, zb) in zip(cable, cable[1:]):
    ln = math.hypot(xb - xa, zb - za)
    nx, nz = -(zb - za) / ln * 0.14, (xb - xa) / ln * 0.14
    face(m, [(xa + nx, YT + 0.12, za + nz), (xa - nx, YT + 0.12, za - nz), (xb - nx, YT + 0.12, zb - nz),
             (xb + nx, YT + 0.12, zb + nz)], CABLE, (0, 1, 0))

# the hinge
m.cylinder_x(ZH + 0.2, YT, 0.9, -11.0, 11.0, PURPLE, segments=10)

# ------------------------------------------------------------------ lid (built closed, then opened)
LW, LZ1, LT = 13.3, 8.7, 2.0
Y0 = YT + 0.05             # the lining (faces down while closed)
l0 = len(m.tris)
m.prism(Model.rounded_rect(-LW, ZH, LW, LZ1, 2.6, 4), Y0, Y0 + LT, TEAL, bottom=PURPLE, side=PURPLE)


def lining(pts, col, lift):
    face(m, [(x, Y0 - lift, z) for x, z in pts], col, (0, -1, 0))


def zl(row):
    """photo row on the lid (15 = its far edge, 195 = the hinge) -> z of the closed lid"""
    return LZ1 - (row - 15) / 180.0 * (LZ1 - ZH)


# the Storyware book: page edges, the two illustrated pages
lining([(-11.6, zl(26)), (12.5, zl(26)), (12.5, zl(174)), (-0.6, zl(174)), (-0.6, zl(150)), (-11.6, zl(150))],
       PAGE_Y, 0.04)
lining([(-11.2, zl(31)), (-0.9, zl(31)), (-0.9, zl(145)), (-11.2, zl(145))], PAGE_L, 0.07)
lining([(-0.4, zl(31)), (12.0, zl(31)), (12.0, zl(118)), (-0.4, zl(118))], PAGE_R, 0.07)
lining(S.circle(-2.3, zl(75), 0.8, 10), ART_R, 0.1)                       # the red balloon
lining([(-10.6, zl(40)), (-6.0, zl(38)), (-7.5, zl(58)), (-10.4, zl(62))], ART_G, 0.1)
lining([(-9.0, zl(115)), (-3.5, zl(100)), (-1.6, zl(135)), (-8.0, zl(140))], ART_G, 0.1)
lining([(3.5, zl(40)), (11.2, zl(36)), (11.2, zl(70)), (6.0, zl(60))], ART_G, 0.1)
# the small red page sensor on the lid's right edge
m.box(LW - 0.1, Y0 + 0.4, zl(118), LW + 0.35, Y0 + 1.6, zl(100), RED)

OPEN = 105
m.transform(list(range(l0, len(m.tris))), Model.rot_x(-OPEN, YT, ZH))

# the cable's last run, from the hinge up the lid's right edge to the page sensor
sx, sy, sz = Model.rot_x(-OPEN, YT, ZH)((LW + 0.1, Y0 + 1.0, zl(118)))
face(m, [(12.66, YT + 0.12, -9.8), (12.94, YT + 0.12, -9.8), (sx + 0.14, sy, sz), (sx - 0.14, sy, sz)],
     CABLE, (0, 0.3, 1))
