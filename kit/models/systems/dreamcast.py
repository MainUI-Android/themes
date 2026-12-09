# SPDX-License-Identifier: GPL-3.0-or-later
"""Sega Dreamcast (1999), the white console.

Real size 19 x 19.6 x 7.6 cm, front +Z. What makes it read as the Dreamcast:
  * a near-square white box, its top edges softly rounded
  * the big round disc lid (part 'lid'), just domed, filling most of the top, with the two
    grooves running from it to the back corners and the finger notch in front of it
  * the round POWER and OPEN buttons at the front corners of the top, the orange light
  * the four controller ports in a set-in bay across the front; the fan grille at the front
    of the right side; the modem on the back
"""
import math

from models import module
from model import Mat, Model

S = module('_sega_32bit')

SUBJECT = "Sega Dreamcast (HKT-3000 / HKT-3020), white"
REFS = ["user-supplied lineup photo: Dreamcast with its controller, dark background",
        "user-supplied lineup photo: Dreamcast with its controller and a VMU in it, white background"]
VIEW = (30, 26)
FLAT = (14, 48)
FOV = 20

BODY = Mat('shell', (228, 228, 226))       # white plastic
LID = Mat('shell2', (233, 233, 231))       # the disc lid
SEAM = Mat('trim', (120, 120, 122))        # lid seam, frames
PLINTH = Mat('trim', (176, 176, 176))      # the base set in under the body
BAY = Mat('trim', (188, 188, 188))         # the set-in strip holding the controller ports
NOTCH = Mat('trim', (200, 200, 198))       # the finger notch in front of the lid
BUTTON = Mat('button', (206, 206, 204))    # POWER / OPEN
HOLE = Mat('hole', (48, 48, 52))           # ports, vents
WELL = Mat('hole', (60, 60, 66))
PIN = Mat('metal', (150, 150, 156))
ORANGE = Mat('light', (255, 132, 20))

HX, Z0, Z1 = 9.5, -9.8, 9.8
R_FRONT, R_BACK = 2.6, 1.0       # plan corner radii
YP = 0.35                        # plinth top
YT = 7.1                         # the flat top round the lid
RV, RS, RF, RB = 1.0, 0.8, 1.2, 0.5   # the round over the walls' top edge: height, insets
CX, CZ = 0.0, 0.9                # lid centre
RH, RL = 7.45, 7.3               # recess radius, lid radius
YL = 7.55                        # top of the lid's dome
N = 48

m = Model('dreamcast')


def lid_ring(r, y):
    return [(CX + r * math.cos(2 * math.pi * i / N), y, CZ + r * math.sin(2 * math.pi * i / N)) for i in range(N)]


# ---------------------------------------------------------------- body
S.slab(m, -HX + 0.6, Z0 + 0.6, HX - 0.6, Z1 - 0.6, R_FRONT - 0.6, R_BACK - 0.3,
       [(0.0, 0, 0, 0), (YP, 0, 0, 0)], PLINTH)
outline = S.slab(m, -HX, Z0, HX, Z1, R_FRONT, R_BACK,
                 S.round_levels(YP, YT, RV, RS, RF, RB, steps=4), BODY, top=False, seg=6)
S.top_with_hole(m, outline, CX, CZ, RH, N, YT, BODY)

# ---------------------------------------------------------------- the lid and its recess
YSEAT = YT - 0.3
S.recess(m, CX, CZ, RH, N, YT, YSEAT, SEAM, SEAM, r_in=RL - 0.6)
S.recess(m, CX, CZ, RL - 0.6, N, YSEAT, 4.0, WELL, WELL)
S.top(m, S.circle(CX, CZ, RL - 0.6, N), 4.0, WELL, lift=0.0)
with m.part('lid'):
    m.cylinder(CX, CZ, RL, YSEAT, YT + 0.06, LID, segments=N, bottom=False, top=False, side=SEAM)
    # a shallow dome: each band at least 4 degrees off the next, so it shades smoothly without
    # drawing rings in the line styles
    S.dome(m, CX, CZ, [(RL, YT + 0.06), (RL - 0.3, YT + 0.18), (3.4, YT + 0.18 + (RL - 3.7) * 0.0875)],
           LID, n=N)

