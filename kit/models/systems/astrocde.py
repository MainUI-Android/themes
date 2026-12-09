# SPDX-License-Identifier: GPL-3.0-or-later
"""Bally Astrocade (Bally Professional Arcade, 1978), low-poly.

Real size about 37 x 11 x 28 cm (W x H x D); shape and layout from a studio photo from
the front right. What makes it read as the Astrocade:
  * the walnut wood-grain shell: a low front band and two wedge sides that climb from it
    to the peak at the back, each top edge picked out by a thin gold line
  * the black tray between them: the flat deck at the front, the tall black block behind
    it with the name plate at its right
  * on the deck the gold 24-key calculator keypad (four columns, six rows) at the left of
    the middle, and the black cartridge bay with its slot and the RESET / EJECT keys to
    its right

The pistol-grip controller is separate (not modelled). Front faces +Z, origin at the
bottom centre.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import Mat, Model  # noqa: E402
from _consoles_80s import Frame, rect, sweep  # noqa: E402

SUBJECT = "Bally Astrocade (Bally Professional Arcade, 1978), walnut and black"
REFS = ["File:Bally-Arcade-Console.jpg"]
VIEW = (30, 26)
FLAT = (0, 40)

WOOD = Mat('wood', (104, 66, 44))         # walnut wood grain
BLACK = Mat('shell', (68, 68, 65))        # the black tray, block and top
FACE = Mat('shell', (30, 30, 30))         # the block's front face
GOLD = Mat('accent', (206, 182, 128))     # trim lines, keypad plate
KEY = Mat('button', (52, 42, 32))         # dark keys on the gold plate
BAY = Mat('trim', (52, 50, 47))           # cartridge bay surround
SLOT = Mat('hole', (6, 6, 6))
CTRL = Mat('button', (24, 24, 24))        # RESET / EJECT
PLATE = Mat('label', (214, 208, 190))     # name plate (no logo)
RED = Mat('accent', (196, 30, 36))

m = Model('astrocde')

HX = 18.5
T = 1.0                    # thickness of the wood sides and front band
ZB, ZF = -14.0, 14.0
H0 = 3.0                   # front band / deck height
H, ZR = 11.2, -6.5         # the ridge: the sides climb to it from the front band
ZP = -1.5                  # the block's front face
HF = H0 + (H - H0) * (ZF - ZP) / (ZF - ZR)     # where the face meets the slope
SIDE = [(ZB, 0.0), (ZF, 0.0), (ZF, H0), (ZR, H)]
MID = [(ZB, 0.0), (ZF, 0.0), (ZF, H0), (ZP, H0), (ZP, HF), (ZR, H)]

# ---------------------------------------------------------------- shell
# the black tray, block and top between the sides; the front band in wood
sweep(m, MID, -HX + T, HX - T, BLACK, cols={1: WOOD, 3: FACE}, left=False, right=False)
# the deck's front strip of gold over the front band (the band's top edge)
m.decal_xz(rect(-HX + T, ZF - 0.12, HX - T, ZF), H0, GOLD, lift=0.01)
# the wood sides: outer face wood, inner face black, top edge gold
for sx in (-1, 1):
    x0, x1 = (HX - T, HX) if sx > 0 else (-HX, -HX + T)
    sweep(m, SIDE, x0, x1, WOOD, cols={0: BLACK, 2: GOLD, 3: BLACK},
          left=(BLACK if sx > 0 else WOOD), right=(WOOD if sx > 0 else BLACK))

# ---------------------------------------------------------------- deck
deck = Frame((0, H0, ZF), (1, 0, 0), (0, 0, -1), (0, 1, 0))    # a = x, b = cm back from the front
# gold keypad: 4 columns x 6 rows of dark keys
KX0, KX1, KB0, KB1 = -9.4, -2.0, 2.0, 11.6
deck.box(m, KX0, KB0, KX1, KB1, 0.0, 0.25, GOLD)
for r in range(6):
    for c in range(4):
        a = KX0 + 1.05 + c * 1.78
        b = KB0 + 1.15 + r * 1.46
        deck.box(m, a - 0.55, b - 0.36, a + 0.55, b + 0.36, 0.25, 0.5, KEY)
# cartridge bay: gold outline, dark surround, the slot, RESET / EJECT in front of it
BX0, BX1, BB0, BB1 = -1.2, 14.0, 1.6, 13.2
deck.box(m, BX0, BB0, BX1, BB1, 0.0, 0.12, GOLD)
deck.box(m, BX0 + 0.15, BB0 + 0.15, BX1 - 0.15, BB1 - 0.15, 0.12, 0.2, BAY)
deck.prism(m, rect(1.5, 6.3, 12.9, 12.1), 0.2, 0.5, BAY)
deck.decal(m, rect(1.8, 6.6, 12.6, 11.8), SLOT, lift=0.52)
deck.box(m, 1.0, 2.7, 3.4, 4.0, 0.2, 0.55, CTRL)
deck.box(m, 4.4, 2.7, 8.2, 4.0, 0.2, 0.55, CTRL)

# name plate on the block's face, at the right
face = Frame((0, H0, ZP), (1, 0, 0), (0, 1, 0), (0, 0, 1))
face.decal(m, rect(1.5, 2.6, 13.5, 5.2), PLATE, lift=0.03)
face.decal(m, rect(6.8, 2.8, 13.25, 5.0), RED, lift=0.05)
