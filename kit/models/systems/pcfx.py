# SPDX-License-Identifier: GPL-3.0-or-later
"""NEC PC-FX (1994), light grey upright tower.

Real size about 14.5 x 25 x 22 cm. Shape and layout follow the owner's studio
photo from the front right. What makes it read as the PC-FX: an upright light
grey box like a small PC tower, the narrow recessed column on the left of the
front (the purple badge and two lights at the top, a dotted vent panel, the
controller ports at the bottom), the stepped top with the CD lid in front
and two raised vent blocks with slots behind it, split down the middle by a
seam with the lid notch at its front, and the side panel framed by a raised
border, a grid of vent holes and rows of slots in it and vertical ribs at
the rear.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import Mat, Model  # noqa: E402
from _nec import ngon  # noqa: E402

SUBJECT = "NEC PC-FX (1994), light grey"
REFS = ["user-supplied photo: PC-FX from the front right with its pad"]
VIEW = (34, 22)
FLAT = (30, 24)

BODY = Mat('shell', (206, 206, 210))
SIDE = Mat('shell2', (192, 192, 196))
TRIM = Mat('trim', (150, 150, 156))
DOT = Mat('hole', (110, 110, 116))
HOLE = Mat('hole', (40, 40, 44))
BADGE = Mat('accent', (120, 70, 130))
BADGE2 = Mat('accent', (226, 186, 70))
LED = Mat('light', (90, 200, 90))

m = Model('pcfx')

W, H, D = 14.5, 25.0, 22.0
X0, X1 = -W / 2, W / 2
ZF, ZB = D / 2, -D / 2
HL = H - 0.8              # the lid (front part of the top) is lower than the vent blocks
ZS = ZB + 9.5             # step between the lid and the vent blocks
CB = 1.2                  # bevel of the vertical front corners and the top edges

# ---------------------------------------------------------------- body
# plan with bevelled front corners, extruded to the lid height
plan = [(X0, ZB), (X1, ZB), (X1, ZF - CB), (X1 - CB, ZF), (X0 + CB, ZF), (X0, ZF - CB)]
m.prism(plan, 0.0, HL, BODY, bottom=TRIM, top=BODY)
# raised vent blocks at the rear of the top, left and right of the centre seam
SEAM = X0 + 8.4
for xa, xb in ((X0, SEAM - 0.08), (SEAM + 0.08, X1)):
    m.box(xa, HL, ZB, xb, H, ZS, BODY, faces={'bottom': None})
    for k in range(12):
        z = ZB + 0.8 + 0.66 * k
        m.decal_xz([(xa + 0.9, z), (xb - 0.9, z), (xb - 0.9, z + 0.28), (xa + 0.9, z + 0.28)], H, TRIM)
m.box(SEAM - 0.08, HL, ZB, SEAM + 0.08, H - 0.2, ZS, TRIM, faces={'bottom': None})
# seam down the lid with the notch at the front, seam across in front of the lid
m.decal_xz([(SEAM - 0.07, ZS), (SEAM + 0.07, ZS), (SEAM + 0.07, ZF - 0.2), (SEAM - 0.07, ZF - 0.2)], HL, TRIM)
m.decal_xz([(SEAM - 0.1, ZF - 2.6), (SEAM + 2.2, ZF - 2.6), (SEAM + 2.2, ZF - 2.2), (SEAM - 0.1, ZF - 2.2)], HL, HOLE)
# the lid's front edge overhangs the front
m.box(X0 + CB, HL - 0.6, ZF, X1 - CB, HL, ZF + 0.4, BODY, faces={'back': None})
m.decal_xz([(X0 + 0.1, ZF - 2.0), (X1 - 0.1, ZF - 2.0), (X1 - 0.1, ZF - 1.88), (X0 + 0.1, ZF - 1.88)], HL, TRIM)

# ---------------------------------------------------------------- front
# the recessed column on the left of the front, in three panels
CX0, CX1 = X0 + 2.6, X0 + 8.2
m.decal_xy([(CX0 - 0.15, 0.4), (CX1 + 0.15, 0.4), (CX1 + 0.15, HL - 2.4), (CX0 - 0.15, HL - 2.4)], ZF, TRIM)
for y0, y1 in ((0.6, 6.4), (6.6, 13.0), (13.2, HL - 2.6)):
    m.decal_xy([(CX0, y0), (CX1, y0), (CX1, y1), (CX0, y1)], ZF, BODY, lift=0.04)
# badge and lights
bx, by = (CX0 + CX1) / 2, HL - 6.0
m.decal_xy([(bx - 1.1, by - 1.1), (bx + 1.1, by - 1.1), (bx + 1.1, by + 1.1), (bx - 1.1, by + 1.1)], ZF, TRIM, lift=0.06)
m.decal_xy(ngon(bx, by, 0.85, 4, 45), ZF, BADGE, lift=0.08)
m.decal_xy(ngon(bx, by + 0.15, 0.4, 4, 45), ZF, BADGE2, lift=0.1)
for lx in (bx - 0.6, bx + 0.6):
    m.decal_xy(ngon(lx, by - 2.3, 0.14, 6), ZF, LED, lift=0.06)
# dotted vent panel
for i in range(5):
    for j in range(9):
        m.decal_xy(ngon(CX0 + 0.9 + i * 0.75, 7.4 + j * 0.62, 0.1, 4, 45), ZF, DOT, lift=0.06)
# controller ports at the bottom
for py in (1.4, 3.9):
    m.decal_xy([(CX0 + 0.8, py), (CX1 - 1.4, py), (CX1 - 1.4, py + 1.6), (CX0 + 0.8, py + 1.6)], ZF, TRIM, lift=0.06)
    m.decal_xy([(CX0 + 1.1, py + 0.35), (CX1 - 1.7, py + 0.35), (CX1 - 1.7, py + 1.25), (CX0 + 1.1, py + 1.25)], ZF,
               HOLE, lift=0.08)

# ---------------------------------------------------------------- right side
SZ0, SZ1 = ZB + 4.2, ZF - 1.9         # the framed panel
SY0, SY1 = 1.8, HL - 3.6
side_pts = [(SZ0, SY0), (SZ1, SY0), (SZ1, SY1), (SZ0, SY1)]
m.polygon([(X1 + 0.03, y, z) for z, y in side_pts], TRIM, normal=(1, 0, 0))
side_in = [(SZ0 + 0.3, SY0 + 0.3), (SZ1 - 0.3, SY0 + 0.3), (SZ1 - 0.3, SY1 - 0.3), (SZ0 + 0.3, SY1 - 0.3)]
m.polygon([(X1 + 0.06, y, z) for z, y in side_in], SIDE, normal=(1, 0, 0))
for i in range(17):
    for j in range(13):
        z, y = SZ0 + 1.6 + i * 0.85, SY0 + 3.6 + j * 0.9
        m.polygon([(X1 + 0.09, y + dy, z + dz) for dz, dy in ngon(0, 0, 0.12, 4, 45)], DOT, normal=(1, 0, 0))
# rows of short vertical slits above and below the holes
for y in (SY0 + 1.0, SY1 - 2.6):
    for i in range(22):
        z = SZ0 + 1.2 + i * 0.62
        m.polygon([(X1 + 0.09, y, z), (X1 + 0.09, y, z + 0.22), (X1 + 0.09, y + 1.6, z + 0.22),
                   (X1 + 0.09, y + 1.6, z)], DOT, normal=(1, 0, 0))
# vertical ribs at the rear of both sides
for s in (-1, 1):
    for k in range(5):
        z = ZB + 0.6 + 0.7 * k
        m.polygon([(s * (X1 + 0.03), 1.6, z), (s * (X1 + 0.03), 1.6, z + 0.25), (s * (X1 + 0.03), HL - 1.0, z + 0.25),
                   (s * (X1 + 0.03), HL - 1.0, z)], TRIM, normal=(s, 0, 0))
# a line along the bottom
for s in (-1, 1):
    m.polygon([(s * (X1 + 0.03), 0.5, ZB), (s * (X1 + 0.03), 0.5, ZF - CB), (s * (X1 + 0.03), 0.62, ZF - CB),
               (s * (X1 + 0.03), 0.62, ZB)], TRIM, normal=(s, 0, 0))