# ---------------------------------------------------------------- grooves from the lid to the back corners
for sg in (-1, 1):
    a = math.atan2(Z0 + 1.2 - CZ, sg * (HX - 1.2) - CX)
    p0 = (CX + (RH + 0.05) * math.cos(a), CZ + (RH + 0.05) * math.sin(a))
    p1 = (sg * (HX - RS - 0.2), Z0 + RB + 0.25)
    nx, nz = -(p1[1] - p0[1]), p1[0] - p0[0]
    ln = math.hypot(nx, nz)
    nx, nz = 0.07 * nx / ln, 0.07 * nz / ln
    S.top(m, [(p0[0] - nx, p0[1] - nz), (p1[0] - nx, p1[1] - nz), (p1[0] + nx, p1[1] + nz),
              (p0[0] + nx, p0[1] + nz)], YT, SEAM)

# ---------------------------------------------------------------- the finger notch in front of the lid
z0, z1 = CZ + RH - 0.1, Z1 - 0.25
S.drape(m, [(z0 + (z1 - z0) * k / 5, -1.5 * (1 - k / 5), 1.5 * (1 - k / 5) + 0.001) for k in range(6)],
        NOTCH, lift=0.03, y_from=YT - 0.01)

# ---------------------------------------------------------------- POWER, the light, OPEN
for bx in (-7.0, 7.0):
    p, n = S.surface_at(m, bx, 9.15)
    S.plate(m, p, *S.frame(n), S.circle(0, 0, 0.95, 20), 0.12, BUTTON)
p, n = S.surface_at(m, -5.2, 9.2)
S.plate(m, p, *S.frame(n), S.circle(0, 0, 0.2, 10), 0.03, ORANGE)

# ---------------------------------------------------------------- the four controller ports in their bay
S.front(m, S.rrect(-7.4, 1.1, 7.4, 4.2, 0.5, 0.5, 3), Z1, BAY)
S.front(m, S.rect(-7.25, 4.0, 7.25, 4.12), Z1, HOLE, lift=0.04)
for px in (-4.65, -1.55, 1.55, 4.65):
    S.front(m, S.rrect(px - 1.05, 1.85, px + 1.05, 3.55, 0.25, 0.55, 3), Z1, SEAM, lift=0.04)
    S.front(m, S.rrect(px - 0.8, 2.05, px + 0.8, 3.3, 0.18, 0.45, 3), Z1, HOLE, lift=0.06)

# ---------------------------------------------------------------- fan grille at the front of the right side
S.side(m, S.rrect(5.3, 2.5, 8.4, 5.6, 0.3, 0.3, 2), HX, SEAM)
for z0, z1 in S.slots(7, 5.55, 8.15, 0.2):
    S.side(m, S.rect(z0, 2.75, z1, 5.35), HX, HOLE, lift=0.04)

# ---------------------------------------------------------------- back
S.back(m, S.rect(-HX + R_BACK + 0.3, 0.8, -1.6, 5.4), Z0, SEAM)                 # the modem
S.back(m, S.rect(-HX + R_BACK + 0.38, 0.88, -1.68, 5.32), Z0, BODY, lift=0.04)
S.back(m, S.rect(-6.2, 2.4, -5.0, 3.3), Z0, HOLE, lift=0.06)                    # phone jack
S.back(m, S.rect(0.6, 2.6, 3.4, 3.6), Z0, HOLE)                                 # AV out
S.back(m, S.rect(4.2, 2.6, 6.1, 3.6), Z0, HOLE)                                 # serial
S.back(m, S.oval(7.4, 3.1, 1.4, 1.0, 3), Z0, HOLE)                              # power
