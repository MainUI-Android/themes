# SPDX-License-Identifier: GPL-3.0-or-later
"""Philips Videopac G7000 (1978, the European Odyssey 2), low-poly.

Real size about 42 x 9 x 34 cm (W x H x D), the Odyssey 2's case. What makes it read as the
Videopac and sets it apart from the US machine, as the regional models really differ: only
in the badging. The same silver top shell on the black base, the same black membrane
keyboard with its light keys and red RESET, the same hood plate with the cartridge slot
and the red power button, but the plate is plain black, without the Odyssey 2's striped
graphics, with the Philips logo's place at its left end, and the silver hood has no
Odyssey logo.

Front faces +Z, origin at the bottom centre.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import Mat, Model  # noqa: E402
from _consoles_early import odyssey_case  # noqa: E402

SUBJECT = "Philips Videopac G7000 (1978), silver and black European unit"
REFS = ["owner's console-generations chart: Magnavox Odyssey 2, the same case (studio photo)",
        "owner's lineup image: Odyssey 2 with its joystick (tiny)"]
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

m = Model('videopac')
odyssey_case(m, CASE, BASE, PLATE, KEY, FRAME, HOLE, POWER, FOOT, 'videopac')
