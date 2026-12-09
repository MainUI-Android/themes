# SPDX-License-Identifier: GPL-3.0-or-later
"""Magnavox Odyssey 2 (1978, the US unit), low-poly.

Real size about 42 x 9 x 34 cm (W x H x D). What makes it read as the Odyssey 2:
  * the brushed-silver top shell on the black base, its deck sloping up from the low front
    lip to the hood across the back
  * the black flat membrane keyboard with its rows of light keys (the red RESET at the
    end of the Q row, the space bar between striped pieces), set right of centre with a
    wide plain margin on its left
  * the black plate on the hood's sloping front with the cartridge slot, the striped
    graphics either side of it and the red power button at its right; the logo's place on
    the silver hood at the left

The Philips Videopac G7000 (videopac) is the same case in its European form.
Front faces +Z, origin at the bottom centre.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import Mat, Model  # noqa: E402
from _consoles_early import odyssey_case  # noqa: E402

SUBJECT = "Magnavox Odyssey 2 (1978), silver and black US unit"
REFS = ["owner's console-generations chart: Odyssey 2 with its two joysticks, from the front right "
        "(studio photo)", "owner's lineup image: Odyssey 2 with its joystick (tiny)"]
VIEW = (30, 34)
FLAT = (10, 50)
FOV = 20

CASE = Mat('shell', (162, 160, 158))      # brushed-silver top shell
BASE = Mat('shell2', (34, 34, 36))        # black base and sides
PLATE = Mat('trim', (40, 38, 38))         # black keyboard membrane, hood plate
FRAME = Mat('trim', (96, 94, 94))         # bevels round the keyboard and the plate
KEY = Mat('button', (206, 204, 200))      # light keys
POWER = Mat('accent', (196, 26, 36))      # red power button and RESET key
HOLE = Mat('hole', (10, 10, 11))          # cartridge slot
FOOT = Mat('trim', (12, 12, 12))

m = Model('odyssey2')
odyssey_case(m, CASE, BASE, PLATE, KEY, FRAME, HOLE, POWER, FOOT, 'odyssey2')
