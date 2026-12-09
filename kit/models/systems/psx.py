# SPDX-License-Identifier: GPL-3.0-or-later
"""Sony PlayStation, the original grey console (SCPH-1000 / 1001), low-poly.

Real size 27.0 x 6.0 x 18.8 cm (W x H x D); the body's faces are 4.6 cm tall over a dark
plinth set in under it. Measured from Evan Amos's photos (top front right with the
controller, and the backs of three revisions). What makes it read as the PlayStation:
  * a wide, flat, light-grey slab with softly chamfered top edges
  * the huge round CD lid (16.8 cm across, nearly the full depth) in the middle, ringed by
    a dark seam; it is wider than the centre section, so it cuts into both wings
  * two grooves split the top into the centre and the wings, from the front edge to the
    lid and from the lid to the back
  * left wing: the large round POWER button at the front, the small RESET behind it, the
    green power light on the front edge; right wing: the large round OPEN button
  * low raised pads on the back of both wings
  * the centre's front: the two recessed frames, each with the memory card slot over the
    controller port
  * ribbed vents along both sides; back: parallel I/O, the recessed panel (serial, the
    three RCA jacks, AV multi out) under a dark slit, AC IN

The CD lid is the moving part "lid" (modelled closed); under it the round disc well with
the spindle and the laser window.
"""
import math

from models import module
from model import Mat, Model

H = module('_sony_home')

SUBJECT = "Sony PlayStation (SCPH-1000 / 1001), grey"
REFS = ["File:PlayStation-SCPH-1000-with-Controller.jpg",
        "File:PlayStation-Model-Backs.jpg"]
VIEW = (26, 30)
FLAT = (16, 52)

BODY = Mat('shell', (174, 174, 170))       # light grey shell and lid
SEAM = Mat('trim', (84, 84, 86))           # lid seam, grooves
PLINTH = Mat('trim', (104, 104, 102))      # the base set in under the body
FRAME = Mat('trim', (138, 138, 135))       # recessed port frames
PORT = Mat('trim', (98, 98, 100))          # controller socket
BUTTON = Mat('button', (160, 160, 157))    # POWER / RESET / OPEN
BLACK = Mat('hole', (26, 26, 28))          # slots, ports, vents
GREEN = Mat('light', (40, 220, 80))
WELL = Mat('hole', (58, 58, 64))
FLOOR = Mat('hole', (36, 36, 40))
SPINDLE = Mat('metal', (168, 170, 180))
LENS = Mat('accent', (70, 110, 220))
PIN = Mat('metal', (150, 150, 140))
RED = Mat('accent', (196, 40, 36))
WHITE = Mat('accent', (230, 230, 226))
YELLOW = Mat('accent', (236, 196, 30))

HX, HZ = 13.5, 9.4          # half width, half depth
YB = 0.9                    # body bottom (top of the plinth)
YT = 5.5                    # top surface
C = 0.4                     # chamfer round the top edges
YK = 5.9                    # top of the raised pads on the back of the wings
ZK = -6.6                   # front edge of the pads
XW = 6.6                    # grooves between the centre and the wings
PIN_IN = 1.5                # plinth set in this much

YL = 3.7                    # underside of the lip over the recessed back panel
RB = 2.0                    # the back panel (centre) is set in this much

CX, CZ = 0.0, -0.3          # lid centre
RL = 8.3                    # lid radius
RS = 8.45                   # seam (recess) radius
YS = YT - 0.35              # lid seat
RW = 6.6                    # disc well radius (12 cm disc + clearance)
YF = 3.0                    # well floor
YSP = 3.55                  # spindle top
N = 32

m = Model('psx')

# ---------------------------------------------------------------- plinth and body
m.box(-HX + PIN_IN, 0.0, -HZ + PIN_IN, HX - PIN_IN, YB, HZ - PIN_IN, PLINTH, faces={'top': None})
S = H.S
notch = [(-HX, -HZ), (-XW, -HZ), (-XW, -HZ + RB), (XW, -HZ + RB), (XW, -HZ), (HX, -HZ), (HX, HZ), (-HX, HZ)]
S.loft_y(m, [(YB, notch), (YL, notch)], BODY, top=False)
S.loft_y(m, [(YL, S.rect(-HX, -HZ, HX, HZ)), (YT - C, S.rect(-HX, -HZ, HX, HZ)),
             (YT, S.rect(-HX + C, -HZ + C, HX - C, HZ - C))], BODY, top=False, bottom=False)
