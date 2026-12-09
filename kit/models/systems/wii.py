# SPDX-License-Identifier: GPL-3.0-or-later
"""Nintendo Wii (RVL-001), white, standing upright in its grey stand on the round base
plate, with a Wii Remote leaning on its side: low-poly.

Real sizes: the console 4.4 x 15.7 x 21.5 cm upright (W x H x D); the stand a grey block
about as long as the console, 3.4 cm high, the console's foot 1.2 cm down in it; the
Wii Remote 3.6 x 14.8 x 3.1 cm. What makes it read as the Wii:
  * a slim, tall, deep white slab standing on its edge, its front-right edge rounded,
    in a low grey stand, the round white plate under it
  * the narrow front: the long black disc slot down its right half in a shallow sloping
    recess, the small POWER and RESET keys over the tall SD card door, EJECT at the foot
  * a seam framing the big plain side a little in from its front and top edges
  * the Wii Remote leaning on the console: a white bar with the round POWER key, the
    cross D-pad, the big A, the minus / HOME / plus row, the speaker grille, 1 and 2 and
    the four player lights, the dark IR window on its top end
"""
import math

from model import Mat, Model  # noqa: E402
from models import module  # noqa: E402

h = module('_nintendo_modern')

SUBJECT = "Nintendo Wii (RVL-001), white, upright on its stand and base plate, with a Wii Remote"
REFS = ["owner photo: Wii upright in its stand with the Wii Remote, studio shot on white "
        "(refs/wii/2.jpg, from the console-generations chart)",
        "owner photo: the same set-up in the lineup chart (refs/wii/1.png, tiny)"]
VIEW = (38, 12)
FLAT = (30, 10)
FOV = 18

WHITE = Mat('shell', (246, 247, 249))     # console and remote
STAND = Mat('shell2', (148, 150, 154))    # the grey stand
PLATE = Mat('shell2', (222, 224, 228))    # the round base plate
SEAM = Mat('trim', (188, 190, 194))       # seams, door outlines
RECESS = Mat('trim', (200, 202, 206))     # the slot's sloping recess
KEY = Mat('button', (218, 220, 224))      # buttons (white, a shade darker so they read)
SLOT = Mat('hole', (14, 14, 16))          # the disc slot
DARK = Mat('hole', (40, 40, 46))          # IR window, grille holes, player lights
RED = Mat('accent', (214, 40, 40))        # the remote's POWER symbol, the console's LED
BLUE = Mat('accent', (70, 140, 230))      # the HOME key's blue

m = Model('wii')

# ---------------------------------------------------------------- stand and base plate
PR = 7.6                    # plate radius
m.cylinder(0, 0, PR, 0.0, 0.45, PLATE, segments=40)
SW, SL, SH = 2.85, 11.3, 4.0    # stand half width, half length, height (above the plate)
Y0 = 0.45


def stand(i):
    return h.rrect(-SW + i, -SL - 0.3 + i, SW - i, SL - 0.3 - i, 0.5 - i * 0.5, 2)


h.upright(m, stand, Y0, Y0 + SH, STAND, top_bevel=0.25, steps=1)

# ---------------------------------------------------------------- console (upright)
WX, DZ, HY = 2.2, 10.77, 15.7
YS = Y0 + SH - 1.6          # the console's bottom, sunk in the stand
YT = YS + HY
ZF = DZ


def body(i):
    # corners (x1, z1) front right, (x0, z1) front left, (x0, z0) back left, (x1, z0) back right
    return h.rrect(-WX + i, -DZ + i, WX - i, DZ - i, (1.0 - i, 0.35 - i * 0.5, 0.35 - i * 0.5, 0.6 - i), (4, 2, 2, 3))


h.upright(m, body, YS, YT, WHITE, top_bevel=0.3, steps=2)

