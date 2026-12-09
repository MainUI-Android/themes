# SPDX-License-Identifier: GPL-3.0-or-later
"""Low-poly Nintendo Game Boy Color (CGB-001), Dandelion yellow.

Real size 7.8 wide x 13.35 tall x 2.74 deep (cm), standing upright, screen facing +Z,
origin at the bottom centre. What makes it read as a Game Boy Color, not the original:
  * smaller and narrower than the DMG, all one colour (yellow here), a flat top with
    small corners and two equally rounded bottom corners (no single big corner)
  * the big black lens over the top half (6.7 wide, 0.6 below the top, down to 6.9
    above the bottom), the screen in its upper part, the power lamp left of the screen
  * a black D-pad straight on the shell at the left; black B and A on a gentle rise at
    the right, no wells around them; two small grey Start / Select bars low in the
    middle; a round grid of speaker holes in the bottom-right corner
  * the front face turning back along the bottom edge
  * back: the cartridge bay at the top, open to the back over its top 2.7 cm, the
    raised plate with the AA battery cover and the model sticker below it
"""
import math

from model import Mat, Model  # noqa: E402
from models import module  # noqa: E402

g = module('_gameboy')

SUBJECT = "Nintendo Game Boy Color (CGB-001, 1998), Dandelion yellow"
REFS = ["owner-supplied photo: Game Boy Color Dandelion, straight front",
        "owner-supplied photo: Game Boy Color Atomic Purple, front"]
VIEW = (24, 14)
FLAT = (0, 0)

BODY = Mat('shell', (250, 228, 52))       # Dandelion yellow
BODY_MID = Mat('shell2', (214, 190, 30))  # battery cover
BODY_DARK = Mat('trim', (170, 148, 20))   # battery cover catch
LENS = Mat('trim', (40, 38, 46))          # black screen lens
SCREEN = Mat('screen', (190, 196, 172))   # unlit LCD
BUTTON = Mat('button', (52, 54, 50))      # D-pad, A, B, power switch
BAR = Mat('button', (118, 116, 100))      # Start / Select
LED = Mat('light', (214, 40, 54))         # power lamp
CAVITY = Mat('hole', (24, 22, 18))        # inside the cartridge bay, ports, speaker holes
STICKER = Mat('label', (176, 178, 184))   # silver model sticker on the back

W2 = 3.9         # half width
H = 13.35        # height
RT = 0.35        # top corner radius
RB = 1.35        # bottom corner radius
ZF = 1.37        # front face
ZM = 0.01        # cartridge bay floor (back of the front half)
ZB = -0.96       # main back face
ZP = -1.37       # raised back plate
ROLL_Y, ROLL = 1.45, 0.32   # the front turns back below ROLL_Y, by ROLL at the bottom

SX = 2.98        # cartridge bay half width
SLOT_BOTTOM = 8.25
PLATE_TOP = 10.6
PLATE_IN = 0.35


def outline(d=0.0):
    """Front silhouette inset by d, counter-clockwise from +Z, from the top-right corner."""
    w, top = W2 - d, H - d
    rt, rb = RT, RB - d
    pts = g.arc(w - rt, top - rt, rt, 0, 90, 3)
    pts += g.arc(-w + rt, top - rt, rt, 90, 180, 3)
    pts += g.arc(-w + rb, d + rb, rb, 180, 270, 6)
    pts += g.arc(w - rb, d + rb, rb, 270, 360, 6)
    return pts


def side_quad(m, a, b, z0, z1, color):
    m.quad((a[0], a[1], z1), (a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z1), color)


