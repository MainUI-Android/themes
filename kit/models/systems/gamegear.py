# SPDX-License-Identifier: GPL-3.0-or-later
"""Sega Game Gear (1990): black landscape handheld, about 21.0 x 11.3 x 3.6 cm.
Stands upright, screen facing +Z.

What makes it read as the Game Gear: a wide black slab whose ends lean in a little
towards the top edge (big rounded lower corners, small upper ones); the glossy black
screen panel, a trapezoid that is wide along the top edge and narrows round the screen;
the big square screen in its grey frame, almost centred; the round D-pad rocker
high on the left grip with the speaker dots below it; buttons 1 and 2 on a slant on the
right grip, each under a sculpted crease, and the small blue Start button in the notch of
the panel's right edge. Positions (cm from the bottom centre of the front face) were
measured on the owner's lineup photo, straightened (it is turned 4.7 degrees):
  * screen frame x -4.2..3.6, y 4.3..10.5; panel 15.6 cm wide at the top edge
  * D-pad centre (-8.0, 7.9), radius 1.25; speaker dots around (-7.25, 3.1)
  * buttons 1 and 2 at (6.5, 6.0) and (8.15, 7.3); Start at (6.55, 9.35)
  * back: two battery doors and the cartridge bay at the top; top edge: volume wheel,
    headphone and extension ports, DC jack and the power switch
The cartridge goes in from the top, label facing the back, and stays 1.7 cm proud of
the top edge. No moving parts. No text or logos."""
import math
import os
import sys

from model import Mat, Model  # noqa: E402

SUBJECT = "Sega Game Gear (1990), black"
REFS = ["user-supplied lineup photo: Game Gear, white background",
        "user-supplied lineup photo: Game Gear, dark background"]
VIEW = (18, 12)
FLAT = (0, 0)

BODY = Mat('shell', (46, 46, 50))          # charcoal grey shell
PANEL = Mat('shell', (16, 16, 18))         # glossy black screen panel, buttons, D-pad
FRAME = Mat('shell', (112, 112, 118))      # grey screen frame
LCD = Mat('screen', (54, 60, 58))           # LCD, dark grey-green
WELL = Mat('hole', (26, 26, 30))          # D-pad well, battery door seams, grille dots
CROSS = Mat('button', (58, 58, 64))         # D-pad cross (a soft emboss on the black disc)
BLUE = Mat('accent', (40, 92, 214))         # Start button
LED = Mat('light', (190, 36, 30))          # power lamp
CAVITY = Mat('hole', (18, 18, 20))        # cartridge bay and slot
SWITCH = Mat('button', (236, 88, 44))       # power switch on the top edge
DOOR = Mat('shell', (56, 56, 62))          # battery doors (a shade lighter than the shell)

W, H = 21.0, 11.3
ZF, ZB = 1.8, -1.8           # front / back faces
BF, BB = 0.5, 0.35           # front / back chamfer (depth = inset)
R_TOP, R_BOT = 1.6, 2.9
TAPER = 0.6                  # the ends lean in towards the top edge
SEG = 4

# cartridge bay at the top of the back
BXL, BXR = -3.9, 3.1         # inner sides (cartridge 6.8 wide, centred at x = -0.4)
ZFL = -0.65                  # bay floor (towards the front)
ZSK = -1.62                  # inner face of the back-shell lip
YLIP = H - 3.9               # where the open bay ends and the lip starts
YBOT = 6.1                   # bottom of the slot


def outline(inset, seg=SEG):
    """Counter-clockwise (seen from +Z) outline of the slab, shrunk by
    `inset`, with the bay's two x positions on the top edge."""
    x0, y0, x1, y1 = -W / 2 + inset, inset, W / 2 - inset, H - inset
    rb, rt = R_BOT - inset, R_TOP - inset
    pts = []
    for cx, cy, r, a0 in ((x1 - rb, y0 + rb, rb, 270), (x1 - rt - TAPER, y1 - rt, rt, 0)):
        for s in range(seg + 1):
            a = math.radians(a0 + 90 * s / seg)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    pts += [(BXR, y1), (BXL, y1)]
    for cx, cy, r, a0 in ((x0 + rt + TAPER, y1 - rt, rt, 90), (x0 + rb, y0 + rb, rb, 180)):
        for s in range(seg + 1):
            a = math.radians(a0 + 90 * s / seg)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


