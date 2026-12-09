# SPDX-License-Identifier: GPL-3.0-or-later
"""Sega CD / Mega-CD model 1 (the front-loading unit) with the Genesis / Mega Drive model 1
on top of it, as the set always stands; low-poly.

The console is the megadrive model (28.0 x 21.2 x 7.0 cm), unchanged. What makes it read
as the Sega CD model 1:
  * a black box as wide and deep as the console under it, a little taller than the
    console's body, so the set is a two-storey stack
  * the front: a soft top edge, then the wide recessed window across nearly the whole
    width: the CD tray face on the left 60 % (a plain light plate where its badge is),
    the indicator panel with its silver frame and grey lights on the right; under it a
    dark recessed base
  * the side tower on the right, set back from the front, standing up beside the
    console to its expansion port; a shallow inset panel on its outer face
The lettering on the tray and the panel is left out.
Moving part "tray" (the tray face; it slides out along +Z).
"""
from models import load, module
from model import Mat, Model

F = module('_sega_md')

SUBJECT = "Sega CD / Mega-CD model 1 (front-loading tray) under a Genesis / Mega Drive model 1, black"
REFS = ["user-supplied lineup photo: Sega CD model 1 under a Genesis model 1, dark background",
        "user-supplied lineup photo: Japanese Mega-CD model 1 under a Mega Drive model 1, dark background"]
VIEW = (25, 26)
FLAT = (18, 30)
FOV = 20

BODY = Mat('shell', (40, 40, 44))        # black plastic, as the console
DARK = Mat('trim', (22, 22, 25))         # the recessed window, grooves, the base
TRAY = Mat('shell2', (30, 30, 34))       # glossy tray face
SEAM = Mat('hole', (8, 8, 10))           # gaps round the tray
FRAME = Mat('metal', (150, 152, 160))    # silver frame of the indicator panel
LAMP = Mat('light', (120, 122, 130))     # grey indicator windows (off)
PLATE = Mat('label', (112, 114, 122))   # the badge's place on the tray, plain

XL, XR = -F.X1 - 0.1, F.X1 + 0.1        # the CD unit's body (the tower is right of it)
ZB, ZF = -F.Z1, F.Z1 + 0.3
H = 7.0                                  # top of the CD unit, where the console stands
YB = 1.4                                 # top of the recessed base
RE = 0.6                                 # rounding of the top front edge
# the recessed window and what is in it
WX0, WX1, WY0, WY1 = XL + 1.0, XR - 0.8, YB + 0.6, H - 1.6
WD = 0.35                                # its depth
TX0, TX1 = WX0 + 0.35, 3.2               # tray face
PX0, PX1, PY0, PY1 = 4.6, 12.4, WY0 + 0.7, WY0 + 2.3     # indicator panel
# the tower
TWX0, TWX1 = XR, XR + 2.6
TWZ0, TWZ1 = -1.6, ZF - 1.5
TWH = H + 4.6

m = Model('segacd')


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def front(pts, z, col):
    m.polygon([(x, y, z) for x, y in pts], col, normal=(0, 0, 1))


# ---------------------------------------------------------------- body
# side profile (z, y): the base set in, the body, the rounded top front edge
prof = [(ZB + 0.6, 0.0), (ZF - 0.9, 0.0), (ZF - 0.9, YB), (ZF, YB), (ZF, H - RE),
        (ZF - RE * 0.29, H - RE * 0.29), (ZF - RE, H), (ZB, H), (ZB, YB), (ZB + 0.6, YB)]
m.extrude_yz(prof, XL, XR, BODY, right=False)
m.polygon([(XR, y, z) for z, y in prof], BODY, normal=(1, 0, 0))
# the recessed base
m.box(XL + 0.6, 0.0, ZB + 0.6, XR - 0.6, YB, ZF - 0.9, DARK, faces={'top': None})

# ---------------------------------------------------------------- the front window
front(rect(WX0, WY0, WX1, WY1), ZF + 0.01, DARK)
front(rect(WX0, WY1 - 0.06, WX1, WY1 + 0.06), ZF + 0.02, SEAM)            # groove over it
front(rect(XL + 0.4, H - RE - 0.25, XR - 0.4, H - RE - 0.15), ZF + 0.01, DARK)
with m.part('tray'):
    m.box(TX0, WY0 + 0.25, ZF - 0.6, TX1, WY1 - 0.25, ZF + 0.05, TRAY, faces={'back': None})
front(rect(TX0 - 0.12, WY0 + 0.13, TX1 + 0.12, WY1 - 0.13), ZF + 0.015, SEAM)
with m.part('tray'):
    front(rect(-7.7, WY0 + 1.05, 1.4, WY0 + 2.15), ZF + 0.07, PLATE)
# indicator panel: silver frame, dark face, two grey lights
for r in (rect(PX0, PY0, PX1, PY0 + 0.14), rect(PX0, PY1 - 0.14, PX1, PY1),
          rect(PX0, PY0, PX0 + 0.14, PY1), rect(PX1 - 0.14, PY0, PX1, PY1)):
    front(r, ZF + 0.03, FRAME)
front(rect(PX0 + 0.7, PY0 + 0.45, PX0 + 2.6, PY1 - 0.45), ZF + 0.03, LAMP)
front(rect(PX0 + 4.0, PY0 + 0.45, PX0 + 5.9, PY1 - 0.45), ZF + 0.03, LAMP)

# ---------------------------------------------------------------- the tower
tprof = [(TWZ0, 0.0), (TWZ1, 0.0), (TWZ1, TWH - 1.0), (TWZ1 - 0.3, TWH - 0.3), (TWZ1 - 1.0, TWH), (TWZ0, TWH)]
m.extrude_yz(tprof, TWX0, TWX1, BODY, left=False)
m.polygon([(TWX0, y, z) for z, y in tprof if True], BODY, normal=(-1, 0, 0))
m.polygon([(TWX1 + 0.02, y, z) for z, y in rect(TWZ0 + 1.2, 2.2, TWZ1 - 1.2, TWH - 1.6)], DARK,
          normal=(1, 0, 0))

# ---------------------------------------------------------------- the console on top
m.merge(load('megadrive'), Model.move(0.0, H, 0.0))
