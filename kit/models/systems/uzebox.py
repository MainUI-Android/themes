# SPDX-License-Identifier: GPL-3.0-or-later
"""Uzebox (Alec Bourque's open-source retro console, 2008): the bare kit board, low-poly.

About 11.5 x 2.6 x 10.7 cm (W x H x D) with the SD card in. The Uzebox has no case: it is
a kit, a small board people solder themselves. What makes it read as Uzebox:
  * a small bare green circuit board on four brass standoffs, nothing around it
  * the two grey SNES controller ports side by side at its front left, their
    one-side-rounded openings facing the player
  * the big 40-pin ATmega644 (the whole console: CPU, video and sound in software) in
    its socket at the back left
  * the SD card slot at the right, a blue card half in it, sticking out at the front
  * along the back: the yellow composite video and white audio RCA jacks and the black
    DC jack with its slide switch; the AD725 video encoder, its crystal and a capacitor
    on the board; a red power light and a reset button at the front middle, between
    the ports and the SD slot
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import Mat, Model  # noqa: E402
from _fantasy import arc, rect, slab  # noqa: E402

SUBJECT = "Uzebox kit board: a bare green PCB with two SNES ports and an SD card slot"
REFS = ["search: Uzebox AVCore board",
        "search: Uzebox retro console kit SNES ports ATmega644"]
VIEW = (26, 40)
FLAT = (15, 40)

PCB = Mat('shell', (40, 116, 64))          # green solder mask
PORT = Mat('shell2', (128, 128, 134))      # SNES port housings (grey)
CHIP = Mat('trim', (30, 30, 34))           # chips, sockets, jacks (black)
HOLE = Mat('hole', (14, 14, 16))           # openings
PIN = Mat('metal', (200, 202, 208))        # pins, crystal can, SD slot shell, regulator tab
BRASS = Mat('metal', (214, 180, 96))       # standoffs, pads round the mounting holes
SD = Mat('accent', (40, 80, 190))          # the SD card
YELLOW = Mat('accent', (240, 200, 40))     # composite video jack
WHITE = Mat('accent', (236, 236, 230))     # audio jack
CAP = Mat('accent', (34, 40, 110))         # electrolytic capacitors
BUTTON = Mat('button', (60, 60, 66))       # reset button cap
LED = Mat('light', (240, 40, 30))          # power light

HX, HZ = 5.75, 4.5           # half size of the board
Y0 = 0.9                     # board underside (on the standoffs)
Y1 = Y0 + 0.16               # board top

m = Model('uzebox')


def part(x0, z0, x1, z1, h, col, top=None):
    """A box standing on the board."""
    faces = {'bottom': None}
    if top is not None:
        faces['top'] = top
    return m.box(x0, Y1, z0, x1, Y1 + h, z1, col, faces=faces)


# ---------------------------------------------------------------- board on standoffs
m.box(-HX, Y0, -HZ, HX, Y1, HZ, PCB)
for sx in (-1, 1):
    for sz in (-1, 1):
        cx, cz = sx * (HX - 0.4), sz * (HZ - 0.4)
        m.cylinder(cx, cz, 0.24, 0.0, Y0, BRASS, segments=6, top=False)
        m.cylinder(cx, cz, 0.3, Y1, Y1 + 0.02, BRASS, segments=10, bottom=False)
        m.cylinder(cx, cz, 0.14, Y1 + 0.02, Y1 + 0.04, HOLE, segments=8, bottom=False, side=HOLE)

# ---------------------------------------------------------------- SNES controller ports (front left)
for cx in (-4.0, -1.3):
    part(cx - 1.2, 2.3, cx + 1.2, HZ + 0.2, 1.55, PORT)
    # the opening: flat on the left, rounded on the right, as on the console
    w, h, yc = 0.95, 0.42, Y1 + 0.8
    pts = [(cx - w, yc - h), (cx + w - h, yc - h)] + arc(cx + w - h, yc, h, -90, 90, 6)[1:-1] + \
          [(cx + w - h, yc + h), (cx - w, yc + h)]
    m.decal_xy(pts, HZ + 0.2, HOLE, lift=0.02)
    m.decal_xy(rect(cx - w + 0.2, yc - 0.06, cx + w - 0.3, yc + 0.06), HZ + 0.2, PIN, lift=0.04)

# ---------------------------------------------------------------- ATmega644 (back left)
part(-5.1, -2.85, 0.3, -1.05, 0.3, CHIP)                       # socket
part(-5.0, -2.75, 0.2, -1.15, 0.62, CHIP)                      # the chip
for z0, z1 in ((-2.95, -2.75), (-1.15, -0.95)):                # its pins
    part(-4.95, z0, 0.15, z1, 0.42, PIN)

# ---------------------------------------------------------------- AD725, its crystal, a capacitor
part(1.1, -2.2, 2.3, -1.5, 0.25, CHIP)
slab(m, 2.9, -2.05, 4.0, -1.6, 0.22, Y1, Y1 + 1.2, PIN, seg=3)      # crystal (HC-49)
m.cylinder(4.5, -3.4, 0.38, Y1, Y1 + 1.15, CAP, segments=14, bottom=False)

# ---------------------------------------------------------------- back edge: RCA jacks, switch, DC jack
for cx, col in ((-3.4, YELLOW), (-1.8, WHITE)):
    part(cx - 0.6, -HZ - 0.1, cx + 0.6, -3.3, 1.2, CHIP)
    m.cylinder_z(cx, Y1 + 0.62, 0.42, -HZ - 0.65, -HZ - 0.1, col, segments=12, front=False)
    m.cylinder_z(cx, Y1 + 0.62, 0.17, -HZ - 0.67, -HZ - 0.65, HOLE, segments=8, front=False, side=HOLE)
part(1.6, -HZ - 0.1, 2.7, -3.0, 1.1, CHIP)                      # DC jack
m.cylinder_z(2.15, Y1 + 0.6, 0.3, -HZ - 0.12, -HZ - 0.1, HOLE, segments=10, front=False)
part(0.6, -HZ - 0.1, 1.3, -3.6, 0.6, CHIP)                      # slide switch

# ---------------------------------------------------------------- SD card slot (right) with a card
part(2.4, -0.6, 5.3, 3.4, 0.38, PIN)
m.decal_xy(rect(2.55, Y1 + 0.04, 5.15, Y1 + 0.34), 3.4, HOLE, lift=0.02)
m.prism(rect(2.65, 1.0, 5.05, HZ + 1.0), Y1 + 0.1, Y1 + 0.3, SD)

# ---------------------------------------------------------------- front middle: reset button, power light
part(0.8, 3.3, 1.5, 4.0, 0.35, CHIP)
m.cylinder(1.15, 3.65, 0.22, Y1 + 0.35, Y1 + 0.55, BUTTON, segments=10, bottom=False)
m.cylinder(1.15, 1.6, 0.17, Y1, Y1 + 0.4, LED, segments=10, bottom=False)
