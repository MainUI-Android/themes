# SPDX-License-Identifier: GPL-3.0-or-later
"""Nintendo 64 (NUS-001), charcoal, with a grey Game Pak in the slot: low-poly.

Real size 26.0 x 7.3 x 19.0 cm (W x H x D, the cartridge hump included). Built from a
studio photo from the front right. What makes it read as the N64:
  * a wide, low charcoal body whose top slopes gently down to the front and rolls over
    into a front face that curves back in the middle, between two round bumper lobes
    that stick out at the front corners below the top
  * the cartridge hump at the back of the top, the grey Game Pak standing in it, a dark
    vent grille on the hump's front slope in front of the Pak
  * on the top in front of the hump: the memory expansion lid in the middle, the POWER
    slider in its oval recess on the left and RESET on the right
  * on the front: the black badge in the middle (no logo), two grey round controller
    ports either side of it, the power light below it
  * vent slits along both sides
"""
import math

from model import Mat, Model  # noqa: E402
from models import module  # noqa: E402

h = module('_nintendo_home')

SUBJECT = "Nintendo 64 (NUS-001), charcoal, with a grey Game Pak inserted"
REFS = ["user photo: Nintendo 64 with controller (console-generations chart, front right)",
        "user photo: Nintendo 64 with controller (lineup, tiny)"]
VIEW = (34, 30)
FLAT = (0, 40)
FOV = 24

BODY = Mat('shell', (76, 75, 78))        # charcoal plastic
SEAM = Mat('trim', (44, 43, 46))         # seams, recesses
BADGE = Mat('trim', (30, 30, 33))        # the front badge (no logo)
BLACK = Mat('hole', (16, 16, 18))        # grille, slot, port insides, sockets
RIB = Mat('trim', (58, 57, 60))          # the grille's ribs
SLIDER = Mat('button', (92, 91, 95))     # POWER / RESET sliders
PORT = Mat('trim', (146, 144, 148))      # grey controller port rims
RED = Mat('light', (206, 36, 32))        # power light
CART = Mat('shell2', (146, 146, 150))    # the grey Game Pak
CART_DK = Mat('trim', (122, 122, 127))   # its recessed front panel and grips

HX, ZB = 13.0, -9.5
# the lower body with the bumper lobes: front at ZF, middle pulled back by SAG_A
ZF, RF_A, SAG_A = 9.5, 3.2, 1.3
YL = 3.3                    # top of the lobes
# the upper body: corners rounded far back, middle flush with the lower body's
HXB, ZFB, RF_B, SAG_B = 12.9, 9.05, 6.0, 0.8
YB0, YT, RT = 2.6, 6.6, 1.7   # its walls start at YB0, top at YT (at the back), top edge radius
DROP = 0.9                  # the top falls this much from the back to the front
TILT = math.degrees(math.atan2(DROP, ZF - ZB))
YH = 7.7                    # top of the cartridge hump

m = Model('n64')


def front_z(x):
    """z of the front face at x (the lobes left out)."""
    return max(h.sag_z(x, HXB, ZFB, RF_B, SAG_B), h.sag_z(x, HX, ZF, RF_A, SAG_A))


def top_y(z):
    """Height of the flat top at z (it slopes down to the front)."""
    return YB0 + (YT - YB0) / math.cos(math.radians(TILT)) - (z - ZB) * DROP / (ZF - ZB)


# ---------------------------------------------------------------- lower body with the lobes
A = lambda i: h.sag_plan(HX, ZB, ZF, RF_A, 1.5, SAG_A, i, seg=(5, 2), nf=4)  # noqa: E731
h.loft(m, [h.ring_xz(A(0.35), 0.0), h.ring_xz(A(0.0), 0.35), h.ring_xz(A(0.0), YL - 0.35),
           h.ring_xz(A(0.12), YL - 0.08), h.ring_xz(A(0.4), YL)], BODY, cap0=SEAM)

# ---------------------------------------------------------------- upper body
B = lambda i: h.sag_plan(HXB, ZB, ZFB, RF_B, 1.5, SAG_B, i, seg=(5, 2), nf=4)  # noqa: E731
rings = [h.ring_xz(B(0.0), YB0), h.ring_xz(B(0.0), YT - RT)]
for k in range(1, 4):
    a = math.radians(90.0 * k / 3)
    rings.append(h.ring_xz(B(RT * (1 - math.cos(a))), YT - RT + RT * math.sin(a)))
ids = h.loft(m, rings, BODY, cap0=False)
m.transform(ids, m.rot_x(TILT, cy=YB0, cz=ZB))     # a rotation keeps every face flat


def on_top(pts, color, lift=0.03):
    """A flat decal on the sloping top: pts are (x, z)."""
    return m.polygon([(x, top_y(z) + lift, z) for x, z in pts], color, normal=(0.0, ZF - ZB, DROP))


# ---------------------------------------------------------------- cartridge hump and grille
HW, HZB, HZF, HZT = 7.2, ZB + 0.15, 0.2, -1.5   # half width, back, front foot, front of its top


def hump(side, y):
    zf = HZF + (HZT - HZF) * (y - 5.0) / (YH - 5.0) if y > 5.0 else HZF
    return h.rrect(-HW + side, HZB + side, HW - side, zf, (0.9, 0.9, 0.3, 0.3), (2, 2, 1, 1))


