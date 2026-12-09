# SPDX-License-Identifier: GPL-3.0-or-later
"""Low-poly Game Boy Advance (AGB-001), Indigo, handheld standing upright, screen to +Z.

Real size 14.45 x 8.2 x 2.45 cm. Front measured from the owner's straight-front photo
of an indigo unit (33.8 px/cm there), colours sampled from it; the whole outline checked
against a clear Glacier unit. What makes it read as a GBA:
  * the wide landscape body: a straight top edge, near-vertical ends rounding into the
    top corners, a bottom edge sweeping down from the ends to a flat middle
  * indigo shell; the big charcoal screen bezel (x +-3.68, y 0.9..7.28, small top
    corners, big round bottom corners) with the LCD (x +-3.15, y 2.5..6.73) in it
  * the light grey D-pad left (-5.27, 4.84), the two small grey Start / Select buttons
    below it on dark label pills; the grey B (4.59, 4.69) and A (5.88, 5.1) right, the
    green power lamp above them, six slanted speaker slots below them
  * light grey L / R shoulder buttons wrapping the top corners and grey bumpers along
    the ends, seen as a grey rim from the front
  * back: grip bulges at both ends, battery cover, sticker, screws, and the cartridge
    bay at the top middle (open to the back over its top 1.5 cm)
"""
import math
import os
import sys

from model import Mat, Model  # noqa: E402

SUBJECT = "Nintendo Game Boy Advance (AGB-001, 2001), Indigo"
REFS = ["owner-supplied photo: Game Boy Advance Indigo, straight front",
        "owner-supplied photo: Game Boy Advance Glacier, front"]
VIEW = (26, 18)
FLAT = (0, 0)

BODY = Mat('shell', (76, 84, 154))       # indigo shell, front face
BODY_SD = Mat('shell2', (60, 66, 128))     # indigo edges, back
BACK_D = Mat('trim', (42, 46, 96))      # darker indigo: battery cover seam, latch
BEZEL = Mat('trim', (34, 36, 42))        # charcoal screen surround
SCREEN = Mat('screen', (156, 162, 156))    # LCD, off (grey)
GREY = Mat('button', (186, 188, 192))     # D-pad, A/B, Start/Select, L/R, end bumpers
GREY_D = Mat('button', (140, 142, 150))   # sides of the grey parts
SLOT = Mat('hole', (20, 18, 28))         # inside the cartridge bay
LED = Mat('light', (70, 190, 80))         # power lamp
HOLE = Mat('hole', (26, 28, 58))         # speaker slots, screw holes
STICKER = Mat('label', (40, 40, 44))      # serial sticker on the back (plain)
PILL = Mat('trim', (70, 78, 146))          # the faint Start / Select label pills

m = Model('gba')

HT = 8.2                    # top edge (middle)
ZF = 1.225                  # front face
ZB = -0.85                  # back face of the middle
ZG = -1.225                 # back of the grips
ZC = -0.45                  # the grey rail on the ends runs from here to the front bevel
BEV = 0.2                   # front bevel

# cartridge bay (cartridge: 5.5 wide below its shoulders, 0.8 thick; turned
# label to the back and seated at x 0, z CZ, bottom edge at y CY)
CZ, CY = -0.35, 5.75
BX = 2.82                   # bay half width (cartridge 2.75)
BZ0, BZ1 = CZ - 0.45, CZ + 0.45   # pocket back wall / bay front wall (cartridge -0.75 .. 0.05)
BY0 = CY - 0.05             # pocket floor
LIP = HT - 1.5             # top of the lip: above it the bay is open at the back

# right half of the outline, bottom to top (measured from the front photo)
RIGHT = [(1.4, 0.0), (2.83, 0.15), (4.5, 0.37), (5.76, 0.6), (6.6, 0.85), (7.05, 1.25),
         (7.225, 2.2), (7.225, 5.0), (7.12, 6.6), (6.85, 7.2), (6.39, 7.6), (5.34, 7.94),
         (4.3, 8.2), (BX, HT)]
OUT = RIGHT + [(-x, y) for x, y in reversed(RIGHT)]     # counter-clockwise seen from +Z
N = len(OUT)
TOP_A = OUT.index((BX, HT))         # edge TOP_A -> TOP_A + 1 runs over the bay


def offset(pts, d):
    """Move every vertex of a convex CCW polygon outwards by d (inwards if d < 0)."""
    out = []
    n = len(pts)
    for i in range(n):
        p0, p1, p2 = pts[i - 1], pts[i], pts[(i + 1) % n]
        e1 = (p1[0] - p0[0], p1[1] - p0[1])
        e2 = (p2[0] - p1[0], p2[1] - p1[1])
        n1 = (e1[1] / math.hypot(*e1), -e1[0] / math.hypot(*e1))
        n2 = (e2[1] / math.hypot(*e2), -e2[0] / math.hypot(*e2))
        b = (n1[0] + n2[0], n1[1] + n2[1])
        bl = math.hypot(*b)
        b = (b[0] / bl, b[1] / bl)
        k = d / max(0.3, b[0] * n1[0] + b[1] * n1[1])
        out.append((p1[0] + b[0] * k, p1[1] + b[1] * k))
    return out


