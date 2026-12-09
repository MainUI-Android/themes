# SPDX-License-Identifier: GPL-3.0-or-later
"""SNK Neo Geo Pocket (monochrome, 1998), dark blue-grey, standing upright,
screen facing +Z.

Real size 13.0 x 7.9 x 3.0 cm. Matched to the owner's small front photo. What
makes it read as the Pocket: a wide slab with a flat top edge and big round
bottom corners, the front rounding back into a deep chin; the large, almost
square black screen window reaching nearly to the top edge, with the
grey-green monochrome LCD; the silver panel left of it carrying the clicky
stick in its dark gate, the slotted speaker below it and the power pill
above; A and B on a slant
on the right, the small option button above B.

Kept apart from the Color by the dark body with the silver left panel, the
black screen window and the grey-green LCD, the speaker slots and no plate behind A / B.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import Mat, Model  # noqa: E402
from _snk import pocket  # noqa: E402

SUBJECT = "SNK Neo Geo Pocket (monochrome, 1998), carbon black"
REFS = ["owner's photo refs/ngp/1.png (front, tiny)"]
VIEW = (22, 12)
FLAT = (0, 0)

m = Model('ngp')

pocket(m, dict(
    W=13.0, H=7.9, D=3.0,
    BODY=Mat('shell', (58, 64, 86)),         # dark blue-grey
    CHIN=Mat('trim', (46, 51, 70)),
    BACK=Mat('shell', (44, 48, 64)),
    BEZEL=Mat('trim', (20, 22, 30)),         # black screen window
    LEFT_PANEL=Mat('shell2', (150, 156, 170)),  # silver panel left of the screen
    FRAME=None,
    LCD=Mat('screen', (140, 150, 128)),      # monochrome LCD, grey-green
    GATE=Mat('trim', (30, 33, 44)),          # dark gate ring
    WELL=Mat('hole', (22, 24, 32)),
    STICK=Mat('button', (112, 118, 132)),    # grey cap
    DOT=Mat('button', (140, 146, 158)),
    BTN=Mat('button', (46, 52, 74)),
    RIM=Mat('trim', (36, 40, 56)),
    PLATE=None,
    HOLE=Mat('hole', (12, 12, 18)),
    LED=Mat('light', (200, 40, 36)),
    DOOR=Mat('trim', (30, 33, 44)),
    SPEAKER='slots',
    SCREEN=(-3.05, 1.75, 3.1, 7.72),
    LCD_BOX=(-2.55, 2.35, 2.6, 7.15),
    JOY=(-4.55, 5.2, 1.08),
    POWER=(-5.0, 7.15),
    LAMP=(-3.95, 7.15),
    SPK=(-4.65, 2.4),
    A=(3.9, 4.75),
    B=(5.15, 5.65),
    OPTION=(5.2, 7.1),
))