BAY_I = 2 * (SEG + 1)        # index of (BXR, top) in the outline; next is (BXL, top)

m = Model('gamegear')

outer = outline(0.0)
front = outline(BF)
back = outline(BB)
n = len(outer)
zfs, zbs = ZF - BF, ZB + BB  # where the straight sides meet the chamfers


def ring(a, za, b, zb, color, skip=()):
    """Quads joining outline a at depth za to outline b at depth zb (zb in
    front of za)."""
    for i in range(n):
        if i in skip:
            continue
        j = (i + 1) % n
        m.quad((b[i][0], b[i][1], zb), (a[i][0], a[i][1], za),
               (a[j][0], a[j][1], za), (b[j][0], b[j][1], zb), color)


# ---- shell: front face, chamfers, sides, back face with the bay notch
m.polygon([(x, y, ZF) for x, y in front], BODY, normal=(0, 0, 1))
ring(outer, zfs, front, ZF, BODY)                       # front chamfer
for i in range(n):                                      # straight sides
    j = (i + 1) % n
    zb = ZFL if i == BAY_I else zbs                     # over the bay only the front part
    m.quad((outer[i][0], outer[i][1], zfs), (outer[i][0], outer[i][1], zb),
           (outer[j][0], outer[j][1], zb), (outer[j][0], outer[j][1], zfs), BODY)
ring(back, ZB, outer, zbs, BODY, skip=(BAY_I,))         # back chamfer
bk = back[:BAY_I + 1] + [(BXR, YLIP), (BXL, YLIP)] + back[BAY_I + 1:]
m.polygon([(x, y, ZB) for x, y in bk], BODY, normal=(0, 0, -1))

# ---- cartridge bay and slot: a dark cavity open at the top and the back
m.polygon([(BXL, YBOT, ZFL), (BXR, YBOT, ZFL), (BXR, H, ZFL), (BXL, H, ZFL)], CAVITY, normal=(0, 0, -1))
wall = [(YLIP, ZB), (H - BB, ZB), (H, ZB + BB), (H, ZFL), (YBOT, ZFL), (YBOT, ZSK), (YLIP, ZSK)]
m.polygon([(BXL, y, z) for y, z in wall], WELL, normal=(1, 0, 0))
m.polygon([(BXR, y, z) for y, z in wall], WELL, normal=(-1, 0, 0))
m.polygon([(BXL, YBOT, ZSK), (BXR, YBOT, ZSK), (BXR, YBOT, ZFL), (BXL, YBOT, ZFL)], CAVITY, normal=(0, 1, 0))
m.polygon([(BXL, YBOT, ZSK), (BXR, YBOT, ZSK), (BXR, YLIP, ZSK), (BXL, YLIP, ZSK)], CAVITY, normal=(0, 0, 1))
m.polygon([(BXL, YLIP, ZB), (BXR, YLIP, ZB), (BXR, YLIP, ZSK), (BXL, YLIP, ZSK)], BODY, normal=(0, 1, 0))

# ---- glossy black screen panel (trapezoid, rounded lower corners)
panel = [(-7.8, 10.7), (-7.05, 10.3), (-6.5, 8.6), (-5.3, 5.6), (-4.25, 3.55), (-3.8, 3.0),
         (-3.2, 2.8), (4.2, 2.8), (4.8, 3.0), (5.25, 3.55), (5.9, 5.6), (6.5, 8.6),
         (6.9, 9.9), (7.25, 10.35), (7.8, 10.7)]