ring_y = [(0.0, 5.0), (0.0, 6.4), (0.12, YH - 0.12), (0.35, YH)]
h.loft(m, [h.ring_xz(hump(s, y), y) for s, y in ring_y], BODY, cap0=False)
# the grille: a black panel on the front slope with ribs running up it
GX = 6.3
yg0, zg0 = 6.55, HZF + (HZT - HZF) * (5.95 - 5.0) / (YH - 5.0)
yg1, zg1 = YH - 0.12, HZT + 0.12 * 0.3
nrm = (0.0, zg0 - zg1, yg1 - yg0)
nl = math.sqrt(nrm[1] ** 2 + nrm[2] ** 2)
ox, oy = 0.0, 0.03 * nrm[1] / nl
oz = 0.03 * nrm[2] / nl
m.polygon([(-GX, yg0 + oy, zg0 + oz), (GX, yg0 + oy, zg0 + oz), (GX, yg1 + oy, zg1 + oz), (-GX, yg1 + oy, zg1 + oz)],
          BLACK, normal=nrm)
for k in range(17):
    x = -GX + 0.45 + (2 * GX - 0.9) * k / 16
    m.polygon([(x - 0.09, yg0 + 2 * oy, zg0 + 2 * oz), (x + 0.09, yg0 + 2 * oy, zg0 + 2 * oz),
               (x + 0.09, yg1 + 2 * oy, zg1 + 2 * oz), (x - 0.09, yg1 + 2 * oy, zg1 + 2 * oz)], RIB, normal=nrm)
# the slot behind the grille (seen round the Pak)
m.decal_xz([(-6.1, -4.0), (6.1, -4.0), (6.1, -1.5), (-6.1, -1.5)], YH, BLACK)

# ---------------------------------------------------------------- on the top
# memory expansion lid: a trapezoid with a seam round it and the catch at the back
lid = [(-3.9, 6.5), (3.9, 6.5), (3.5, 2.4), (-3.5, 2.4)]
lid_i = [(-3.72, 6.32), (3.72, 6.32), (3.33, 2.58), (-3.33, 2.58)]
for q in h.strip(lid, lid_i):
    on_top(q, SEAM)
on_top([(0.4, 2.58), (1.5, 2.58), (1.5, 3.15), (0.4, 3.15)], SEAM)
# POWER (left) and RESET (right): sliders in oval recesses
for sx in (-1, 1):
    cx, cz = sx * 7.5, 4.4
    on_top([(cx + 1.15 * math.cos(a), cz + 1.55 * math.sin(a))
            for a in [2 * math.pi * k / 16 for k in range(16)]], SEAM)
    sl = h.rrect(-0.6, -0.95, 0.6, 0.95, 0.55, 2)
    y0 = top_y(cz)
    ids = m.prism(sl, y0 - 0.2, y0 + 0.35, SLIDER, bottom=False)
    m.transform(ids, m.move(cx, 0, cz - 0.25 * sx + 0.25))

# ---------------------------------------------------------------- front
def on_front(pts, color, lift=0.03):
    """A decal on the curved front, following it: pts are (x, y)."""
    return m.polygon([(x, y, front_z(x) + lift) for x, y in pts], color, normal=(0.0, 0.0, 1.0))


on_front(h.rrect(-2.4, 1.9, 2.4, 4.6, 0.4, 2), BADGE, lift=0.15)
for cx in (-6.5, -3.75, 3.75, 6.5):
    on_front(h.circle(cx, 1.75, 1.05, 16), PORT)
    on_front(h.rrect(cx - 0.55, 1.45, cx + 0.55, 2.1, (0.3, 0.3, 0.08, 0.08), (2, 2, 1, 1)), BLACK, lift=0.06)
on_front(h.rrect(-0.45, 1.0, 0.45, 1.2, 0.1, 1), RED)

# ---------------------------------------------------------------- sides: vent slits
for sx in (-1, 1):
    x = sx * (HXB + 0.02)
    for k in range(14):
        z = -8.4 + 0.55 * k
        pts = [(x, 3.3, z), (x, 3.3, z + 0.22), (x, 4.6, z + 0.22), (x, 4.6, z)]
        m.polygon(pts, BLACK, normal=(sx, 0, 0))

# ---------------------------------------------------------------- back: sockets
for x0, x1, y0, y1 in ((3.4, 6.6, 1.4, 2.4), (-6.6, -4.6, 1.2, 2.6), (-1.2, 1.2, 1.3, 2.3)):
    m.polygon([(x1, y0, ZB - 0.02), (x0, y0, ZB - 0.02), (x0, y1, ZB - 0.02), (x1, y1, ZB - 0.02)],
              BLACK, normal=(0, 0, -1))

# ---------------------------------------------------------------- the Game Pak
CW, CTOP, CZ0, CZ1 = 5.8, YH + 4.6, -3.7, -1.8


def pak(top):
    return h.rrect(-CW, YH - 1.0, CW, top, (1.1, 1.1, 0.05, 0.05), (3, 3, 1, 1))


with m.part('cart'):
    h.loft(m, [h.ring_xy(pak(CTOP), CZ0), h.ring_xy(pak(CTOP), CZ1 - 0.75), h.ring_xy(pak(CTOP - 0.8), CZ1)], CART)
    m.decal_xy(h.rrect(-4.3, YH + 0.25, 4.3, CTOP - 1.25, (0.5, 0.5, 0.1, 0.1), 2), CZ1, CART_DK)
    for k in range(5):                                    # grip ridges on the back
        gy = CTOP - 1.1 - 0.45 * k
        m.polygon([(4.6, gy, CZ0 - 0.02), (-4.6, gy, CZ0 - 0.02), (-4.6, gy + 0.2, CZ0 - 0.02),
                   (4.6, gy + 0.2, CZ0 - 0.02)], CART_DK, normal=(0, 0, -1))
