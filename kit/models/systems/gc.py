# SPDX-License-Identifier: GPL-3.0-or-later
"""Nintendo GameCube (DOL-001), indigo, with its handle: low-poly.

Real size 15.0 x 11.0 x 16.1 cm (W x H x D), the handle about 3 cm more at the back.
Built from a studio photo from the front right. What makes it read as the GameCube:
  * an indigo cube, a little deeper than wide, with softly rounded edges and a seam
    round the foot
  * the top: the disc lid filling it, a seam round it, the big black round plate in
    its middle (no logo), the light grey OPEN button at the back left and the round
    POWER and RESET buttons in the two front corners
  * the front: a light grey panel over most of it, the four round controller ports in
    a row across its top half, the two memory card doors below them, thin slits under grey doors
  * the square-holed fan grille on the right side
  * the black carrying handle lying almost flat behind the top
"""
from model import Mat, Model  # noqa: E402
from models import module  # noqa: E402

h = module('_nintendo_home')

SUBJECT = "Nintendo GameCube (DOL-001), indigo, with its handle"
REFS = ["user photo: Nintendo GameCube with controller (console-generations chart, front left)",
        "user photo: Nintendo GameCube with controller (lineup, tiny)"]
VIEW = (32, 28)
FLAT = (20, 34)
FOV = 24

BODY = Mat('shell', (98, 88, 170))       # indigo plastic
SEAM = Mat('trim', (52, 46, 100))        # seams
PANEL = Mat('shell2', (198, 199, 203))   # light grey front panel
PLATE = Mat('trim', (38, 38, 42))        # the black plate on the lid (no logo)
OPEN = Mat('button', (226, 227, 229))    # OPEN button
BUTTON = Mat('button', (106, 96, 180))   # POWER / RESET
BLACK = Mat('hole', (18, 16, 26))        # ports, slots, grille holes, feet
HANDLE = Mat('shell2', (34, 34, 37))     # the handle
DOOR = Mat('trim', (150, 151, 156))      # memory card door seams

HX, HZ, H = 7.5, 8.05, 11.0
R = 0.7                     # plan radius of the vertical edges
RT = 0.6                    # rounded top edge
YS = 1.3                    # the seam round the foot
ZF = HZ

m = Model('gc')


def plan(i):
    return h.rrect(-HX + i, -HZ + i, HX - i, HZ - i, max(0.1, R - i), 3)


# ---------------------------------------------------------------- body
rings = [h.ring_xz(plan(0.25), 0.0), h.ring_xz(plan(0.0), 0.2), h.ring_xz(plan(0.0), YS - 0.06),
         h.ring_xz(plan(0.12), YS), h.ring_xz(plan(0.0), YS + 0.06)]
rings += h.bevel_rings(plan, YS + 0.06, H, RT, steps=3)[1:]
h.loft(m, rings, BODY, cap0=SEAM, bands=[None, None, SEAM, SEAM] + [None] * (len(rings) - 5))
# feet: black corners under the foot seam
for sx in (-1, 1):
    for sz in (-1, 1):
        x0, x1 = sorted((sx * (HX - 0.75), sx * (HX - 1.6)))
        z = sz * (HZ + 0.02)
        m.polygon([(x0, 0.25, z), (x1, 0.25, z), (x1, 0.6, z), (x0, 0.6, z)], BLACK, normal=(0, 0, sz))

# ---------------------------------------------------------------- top
TOP = H
BTN = ((-6.0, 6.1, 0.62, BUTTON), (6.0, 6.1, 0.62, BUTTON), (-6.1, -4.6, 0.72, OPEN))
# the lid: a seam round it, cut round the buttons in its corners
lid_o = h.rrect(-6.55, -7.35, 6.55, 7.1, (1.7, 1.7, 1.0, 0.5), 4)
lid_i = h.rrect(-6.4, -7.2, 6.4, 6.95, (1.55, 1.55, 0.85, 0.35), 4)
for q in h.strip(lid_o, lid_i):
    m.decal_xz(q, TOP, SEAM)
