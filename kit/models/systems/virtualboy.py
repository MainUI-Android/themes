# SPDX-License-Identifier: GPL-3.0-or-later
"""Nintendo Virtual Boy (VUE-001, 1995) on its stand: low-poly.

Real size of the headset about 25.4 wide, 9 tall and 11.5 deep, 16 with the eyeshade (cm), on
the stand that holds it about 22 cm over the table. The red face (the side away from the
player) faces +Z, the eyeshade -Z. What makes it read as the Virtual Boy:
  * the wide, low, visor-like headset: a glossy red upper housing with big rounded front
    corners, a raked front face and a lower central lip, over a narrower black underbody
  * the raised plateau on top with the dark grey pad of the focus / IPD controls
  * the black rubber eyeshade sticking out of the back, with the nose notch
  * the black stand under the middle: a short column, the round clamp knob and the
    splayed legs with their foot brace and the rubber-tipped stay
"""
import math

from model import Mat, Model  # noqa: E402
from models import module  # noqa: E402

h = module('_nintendo_handheld')

SUBJECT = "Nintendo Virtual Boy (VUE-001, 1995), red and black, on its stand"
REFS = ["owner-supplied photo: Virtual Boy on its stand with its controller, from the front right"]
VIEW = (28, 18)
FOV = 18
FLAT = (24, 10)

RED = Mat('shell', (214, 14, 34))           # the red upper housing
BLACK = Mat('shell2', (40, 40, 44))         # the black underbody
SHADE = Mat('trim', (26, 26, 28))           # rubber eyeshade
EYE = Mat('screen', (90, 16, 22))           # eyepiece windows (the red display behind)
PAD = Mat('button', (94, 90, 94))           # grey focus / IPD pad on top
STAND = Mat('shell2', (34, 34, 38))         # the stand
TIP = Mat('trim', (22, 22, 24))             # rubber feet and the stay's tip
HOLE = Mat('hole', (14, 14, 16))

W2 = 12.7                       # half width of the housing
ZF, ZB = 5.5, -6.0               # its front (red face) and back
ZR = -3.5                       # the red upper housing from here forwards, black behind
YB = 30.0                       # the housing's lower edge
HR = 5.8                        # its height
YU = YB - 3.2                   # underside of the black underbody
SEG = 4

m = Model('virtualboy')


def section(z, hw, ht, r):
    """A cross-section of the housing at depth z: half width hw, height ht over YB, top
    corners rounded by r."""
    pts = h.rrect(-hw, YB, hw, YB + ht, (r, r, 0.4, 0.4), SEG)
    return [(x, y, z) for x, y in pts]


# ---------------------------------------------------------------- housing
# back to front: the black rear part, then the red part with its rounded front corners
SECS = [(ZB, W2 - 0.5, HR - 0.5, 1.6), (ZB + 0.6, W2, HR - 0.1, 1.8), (ZR, W2, HR, 1.8)]
RF = 3.0
for k in range(5):
    a = math.radians(90.0 * k / 4)
    SECS.append((ZF - RF + RF * math.sin(a) - 0.9 * math.sin(a) ** 3, W2 - RF + RF * math.cos(a),
                 HR - 0.9 * math.sin(a) ** 2, 1.8 + 0.6 * math.sin(a)))
bands = [BLACK, BLACK] + [RED] * (len(SECS) - 3)
h.loft(m, [section(*sct) for sct in SECS], RED, cap0=BLACK, bands=bands)

# raised plateau on top, narrower towards the front, with the grey pad
YT = YB + HR


def plateau(y, inset):
    pts = [(-6.8 + inset, ZF - 2.0 - inset), (6.8 - inset, ZF - 2.0 - inset), (8.6 - inset, ZB + 1.5 + inset),
           (-8.6 + inset, ZB + 1.5 + inset)]
    return [(x, y, z) for x, z in pts]


h.loft(m, [plateau(YT - 0.05, 0.0), plateau(YT + 0.4, 0.5)], RED, cap0=False)
pad = h.rrect(-2.8, ZB + 2.0, 2.8, ZB + 4.6, 1.2, 3)
m.polygon([(x, YT + 0.42, z) for x, z in pad], PAD, normal=(0, 1, 0))
m.prism(h.rrect(-1.2, ZB + 2.5, 1.2, ZB + 4.1, 0.7, 2), YT + 0.4, YT + 0.7, PAD, bottom=False)

