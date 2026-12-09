# SPDX-License-Identifier: GPL-3.0-or-later
"""Sega NAOMI (1998): the motherboard in its steel cage with a game cartridge (ROM
board) on top, low-poly.

About 30 x 9 x 27 cm (W x H x D). What makes it read as NAOMI:
  * the bare galvanised-steel cage, a squat silver box with rows of round vent holes
  * the game cartridge: the ROM board in its sheet-metal shield, a flat steel lid
    sitting on the cage top, with the white game sticker and a row of vent holes
  * the filter board across the front: the white power connector, the JVS port, the
    blue VGA socket, the red and white audio jacks, the DIP switches
  * the round cooling fan grille in the right side
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import Mat, Model  # noqa: E402
from _arcade_boards import chip, circle, rect, ring_quads, side_decal, vga  # noqa: E402

SUBJECT = "Sega NAOMI motherboard in its steel cage, with a ROM board cartridge"
REFS = []  # no photos: built from the real hardware
VIEW = (30, 30)
FLAT = (22, 44)

STEEL = Mat('shell', (186, 190, 196))       # galvanised steel cage
EDGE = Mat('trim', (120, 124, 132))         # folds and seams of the cage
HOLE = Mat('hole', (28, 30, 34))            # vent holes, openings
COVER = Mat('shell2', (204, 208, 214))      # the cartridge's steel shield
CHIP = Mat('trim', (30, 30, 34))
LABEL = Mat('label', (238, 236, 228))       # game sticker
PLATE = Mat('trim', (96, 100, 108))         # filter board plate
BLUE = Mat('accent', (44, 78, 200))         # VGA socket
RED = Mat('accent', (210, 40, 40))          # audio jacks
WHITE = Mat('accent', (236, 236, 232))
PLUG = Mat('metal', (228, 224, 210))        # white power connector
JVS = Mat('metal', (200, 202, 210))         # JVS (USB-type) port shell
DIP = Mat('accent', (200, 40, 40))          # DIP switches

HX, HZ = 15.0, 13.0
H = 7.0              # cage top
YC = 8.6             # cartridge lid

m = Model('naomi')

# ---------------------------------------------------------------- the cage
m.box(-HX, 0.0, -HZ, HX, H, HZ, STEEL)
# folded lip round the top edge
for sx in (-1, 1):
    pts = rect(-HZ, H - 0.35, HZ, H - 0.25)
    m.polygon([(sx * (HX + 0.02), y, z) for z, y in pts], EDGE, normal=(sx, 0, 0))
back = rect(-HX, H - 0.35, HX, H - 0.25)
m.polygon([(x, y, -HZ - 0.02) for x, y in back], EDGE, normal=(0, 0, -1))


# vent holes: rows of round holes on the sides and the back
def holes(cols, rows, u0, u1, v0, v1, place):
    du, dv = (u1 - u0) / max(1, cols - 1), (v1 - v0) / max(1, rows - 1)
    for i in range(cols):
        for j in range(rows):
            u, v = u0 + i * du + (du / 2 if j % 2 else 0.0), v0 + j * dv
            if u > u1 + 1e-6:
                continue
            place(circle(u, v, 0.26, 6))


holes(8, 3, -11.5, -3.5, 1.6, 5.2, lambda p: side_decal(m, p, HX, HOLE))
holes(8, 3, 6.0, 11.5, 1.6, 5.2, lambda p: side_decal(m, p, HX, HOLE))
holes(16, 3, -11.5, 11.5, 1.6, 5.2, lambda p: side_decal(m, p, -HX, HOLE))
holes(16, 3, -12.0, 12.0, 1.6, 5.2,
      lambda p: m.polygon([(x, y, -HZ - 0.02) for x, y in p], HOLE, normal=(0, 0, -1)))

# the fan grille in the right side
FZ, FY, FR = 1.2, 3.5, 2.9
side_decal(m, circle(FZ, FY, FR, 20), HX, HOLE)
for r in (2.3, 1.4):
    for q in ring_quads(FZ, FY, r, r + 0.16, 20):
        side_decal(m, q, HX, STEEL, lift=0.04)
side_decal(m, circle(FZ, FY, 0.75, 12), HX, EDGE, lift=0.05)
for a in (45, 135, 225, 315):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    n = (-s * 0.08, c * 0.08)
    p0, p1 = (FZ + 0.75 * c, FY + 0.75 * s), (FZ + FR * c, FY + FR * s)
    side_decal(m, [(p0[0] - n[0], p0[1] - n[1]), (p1[0] - n[0], p1[1] - n[1]),
                   (p1[0] + n[0], p1[1] + n[1]), (p0[0] + n[0], p0[1] + n[1])], HX, STEEL, lift=0.04)

# ---------------------------------------------------------------- filter board (front)
ZF = HZ
m.decal_xy(rect(-14.2, 0.6, 14.2, 6.0), ZF, PLATE, lift=0.02)
ZP = ZF + 0.02
m.box(-13.4, 1.6, ZP, -9.0, 3.6, ZP + 1.2, PLUG, faces={'back': None})          # power
for k in range(5):
    m.decal_xy(rect(-13.1 + k * 0.82, 2.0, -12.6 + k * 0.82, 3.2), ZP + 1.2, HOLE, lift=0.02)
m.box(-7.8, 2.0, ZP, -5.6, 3.2, ZP + 0.6, JVS, faces={'back': None})            # JVS
m.decal_xy(rect(-7.5, 2.35, -5.9, 2.85), ZP + 0.6, HOLE, lift=0.02)
vga(m, -2.2, 2.6, ZP, JVS, BLUE, HOLE)                                           # VGA
for x, col in ((2.4, RED), (4.4, WHITE)):                                         # audio
    m.cylinder_z(x, 2.6, 0.6, ZP, ZP + 0.9, col, segments=12, back=False)
    m.cylinder_z(x, 2.6, 0.22, ZP + 0.9, ZP + 0.92, HOLE, segments=8, back=False)
m.box(6.6, 1.9, ZP, 9.4, 3.3, ZP + 0.5, DIP, faces={'back': None})              # DIP switches
for k in range(4):
    m.decal_xy(rect(6.85 + k * 0.65, 2.3, 7.25 + k * 0.65, 2.9), ZP + 0.5, WHITE, lift=0.02)
for x in (11.2, 13.0):                                                            # test / service
    m.cylinder_z(x, 2.6, 0.45, ZP, ZP + 0.5, CHIP, segments=10, back=False)

# ---------------------------------------------------------------- the cartridge (ROM board)
PX0, PX1, PZ0, PZ1 = -13.8, 13.8, -12.2, 11.6
m.box(PX0, H, PZ0, PX1, YC, PZ1, COVER, faces={'bottom': None})
# seam round the lower edge of the shield
for sz, z in ((1, PZ1), (-1, PZ0)):
    m.polygon([(x, y, z + sz * 0.02) for x, y in rect(PX0, H, PX1, H + 0.15)], EDGE, normal=(0, 0, sz))
for x in (PX0, PX1):
    side_decal(m, rect(PZ0, H, PZ1, H + 0.15), x, EDGE)
# vent holes along the back of the lid
holes(14, 2, -12.0, 12.0, -11.0, -9.8,
      lambda p: m.decal_xz([(x, z) for x, z in p], YC, HOLE, lift=0.02))
# the game sticker at the front left, a small warning sticker at the right
m.decal_xz(rect(-12.6, 3.0, 4.0, 10.4), YC, LABEL, lift=0.02)
m.decal_xz(rect(8.2, 7.4, 12.6, 10.4), YC, LABEL, lift=0.02)