m.decal_xy(panel, ZF, PANEL, lift=0.03)
m.decal_xy([(-4.2, 4.3), (3.6, 4.3), (3.6, 10.5), (-4.2, 10.5)], ZF, FRAME, lift=0.06)
m.decal_xy([(-3.7, 4.85), (3.1, 4.85), (3.1, 10.0), (-3.7, 10.0)], ZF, LCD, lift=0.09)
m.decal_xy([(-5.25, 7.2), (-4.95, 7.2), (-4.95, 7.5), (-5.25, 7.5)], ZF, LED, lift=0.06)

# ---- D-pad: black rocker disc in a darker well, lighter cross on top
dx, dy = -8.0, 7.9
m.decal_xy([(dx + 1.4 * math.cos(2 * math.pi * (i + 0.5) / 20), dy + 1.4 * math.sin(2 * math.pi * (i + 0.5) / 20))
            for i in range(20)], ZF, WELL, lift=0.03)
m.cylinder_z(dx, dy, 1.25, ZF, ZF + 0.3, PANEL, segments=20, back=False)
a, b = 0.3, 0.95
cross = [(a, -b), (a, -a), (b, -a), (b, a), (a, a), (a, b), (-a, b), (-a, a), (-b, a), (-b, -a), (-a, -a), (-a, -b)]
m.decal_xy([(dx + x, dy + y) for x, y in cross], ZF + 0.3, CROSS, lift=0.03)

# ---- the sculpted grip creases: a crescent under the D-pad and one
# under buttons 1 and 2
def arc(cx, cy, r, a0, a1, w=0.13, seg=6):
    pts_o, pts_i = [], []
    for k in range(seg + 1):
        a = math.radians(a0 + (a1 - a0) * k / seg)
        pts_o.append((cx + (r + w) * math.cos(a), cy + (r + w) * math.sin(a)))
        pts_i.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    m.decal_xy(pts_o + pts_i[::-1], ZF, WELL, lift=0.03)


arc(dx, dy, 2.0, 228, 330)
arc(7.3, 6.5, 1.95, 200, 335)

# ---- buttons 1 and 2 (black) and the small blue Start button
for bx, by in ((6.5, 6.0), (8.15, 7.3)):
    m.cylinder_z(bx, by, 0.68, ZF, ZF + 0.35, PANEL, segments=14, back=False)
m.cylinder_z(6.55, 9.35, 0.45, ZF, ZF + 0.22, BLUE, segments=14, back=False)

# ---- speaker grille: a patch of dots below the D-pad
for r in range(4):
    for c in range(5):
        x, y = -8.15 + c * 0.42 + (0.21 if r % 2 else 0), 2.5 + r * 0.42
        s = 0.09
        m.decal_xy([(x - s, y - s), (x + s, y - s), (x + s, y + s), (x - s, y + s)], ZF, WELL, lift=0.03)

# ---- back: the two battery doors, each with a dark seam round it
for x0, x1 in ((-9.7, -4.5), (3.8, 9.7)):
    for k, col in ((0.0, WELL), (0.12, DOOR)):
        o = Model.rounded_rect(x0 + k, 1.2 + k, x1 - k, 6.9 - k, 0.7 - k, 1)
        m.polygon([(x, y, ZB - 0.03 - k * 0.2) for x, y in o], col, normal=(0, 0, -1))

# ---- top edge ports (rear half of the top face)
def top_decal(xa, xb, za, zb, col, lift=0.03):
    m.decal_xz([(xa, zb), (xb, zb), (xb, za), (xa, za)], H, col, lift=lift)


top_decal(-8.6, -7.9, -1.0, -0.2, WELL)          # volume wheel
top_decal(-7.3, -6.9, -0.8, -0.4, WELL)          # headphone jack
top_decal(-6.0, -4.6, -0.85, -0.35, WELL)        # extension port
top_decal(5.6, 6.1, -0.85, -0.35, WELL)          # DC jack
top_decal(7.4, 8.4, -0.9, -0.3, WELL)            # power switch slot
top_decal(7.5, 7.9, -0.8, -0.4, SWITCH, 0.06)    # power switch
