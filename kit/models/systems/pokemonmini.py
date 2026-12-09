# SPDX-License-Identifier: GPL-3.0-or-later
"""Pokemon mini (MIN-001, 2001), Wooper Blue: low-poly.

Real size 7.4 x 5.8 x 2.3 cm, the smallest cartridge console. Stands upright, screen
facing +Z. What makes it read as the Pokemon mini:
  * a tiny, thick, pebble-like body in see-through light blue, wider than tall, the
    bottom corners rounder than the top ones
  * the big dark rounded frame of the screen over the upper half, the small 3:2
    monochrome LCD (96 x 64 dots) in it
  * a small D-pad bottom left; the round A and B buttons bottom right on a rising
    diagonal, the small C button between the D-pad and B
  * the card slot and the power button on the top edge; the AAA battery cover on the back
"""
from model import Mat, Model  # noqa: E402
from models import module  # noqa: E402

h = module('_nintendo_handheld')

SUBJECT = "Pokemon mini (MIN-001, 2001), Wooper Blue"
REFS = ["search: Pokemon mini Wooper Blue",
        "search: Pokemon mini handheld console front"]
VIEW = (26, 18)
FLAT = (0, 0)

BLUE = Mat('shell', (124, 178, 224))        # see-through Wooper Blue, read as a flat colour
FRAME = Mat('trim', (64, 70, 86))           # screen frame
LCD = Mat('screen', (156, 168, 146))        # the (off) LCD
KEY = Mat('button', (46, 58, 104))          # D-pad, A, B, C (navy)
POWER = Mat('button', (210, 214, 222))      # power button
SLOT = Mat('hole', (24, 30, 44))            # card slot
COVER = Mat('shell2', (100, 152, 204))      # battery cover on the back
LATCH = Mat('trim', (70, 112, 156))

W2, H = 3.7, 5.8
Z0, Z1 = -1.15, 1.15

m = Model('pokemonmini')

h.slab(m, lambda i: h.rrect(-W2 + i, i, W2 - i, H - i, (0.9 - i, 0.9 - i, 1.6 - i, 1.6 - i), 4),
       Z0, Z1, BLUE, back_bevel=0.6, front_bevel=0.35)

# screen
h.decal(m, h.rrect(-2.55, 2.5, 2.55, 5.3, 0.55, 3), Z1, FRAME)
h.decal(m, h.rect(-1.65, 3.05, 1.65, 5.0), Z1, LCD, lift=0.04)

# D-pad, C, B, A
h.dpad(m, -2.4, 1.35, 0.68, 0.24, Z1, 0.2, KEY)
h.button(m, 0.2, 0.9, 0.28, Z1, 0.15, KEY, segments=12)
h.button(m, 1.55, 1.15, 0.45, Z1, 0.2, KEY, segments=16)
h.button(m, 2.65, 1.75, 0.45, Z1, 0.2, KEY, segments=16)

# top edge: card slot and power button
m.polygon([(-2.3, H + 0.02, -0.45), (-2.3, H + 0.02, 0.3), (0.6, H + 0.02, 0.3), (0.6, H + 0.02, -0.45)],
          SLOT, normal=(0, 1, 0))
m.box(1.6, H - 0.05, -0.3, 2.5, H + 0.15, 0.25, POWER, faces={'bottom': None})

# back: battery cover with its latch notch
h.back_decal(m, h.rrect(-1.6, 0.8, 1.6, 3.0, 0.2, 2), Z0, COVER)
h.back_decal(m, h.rect(-0.35, 2.7, 0.35, 3.0), Z0, LATCH, lift=0.04)
