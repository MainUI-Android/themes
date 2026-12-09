# SPDX-License-Identifier: GPL-3.0-or-later
"""SNK Neo Geo CD, the first, front-loading model (1994), black.

Real size about 34 x 9 x 26 cm. No photo: built from what the console is
known for. What makes it read as the Neo Geo CD: the wide black Neo Geo box
with a rounded front top edge, the CD tray in the middle of the front, shown
open with a disc on it, and the two Neo Geo controller ports low on the
front corners, the power and open buttons above them.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import Mat, Model  # noqa: E402
from _snk import dsub_port, ngon  # noqa: E402

SUBJECT = "SNK Neo Geo CD, front-loading model (1994), black"
REFS = []
VIEW = (24, 26)
FLAT = (14, 40)

BODY = Mat('shell', (44, 46, 48))
BASE = Mat('shell', (26, 27, 28))
TRAY = Mat('shell2', (58, 60, 62))
GROOVE = Mat('trim', (16, 16, 18))
PORT = Mat('trim', (96, 98, 100))
HOLE = Mat('hole', (8, 8, 10))
BTN = Mat('button', (82, 84, 88))
DISC = Mat('metal', (196, 200, 210))      # the CD's silver face
HUB = Mat('trim', (150, 154, 162))
LED = Mat('light', (220, 40, 30))

W, H, D = 34.0, 9.0, 26.0
XL, XR = -W / 2, W / 2
ZF, ZB = D / 2, -D / 2
YB = 0.6                    # the base plinth under the body
YF = 6.2                    # top of the flat front face

m = Model('neogeocd')

# body: side profile with the rounded front top edge, on a darker plinth
prof = [(ZF, YB), (ZF, YF), (ZF - 0.3, 7.3), (ZF - 1.0, 8.25), (ZF - 2.1, 8.85), (ZF - 3.2, H),
        (ZB, H), (ZB, YB)]
m.extrude_yz(prof, XL, XR, BODY)
m.box(XL + 0.5, 0, ZB + 0.5, XR - 0.5, YB, ZF - 0.5, BASE, faces={'top': None})

# seams on the top: the centre panel and the vent grilles at the back corners
for sx in (-1, 1):
    m.decal_xz([(sx * 9.0 - 0.07, ZF - 3.2), (sx * 9.0 + 0.07, ZF - 3.2), (sx * 9.0 + 0.07, ZB + 1.0),
                (sx * 9.0 - 0.07, ZB + 1.0)], H, GROOVE)
    for k in range(7):
        z0 = ZB + 1.2 + k * 0.55
        m.decal_xz([(sx * 10.5, z0 + 0.22), (sx * 15.5, z0 + 0.22), (sx * 15.5, z0), (sx * 10.5, z0)][::sx],
                   H, GROOVE)
m.decal_xz([(-9.0, ZB + 1.07), (9.0, ZB + 1.07), (9.0, ZB + 0.93), (-9.0, ZB + 0.93)], H, GROOVE)

# CD tray: the opening in the front and the tray, open, with a disc on it
TX, TY0, TY1, TL = 7.3, 3.6, 4.35, 13.5
m.decal_xy([(-TX - 0.3, TY0 - 0.3), (TX + 0.3, TY0 - 0.3), (TX + 0.3, TY1 + 0.45), (-TX - 0.3, TY1 + 0.45)],
           ZF, HOLE, lift=0.02)
m.box(-TX, TY0, ZF - 0.5, TX, TY1, ZF + TL - 0.3, TRAY, faces={'back': None})
m.box(-TX - 0.15, TY0 - 0.2, ZF + TL - 0.3, TX + 0.15, TY1 + 0.4, ZF + TL, BODY, faces={'back': None})


def clipped_circle(cz, r, n=32):
    """a circle on the tray top (x, z), cut off where it goes into the console"""
    zmin = ZF + 0.05
    pts = [(r * math.cos(2 * math.pi * i / n), cz + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
    out = []
    for i in range(n):
        p, q = pts[i], pts[(i + 1) % n]
        if p[1] >= zmin:
            out.append(p)
        if (p[1] >= zmin) != (q[1] >= zmin):
            t = (zmin - p[1]) / (q[1] - p[1])
            out.append((p[0] + (q[0] - p[0]) * t, zmin))
    return out


CZ = ZF + TL - 0.3 - 6.6
m.decal_xz(clipped_circle(CZ, 6.25), TY1, GROOVE, lift=0.02)
m.decal_xz(clipped_circle(CZ, 6.0), TY1, DISC, lift=0.05)
m.decal_xz(clipped_circle(CZ, 1.9, 20), TY1, HUB, lift=0.07)
m.decal_xz(clipped_circle(CZ, 0.75, 16), TY1, HOLE, lift=0.09)

# front: power (left) and open (right) buttons, lamp, the two controller ports
for bx in (-13.6, 13.6):
    m.decal_xy(Model.rounded_rect(bx - 1.25, 4.15, bx + 1.25, 5.25, 0.3, 2), ZF, GROOVE, lift=0.02)
    m.box(bx - 1.05, 4.3, ZF, bx + 1.05, 5.1, ZF + 0.3, BTN, faces={'back': None})
m.decal_xy(ngon(-11.4, 4.7, 0.18, 10), ZF, LED, lift=0.03)
for px in (-12.4, 12.4):
    dsub_port(m, px, 2.0, ZF, PORT, HOLE)
# the line of the front panel above the base
m.decal_xy([(XL, 0.95), (XR, 0.95), (XR, 1.05), (XL, 1.05)], ZF, GROOVE, lift=0.02)
