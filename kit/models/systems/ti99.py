# SPDX-License-Identifier: GPL-3.0-or-later
"""Texas Instruments TI-99/4A (1981), silver and black, low poly.

Real size 38 x 26 x 7 cm (W x D x H). What makes it read as the TI-99/4A:
  * a wide, low silver wedge on a black base: a thin front edge, the keyboard deck
    sloping up to a slightly higher flat rear section, a soft step between them
  * the black keyboard on the left two thirds of the deck: four staggered rows and a
    bottom row of ALPHA LOCK, a long space bar and FCTN, with the narrow slot for the
    key overlay strip and the small model badge on the silver band above it
  * the big black cartridge port to the right of the keyboard, from the step almost
    to the front edge, its hinged door at the top
  * the speaker grille of small square holes at the back right of the rear section
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import Mat, Model  # noqa: E402
from _micros_us import along, back_decal, keyboard, loft, placed, rect, section, side_decal, slope  # noqa: E402

SUBJECT = "Texas Instruments TI-99/4A (1981), silver and black"
REFS = ["owner-supplied photo: TI-99/4A from the front left (poster crop)"]
VIEW = (-28, 30)
FLAT = (0, 52)
FOV = 22

SILVER = Mat('shell', (198, 198, 196))    # the brushed aluminium-look top
SIDE = Mat('shell', (172, 172, 172))      # silver front and side walls
BLACK = Mat('shell2', (36, 36, 38))       # base
KEY = Mat('button', (44, 44, 46))         # black keys
KEYTOP = Mat('button', (60, 60, 62))
WELL = Mat('trim', (20, 20, 22))          # keyboard surround
PORT = Mat('trim', (30, 30, 32))          # cartridge port
DOOR = Mat('hole', (14, 14, 16))          # its door, the overlay slot, sockets
BADGE = Mat('label', (26, 26, 28))        # model badge (its place only)
GRILLE = Mat('hole', (60, 60, 62))        # speaker holes
LED = Mat('light', (232, 34, 30))

m = Model('ti99')

X, Z = 19.0, 13.0
FRONT = (12.7, 2.4)         # top of the front lip (z, y)
DECK = (-0.8, 5.3)          # back of the keyboard deck
STEP = (-2.2, 7.0)          # front edge of the rear section
BACK = (-12.7, 7.0)
YB = 1.1                    # black base up to here
R = 0.7

secs = [section(X, Z, FRONT, R, 3, splits=(YB,))]
for z, y in (DECK, STEP, BACK):
    secs.append(section(X, z, (z, y), R, 3, splits=(YB,)))
secs.append(section(X, -Z, (-Z, 6.4), R, 3, splits=(YB,)))
N = len(secs[0])


def col(i, k):
    if k in (0, N - 2, N - 1):          # the walls below the split, the bottom
        return BLACK
    return SIDE if k in (1, N - 3) else SILVER


loft(m, secs, col, front=SIDE, back=BLACK)
# the front wall's black base
m.decal_xy(rect(-X, 0.0, X, YB), Z, BLACK, lift=0.03)

# ---------------------------------------------------------------- keyboard (left)
P = 1.9
ROWS = [
    (0.75, [1] * 11),                                   # 1 .. 0 =
    (1.25, [1] * 11),                                   # Q .. P /
    (0.0, [1.5] + [1] * 10 + [1.5]),                    # CTRL A .. ; ENTER
    (0.0, [1.75] + [1] * 10 + [1.75]),                  # SHIFT Z .. . SHIFT
    (0.0, [1.75, -0.25, 9.0, -0.25, 1.75]),             # ALPHA LOCK, space, FCTN
]
KW = 13.5 * P
K0 = -X + 1.5
ang = slope(FRONT, DECK)
at = along(FRONT, DECK, 1.6)


def well():
    m.decal_xz(rect(K0 - 0.35, -5 * P - 0.35, K0 + KW + 0.35, 0.35), 0.0, WELL)
    m.decal_xz(rect(K0 + 0.2, -5 * P - 1.2, K0 + KW - 0.2, -5 * P - 0.85), 0.0, DOOR)   # overlay strip slot
    m.decal_xz(rect(K0 + KW - 7.4, -5 * P - 3.0, K0 + KW - 4.6, -5 * P - 2.0), 0.0, BADGE)


placed(m, well, ang, at)
placed(m, lambda: keyboard(m, ROWS, P, K0, KEY, h=0.5, top=KEYTOP), ang, at)

# ---------------------------------------------------------------- cartridge port (right)
CX0, CX1 = K0 + KW + 1.0, X - 1.3
L = along(FRONT, DECK, 0)


def port():
    D = 13.8                                  # from the step down to 1 cm above the front edge
    m.decal_xz(rect(CX0, -D, CX1, -1.0), 0.0, PORT)
    m.decal_xz(rect(CX0 + 0.25, -D + 0.15, CX1 - 0.25, -D + 4.6), 0.0, DOOR, lift=0.04)   # the door
    m.decal_xz(rect(CX0 + 0.25, -1.6, CX1 - 0.25, -1.3), 0.0, DOOR, lift=0.04)            # front lip line


placed(m, port, ang, L)

# ---------------------------------------------------------------- speaker grille (back right)
for r in range(6):
    for c in range(12):
        x = 7.7 + c * 0.85
        z = -12.3 + r * 0.85
        m.decal_xz(rect(x, z, x + 0.55, z + 0.55), BACK[1], GRILLE)

# ---------------------------------------------------------------- front, sides and back
m.decal_xy(rect(X - 3.2, 1.45, X - 2.7, 1.8), Z, LED, lift=0.04)          # power light
m.decal_xy(rect(X - 5.6, 1.4, X - 3.8, 1.85), Z, DOOR, lift=0.04)          # power switch
side_decal(m, rect(-8.0, 1.4, 2.0, 3.8), X, DOOR)                          # expansion port, right side
side_decal(m, rect(-6.0, 1.5, -3.2, 2.8), -X, DOOR)                        # joystick port, left side
for cx, w in ((-12.0, 3.0), (-6.0, 2.0), (6.0, 1.6)):                      # cassette, video, power
    back_decal(m, rect(cx - w / 2, 2.0, cx + w / 2, 4.0), -Z, DOOR)