# front (x from -2.2 at the left to 2.2 at the right, y down from the top)
F = ZF
# the slot in its sloping recess, down the right half
m.decal_xy(h.rrect(-0.3, YT - 13.3, 1.4, YT - 1.15, (0.6, 0.9, 0.9, 0.6), 3), F, RECESS)
m.decal_xy(h.rrect(0.7, YT - 13.1, 1.24, YT - 1.3, 0.27, 3), F, SLOT, lift=0.04)
# POWER (with its LED) and RESET at the top left, the SD door, EJECT at the foot
m.extrude_xy(h.rrect(-1.65, YT - 2.05, -0.4, YT - 1.5, 0.12, 1), F - 0.01, F + 0.1, KEY, back=False)
m.decal_xy(h.circle(-1.95, YT - 1.77, 0.07, 6), F, RED)
m.extrude_xy(h.rrect(-1.85, YT - 3.25, -0.6, YT - 2.75, 0.12, 1), F - 0.01, F + 0.08, KEY, back=False)
h.seam(m, h.rrect(-2.0, YT - 10.5, -0.6, YT - 4.5, 0.12, 1), h.rrect(-1.92, YT - 10.42, -0.68, YT - 4.58, 0.08, 1),
       F, SEAM)
m.extrude_xy(h.rrect(-1.95, YT - 13.7, -0.8, YT - 13.1, 0.12, 1), F - 0.01, F + 0.08, KEY, back=False)

# the seam framing the right side, a little in from its front and top edges
xs = WX + 0.02
for q in ([(DZ - 1.25, YS + 1.2), (DZ - 1.15, YS + 1.2), (DZ - 1.15, YT - 0.95), (DZ - 1.25, YT - 1.05)],
          [(-DZ + 0.6, YT - 1.05), (DZ - 1.25, YT - 1.05), (DZ - 1.15, YT - 0.95), (-DZ + 0.6, YT - 0.95)]):
    h.side_decal(m, q, xs, SEAM)

# ---------------------------------------------------------------- the Wii Remote
RW, RD, RH = 1.81, 1.54, 14.8
rm = Model('wii_remote')


def remote(i):
    return h.rrect(-RW + i, -RD + i, RW - i, RD - i, (0.95 - i, 0.95 - i, 0.75 - i, 0.75 - i), 3)


h.upright(rm, remote, 0.0, RH, WHITE, bottom_bevel=0.3, top_bevel=0.55, steps=2, top=DARK)
RF = RD
t = RH                                    # positions measured down from the top end
h.button(rm, -0.65, t - 1.15, 0.33, RF, 0.08, KEY, segments=12)
h.decal(rm, h.circle(-0.65, t - 1.15, 0.13, 8), RF + 0.08, RED)
h.key(rm, h.cross(0, t - 2.75, 1.0, 0.34), RF, 0.2, KEY)
h.button(rm, 0, t - 5.0, 0.66, RF, 0.22, KEY, segments=20)
for x in (-0.95, 0.95):
    h.button(rm, x, t - 7.7, 0.27, RF, 0.08, KEY, segments=10)
h.button(rm, 0, t - 7.7, 0.29, RF, 0.06, KEY, segments=10)
h.decal(rm, h.circle(0, t - 7.7, 0.18, 10), RF + 0.06, BLUE)
h.dot_grid(rm, 0, t - 9.35, 4, 5, 0.26, 0.055, RF, DARK)
for y in (t - 11.05, t - 12.35):
    h.button(rm, 0, y, 0.42, RF, 0.12, KEY, segments=12)
for k in range(4):
    x = -0.75 + 0.5 * k
    h.decal(rm, h.rect(x - 0.08, t - 13.45, x + 0.08, t - 13.3), RF, DARK)

# tipped back against the console's side, turned to face the front right
BACK, LEAN, TURN = 12.0, 14.0, 36.0


def pose(p):
    x, y, z = p
    b, c, a = math.radians(BACK), math.radians(LEAN), math.radians(TURN)
    y, z = y * math.cos(b) + z * math.sin(b), -y * math.sin(b) + z * math.cos(b)    # top back (-Z)
    x, y = x * math.cos(c) - y * math.sin(c), x * math.sin(c) + y * math.cos(c)    # top towards -X
    x, z = x * math.cos(a) + z * math.sin(a), -x * math.sin(a) + z * math.cos(a)
    return (x + 8.6, y + 0.555, z + 5.0)


m.merge(rm, pose)
h.recentre(m)