def grey_edge(a, b):
    """Edges of the ends: there the middle of the side is the light grey
    rail (L / R buttons at the top corners, bumpers below)."""
    return all(abs(p[0]) >= 4.29 and (p[1] >= 5 or abs(p[0]) >= 6.5) for p in (a, b))


INN = offset(OUT, -BEV)
ZS = ZF - BEV

# ---- shell: front face, bevel, sides, back
m.polygon([(x, y, ZF) for x, y in INN], BODY, normal=(0, 0, 1))
for i in range(N):
    j = (i + 1) % N
    a, b, c, d = OUT[i], OUT[j], INN[j], INN[i]
    m.quad((a[0], a[1], ZS), (b[0], b[1], ZS), (c[0], c[1], ZF), (d[0], d[1], ZF), GREY if grey_edge(a, b) else BODY)
    nrm = (b[1] - a[1], a[0] - b[0], 0)

    def wall(z0, z1, col):
        m.polygon([(a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z1), (a[0], a[1], z1)], col, normal=nrm)
    if i == TOP_A:
        wall(BZ1, ZS, BODY_SD)             # over the bay only the front strip of the top
    elif grey_edge(a, b):
        wall(ZC, ZS, GREY)
        wall(ZB, ZC, BODY_SD)
    else:
        wall(ZB, ZS, BODY_SD)

back = OUT[:TOP_A + 1] + [(BX, LIP), (-BX, LIP)] + OUT[TOP_A + 1:]
m.polygon([(x, y, ZB) for x, y in back], BODY, normal=(0, 0, -1))

# ---- cartridge bay (dark; faces point into the bay)
m.polygon([(-BX, BY0, BZ1), (BX, BY0, BZ1), (BX, HT, BZ1), (-BX, HT, BZ1)], SLOT, normal=(0, 0, -1))   # front wall
side = [(ZB, HT), (ZB, LIP), (BZ0, LIP), (BZ0, BY0), (BZ1, BY0), (BZ1, HT)]
m.polygon([(-BX, y, z) for z, y in side], SLOT, normal=(1, 0, 0))
m.polygon([(BX, y, z) for z, y in side], SLOT, normal=(-1, 0, 0))
m.polygon([(-BX, BY0, BZ0), (BX, BY0, BZ0), (BX, BY0, BZ1), (-BX, BY0, BZ1)], SLOT, normal=(0, 1, 0))   # floor
m.polygon([(-BX, BY0, BZ0), (BX, BY0, BZ0), (BX, LIP, BZ0), (-BX, LIP, BZ0)], SLOT, normal=(0, 0, 1))    # pocket back wall
m.polygon([(-BX, LIP, ZB), (BX, LIP, ZB), (BX, LIP, BZ0), (-BX, LIP, BZ0)], BODY_SD, normal=(0, 1, 0))  # top of the lip

# ---- grips: bulges on the back of both ends, bevelled all round
GX0, GX1 = 4.3, 4.65        # inner edge of a grip: at the top / bottom, at mid height
GD = 0.5                    # the grip's back face is this much narrower on its inner side
GIN = offset(OUT, -0.35)


for s in (1, -1):
    idx = [i for i, p in enumerate(OUT) if s * p[0] >= GX0 - 0.01]
    poly = [OUT[i] for i in idx] + [(s * GX1, 4.2)]       # inner edge: top end, mid point, bottom end
    backp = [GIN[i] for i in idx] + [(s * (GX1 + GD), 4.2)]
    m.polygon([(x, y, ZG) for x, y in backp], BODY, normal=(0, 0, -1))
    n = len(poly)
    for k in range(n):
        a, b, c, d = poly[k], poly[(k + 1) % n], backp[(k + 1) % n], backp[k]
        col = BODY_SD
        m.polygon([(a[0], a[1], ZB), (b[0], b[1], ZB), (c[0], c[1], ZG), (d[0], d[1], ZG)], col,
                  normal=(b[1] - a[1], a[0] - b[0], -0.4 * math.hypot(b[0] - a[0], b[1] - a[1])))

# ---- back details: serial sticker, battery cover, latch, screws
LB = ZB - 0.02


def back_decal(pts, col, z=LB):
    m.polygon([(x, y, z) for x, y in pts], col, normal=(0, 0, -1))