def build():
    m = Model('gbc')
    out0 = outline()

    # ---- front half (ZM .. ZF), the front rolling back at the bottom
    g.rolled_front(m, out0, ZF, ZM, ROLL_Y, ROLL, BODY)
    m.polygon([(x, y, ZM) for x, y in out0], CAVITY, normal=(0, 0, -1))

    # ---- back half (ZB .. ZM) with the cartridge bay cut out of the top.
    # out0: top-right corner 0..3, top-left 4..7, bottom-left 8..14, bottom-right 15..21
    back = out0[:4] + [(SX, H), (SX, SLOT_BOTTOM), (-SX, SLOT_BOTTOM), (-SX, H)] + out0[4:]
    m.polygon([(x, y, ZB) for x, y in back], BODY, normal=(0, 0, -1))
    nb = len(back)
    for i in range(nb):
        a, b = back[i], back[(i + 1) % nb]
        if i == 4:
            side_quad(m, a, (SX, PLATE_TOP), ZB, ZM, BODY)
            side_quad(m, (SX, PLATE_TOP), b, ZB, ZM, CAVITY)
        elif i == 5:
            side_quad(m, a, b, ZB, ZM, CAVITY)
        elif i == 6:
            side_quad(m, a, (-SX, PLATE_TOP), ZB, ZM, CAVITY)
            side_quad(m, (-SX, PLATE_TOP), b, ZB, ZM, BODY)
        else:
            side_quad(m, a, b, ZB, ZM, BODY)

    # ---- raised back plate (ZP .. ZB) over the lower bay and the batteries
    ins = outline(PLATE_IN)
    plate = ins[8:] + [(W2 - PLATE_IN, PLATE_TOP), (-(W2 - PLATE_IN), PLATE_TOP)]
    m.polygon([(x, y, ZP) for x, y in plate], BODY, normal=(0, 0, -1))
    for i in range(len(plate)):
        side_quad(m, plate[i], plate[(i + 1) % len(plate)], ZP, ZB, BODY)
    m.polygon([(-SX, SLOT_BOTTOM, ZB), (SX, SLOT_BOTTOM, ZB), (SX, PLATE_TOP, ZB), (-SX, PLATE_TOP, ZB)],
              CAVITY, normal=(0, 0, 1))
    bat = Model.rounded_rect(-2.85, 1.3, 2.85, 6.1, 0.35, segments=1)
    m.polygon([(x, y, ZP - 0.02) for x, y in bat], BODY_MID, normal=(0, 0, -1))
    m.polygon([(x, y, ZP - 0.04) for x, y in g.rect(-0.5, 1.45, 0.5, 1.85)], BODY_DARK, normal=(0, 0, -1))
    m.polygon([(x, y, ZP - 0.02) for x, y in g.rect(-2.6, 6.6, 2.6, 9.5)], STICKER, normal=(0, 0, -1))

    # ---- front: lens, screen, power lamp
    m.decal_xy(Model.rounded_rect(-3.35, 6.9, 3.35, 12.85, 0.35, segments=2), ZF, LENS, lift=0.02)
    m.decal_xy(g.rect(-2.1, 8.25, 2.1, 12.0), ZF, SCREEN, lift=0.04)
    m.decal_xy(g.circle(-2.88, 10.65, 0.1, 6), ZF, LED, lift=0.04)

    # ---- D-pad, B, A straight on the shell
    a, b = 0.3, 0.92
    cross = [(a, -b), (a, -a), (b, -a), (b, a), (a, a), (a, b),
             (-a, b), (-a, a), (-b, a), (-b, -a), (-a, -a), (-a, -b)]
    m.extrude_xy([(x - 1.84, y + 4.73) for x, y in cross], ZF - 0.01, ZF + 0.26, BUTTON, back=False)
    for cx, cy in ((1.35, 4.51), (2.81, 4.97)):
        m.cylinder_z(cx, cy, 0.46, ZF - 0.01, ZF + 0.24, BUTTON, segments=14, back=False)

    # ---- Select / Start: two small grey bars
    for cx in (-0.35, 0.81):
        m.extrude_xy(g.pill(cx, 2.24, 0.78, 0.28, seg=2), ZF - 0.01, ZF + 0.1, BAR, back=False)

    # ---- speaker: a round grid of holes in the bottom-right corner
    for hx, hy in g.hex_holes(2.41, 1.86, 0.74, 0.33):
        m.decal_xy(g.circle(hx, hy, 0.07, 5), ZF, CAVITY, lift=0.03)

    # ---- top: power switch (left), infrared window
    m.box(-3.2, H, 0.25, -2.55, H + 0.14, 0.85, BUTTON, faces={'bottom': None})
    m.decal_xz([(-2.0, 0.2), (-0.8, 0.2), (-0.8, 0.95), (-2.0, 0.95)], H, CAVITY, lift=0.02)

    # ---- left side: power jack and volume wheel; right side: link port
    def side_decal(x, nx, y0, y1, z0, z1, color):
        m.polygon([(x, y0, z0), (x, y0, z1), (x, y1, z1), (x, y1, z0)], color, normal=(nx, 0, 0))
    side_decal(-W2 - 0.02, -1, 9.0, 10.0, -0.35, 0.45, CAVITY)
    m.box(-W2 - 0.12, 7.4, -0.2, -W2, 8.6, 0.3, BUTTON, faces={'right': None})
    side_decal(W2 + 0.02, 1, 9.3, 10.7, -0.5, 0.5, CAVITY)
    # ---- bottom: headphone jack
    m.polygon([(x, -0.02, z) for x, z in g.circle(1.5, -0.1, 0.2, 6)], CAVITY, normal=(0, -1, 0))
    return m


m = build()
