# SPDX-License-Identifier: GPL-3.0-or-later
"""Sega Mega Drive / Genesis, model 1 (black, 28.0 x 21.2 x 7.0 cm); low-poly.

What makes it read as the Mega Drive model 1 (the shape is in _sega_md.py):
  * a low black slab with soft edges, flat at the back and sloping gently to the front
  * the big raised round disc right of centre with its rounded rim, the cartridge slot
    across its back and the red band on its front
  * the long ribbed vent at the back left; in front of it on the slope the control
    panel: headphone jack, volume slider, power slide switch, light grey reset button
  * the two controller ports in the front face at the right
The Japanese / European Mega Drive and the North American Genesis model 1 share the
shape; their lettering is left out.
"""
from models import module
from model import Model

F = module('_sega_md')

SUBJECT = "Sega Genesis / Mega Drive model 1, black"
REFS = ["user-supplied lineup photo: Genesis model 1 with its 6-button pad, white background",
        "user-supplied lineup photo: Japanese Mega Drive model 1, dark background",
        "user-supplied lineup photo: Genesis model 1, dark background"]
VIEW = (25, 30)
FLAT = (12, 50)
FOV = 20

m = Model('megadrive')
F.console(m)
