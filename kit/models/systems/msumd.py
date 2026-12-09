# SPDX-License-Identifier: GPL-3.0-or-later
"""MSU-MD (Mega Drive games with CD-quality streamed music): the Mega Drive model 1 with a
big music note standing in its cartridge slot; low-poly.

The console is the megadrive model (28.0 x 21.2 x 7.0 cm). What makes it read as MSU-MD:
  * the black Mega Drive / Genesis model 1 as the megadrive icon shows it: the raised
    disc with the red band, the ribbed vent, the control panel, the ports
  * a pair of beamed eighth notes, 9.5 cm tall, in the disc's red, standing upright in
    the cartridge slot where the game would be and facing the front: the two note heads
    on the slot, the stems rising from their right sides to the thick beam, which climbs
    to the right
"""
import math

from models import load, module
from model import Mat, Model

F = module('_sega_md')

SUBJECT = "Sega Mega Drive / Genesis model 1 with a big beamed music note in its slot, for MSU-MD audio"
REFS = ["user-supplied lineup photo: Genesis model 1 with its 6-button pad, white background",
        "user-supplied lineup photo: Japanese Mega Drive model 1, dark background",
        "user-supplied lineup photo: Genesis model 1, dark background"]
VIEW = (25, 26)
FLAT = (10, 36)
FOV = 20

NOTE = Mat('accent', (222, 44, 52))        # the note, a touch brighter than the disc band's red
NOTE_EDGE = Mat('accent', (150, 22, 30))   # its sides

RX, RY, TILT = 1.45, 1.0, 22.0     # note head: half axes, tilted up to the right
HX = 2.6                           # heads at x = cx - HX and cx + HX
SW = 0.42                          # stem width
BEAM = 1.2                         # beam thickness (vertical)
YB0, YB1 = 7.0, 7.9                # beam bottom above the heads' base, left and right stems
D = 1.1                            # thickness (z), fits the 2.3 cm slot
CX = F.DCX
Y0 = F.DISC_TOP                    # standing on the slot
Z0 = F.SZ - D / 2                  # its back face

m = Model('msumd')
m.merge(load('megadrive'))


def head(cx):
    """A note head: an ellipse turned TILT degrees, resting on y = Y0."""
    a = math.radians(TILT)
    pts = []
    for i in range(16):
        t = 2 * math.pi * i / 16
        x, y = RX * math.cos(t), RY * math.sin(t)
        pts.append((cx + x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)))
    low = min(y for _, y in pts)
    return [(x, y - low + Y0) for x, y in pts]


def stem_x(cx):
    """The stem's right edge: the head's rightmost point, a little in."""
    return max(x for x, _ in head(cx)) - 0.06


def beam_y(x):
    xl, xr = stem_x(CX - HX), stem_x(CX + HX)
    return YB0 + (YB1 - YB0) * (x - xl) / (xr - xl)


n = Model('note')
for cx in (CX - HX, CX + HX):
    h = head(cx)
    n.extrude_xy(h, Z0, Z0 + D, NOTE, side=NOTE_EDGE)
    x1 = stem_x(cx)
    x0 = x1 - SW
    yh = max(y for x, y in h if x > x0) - 0.3          # into the head
    n.extrude_xy([(x0, yh), (x1, yh), (x1, beam_y(x1) + Y0), (x0, beam_y(x0) + Y0)],
                 Z0 + 0.02, Z0 + D - 0.02, NOTE, side=NOTE_EDGE)
xl, xr = stem_x(CX - HX) - SW, stem_x(CX + HX)
n.extrude_xy([(xl, beam_y(xl) + Y0), (xr, beam_y(xr) + Y0), (xr, beam_y(xr) + Y0 + BEAM),
              (xl, beam_y(xl) + Y0 + BEAM)], Z0, Z0 + D, NOTE, side=NOTE_EDGE)
m.merge(n)
