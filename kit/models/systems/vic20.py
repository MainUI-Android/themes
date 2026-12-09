# SPDX-License-Identifier: GPL-3.0-or-later
"""Commodore VIC-20 (1981), low-poly.

The breadbin case the C64 took over (40.4 x 21.6 cm, 7.5 cm high on its feet, see
_commodore_photo.py), with the same 66-key keyboard. What makes it read as the VIC-20
rather than the C64:
  * the warm off-white case, the dark brown keys standing out of it
  * the four wide caramel-tan function keys in their own opening at the right end
  * the thin dark badge at the back left just before the top curves down, the power
    light at the back right
  * the right end: the long low opening with one joystick port (the C64 has two), the
    power switch and the power socket
  * the back: no RF socket (its modulator was a separate box), only the A/V and serial
    DINs between the expansion port at the right and the cassette and user ports
"""
import os
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))  # for _commodore_photo
from model import Mat, Model  # noqa: E402
from _commodore_photo import VIC_KEYS, VIC_WELLS, breadbin  # noqa: E402

SUBJECT = "Commodore VIC-20 (1981), off-white with dark brown keys and tan function keys"
REFS = ["user-supplied lineup photo: VIC-20 from the front left, white background (tiny)"]
VIEW = (28, 30)
FLAT = (18, 46)

PAL = {
    'body': Mat('shell', (224, 211, 189)),     # warm off-white case
    'wall': Mat('hole', (92, 82, 70)),         # sides of the keyboard opening
    'floor': Mat('hole', (34, 28, 24)),        # keyboard base between the keys
    'k': Mat('button', (72, 60, 52)),          # dark brown keys
    'f': Mat('button', (178, 133, 88)),        # caramel-tan function keys
    'badge': Mat('label', (52, 44, 40)),       # dark badge (no text)
    'led': Mat('light', (226, 40, 32)),
    'port': Mat('hole', (32, 28, 24)),
    'recess': Mat('hole', (20, 18, 16)),
    'metal': Mat('metal', (150, 150, 150)),
    'switch': Mat('button', (40, 36, 32)),
    'foot': Mat('trim', (44, 42, 40)),
}

m = Model('vic20')
breadbin(m, PAL, VIC_KEYS, VIC_WELLS, x0=-18.44, badge=(-18.4, -9.0, -1.2, -0.2), led=(11.8, 0.0),
         slot=(-6.8, 3.6, 1.5, 3.6),
         side=[('joy', 1.8), ('switch', -1.6), ('power', -4.6)],
         back=[('user', -13.6), ('cassette', -6.6), ('din', -2.2), ('din', 1.6),
               ('expansion', 12.0, 9.0)])  # 0.156 in contacts, the C64's are 0.1 in