m.polygon([(x, YL, z) for x, z in S.rect(-XW, -HZ, XW, -HZ + RB)], BODY, normal=(0, -1, 0))

# the top, with the round recess of the lid: front and back halves split at z = CZ
hole = H.disc_xz(CX, CZ, RS, N)                     # vertex 0 at +x, N/4 at the front (+z)
q = N // 2
fx, fz = HX - C, HZ - C
H.top(m, [hole[0], (fx, CZ), (fx, fz), (-fx, fz), (-fx, CZ)] + [hole[k] for k in range(q, 0, -1)],
      YT, BODY, lift=0.0)
H.top(m, [hole[q], (-fx, CZ), (-fx, -fz), (fx, -fz), (fx, CZ)] + [hole[k % N] for k in range(N, q, -1)],
      YT, BODY, lift=0.0)

# the recess: dark seam wall, lid seat ring, disc well
for i in range(N):
    (xa, za), (xb, zb) = hole[i], hole[(i + 1) % N]
    mx, mz = (xa + xb) / 2 - CX, (za + zb) / 2 - CZ
    m.polygon([(xa, YS, za), (xb, YS, zb), (xb, YT, zb), (xa, YT, za)], SEAM, normal=(-mx, 0, -mz))
well = H.disc_xz(CX, CZ, RW, N)
for i in range(N):
    j = (i + 1) % N
    m.polygon([(well[i][0], YS, well[i][1]), (hole[i][0], YS, hole[i][1]), (hole[j][0], YS, hole[j][1]),
               (well[j][0], YS, well[j][1])], SEAM, normal=(0, 1, 0))
    (xa, za), (xb, zb) = well[i], well[j]
    mx, mz = (xa + xb) / 2 - CX, (za + zb) / 2 - CZ
    m.polygon([(xa, YF, za), (xb, YF, zb), (xb, YS, zb), (xa, YS, za)], WELL, normal=(-mx, 0, -mz))
m.polygon([(x, YF, z) for x, z in well], FLOOR, normal=(0, 1, 0))
m.cylinder(CX, CZ, 1.6, YF, YSP, SPINDLE, segments=12, bottom=False)
m.cylinder(CX, CZ, 0.6, YSP, YSP + 0.3, SPINDLE, segments=8, bottom=False, side=SEAM)
H.top(m, S.rect(CX - 0.8, CZ + 2.1, CX + 0.8, CZ + 5.4), YF, BLACK)
H.top(m, H.disc_xz(CX, CZ + 3.3, 0.5, 8), YF, LENS, lift=0.04)

with m.part('lid'):
    m.cylinder(CX, CZ, RL, YS, YT + 0.03, BODY, segments=N, bottom=False, side=SEAM)

# ---------------------------------------------------------------- pads on the back of the wings
for sx in (-1, 1):
    x0, x1 = sorted((sx * XW, sx * HX))
    xi0, xi1 = (x0 + C, x1) if sx < 0 else (x0, x1 - C)
    S.loft_y(m, [(YT - C, S.rect(x0, -HZ, x1, ZK)), (YK - C, S.rect(x0, -HZ, x1, ZK)),
                 (YK, S.rect(xi0, -HZ + C, xi1, ZK))], BODY, bottom=False)