m.decal_xz(h.circle(0.0, -0.2, 3.45, 32), TOP, PLATE, lift=0.04)
m.decal_xz(h.rrect(2.7, -6.05, 5.3, -5.15, 0.3, 2), TOP, SEAM, lift=0.04)
for x, z, r, col in BTN:
    m.decal_xz(h.circle(x, z, r + 0.18, 16), TOP, SEAM, lift=0.04)
    m.cylinder(x, z, r, TOP, TOP + 0.18, col, segments=16, bottom=False)

# ---------------------------------------------------------------- front
m.decal_xy(h.rrect(-6.5, 0.55, 6.6, 8.25, 0.35, 2), ZF, PANEL)
for cx in (-4.65, -1.55, 1.55, 4.65):
    m.decal_xy(h.circle(cx, 6.0, 0.78, 16), ZF, BLACK, lift=0.05)
for x0, x1 in ((-4.6, -1.0), (1.0, 4.6)):
    for q in h.strip(h.rrect(x0, 2.5, x1, 4.2, 0.15, 1), h.rrect(x0 + 0.1, 2.6, x1 - 0.1, 4.1, 0.08, 1)):
        m.decal_xy(q, ZF, DOOR, lift=0.05)
    m.decal_xy([(x0 + 0.2, 3.2), (x1 - 0.2, 3.2), (x1 - 0.2, 3.5), (x0 + 0.2, 3.5)], ZF, BLACK, lift=0.08)

# ---------------------------------------------------------------- right side: fan grille
GZ0, GZ1, GY0, GY1 = -4.2, 1.8, 2.3, 9.2
m.polygon([(HX + 0.02, GY0, GZ1), (HX + 0.02, GY0, GZ0), (HX + 0.02, GY1, GZ0), (HX + 0.02, GY1, GZ1)],
          SEAM, normal=(1, 0, 0))
NZ, NY = 9, 11
for i in range(NZ):
    for j in range(NY):
        z0 = GZ0 + 0.12 + (GZ1 - GZ0 - 0.12) * i / NZ
        y0 = GY0 + 0.12 + (GY1 - GY0 - 0.12) * j / NY
        z1 = z0 + (GZ1 - GZ0 - 0.12) / NZ - 0.14
        y1 = y0 + (GY1 - GY0 - 0.12) / NY - 0.14
        m.polygon([(HX + 0.05, y0, z1), (HX + 0.05, y0, z0), (HX + 0.05, y1, z0), (HX + 0.05, y1, z1)],
                  BLACK, normal=(1, 0, 0))

# ---------------------------------------------------------------- back: sockets
for x0, x1, y0, y1 in ((-5.6, -3.4, 1.8, 2.8), (-2.4, 0.6, 1.8, 2.8), (3.4, 5.4, 1.7, 3.1)):
    m.polygon([(x1, y0, -HZ - 0.02), (x0, y0, -HZ - 0.02), (x0, y1, -HZ - 0.02), (x1, y1, -HZ - 0.02)],
              BLACK, normal=(0, 0, -1))

# ---------------------------------------------------------------- the handle
# a U-shaped loop in plan (arms into the back, grip bar behind), tilted up about its root
HO, HI = 6.3, 4.9           # outer / inner half width
ZR, ZO, ZI = -HZ + 0.6, -HZ - 2.8, -HZ - 1.6
u = [(HO, ZR)] + h.arc(HO - 2.2, ZO + 2.2, 2.2, 0, -90, 5) + h.arc(-HO + 2.2, ZO + 2.2, 2.2, -90, -180, 5) + \
    [(-HO, ZR), (-HI, ZR)] + h.arc(-HI + 1.0, ZI + 1.0, 1.0, 180, 270, 3) + h.arc(HI - 1.0, ZI + 1.0, 1.0, 270, 360, 3) + \
    [(HI, ZR)]
ids = m.prism(u, H - 1.9, H - 0.6, HANDLE)
m.transform(ids, m.rot_x(9, cy=H - 1.2, cz=-HZ))
