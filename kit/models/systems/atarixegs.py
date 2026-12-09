# SPDX-License-Identifier: GPL-3.0-or-later
"""Atari XE Game System (XEGS, 1987), light grey, with its keyboard, low-poly.

Console about 29.5 x 7.0 x 22.0 cm, keyboard 37.6 x 3.6 x 14.0 cm (W x H x D), the
keyboard pushed up against the console's front as in the reference picture. What makes
it read as the XEGS:
  * a compact warm light grey console with a big flat top: the cartridge slot in a
    raised frame on it, a little left of the middle; across its front a narrow sloping
    panel with the big POWER button at the left and the four pastel console keys
    (green, peach, pink, lavender) in a row at the right
  * the detachable keyboard in front, wider than the console: a thin light grey wedge
    with light cream keys, four rows and the space bar, staggered like a typewriter's
    (the Atari 800's layout)
  * the two joystick ports in the console front and the keyboard socket in its left side
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import Mat, Model  # noqa: E402
from _atari import ATARI8_KEYS, Slope, de9, front_decal, keyboard, keycap, rect, rows, side_decal, sweep  # noqa: E402

SUBJECT = "Atari XE Game System (XEGS, 1987), light grey, with its keyboard"
REFS = ["chart crops: Atari XEGS console on its keyboard, and the keyboard alone (owner-supplied, refs/atarixegs/1.png, 2.png)"]
VIEW = (28, 32)
FLAT = (0, 44)

CASE = Mat('shell', (178, 176, 166))      # warm light grey case
PANEL = Mat('shell2', (150, 148, 140))    # button panel and slot frame
WALL = Mat('trim', (112, 110, 104))       # keyboard well walls, seams
FLOOR = Mat('hole', (92, 90, 84))         # between the keys
KEY = Mat('button', (222, 220, 206))      # light cream-grey keys
BUTTON = Mat('button', (196, 194, 184))   # power button
COLOURS = [Mat('accent', c) for c in ((206, 214, 186), (232, 212, 186), (226, 196, 196), (194, 196, 216))]
HOLE = Mat('hole', (22, 22, 26))          # slot, ports, socket
LED = Mat('light', (230, 40, 34))

m = Model('atarixegs')

# ---------------------------------------------------------------- console
CX, CR = 14.75, 0.7                         # half width, end rounding
CXI = CX - CR
CZF, CZB = 3.0, -19.0                       # front / back
PAN_A, PAN_B = (CZF - 0.4, 4.9), (-1.9, 6.6)    # the sloping button panel (z, y)
CPROF = [(CZB, 0.0), (CZF, 0.0), (CZF, 3.3), PAN_A, PAN_B, (CZB + 0.5, 7.0), (CZB, 6.5)]
sweep(m, CPROF, CX, CASE, skip={3, 4}, r=CR)

p = Slope(PAN_A, PAN_B)
p.well(m, -CXI, CXI, 0, p.length, (-CX + 1.2, CX - 1.2, 0.7, p.length - 0.6, 0.12), CASE, WALL, PANEL)
# POWER (large) at the left; RESET, OPTION, SELECT, START in a row
pu = p.length / 2


def button(x0, x1, u0, u1, col):
    keycap(m, p, rect(x0, u0, x1, u1), -0.12, 0.45, col, inset=0.15)


button(-12.2, -8.4, pu - 1.6, pu + 1.6, BUTTON)
p.decal(m, rect(-7.4, pu + 0.9, -6.8, pu + 1.5), LED)
for i in range(4):
    x = -1.0 + i * 3.4
    button(x, x + 2.8, pu - 1.1, pu + 1.1, COLOURS[i])

# top: the raised cartridge slot frame
t = Slope(PAN_B, (CZB + 0.5, 7.0))
SU0, SU1 = 3.2, 9.8
t.rect(m, -CXI, CXI, 0, t.length, 0, CASE)
t.block(m, -9.4, 5.0, SU0, SU1, 0, 0.6, PANEL)
t.decal(m, rect(-6.8, 5.7, 2.4, 7.3), HOLE, lift=0.63)
# seam between the panel and the top
t.decal(m, rect(-CXI, 0, CXI, 0.3), WALL, lift=0.02)

# front: joystick ports; left side: keyboard socket
for cx in (-6.0, 6.0):
    front_decal(m, CZF, de9(cx, 1.6, 2.9, 1.15), HOLE)
side_decal(m, -CX, rect(-9.0, 2.2, -6.6, 3.6), HOLE)

# ---------------------------------------------------------------- keyboard
KX, KR = 18.8, 0.6
KXI = KX - KR
KZF, KZB = 17.0, 3.0
KA, KB = (KZF - 0.5, 1.6), (KZB + 0.9, 3.6)
KPROF = [(KZB, 0.0), (KZF, 0.0), (KZF, 1.1), KA, KB, (KZB, 3.4)]
sweep(m, KPROF, KX, CASE, skip={3}, r=KR)
k = Slope(KA, KB)
P = 1.85
kw0 = -15 * P / 2 - 0.35
k.well(m, -KXI, KXI, 0, k.length, (kw0, -kw0, 0.6, 0.6 + 5 * P + 0.5, 0.3), CASE, WALL, FLOOR)
keyboard(m, k, rows(ATARI8_KEYS), kw0 + 0.25, 0.85, -0.3, 0.5, {'k': KEY}, pitch=P)
