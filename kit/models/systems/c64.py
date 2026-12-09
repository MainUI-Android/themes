# SPDX-License-Identifier: GPL-3.0-or-later
"""Commodore 64 (1982 "breadbin"), low-poly.

Real size 40.4 x 21.6 cm, 7.5 cm high on its feet; the case is the VIC-20's (see
_commodore_photo.py). What makes it read as the C64:
  * the breadbin in its brown-grey beige: a tall front, the top one slope rising to the
    back, the big round back edge, rounded ends
  * the tall dark brown keys in an opening that hugs them, set to the left: four rows of
    16 key units and the space bar in a notch of its own, the case coming up beside it
  * the four wide grey-brown function keys in an opening of their own at the right, a
    wide plain margin beyond them
  * the long brown-grey badge at the back left where the top curves down, the power light at
    the back right
  * the right end: the long low opening with the two joystick ports, the power switch and
    the power socket
  * the back: expansion port at the right, then RF, the A/V and serial DINs, the cassette
    and user ports at the left
"""
import os
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))  # for _commodore_photo
from model import Mat, Model  # noqa: E402
from _commodore_photo import VIC_KEYS, VIC_WELLS, breadbin  # noqa: E402

SUBJECT = "Commodore 64 (breadbin, 1982, rainbow badge), brown-grey beige with dark brown keys"
REFS = ["user-supplied lineup photo: C64 breadbin from the front left, white background",
        "user-supplied poster photo: C64 breadbin from the front right (sepia-toned)"]
VIEW = (28, 30)
FLAT = (18, 46)

PAL = {
    'body': Mat('shell', (184, 170, 150)),     # brown-grey beige case
    'wall': Mat('hole', (62, 54, 47)),         # sides of the keyboard opening
    'floor': Mat('hole', (30, 26, 23)),        # keyboard base between the keys
    'k': Mat('button', (72, 61, 53)),          # dark brown keys
    'f': Mat('button', (140, 127, 111)),       # grey-brown function keys
    'badge': Mat('label', (96, 86, 77)),       # brown-grey badge (no text)
    'led': Mat('light', (226, 40, 32)),
    'port': Mat('hole', (28, 25, 22)),
    'recess': Mat('hole', (18, 16, 15)),
    'metal': Mat('metal', (150, 150, 150)),
    'switch': Mat('button', (36, 32, 29)),
    'foot': Mat('trim', (40, 38, 36)),
}

m = Model('c64')
breadbin(m, PAL, VIC_KEYS, VIC_WELLS, x0=-18.44, badge=(-18.4, -7.0, -0.5, 0.7), led=(15.1, 0.0),
         slot=(-6.8, 3.6, 1.5, 3.6),
         side=[('joy', 1.8), ('joy', -1.5), ('switch', -3.95), ('power', -5.65)],
         back=[('user', -13.6), ('cassette', -6.6), ('din', -2.6), ('din', 1.0), ('rf', 4.4),
               ('channel', 6.2), ('expansion', 12.6)])