# ---------------------------------------------------------------- grooves
zl = CZ + math.sqrt(RS * RS - XW * XW)               # where a groove meets the lid at the front
zb = CZ - math.sqrt(RS * RS - XW * XW)
for x in (-XW, XW):
    H.top(m, S.rect(x - 0.07, zl, x + 0.07, fz), YT, SEAM)
    H.top(m, S.rect(x - 0.07, ZK, x + 0.07, zb), YT, SEAM)
    m.polygon([(x - 0.07, YT - C + 0.02, HZ + 0.02), (x + 0.07, YT - C + 0.02, HZ + 0.02),
               (x + 0.07, YT + 0.02, fz + 0.02), (x - 0.07, YT + 0.02, fz + 0.02)], SEAM, normal=(0, 1, 1))
    H.front(m, S.rect(x - 0.07, YB, x + 0.07, YT - C), HZ, SEAM)

# ---------------------------------------------------------------- buttons, light
WX = -10.1
m.cylinder(WX, 5.8, 1.7, YT, YT + 0.22, BUTTON, segments=20, bottom=False, side=SEAM)     # POWER
m.cylinder(-10.8, 2.0, 0.85, YT, YT + 0.18, BUTTON, segments=14, bottom=False, side=SEAM)  # RESET
m.cylinder(10.1, 6.0, 1.75, YT, YT + 0.22, BUTTON, segments=20, bottom=False, side=SEAM)   # OPEN
for w, col, lift in ((0.32, BLACK, 0.02), (0.18, GREEN, 0.04)):        # the light in a notch in the edge
    m.polygon([(WX - w, YT - C + lift, HZ + lift), (WX + w, YT - C + lift, HZ + lift),
               (WX + w, YT - C * 0.2 + lift, HZ - C * 0.8 + lift), (WX - w, YT - C * 0.2 + lift, HZ - C * 0.8 + lift)],
              col, normal=(0, 1, 1))

# ---------------------------------------------------------------- front: memory card slots over controller ports
for cx in (-3.15, 3.15):
    H.front(m, S.rect(cx - 2.2, 1.2, cx + 2.2, 4.15), HZ, FRAME)
    H.front(m, S.rect(cx - 2.0, 3.72, cx + 2.0, 3.92), HZ, BLACK, lift=0.04)         # memory card
    H.front(m, H.controller_port(cx, 1.45, 3.9, 1.4, 0.4), HZ, PORT, lift=0.04)      # controller
    for k in (-1, 0, 1):
        H.front(m, S.rect(cx + 1.25 * k - 0.52, 1.75, cx + 1.25 * k + 0.52, 2.4), HZ, BLACK, lift=0.06)
        H.front(m, S.rect(cx + 1.25 * k - 0.36, 2.02, cx + 1.25 * k + 0.36, 2.13), HZ, PIN, lift=0.08)

# ---------------------------------------------------------------- vents along both sides
for x in (-HX, HX):
    for z0, z1 in H.slots(26, -8.3, 8.3, 0.32):
        H.side(m, [(z0, YB + 0.55), (z1, YB + 0.55), (z1, YT - C - 0.35), (z0, YT - C - 0.35)], x, BLACK)

# ---------------------------------------------------------------- back
ZP = -HZ + RB                                                          # the recessed panel
H.back(m, S.rect(-XW, YL - 0.45, XW, YL), ZP, BLACK)                   # the dark slit under the lip
H.back(m, S.rect(7.2, 1.5, 12.9, 3.6), -HZ, BLACK)                     # parallel I/O
H.back(m, S.rect(7.6, 2.3, 12.5, 2.9), -HZ, PIN, lift=0.04)
H.back(m, S.rect(4.7, 2.3, 6.2, 3.2), ZP, BLACK)                       # serial I/O
for cx, col in ((3.6, RED), (2.4, WHITE), (0.3, YELLOW)):              # audio R, L, video
    H.back(m, S.circle(cx, 2.1, 0.42, 10), ZP, col)
    H.back(m, S.circle(cx, 2.1, 0.17, 6), ZP, BLACK, lift=0.04)
H.back(m, S.circle(1.3, 2.3, 0.2, 6), ZP, BLACK)                       # RFU DC
H.back(m, S.rect(-4.6, 1.5, -2.6, 2.1), ZP, BLACK)                     # AV multi out
H.back(m, S.rrect(-10.4, 1.4, -8.4, 2.6, 0.25, 2), -HZ, BLACK)         # AC IN
