# SPDX-License-Identifier: GPL-3.0-or-later
"""Apple II (1977), beige, with its monitor on top, low poly.

The computer: real size 38 x 45 x 11 cm (W x D x H). What makes it read as the Apple II:
  * the long beige case: a low front, the keyboard set into the deck sloping up from it,
    then the flat lid over the back two thirds, a small step at the lid's front edge
  * the wide chamfers along both top edges, from front to back, with the ventilation
    slots across them halfway along the lid
  * the dark brown keyboard (four rows of 13 or 12 keys and the space bar, the square
    POWER light at its bottom left) centred in a dark well
  * the dark badge plate in the middle of the lid, just behind its front edge (its
    place only)
The monitor stands on the lid as in the owner's photo: a beige-grey box tapering to the
back at the sides, its black front with the big rounded picture tube.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import Mat, Model  # noqa: E402
from _micros_us import along, back_decal, keyboard, keycap, loft, placed, rect, section, slope  # noqa: E402

SUBJECT = "Apple II (1977), beige, with a monitor on top"
REFS = ["owner-supplied photo: Apple II from the front (poster crop)",
        "owner-supplied photo: Apple II with the monitor on top (mural crop)"]
VIEW = (26, 22)
FLAT = (0, 22)
FOV = 24

BEIGE = Mat('shell', (216, 204, 172))     # case
SIDE = Mat('shell', (196, 184, 152))      # chamfers, walls
UNDER = Mat('shell', (170, 160, 132))
SEAM = Mat('trim', (150, 140, 112))
VENT = Mat('hole', (84, 76, 62))
BADGE = Mat('label', (38, 32, 30))        # the badge plate (its place only)
KEY = Mat('button', (70, 56, 48))         # dark brown keys
KEYTOP = Mat('button', (88, 72, 62))
WELL = Mat('trim', (46, 38, 34))
LAMP = Mat('light', (238, 234, 218))      # POWER light
SLOT = Mat('hole', (40, 36, 32))
MON = Mat('shell2', (196, 190, 172))      # monitor body
FACE = Mat('trim', (34, 34, 36))          # its black front
TUBE = Mat('screen', (64, 84, 76))        # the picture tube


m = Model('apple2')

# ---------------------------------------------------------------- the computer
X, Z = 19.0, 22.5
H = 10.8
NOSE = (21.5, 2.8)          # top of the front (z, y)
DECK = (6.9, 9.2)           # back of the keyboard deck
LID = (6.5, H)              # front edge of the lid
CH = (3.8, 2.2)             # the lid's top-edge chamfers: across, down
CK = (1.6, 1.0)             # smaller ones beside the keyboard

profile = [NOSE, DECK, LID, (-Z + 0.6, H)]
secs = [section(X, Z, (Z - 0.3, 2.0), chamfer=(1.2, 0.8))]
secs += [section(X, z, (z, y), chamfer=CH if y > DECK[1] else CK) for z, y in profile]
secs.append(section(X, -Z, (-Z, H - 0.6), chamfer=CH))
N = len(secs[0])            # (X,0) (X,H-d) (X-c,H) (-X+c,H) (-X,H-d) (-X,0)


def col(i, k):
    if k == N - 1:
        return UNDER
    if k == 2:
        return BEIGE
    return SIDE


loft(m, secs, col, front=BEIGE, back=SIDE)

# the lid's back seam
m.decal_xz(rect(-X + CH[0], -Z + 1.4, X - CH[0], -Z + 1.6), H, SEAM)

# vent slots across both chamfers
for s in (-1, 1):
    c, d = CH
    for k in range(8):
        z0 = -15.8 + k * 1.2
        z1 = z0 + 0.45
        t0, t1 = 0.18, 0.82
        pts = []
        for t, z in ((t0, z0), (t1, z0), (t1, z1), (t0, z1)):
            pts.append((s * (X - c * t) + s * 0.02, H - d * (1 - t) + 0.02, z))
        m.polygon(pts, VENT, normal=(s * d, c, 0))

# the badge in the middle of the lid
m.decal_xz(rect(-4.8, 1.6, 4.8, 4.0), H, BADGE)

# ---------------------------------------------------------------- keyboard
P = 1.9
ROWS = [
    (0.5, [1] * 13),                                   # 1 .. 0 : - RESET
    (0.0, [1] * 13),                                   # ESC Q .. P REPT RETURN
    (0.25, [1] * 13),                                  # CTRL A .. ; left right
    (0.0, [1.5] + [1] * 10 + [1.5]),                   # SHIFT Z .. / SHIFT
    (2.75, [8.0]),                                     # space bar
]
KW = 13.5 * P
K0 = -KW / 2
ang = slope(NOSE, DECK)
at = along(NOSE, DECK, 3.8)


def well():
    m.decal_xz(rect(K0 - 0.45, -5 * P - 0.45, K0 + KW + 0.45, 0.45), 0.0, WELL)


def keys():
    keyboard(m, ROWS, P, K0, KEY, h=0.6, top=KEYTOP)
    keycap(m, K0 + 0.25 * P, -P + 0.2, K0 + 1.1 * P, -0.2, 0.3, 0.06, LAMP)     # POWER light


placed(m, well, ang, at)
placed(m, keys, ang, at)

# ---------------------------------------------------------------- the back: cable notches
for k in range(8):
    cx = -15.4 + k * 4.4
    back_decal(m, rect(cx - 1.1, 4.2, cx + 1.1, 8.0), -Z, SLOT)

# ---------------------------------------------------------------- the monitor on the lid
MW, MH = 24.0, 23.0
F = 1.0                     # its front, just behind the badge
B = -21.0
y0 = H
front = [(-MW / 2, y0), (MW / 2, y0), (MW / 2, y0 + MH), (-MW / 2, y0 + MH)]
rear = [(-9.0, y0), (9.0, y0), (9.0, y0 + MH - 1.0), (-9.0, y0 + MH - 1.0)]
D = 5.0                     # straight part behind the front
m.box(-MW / 2, y0, F - D, MW / 2, y0 + MH, F, MON, faces={'back': None, 'bottom': None, 'front': FACE})
q = [(x, y, F - D) for x, y in front]
r = [(x, y, B) for x, y in rear]
for i, nrm in ((1, (1, 0, -0.18)), (2, (0, 1, -0.06)), (3, (-1, 0, -0.18))):
    j = (i + 1) % 4
    m.polygon([q[i], q[j], r[j], r[i]], MON, normal=nrm)
m.polygon(r, MON, normal=(0, 0, -1))
SC = y0 + MH / 2 + 1.6     # the tube sits high, over a deep chin
m.decal_xy(Model.rounded_rect(-9.0, SC - 7.4, 9.0, SC + 6.8, 2.2, 4), F, TUBE, lift=0.04)
