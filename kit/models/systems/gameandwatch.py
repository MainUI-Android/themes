# SPDX-License-Identifier: GPL-3.0-or-later
"""Nintendo Game & Watch, Silver series single screen (Flagman FL-02, 1980): low-poly.

Real size about 9.6 x 6.5 x 1.0 cm, a thin card-like slab. Stands upright, the face to +Z.
Layout measured from the owner's straight-front photo. What makes it read as an early
Game & Watch:
  * the thin landscape slab: an orange plastic frame round a brushed silver face plate
  * the raised silver window panel in the upper middle, lit along its top edge, with the
    orange-framed grey LCD in it
  * the four round red buttons in orange rings, two on each side low down
  * the three small pale pill buttons (GAME A / GAME B / TIME) under the panel, right of
    centre
"""
from model import Mat, Model  # noqa: E402
from models import module  # noqa: E402

h = module('_nintendo_handheld')
o = module('_nintendo_odd')

SUBJECT = "Nintendo Game & Watch Silver series, single screen (Flagman FL-02, 1980)"
REFS = ["owner-supplied photo: Game & Watch Silver series (Flagman), straight front"]
VIEW = (24, 16)
FLAT = (0, 0)

FRAME = Mat('shell', (214, 124, 38))        # orange plastic case and frame
PLATE = Mat('metal', (168, 172, 177))       # brushed silver face plate
PANEL = Mat('metal', (152, 158, 164))       # the raised window panel
LIT = Mat('metal', (222, 224, 228))         # its lit top edge
SHADOW = Mat('trim', (84, 88, 96))          # its shaded bottom edge
BEZEL = Mat('accent', (198, 122, 58))       # orange print round the LCD
EDGE = Mat('trim', (40, 22, 10))            # dark line inside it
LCD = Mat('screen', (128, 138, 130))        # the grey LCD
RED = Mat('button', (158, 8, 44))           # the four red buttons
RING = Mat('accent', (196, 104, 52))        # orange rings round the buttons
PILL = Mat('button', (196, 196, 190))       # GAME A / GAME B / TIME
LOGO = Mat('trim', (150, 154, 160))         # the plain box where the logo is printed

W2, H = 4.8, 6.5
Z0, Z1 = -0.5, 0.42          # the case; the frame's lip stands to ZL
ZL = 0.5
RIM = 0.36                   # width of the orange frame on the face
PZ = ZL - 0.05               # the face plate, just behind the lip

m = Model('gameandwatch')

# case
h.slab(m, lambda i: h.rrect(-W2 + i, i, W2 - i, H - i, 0.22 - i * 0.5, 3), Z0, Z1, FRAME,
       back_bevel=0.15, front_bevel=0.04)
# frame lip round the plate
outer = [(x, y, Z1) for x, y in h.rrect(-W2 + 0.04, 0.04, W2 - 0.04, H - 0.04, 0.2, 3)]
inner = [(x, y, Z1) for x, y in h.rrect(-W2 + RIM, RIM, W2 - RIM, H - RIM, 0.02, 3)]
o.raised_ring(m, outer, inner, ZL - Z1, FRAME)
h.decal(m, h.rect(-W2 + RIM, RIM, W2 - RIM, H - RIM), PZ - 0.02, PLATE, lift=0.0)

# raised window panel: bevelled top and bottom edges
PX0, PX1, PY0, PY1 = -2.71, 2.75, 1.26, 5.94
PT = PZ + 0.08
m.polygon([(PX0, PY0 + 0.2, PT), (PX1, PY0 + 0.2, PT), (PX1, PY1 - 0.18, PT), (PX0, PY1 - 0.18, PT)], PANEL,
          normal=(0, 0, 1))
m.quad((PX0, PY1 - 0.18, PT), (PX1, PY1 - 0.18, PT), (PX1 - 0.03, PY1, PZ), (PX0 + 0.03, PY1, PZ), LIT)
m.quad((PX0 + 0.03, PY0, PZ), (PX1 - 0.03, PY0, PZ), (PX1, PY0 + 0.2, PT), (PX0, PY0 + 0.2, PT), SHADOW)
for x, s in ((PX0, -1), (PX1, 1)):
    m.polygon([(x, PY0 + 0.2, PT), (x, PY1 - 0.18, PT), (x - s * 0.03, PY1, PZ), (x - s * 0.03, PY0, PZ)], PANEL,
              normal=(s, 0, 0))

# LCD in its orange print
h.decal(m, h.rrect(-2.28, 1.92, 2.28, 5.17, 0.32, 3), PT, BEZEL, lift=0.01)
h.decal(m, h.rrect(-2.06, 2.1, 2.08, 4.99, 0.22, 3), PT, EDGE, lift=0.02)
h.decal(m, h.rrect(-1.98, 2.18, 2.0, 4.91, 0.18, 3), PT, LCD, lift=0.03)
# logo's place: a plain box top left
h.decal(m, h.rect(-4.12, 4.66, -3.0, 5.65), PZ, LOGO, lift=0.0)
h.decal(m, h.rect(-4.07, 4.71, -3.05, 5.6), PZ, PLATE, lift=0.01)

# the four red buttons in their rings
for bx in (-3.54, 3.56):
    for by in (2.18, 1.02):
        h.decal(m, h.circle(bx, by, 0.45, 20), PZ, RING, lift=0.0)
        h.button(m, bx, by, 0.35, PZ, 0.1, RED, segments=20)

# GAME A / GAME B / TIME
for bx in (0.17, 1.2, 2.22):
    h.decal(m, h.rrect(bx - 0.37, 0.65, bx + 0.37, 1.13, 0.24, 3), PZ, RING, lift=0.0)
    m.extrude_xy(h.rrect(bx - 0.29, 0.72, bx + 0.29, 1.06, 0.17, 3), PZ - 0.01, PZ + 0.07, PILL, back=False)
