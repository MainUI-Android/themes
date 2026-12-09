# SPDX-License-Identifier: GPL-3.0-or-later
"""Nintendo Switch OLED model (HEG-001) in handheld mode, the neon blue Joy-Con on the left
and the neon red one on the right: low-poly.

Real size 24.2 x 10.2 x 1.39 cm with the Joy-Con attached: the console 17.7 cm of it, each
Joy-Con 3.25. Stands upright, the screen facing +Z. What makes it read as the Switch:
  * a wide, thin slab in three parts: the black console in the middle, a Joy-Con at each
    end in its own colour, neon blue left and neon red right, their outer corners rounded
    in big curves (the console's own corners nearly square), a dark rail between them
  * the black glass front nearly filled by the 7" 16:9 screen, a thin even bezel round it
  * left Joy-Con: minus at the top inner corner, the stick high up, the four direction
    buttons in a diamond under it, the square capture button low on the inner side
  * right Joy-Con: plus at the top inner corner, the A B X Y diamond high up, the stick
    under it, the round HOME button low on the inner side
  * the sticks: dark round caps standing out from the face
  * on the top edge: POWER and the volume keys at the left, the vent, the game card slot
    at the right
"""
from model import Mat, Model  # noqa: E402
from models import module  # noqa: E402

h = module('_nintendo_modern')

SUBJECT = "Nintendo Switch OLED model (HEG-001), handheld, neon blue / neon red Joy-Con"
REFS = ["owner photo: Switch OLED in handheld mode with neon blue / neon red Joy-Con, straight "
        "front (refs/switch/2.png)",
        "owner photo: Switch in its dock, the Joy-Con on the grip, studio shot on white "
        "(refs/switch/3.jpg, for the Joy-Con's colours and keys)",
        "owner photo: Switch docked with the Joy-Con beside it (refs/switch/1.png, tiny)"]
VIEW = (16, 10)
FLAT = (0, 0)
FOV = 20

BLUE = Mat('shell', (20, 186, 224))      # neon blue Joy-Con
RED = Mat('shell2', (246, 72, 60))       # neon red Joy-Con
CASE = Mat('trim', (50, 52, 58))         # the console's edges
RAIL = Mat('hole', (16, 16, 18))         # the gap of the rails between console and Joy-Con
GLASS = Mat('trim', (20, 20, 24))        # the black glass front
SCREEN = Mat('screen', (40, 54, 74))     # the display
KEY = Mat('button', (36, 36, 40))        # buttons
STICK = Mat('button', (60, 62, 68))      # stick caps
RIM = Mat('hole', (14, 14, 16))          # the well round each stick, the vent, the slot

HW, HJ = 8.85, 12.1         # half width of the console, of the whole
H = 10.2
ZB, ZF = -0.695, 0.695
RJ = 1.85                   # the Joy-Con's outer corner radius

m = Model('switch')

# ---------------------------------------------------------------- console
h.slab(m, lambda i: h.rrect(-HW + 0.02, 0.02 + i, HW - 0.02, H - 0.02 - i, 0.3, 2), ZB, ZF, CASE,
       back_bevel=0.12, front_bevel=0.1, steps=1, front=GLASS)
sw, sh = 15.5 / 2, 8.72 / 2               # 7" 16:9
SY = 5.12
m.decal_xy(h.rect(-sw, SY - sh, sw, SY + sh), ZF, SCREEN)
# the top edge: POWER, volume - and +, the vent, the game card slot
for x0, x1 in ((-7.1, -6.5), (-5.9, -5.15), (-5.0, -4.25)):
    m.box(x0, H - 0.04, -0.3, x1, H + 0.08, 0.12, KEY, faces={'bottom': None})
m.decal_xz(h.rect(-2.8, -0.35, 2.8, 0.05), H - 0.02, RIM)
m.decal_xz(h.rect(3.6, -0.45, 6.4, 0.25), H - 0.02, RIM)
m.decal_xz(h.rect(3.75, -0.32, 6.25, 0.12), H - 0.02, CASE, lift=0.04)


# ---------------------------------------------------------------- Joy-Con
def joycon(sx, col):
    """One Joy-Con, sx = -1 left, 1 right: big rounded outer corners, bevelled edges."""
    xi, xo = sx * (HW + 0.06), sx * HJ
    x0, x1 = min(xi, xo), max(xi, xo)

    def plan(i):
        rad = (RJ - i, 0.15, 0.15, RJ - i) if sx > 0 else (0.15, RJ - i, RJ - i, 0.15)
        seg = (6, 1, 1, 6) if sx > 0 else (1, 6, 6, 1)
        return h.rrect(x0 + (i if sx < 0 else 0), i, x1 - (i if sx > 0 else 0), H - i, rad, seg)
    h.slab(m, plan, ZB, ZF, col, back_bevel=0.35, front_bevel=0.28, steps=2)
    # the rail's dark gap
    xa, xb = sorted((sx * (HW - 0.02), sx * (HW + 0.08)))
    m.box(xa, 0.05, ZB + 0.15, xb, H - 0.05, ZF - 0.02, RAIL)


joycon(-1, BLUE)
joycon(1, RED)


def stick(cx, cy):
    m.decal_xy(h.circle(cx, cy, 0.92, 20), ZF, RIM)
    m.cylinder_z(cx, cy, 0.42, ZF, ZF + 0.5, KEY, segments=12, back=False)
    h.dome(m, cx, cy, 0.8, ZF + 0.5, 0.3, STICK, segments=20, rings=2)


def diamond(cx, cy, d=0.8, r=0.37):
    for dx, dy in ((0, d), (d, 0), (0, -d), (-d, 0)):
        h.button(m, cx + dx, cy + dy, r, ZF, 0.14, KEY, segments=12)


JX = HJ - 1.72              # the Joy-Con's button column (|x|), measured from the outer edge
YA, YB, YC = H - 2.6, H - 5.45, H - 7.45
# left: minus, stick, direction buttons, capture
h.key(m, h.rect(-HW - 0.5 - 0.29, H - 1.04, -HW - 0.5 + 0.27, H - 0.9), ZF, 0.08, KEY)
stick(-JX, YA)
diamond(-JX, YB)
h.key(m, h.rrect(-HJ + 2.12, YC - 0.29, -HJ + 2.68, YC + 0.27, 0.06, 1), ZF, 0.1, KEY)
# right: plus, A B X Y, stick, HOME
h.key(m, h.rect(HW + 0.25, H - 1.04, HW + 0.75, H - 0.9), ZF, 0.08, KEY)
h.key(m, h.rect(HW + 0.43, H - 1.22, HW + 0.57, H - 0.72), ZF, 0.08, KEY)
diamond(JX, YA)
stick(JX, YB)
h.button(m, HW + 1.0, YC, 0.33, ZF, 0.1, KEY, segments=14)
h.decal(m, h.circle(HW + 1.0, YC, 0.4, 14), ZF, RIM, lift=0.01)
