# SPDX-License-Identifier: GPL-3.0-or-later
"""SNK Neo Geo Pocket Color (1999), platinum silver, standing upright,
screen facing +Z.

Real size 13.0 x 8.0 x 3.05 cm. Matched to the owner's small front photo. What
makes it read as the Pocket Color: the Pocket's wide slab (flat top edge,
big round bottom corners, the front rounding back into a deep chin) in
silver; the big screen window in grey plastic round a black-framed colour
LCD; the clicky stick in its silver gate on the left, the speaker dots
below it and the dark power pill and lamp above; A and B on a slant inside
a pale crescent plate on the right, the small round option button above.

Kept apart from the monochrome Pocket by the silver body, the grey screen
window, the dark colour LCD and the plate behind A / B.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import Mat, Model  # noqa: E402
from _snk import pocket  # noqa: E402

SUBJECT = "SNK Neo Geo Pocket Color (1999), platinum silver"
REFS = ["owner's photo refs/ngpc/1.png (front, tiny)"]
VIEW = (22, 12)
FLAT = (0, 0)

m = Model('ngpc')

pocket(m, dict(
    W=13.0, H=8.0, D=3.0,
    BODY=Mat('shell', (182, 182, 186)),      # platinum silver
    CHIN=Mat('trim', (214, 212, 214)),       # the chin catches the light
    BACK=Mat('shell', (150, 150, 156)),
    BEZEL=Mat('trim', (124, 124, 126)),      # grey screen window
    FRAME=Mat('trim', (36, 36, 38)),         # black frame round the LCD
    LCD=Mat('screen', (40, 46, 52)),         # colour LCD, off
    GATE=Mat('trim', (200, 200, 206)),       # silver gate ring
    WELL=Mat('hole', (40, 40, 44)),
    STICK=Mat('button', (66, 64, 68)),
    BTN=Mat('button', (60, 58, 62)),
    RIM=Mat('trim', (138, 138, 144)),
    PLATE=Mat('shell2', (218, 218, 222)),    # pale crescent behind A / B
    HOLE=Mat('hole', (40, 40, 44)),
    LED=Mat('light', (200, 40, 36)),
    DOOR=Mat('trim', (118, 118, 124)),
    SPEAKER='dots',
    SCREEN=(-3.15, 1.45, 3.1, 7.65),
    LCD_BOX=(-2.45, 2.2, 2.4, 6.9),
    JOY=(-4.7, 4.8, 1.0),
    POWER=(-5.35, 6.75),
    LAMP=(-4.25, 6.7),
    SPK=(-4.95, 2.5),
    A=(3.9, 4.2),
    B=(5.1, 4.95),
    OPTION=(5.2, 6.7),
))
