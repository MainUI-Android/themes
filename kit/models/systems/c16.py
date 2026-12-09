# SPDX-License-Identifier: GPL-3.0-or-later
"""Commodore 16 (1984), low-poly.

The breadbin case of the VIC-20 and C64 (40.4 x 21.6 cm, 7.5 cm high on its feet, see
_commodore_photo.py), moulded in dark charcoal. What makes it read as the C16:
  * the charcoal breadbin with the light grey keys standing out of its keyboard opening,
    the space bar in its notch at the front
  * the four darker grey function keys (F1, F2, F3, HELP) in a column of their own at the
    right end, as on the C64
  * the silver badge at the back left, the power light at the back right
  * the right end: the reset button, then the power switch and the power socket in a
    short opening low down
  * the back: no user port; mini-DIN sockets for the cassette and the two joysticks at
    the left, then the DIN sockets and the expansion port
"""
import os
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))  # for _commodore_photo
from model import Mat, Model  # noqa: E402
from _commodore_photo import VIC_KEYS, VIC_WELLS, breadbin  # noqa: E402

SUBJECT = "Commodore 16 (1984), charcoal with light grey keys"
REFS = ["user-supplied lineup photo: C16 from the front left, white background (tiny)"]
VIEW = (28, 30)
FLAT = (18, 46)

PAL = {
    'body': Mat('shell', (64, 61, 58)),        # dark charcoal case
    'wall': Mat('hole', (34, 32, 31)),         # sides of the keyboard opening
    'floor': Mat('hole', (18, 17, 17)),        # keyboard base between the keys
    'k': Mat('button', (176, 170, 160)),       # light grey keys
    'f': Mat('button', (112, 107, 101)),       # darker grey function keys
    'badge': Mat('label', (168, 166, 164)),    # silver badge (no text)
    'led': Mat('light', (226, 40, 32)),
    'port': Mat('hole', (18, 17, 17)),
    'recess': Mat('hole', (10, 10, 10)),
    'metal': Mat('metal', (140, 140, 140)),
    'switch': Mat('button', (28, 27, 27)),
    'foot': Mat('trim', (30, 30, 32)),
}

m = Model('c16')
breadbin(m, PAL, VIC_KEYS, VIC_WELLS, x0=-18.44, badge=(-18.0, -7.4, -0.5, 0.8), led=(15.5, 0.0),
         slot=(-6.8, -1.2, 1.5, 3.6),
         side=[('reset', 1.0), ('switch', -2.6), ('power', -5.0)],
         back=[('minidin', -16.0), ('minidin', -14.2), ('minidin', -12.4), ('din', -2.2), ('din', 1.6),
               ('rf', 4.6), ('expansion', 12.4)])
