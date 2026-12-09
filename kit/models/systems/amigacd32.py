# SPDX-License-Identifier: GPL-3.0-or-later
"""Commodore Amiga CD32 (1993), low-poly.

Real size about 31 x 6.0 x 19.5 cm (W x H x D), 7.2 cm high at the lid,, fitted to the owner's front photo. What
makes it read as the CD32:
  * a low, flat, square-cut box in dark charcoal grey, its top split by a seam into the
    CD half at the left (a bit wider) and the electronics half at the right
  * the big round top-loading lid filling the left half: a flat disc at the back, a
    crease, then the front curving down into a smoked window over the drive
  * on the right half ten long vent slots across the middle, the black name plate
    under them (red and white lettering as plain blocks)
  * the front of the right half: the rounded oblong button, the power light, the volume slider
    and the headphone socket
"""
import os
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))  # for _commodore_b
from model import Mat, Model  # noqa: E402
from _commodore_b import box_body, domed_lid, front_pill  # noqa: E402

SUBJECT = "Commodore Amiga CD32 (1993), dark grey"
REFS = ["user-supplied lineup photo: Amiga CD32 from the front, above, dark background (about 530 px)"]
VIEW = (22, 38)
FLAT = (0, 50)

BODY = Mat('shell', (84, 86, 84))          # charcoal case
LID = Mat('shell2', (90, 92, 90))          # the lid, the same plastic
WINDOW = Mat('screen', (34, 36, 36))       # the smoked window in the lid
SEAM = Mat('trim', (22, 24, 22))           # the seam between the halves, the lid's gap
VENT = Mat('hole', (26, 28, 26))           # vent slots
PLATE = Mat('label', (22, 22, 24))         # the black name plate
RED = Mat('accent', (200, 40, 50))         # its red lettering (no text)
WHITE = Mat('accent', (226, 226, 222))     # its white lettering
BUTTON = Mat('button', (70, 72, 70))
LED = Mat('light', (236, 236, 230))
SLOT = Mat('hole', (24, 24, 24))

W, D, H = 31.0, 19.5, 6.0
HX, HZ = W / 2, D / 2
XS = -HX + 0.545 * W            # the seam between the halves
LX, LR = -HX + 0.258 * W, 7.6  # the lid's centre and radius
LZ = HZ - 0.6 - LR

m = Model('amigacd32')
box_body(m, HX, HZ, H, 0.25, 0.35, BODY)

# the seam across the top and down the front and back
m.decal_xz([(XS - 0.08, -HZ + 0.05), (XS + 0.08, -HZ + 0.05), (XS + 0.08, HZ - 0.3), (XS - 0.08, HZ - 0.3)], H, SEAM)
m.decal_xy([(XS - 0.08, 0.1), (XS + 0.08, 0.1), (XS + 0.08, H - 0.3), (XS - 0.08, H - 0.3)], HZ, SEAM)

# the lid: back flat, crease, the front curving down into the window
domed_lid(m, LX, LZ, LR, H, [(0.0, 1.25), (0.33, 1.25), (0.62, 1.0), (0.78, 0.75), (0.9, 0.5), (1.0, 0.2)],
          LID, WINDOW, 0.62, SEAM, segments=32, creases=(0.33,))

# right half: ten vent slots, the name plate under them
for i in range(10):
    z = -1.85 + i * 0.6
    m.decal_xz([(XS + 0.35, z), (HX - 0.3, z), (HX - 0.3, z + 0.3), (XS + 0.35, z + 0.3)], H, VENT)
m.decal_xz([(XS + 1.9, 4.4), (HX - 0.9, 4.4), (HX - 0.9, 7.1), (XS + 1.9, 7.1)], H, PLATE)
m.decal_xz([(3.9, 5.35), (9.7, 5.35), (9.7, 6.3), (3.9, 6.3)], H, RED, lift=0.04)
m.decal_xz([(10.9, 5.35), (12.7, 5.35), (12.7, 6.3), (10.9, 6.3)], H, WHITE, lift=0.04)

# front of the right half: the button, power light, volume slider, headphone socket
m.decal_xy(Model.rounded_rect(1.95, 2.0, 5.55, 5.1, 1.05, 4), HZ, SEAM)
m.extrude_xy(Model.rounded_rect(2.1, 2.15, 5.4, 4.95, 0.9, 4), HZ, HZ + 0.15, BUTTON, back=False)
m.decal_xy([(6.8, 4.3), (8.3, 4.3), (8.3, 4.65), (6.8, 4.65)], HZ, LED)
m.decal_xy([(6.8, 3.2), (8.3, 3.2), (8.3, 3.42), (6.8, 3.42)], HZ, SLOT)
m.decal_xy([(8.6, 3.4), (10.9, 3.4), (10.9, 3.9), (8.6, 3.9)], HZ, SLOT)
m.box(9.5, 2.65, HZ, 9.95, 4.7, HZ + 0.3, BUTTON, faces={'back': None})
front_pill(m, 14.15, 3.6, 0.42, 0.42, HZ, 0.0, SLOT, None, segments=12)

# back: ports
for x0, x1 in ((-12.0, -7.0), (-5.5, -3.5), (-2.0, 0.5), (3.0, 4.2), (5.0, 6.2), (8.0, 11.5)):
    m.polygon([(x1, 1.6, -HZ - 0.03), (x0, 1.6, -HZ - 0.03), (x0, 2.6, -HZ - 0.03), (x1, 2.6, -HZ - 0.03)],
              SLOT, normal=(0, 0, -1))