back_decal([(-3.4, 4.95), (3.4, 4.95), (3.4, 6.3), (-3.4, 6.3)], STICKER)
back_decal([(-3.4, 0.3), (3.4, 0.3), (3.4, 4.8), (-3.4, 4.8)], BACK_D)
back_decal([(-3.27, 0.43), (3.27, 0.43), (3.27, 4.67), (-3.27, 4.67)], BODY, z=LB - 0.02)
back_decal([(-0.8, 4.2), (0.8, 4.2), (0.8, 5.1), (-0.8, 5.1)], BACK_D, z=LB - 0.04)
for x, y, z in ((4.75, 7.0, ZB), (-4.75, 7.0, ZB), (6.6, 2.5, ZG), (-6.6, 2.5, ZG)):
    back_decal([(x + 0.17 * math.cos(a * math.pi / 2), y + 0.17 * math.sin(a * math.pi / 2)) for a in range(4)], HOLE, z=z - 0.02)

# ---- front: bezel and screen
bez = []
for cx, cy, r, a0 in ((3.68 - 0.45, 7.28 - 0.45, 0.45, 0), (-3.68 + 0.45, 7.28 - 0.45, 0.45, 90),
                      (-3.68 + 1.3, 0.9 + 1.3, 1.3, 180), (3.68 - 1.3, 0.9 + 1.3, 1.3, 270)):
    steps = 1 if r < 1 else 3
    for k in range(steps + 1):
        a = math.radians(a0 + 90 * k / steps)
        bez.append((cx + r * math.cos(a), cy + r * math.sin(a)))
m.decal_xy(bez, ZF, BEZEL)
m.decal_xy([(-3.15, 2.5), (3.15, 2.5), (3.15, 6.73), (-3.15, 6.73)], ZF, SCREEN, lift=0.04)

# ---- D-pad
DX, DY, DA, DW = -5.27, 4.84, 0.92, 0.37
cross = [(DW, -DA), (DW, -DW), (DA, -DW), (DA, DW), (DW, DW), (DW, DA),
         (-DW, DA), (-DW, DW), (-DA, DW), (-DA, -DW), (-DW, -DW), (-DW, -DA)]
m.decal_xy([(DX + x + 0.06 * (1 if x > 0 else -1), DY + y + 0.06 * (1 if y > 0 else -1)) for x, y in cross],
           ZF, BEZEL)
m.extrude_xy([(DX + x, DY + y) for x, y in cross], ZF, ZF + 0.28, GREY_D, front=GREY, back=False)

# ---- B / A, Start / Select on their pills
for x, y in ((4.59, 4.69), (5.88, 5.1)):
    m.cylinder_z(x, y, 0.47, ZF, ZF + 0.25, GREY_D, segments=14, front=GREY, back=False)
for x, y in ((-4.3, 2.87), (-4.3, 2.05)):
    m.decal_xy([(x - 1.34, y - 0.26), (x + 0.1, y - 0.2), (x + 0.1, y + 0.2), (x - 1.34, y + 0.26)], ZF, PILL)
    m.cylinder_z(x, y, 0.2, ZF, ZF + 0.15, GREY_D, segments=8, front=GREY, back=False)

# ---- power lamp, speaker slots
m.decal_xy([(4.48, 6.74), (4.68, 6.74), (4.68, 6.94), (4.48, 6.94)], ZF, LED)
for k in range(6):            # parallel slots rising to the right, the stack leaning left
    y = 3.25 - 0.27 * k
    x0, x1 = 4.4 - 0.05 * k, 5.76 - 0.05 * k
    m.decal_xy([(x0, y), (x1, y + 0.12), (x1, y + 0.18), (x0, y + 0.06)], ZF, HOLE)


# ---- edges: power switch, volume slider and headphone jack on the bottom, link port on the top
def edge_decal(x, half, z0, z1, color, top=False):
    """A dark patch on the outline's side wall around x, from z0 to z1."""
    for i in range(N):
        a, b = OUT[i], OUT[(i + 1) % N]
        if (a[1] > 4.1) == top and min(a[0], b[0]) <= x <= max(a[0], b[0]) and a[0] != b[0]:
            break
    dx, dy = b[0] - a[0], b[1] - a[1]
    ln = math.hypot(dx, dy)
    nx, ny = dy / ln, -dx / ln
    t = (x - a[0]) / dx
    px, py = a[0] + dx * t + nx * 0.02, a[1] + dy * t + ny * 0.02
    ux, uy = dx / ln * half, dy / ln * half
    m.polygon([(px - ux, py - uy, z0), (px + ux, py + uy, z0), (px + ux, py + uy, z1), (px - ux, py - uy, z1)],
              color, normal=(nx, ny, 0))


edge_decal(-4.5, 0.4, -0.2, 0.2, HOLE)
edge_decal(-3.3, 0.35, -0.12, 0.12, HOLE)
edge_decal(4.0, 0.2, -0.2, 0.2, HOLE)
edge_decal(4.0, 0.55, -0.55, -0.05, HOLE, top=True)
