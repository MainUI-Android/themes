# SPDX-License-Identifier: GPL-3.0-or-later
"""Sega Dreamcast VMU (Visual Memory Unit, HKT-7000), white.

Real size 4.7 x 8.0 x 1.6 cm. Stands upright, screen facing +Z. Laid out from the owner's
photo of the unit (refs/vmu/2.jpg, straightened; the printed logo left out). What makes it
read as the VMU:
  * an off-white tablet, its top corners tight and its bottom corners well rounded, a
    narrower lip along the top edge with the dark grey connector standing out of it
  * the big, almost square, teal LCD in a thin light bezel across the middle
  * the round blue-grey D-pad at the lower left, a raised cross on a disc in a dark ring
  * the small SLEEP and MODE buttons side by side above the bigger A and B, all blue-grey
    in dark rings; B sits a little higher than A
  * the battery cover on the back
"""
from models import module
from model import Mat, Model

S = module('_sega_32bit')

SUBJECT = "Sega Dreamcast VMU (Visual Memory Unit), white"
REFS = ["user-supplied photo: the VMU on its own, from the front (refs/vmu/2.jpg)",
        "user-supplied lineup photo: the VMU small in the Dreamcast controller's slot"]
VIEW = (22, 12)
FLAT = (0, 0)

BODY = Mat('shell', (236, 236, 232))       # off-white plastic
LCD = Mat('screen', (100, 156, 146))       # the teal LCD
FRAME = Mat('trim', (150, 156, 156))        # thin light bezel round the LCD
BUTTON = Mat('button', (166, 180, 206))    # D-pad, SLEEP, MODE, A, B
RING = Mat('trim', (104, 108, 118))        # the dark rings the buttons sit in
CONN = Mat('trim', (74, 76, 80))           # the connector on the top
SEAM = Mat('trim', (176, 176, 174))
HOLE = Mat('hole', (60, 60, 64))

W = 4.7
HT = 7.62                    # top of the main body; the lip takes it to 8.0
RT, RB = 0.35, 0.85          # top and bottom corner radii
ZB, ZF = -0.8, 0.8           # back / front faces


def outline(d, seg=3, bseg=6):
    """The front outline shrunk by d, counter-clockwise from the top right."""
    a = W / 2 - d
    rt, rb = max(0.05, RT - d), max(0.05, RB - d)
    return (S.arc(a - rt, HT - d - rt, rt, 0, 90, seg) + S.arc(-a + rt, HT - d - rt, rt, 90, 180, seg)
            + S.arc(-a + rb, d + rb, rb, 180, 270, bseg) + S.arc(a - rb, d + rb, rb, 270, 360, bseg))


m = Model('vmu')

S.loft_z(m, [(ZB, outline(0.12)), (ZB + 0.15, outline(0.0)), (0.42, outline(0.0)),
             (0.66, outline(0.1)), (ZF, outline(0.28))], BODY)

# ---------------------------------------------------------------- the lip and the connector
m.prism(S.rrect(-2.15, -0.62, 2.15, 0.6, 0.28, 0.28, 3), HT - 0.05, 8.0, BODY)
m.box(-1.25, 8.0, -0.42, 1.85, 8.46, 0.42, CONN)
S.front(m, S.rect(0.12, 8.03, 0.17, 8.43), 0.42, HOLE)

# ---------------------------------------------------------------- screen
S.front(m, S.rect(-1.62, 3.28, 1.62, 6.24), ZF, FRAME)
S.front(m, S.rect(-1.55, 3.35, 1.55, 6.17), ZF, LCD, lift=0.04)

# ---------------------------------------------------------------- D-pad
S.front(m, S.circle(-1.24, 2.08, 0.76, 24), ZF, RING)
m.cylinder_z(-1.24, 2.08, 0.66, ZF, ZF + 0.14, BUTTON, segments=24, back=False)
m.extrude_xy(S.cross(-1.24, 2.08, 0.6, 0.23), ZF + 0.14, ZF + 0.22, BUTTON, back=False)

# ---------------------------------------------------------------- SLEEP, MODE, A, B
for bx, by, r, h in ((0.05, 2.41, 0.2, 0.1), (0.86, 2.37, 0.2, 0.1),
                     (0.43, 1.57, 0.36, 0.16), (1.47, 1.74, 0.36, 0.16)):
    S.front(m, S.circle(bx, by, r + 0.07, 20), ZF, RING)
    m.cylinder_z(bx, by, r, ZF, ZF + h, BUTTON, segments=20, back=False)

# ---------------------------------------------------------------- back: battery cover
S.back(m, S.rrect(-1.55, 1.6, 1.55, 5.4, 0.4, 0.8, 3), ZB, SEAM)
S.back(m, S.rrect(-1.47, 1.68, 1.47, 5.32, 0.34, 0.74, 3), ZB, BODY, lift=0.04)
S.back(m, S.rect(-0.5, 5.0, 0.5, 5.15), ZB, HOLE, lift=0.06)
