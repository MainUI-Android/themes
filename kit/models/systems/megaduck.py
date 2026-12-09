# SPDX-License-Identifier: GPL-3.0-or-later
"""Welback Mega Duck WG-108 (Cougar Boy), white: low-poly.

Real size about 9.6 x 14.2 x 2.8 cm, a Game Boy sized brick. Stands upright, screen
facing +Z. Layout measured from the owner's photo of two units lying on a table. What
makes it read as a Mega Duck rather than a Game Boy:
  * the off-white body, a little narrower round the screen than round the controls,
    with soft top corners and two equal big bottom corners
  * the wide black screen surround filling the top half, its lower corners rounder,
    with the olive LCD in it
  * the big teal diamond D-pad with its cross, and the two teal round buttons side by
    side on the right, the right one a little higher
  * the two dark Select / Start bars under them and the slanted speaker slots in the
    lower right corner; the cartridge slot along the top
"""
from model import Mat, Model  # noqa: E402
from models import module  # noqa: E402

h = module('_handheld_misc')

SUBJECT = "Welback Mega Duck WG-108 / Cougar Boy, white"
REFS = ["owner-supplied photo: two Mega Duck / Cougar Boy units with cartridges, on a table"]
VIEW = (24, 16)
FLAT = (0, 0)

BODY = Mat('shell', (214, 220, 218))       # off-white plastic
SEAM = Mat('trim', (170, 176, 176))        # seams and grooves
BEZEL = Mat('trim', (36, 42, 44))          # black screen surround
LCD = Mat('screen', (92, 108, 36))         # olive LCD
TEAL = Mat('button', (52, 142, 138))       # D-pad and A / B
GROOVE = Mat('trim', (30, 96, 94))         # the cross on the D-pad
BAR = Mat('button', (52, 58, 62))          # Select / Start
SLOT = Mat('hole', (120, 126, 128))        # speaker slots
DARK = Mat('hole', (34, 34, 38))           # cartridge slot, ports

W_TOP, W_LOW, H = 4.55, 4.8, 14.2
ZF, ZB = 1.4, -1.4

m = Model('megaduck')


def half_width(y):
    """The body's half width at height y: narrower round the screen."""
    if y >= 8.5:
        return W_TOP
    if y <= 6.5:
        return W_LOW
    t = (8.5 - y) / 2.0
    t = t * t * (3 - 2 * t)
    return W_TOP + (W_LOW - W_TOP) * t


def body_outline():
    rt, rb = 1.1, 1.7
    pts = []
    # right side, bottom to top
    for y in (rb, 3.0, 5.0, 6.5, 7.0, 7.5, 8.0, 8.5, 10.5, 12.5, H - rt):
        pts.append((half_width(y), y))
    pts += h.arc(W_TOP - rt, H - rt, rt, 0, 90, 4)[1:]
    pts += h.arc(-W_TOP + rt, H - rt, rt, 90, 180, 4)[:-1]
    for y in (H - rt, 12.5, 10.5, 8.5, 8.0, 7.5, 7.0, 6.5, 5.0, 3.0, rb):
        pts.append((-half_width(y), y))
    pts += h.arc(-W_LOW + rb, rb, rb, 180, 270, 6)[1:]
    pts += h.arc(W_LOW - rb, rb, rb, 270, 360, 6)[1:-1]
    return pts


OUT = body_outline()
FACE = h.slab(m, OUT, ZB, ZF, BODY, bevel=0.3, back_bevel=0.3)

# ---------------------------------------------------------------- front
m.decal_xy(h.rrect(-3.78, 7.55, 3.78, 13.2, 0.45, 0.45, 0.95, 0.95), ZF, BEZEL, lift=0.03)
m.decal_xy(h.rect(-2.6, 8.15, 2.6, 12.65), ZF, LCD, lift=0.06)

# D-pad: a diamond with a cross in it
DX, DY = -2.62, 4.95
diamond = h.ngon(DX, DY, 1.58, 4, 90)
h.button(m, diamond, ZF, 0.28, TEAL)
zt = ZF + 0.28
m.decal_xy(h.rect(DX - 0.06, DY - 1.12, DX + 0.06, DY + 1.12), zt, GROOVE, lift=0.02)
m.decal_xy(h.rect(DX - 1.12, DY - 0.06, DX + 1.12, DY + 0.06), zt, GROOVE, lift=0.02)

# B and A, the right one a little higher
for bx, by in ((1.3, 5.6), (3.4, 5.85)):
    m.decal_xy(h.ngon(bx, by, 0.76, 16), ZF, SEAM, lift=0.02)
    h.dome(m, bx, by, 0.64, ZF, 0.3, TEAL)

# Select / Start bars
for px in (1.35, 3.35):
    h.button(m, h.pill(px, 3.55, 0.82, 0.13, 6), ZF, 0.1, BAR)

# speaker slots in the lower right corner
for i in range(5):
    cx, cy = 1.7 + 0.42 * i, 1.35 + 0.22 * i
    m.decal_xy(h.pill(cx, cy, 0.42, 0.06, 62, 1), ZF, SLOT, lift=0.03)

# ---------------------------------------------------------------- top, sides, back
# cartridge slot along the top
h.top_decal(m, [(-3.1, -0.2), (3.1, -0.2), (3.1, -1.05), (-3.1, -1.05)], H, DARK)
h.top_decal(m, [(-4.0, 1.0), (4.0, 1.0), (4.0, 0.95), (-4.0, 0.95)], H, SEAM)
# volume wheel (right), contrast wheel and link port (left), phones jack (bottom)
m.cylinder_x(-0.1, 9.6, 0.5, W_TOP, W_TOP + 0.12, BAR, segments=10, left=False)
m.cylinder_x(-0.1, 11.0, 0.5, -W_TOP - 0.12, -W_TOP, BAR, segments=10, right=False)
h.side_decal(m, h.rect(-0.45, 2.6, 0.45, 3.8), -W_LOW, DARK)
m.polygon([(1.2 + 0.2 * x, -0.02, 0.2 * z) for x, z in reversed(h.ngon(0, 0, 1.0, 8))], DARK, normal=(0, -1, 0))
# back: battery cover and screws
h.back_decal(m, h.rrect(-3.2, 0.9, 3.2, 6.4, 0.3), ZB, SEAM)
h.back_decal(m, h.rrect(-3.12, 0.98, 3.12, 6.32, 0.25), ZB - 0.02, BODY)
for sx in (-3.8, 3.8):
    for sy in (8.2, 13.2):
        h.back_decal(m, h.ngon(sx, sy, 0.17, 6), ZB, DARK)
