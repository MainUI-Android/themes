# SPDX-License-Identifier: GPL-3.0-or-later
"""SNES MSU-1 (games with CD-quality streamed music): the Super Nintendo with a big music
note standing in its cartridge slot; low-poly.

The console is the snes model (20.0 x 24.2 x 7.2 cm). What makes it read as MSU-1:
  * the North American SNES as the snes icon shows it: the grey box, the purple sliders,
    the slot housing, the grooved front with the controller ports
  * a pair of beamed eighth notes, 9.5 cm tall, in the sliders' purple a touch brighter,
    standing upright in the cartridge slot where the game would be and facing the front (as msumd puts a
    red one in the Mega Drive's slot): the two note heads on the slot, the stems rising
    from their right sides to the thick beam, which climbs to the right
"""
import math

from models import module
from model import Mat, Model

F = module('_snes_family')
S = F.S

SUBJECT = "Super Nintendo (North American) with a big beamed music note in its slot, for MSU-1 audio"
REFS = ["user-supplied lineup photo: North American SNES with its controller, studio photo on white",
        "user-supplied lineup photo: North American SNES with its pad (small)"]
VIEW = (26, 24)
FLAT = (10, 34)
FOV = 22

NOTE = Mat('accent', (140, 114, 206))      # the note, the sliders' purple a touch brighter
NOTE_EDGE = Mat('accent', (100, 78, 160))  # its sides

m = Model('snesmsu1')
F.console(m, flaps=False)

# ---------------------------------------------------------------- the note
RX, RY, TILT = 1.45, 1.0, 22.0     # note head: half axes, tilted up to the right
HX = 2.6                           # heads at x = -HX and +HX
SW = 0.42                          # stem width
BEAM = 1.2                         # beam thickness (vertical)
YB0, YB1 = 7.0, 7.9                # beam bottom above the heads' base, left and right stems
D = 1.1                            # thickness (z), fits the 2.5 cm slot
Y0 = S.HP                          # standing on the slot
Z0 = S.SLOT_Z - D / 2              # its back face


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
    xl, xr = stem_x(-HX), stem_x(HX)
    return YB0 + (YB1 - YB0) * (x - xl) / (xr - xl)


n = Model('note')
for cx in (-HX, HX):
    h = head(cx)
    n.extrude_xy(h, Z0, Z0 + D, NOTE, side=NOTE_EDGE)
    x1 = stem_x(cx)
    x0 = x1 - SW
    yh = max(y for x, y in h if x > x0) - 0.3          # into the head
    n.extrude_xy([(x0, yh), (x1, yh), (x1, beam_y(x1) + Y0), (x0, beam_y(x0) + Y0)],
                 Z0 + 0.02, Z0 + D - 0.02, NOTE, side=NOTE_EDGE)
xl, xr = stem_x(-HX) - SW, stem_x(HX)
n.extrude_xy([(xl, beam_y(xl) + Y0), (xr, beam_y(xr) + Y0), (xr, beam_y(xr) + Y0 + BEAM),
              (xl, beam_y(xl) + Y0 + BEAM)], Z0, Z0 + D, NOTE, side=NOTE_EDGE)
m.merge(n)