# lower central lip on the front face
lip0 = [(-6.4, YB - 1.0, ZF + 0.3), (6.4, YB - 1.0, ZF + 0.3), (7.3, YB - 1.0, ZF - 1.2), (-7.3, YB - 1.0, ZF - 1.2)]
lip1 = [(-8.7, YB + 0.02, ZF - 0.02), (8.7, YB + 0.02, ZF - 0.02), (9.4, YB + 0.02, ZF - 1.5), (-9.4, YB + 0.02, ZF - 1.5)]
h.loft(m, [lip0, lip1], RED, cap0=BLACK, cap1=False)

# ---------------------------------------------------------------- black underbody
UB = [(YB + 0.02, 0.6), (YB - 1.4, 1.4), (YU, 4.0)]


def under(y, inset):
    pts = h.rrect(-W2 + 0.6 + inset, ZB + 0.3 + inset * 0.3, W2 - 0.6 - inset, ZF - 1.0 - inset * 0.6, 2.0, 2)
    return [(x, y, z) for x, z in pts]


h.loft(m, [under(y, i) for y, i in UB], BLACK, cap0=False)
# cartridge slot at the back of the underside
m.polygon([(-3.2, YU - 0.01, ZB + 1.4), (3.2, YU - 0.01, ZB + 1.4), (3.2, YU - 0.01, ZB + 2.0),
           (-3.2, YU - 0.01, ZB + 2.0)], HOLE, normal=(0, -1, 0))

# ---------------------------------------------------------------- eyeshade
# the outline seen from behind (x, y over YB): wide, the nose notch below
RIGHT = [(0.0, 6.3), (4.5, 6.5), (7.4, 6.1), (8.6, 5.0), (8.9, 3.1), (8.5, 1.1), (7.3, -0.2),
         (5.0, -0.6), (2.6, -0.3), (1.5, 0.6), (0.8, 1.4)]
RIGHT = [(x * 0.9, 0.3 + y * 0.8) for x, y in RIGHT]
OUTLINE = list(reversed(RIGHT + [(0.0, 1.66)] + [(-x, y) for x, y in reversed(RIGHT[1:])]))
ZE = ZB - 4.5                   # the rim
base = [(x, YB + y, ZB + 0.3) for x, y in OUTLINE]
rim_out = [(x * 1.04, YB + 2.9 + (y - 2.9) * 1.06, ZE) for x, y in OUTLINE]
inner = h.offset(OUTLINE, -0.75)
rim_in = [(x * 1.04, YB + 2.9 + (y - 2.9) * 1.06, ZE) for x, y in inner]
deep = [(x, YB + y, ZB - 0.6) for x, y in inner]
h.band(m, rim_out, base, SHADE)
h.ring_face(m, rim_out, rim_in, SHADE, (0, 0, -1))
h.band(m, deep, rim_in, SHADE, inward=True)
m.polygon([(x, YB + y, ZB - 0.6) for x, y in inner], SHADE, normal=(0, 0, -1))
for sx in (-1, 1):
    m.polygon([(sx * 2.8 + x, YB + y, ZB - 0.62) for x, y in h.rrect(-1.5, 1.9, 1.5, 4.0, 0.4, 2)], EYE,
              normal=(0, 0, -1))

# ---------------------------------------------------------------- stand
YJ = 20.0                       # the clamp knob
m.box(-1.2, YJ + 0.6, -1.4, 1.2, YU + 0.05, 1.4, STAND, faces={'top': None})
m.box(1.2, YU - 1.9, -0.6, 3.4, YU - 1.2, 0.6, STAND)          # clamp lever
m.cylinder(0.0, 0.0, 2.0, YJ - 0.6, YJ + 0.7, STAND, segments=16)
FA = (-12.5, 0.5, -4.0)          # back-left foot
FB = (7.0, 0.5, 6.0)             # front-right foot
h.beam(m, (-0.6, YJ - 0.3, 0.4), FA, 0.8, 0.7, STAND, side=(0, 0, 1))
h.beam(m, (0.4, YJ - 0.3, -0.6), FB, 0.8, 0.7, STAND, side=(1, 0, 0))
BR = tuple(f + 0.3 * (t - f) for f, t in zip(FB, (0.4, YJ - 0.3, -0.6)))     # where the brace meets leg B
h.beam(m, FA, BR, 0.5, 0.5, STAND, side=(0, 1, 0))
STAY = (12.5, 5.5, -2.0)
h.beam(m, FB, STAY, 0.5, 0.5, STAND, side=(0, 1, 0))
m.cylinder(STAY[0], STAY[2], 0.75, STAY[1] - 0.6, STAY[1] + 0.6, TIP, segments=10)
for f in (FA, FB):
    m.box(f[0] - 0.7, 0.0, f[2] - 0.7, f[0] + 0.7, 0.5, f[2] + 0.7, TIP)

h.recentre(m)
