# SPDX-License-Identifier: GPL-3.0-or-later
"""Sammy Atomiswave (2003): the board unit with a game cartridge plugged into its top,
low-poly.

About 26 x 18 x 21 cm (W x H x D) with the cartridge in. What makes it read as
Atomiswave:
  * a low black metal box (the board inside), much smaller than the cartridge-and-cage
    boards before it
  * the game cartridge standing upright in the slot across the back of the top, like
    a Neo Geo MVS cart: a wide black plastic shell with the big game sticker (a
    white title band over the art) on its front, grip ridges along its top and ribs
    on its ends
  * the JAMMA edge sticking out of the front (green tongue, gold fingers), the VGA
    socket and the kick-harness connector beside it
  * vent slots in the top in front of the cartridge
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import Mat, Model  # noqa: E402
from _arcade_boards import card_edge, rect, side_decal, slab, vga  # noqa: E402

SUBJECT = "Sammy Atomiswave board with a game cartridge, black"
REFS = []  # no photos: built from the real hardware
VIEW = (30, 28)
FLAT = (20, 24)

CASE = Mat('shell', (44, 46, 52))           # black-painted steel box
EDGE = Mat('trim', (22, 22, 26))            # seams
VENT = Mat('hole', (10, 10, 12))            # slots, openings
CART = Mat('shell2', (28, 28, 32))          # cartridge shell
LABEL = Mat('label', (236, 232, 220))       # game sticker
ART = Mat('accent', (40, 70, 160))          # the game's art on the sticker
ART2 = Mat('accent', (236, 120, 30))
PCB = Mat('accent', (40, 110, 66))          # board edge
BLUE = Mat('accent', (44, 78, 200))         # VGA socket body
PORT = Mat('metal', (196, 198, 206))        # socket shell
WHITE = Mat('metal', (228, 224, 210))       # kick-harness connector

HX, HZ = 13.0, 10.5
H = 6.2                    # box top
# cartridge: standing in the slot near the back
CW, CT, CH = 9.3, 1.2, 10.5       # half width, half thickness, height above the collar
CZ = -5.6                          # its centre line

m = Model('atomiswave')

# ---------------------------------------------------------------- the box
slab(m, -HX, -HZ, HX, HZ, 0.6, 0.0, H, CASE, bevel=0.2, bottom=True)
# seam of the lid round the sides
for sz in (-1, 1):
    pts = rect(-HX + 0.6, H - 1.0, HX - 0.6, H - 0.88)
    m.polygon([(x, y, sz * (HZ + 0.02)) for x, y in pts], EDGE, normal=(0, 0, sz))
for sx in (-1, 1):
    side_decal(m, rect(-HZ + 0.6, H - 1.0, HZ - 0.6, H - 0.88), sx * HX, EDGE)
# vent slots in the top, in front of the cartridge
for k in range(9):
    x0 = -9.3 + k * 2.2
    m.decal_xz(rect(x0, 2.0, x0 + 0.6, 6.0), H, VENT, lift=0.02)
# vents in the right side
for k in range(6):
    z0 = -6.0 + k * 1.6
    side_decal(m, rect(z0, 1.6, z0 + 0.8, 4.2), HX, VENT)

# ---------------------------------------------------------------- the slot and the cartridge
# a raised collar round the slot, the cartridge standing in it
SX0, SX1, SZ0, SZ1 = -CW - 0.7, CW + 0.7, CZ - CT - 0.7, CZ + CT + 0.7
Y0 = H + 0.7
m.box(SX0, H, SZ0, SX1, Y0, SZ1, EDGE, faces={'bottom': None, 'top': None})
for pts in (rect(SX0, CZ + CT, SX1, SZ1), rect(SX0, SZ0, SX1, CZ - CT),
            rect(SX0, CZ - CT, -CW, CZ + CT), rect(CW, CZ - CT, SX1, CZ + CT)):
    m.decal_xz(pts, Y0, EDGE, lift=0.0)
YT = Y0 + CH
m.extrude_xy(Model.rounded_rect(-CW, Y0, CW, YT, 0.7, 2), CZ - CT, CZ + CT, CART)
# the sticker on the front: a white title band over the game's art
m.decal_xy(rect(-CW + 0.4, Y0 + 0.4, CW - 0.4, YT - 1.9), CZ + CT, ART, lift=0.02)
m.decal_xy([(-CW + 0.4, Y0 + 0.4), (-CW + 9.0, Y0 + 0.4), (-CW + 3.5, YT - 4.2), (-CW + 0.4, YT - 4.2)],
           CZ + CT, ART2, lift=0.04)
m.decal_xy([(CW - 0.4, Y0 + 0.4), (CW - 0.4, YT - 6.4), (CW - 6.0, Y0 + 0.4)], CZ + CT, ART2, lift=0.04)
m.decal_xy(rect(-CW + 0.4, YT - 4.2, CW - 0.4, YT - 1.9), CZ + CT, LABEL, lift=0.04)
# grip ribs on the ends, ridges along the top of the front
for sx in (-1, 1):
    for k in range(4):
        y0 = YT - 5.6 + k * 1.0
        x0, x1 = sorted((sx * CW, sx * (CW + 0.18)))
        m.box(x0, y0, CZ - CT + 0.3, x1, y0 + 0.45, CZ + CT - 0.3, CART, faces={'left' if sx > 0 else 'right': None})
for k in range(3):
    y0 = YT - 1.55 + k * 0.42
    m.box(-CW + 1.0, y0, CZ + CT, CW - 1.0, y0 + 0.2, CZ + CT + 0.18, CART, faces={'back': None})

# ---------------------------------------------------------------- front: JAMMA, VGA, kick harness
m.decal_xy(rect(-10.6, 1.0, 1.2, 2.3), HZ, VENT, lift=0.02)
card_edge(m, PCB, 1.5, 1.66, 1.2, fn=Model.move(-4.7, 0.0, HZ))
vga(m, 5.0, 3.0, HZ, PORT, BLUE, VENT)
m.box(8.6, 1.2, HZ, 11.6, 2.6, HZ + 0.9, WHITE, faces={'back': None})
m.decal_xy(rect(8.9, 1.6, 11.3, 2.2), HZ + 0.9, VENT, lift=0.02)
