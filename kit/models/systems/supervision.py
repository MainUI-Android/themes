# SPDX-License-Identifier: GPL-3.0-or-later
"""Watara Supervision (the original model with the hinged screen), grey: low-poly.

Real size about 10.4 x 17.1 x 3.2 cm with the screen opened out. Stands upright, the
screen facing +Z and tilted back a little on its hinge. Layout measured from the
owner's photo of one unit lying open on a table. What makes it read as a Supervision:
  * two parts: a wide grey screen unit on top and a narrower grey hand grip below,
    joined by a black hinge barrel
  * the black glass frame filling the screen unit, with the big square pale LCD in it
  * the grip's straight top and U-shaped bottom, the black diamond D-pad on the left
    and the two teal round buttons climbing to the right, two black Select / Start
    slots above them
"""
from model import Mat, Model  # noqa: E402
from models import module  # noqa: E402

h = module('_handheld_misc')

SUBJECT = "Watara Supervision (hinged-screen model), grey"
REFS = ["owner-supplied photo: Watara Supervision with the hinged screen, open on a table"]
VIEW = (24, 16)
FLAT = (0, 0)

BODY = Mat('shell', (140, 144, 152))       # mid grey plastic
FRAME = Mat('shell2', (132, 136, 146))     # the screen unit, a shade darker
GLASS = Mat('trim', (18, 22, 24))          # black frame round the LCD
LCD = Mat('screen', (168, 182, 150))       # pale grey-green LCD
HINGE = Mat('trim', (26, 28, 30))          # black hinge barrel
DPAD = Mat('button', (30, 34, 38))         # black diamond D-pad
MARK = Mat('trim', (96, 100, 106))         # the cross printed on it
TEAL = Mat('button', (76, 170, 166))       # A / B
SLOT = Mat('hole', (24, 26, 28))           # Select / Start slots, cartridge slot
SEAM = Mat('trim', (112, 116, 124))

ZF, ZB = 1.6, -1.6              # grip
HY = 7.65                        # top of the grip
AX_Y, AX_Z = 8.3, 0.0            # hinge axis
TILT = -14                       # screen unit tilted back

m = Model('supervision')

# ---------------------------------------------------------------- grip
grip = h.rrect(-4.75, 0, 4.75, HY, 0.45, 0.45, 2.5, 2.5, seg=4)
h.slab(m, grip, ZB, ZF, BODY, bevel=0.3, back_bevel=0.3)

DX, DY = -2.2, 4.72
h.button(m, h.ngon(DX, DY, 1.5, 4, 90), ZF, 0.25, DPAD)
zt = ZF + 0.25
m.decal_xy(h.rect(DX - 0.05, DY - 1.0, DX + 0.05, DY + 1.0), zt, MARK, lift=0.02)
m.decal_xy(h.rect(DX - 1.0, DY - 0.05, DX + 1.0, DY + 0.05), zt, MARK, lift=0.02)

for bx, by in ((0.95, 4.08), (2.82, 5.12)):
    m.decal_xy(h.ngon(bx, by, 0.74, 16), ZF, SEAM, lift=0.02)
    h.dome(m, bx, by, 0.62, ZF, 0.32, TEAL)

for sx in (0.1, 1.95):
    m.decal_xy(h.rrect(sx - 0.5, 6.66, sx + 0.5, 6.9, 0.1), ZF, SLOT, lift=0.03)

# cartridge slot on the grip's top, behind the hinge; phones jack and link port
h.top_decal(m, h.rect(-3.0, -1.35, 3.0, -0.9), HY, SLOT)
h.side_decal(m, h.rect(-0.4, 3.0, 0.4, 3.9), 4.75, SLOT)
h.side_decal(m, h.ngon(0.0, 5.3, 0.22, 8), -4.75, SLOT)
# back: battery cover
h.back_decal(m, h.rrect(-3.4, 0.9, 3.4, 6.2, 0.6), ZB, SEAM)
h.back_decal(m, h.rrect(-3.3, 1.0, 3.3, 6.1, 0.5), ZB - 0.02, BODY)

# ---------------------------------------------------------------- hinge
m.cylinder_x(AX_Z, AX_Y, 0.66, -3.95, 3.95, HINGE, segments=16)

# ---------------------------------------------------------------- screen unit (built flat, then tilted)
first = len(m.tris)
SZF, SZB = 0.75, -0.75
unit = h.rrect(-5.2, 8.94, 5.2, 17.13, 0.7, 0.7, 0.9, 0.9, seg=4)
h.slab(m, unit, SZB, SZF, FRAME, bevel=0.3, back_bevel=0.25)
m.decal_xy(h.rrect(-4.55, 9.7, 4.55, 16.55, 0.3), SZF, GLASS, lift=0.03)
m.decal_xy(h.rect(-2.8, 10.42, 2.8, 15.88), SZF, LCD, lift=0.06)
h.back_decal(m, h.rrect(-4.2, 9.8, 4.2, 16.3, 0.5), SZB, SEAM)
h.back_decal(m, h.rrect(-4.1, 9.9, 4.1, 16.2, 0.45), SZB - 0.02, FRAME)
m.transform(range(first, len(m.tris)), Model.rot_x(TILT, AX_Y, AX_Z))
