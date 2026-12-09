# SPDX-License-Identifier: GPL-3.0-or-later
"""IBM Personal Computer 5150 (1981) with the 5151 monochrome display on top and the
83-key Model F keyboard in front, fitted to the owner's poster photo of the three, low-poly.

Real size of the system unit 50 x 14.2 x 40.6 cm (W x H x D), the 5151 display about
36 x 28 x 35 cm, the keyboard about 49.5 x 5.5 x 20.5 cm. What makes it read as the IBM PC:
  * the wide, low, plain grey-beige box with the display standing on it, a little back from
    its front: the badge's place at the left of the front with the grille of upright slots
    below it, the two black full-height 5.25-inch drives side by side filling the right half
    high up, each with its slot and its light lever across the middle
  * the big red power switch at the back of the right side
  * the boxy 5151: its rim standing out round the front, the dark screen sunk deep into the
    left of the front, a column at the right with the badge's place at the top and the two
    knobs below, the back narrowing and its bottom rising towards the back, a shadow gap
    under it; a DOS prompt in green on the screen
  * the heavy keyboard in front, turned a little, with its wide rounded front edge: the two columns of dark grey
    function keys in a well of their own at the left, the light typewriter keys with the
    dark grey modifiers at both ends, the numeric pad at the right
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import Mat, Model  # noqa: E402
from _nintendo_handheld import loft, rrect  # noqa: E402
from _pc_phone import circle, face_with_opening, rect, sunk_frame  # noqa: E402
from _pc_photo import kb_case, plinth, rows, slots  # noqa: E402
from _uk_micros import back_decal, side_decal  # noqa: E402

SUBJECT = "IBM PC 5150 (1981) with the 5151 monochrome display and the Model F keyboard, grey-beige"
REFS = ["user-supplied poster photo: IBM PC 5150 with its 5151 display and keyboard, from the front left (sepia)",
        "user-supplied mural: IBM PC 5150 with its display and keyboard, from the front left (tiny, blue background)"]
VIEW = (-28, 18)
FLAT = (-22, 24)
FOV = 24

BEIGE = Mat('shell', (216, 211, 196))      # system unit, display, keyboard case
UNDER = Mat('shell', (176, 171, 158))
SEAM = Mat('trim', (168, 163, 148))
BADGE = Mat('label', (72, 74, 80))         # the badges' places (no logo)
GRILLE = Mat('hole', (60, 58, 54))
DRIVE = Mat('trim', (38, 38, 40))          # black drive fronts
SLOT = Mat('hole', (12, 12, 14))
LEVER = Mat('button', (206, 204, 196))     # the drive door levers
SWITCH = Mat('button', (196, 40, 34))      # the big red switch
PORT = Mat('hole', (30, 30, 32))
WALL = Mat('trim', (150, 146, 132))        # walls of the screen's opening
GLASS = Mat('screen', (48, 56, 52))        # the dark picture tube
TEXT = Mat('accent', (84, 232, 130))       # green phosphor
KNOB = Mat('button', (64, 62, 58))
GAP = Mat('trim', (70, 68, 62))            # the shadow gap under the display
KEY = Mat('button', (214, 210, 198))       # typewriter keys
GREY = Mat('button', (124, 122, 116))      # function keys and modifiers
KWALL = Mat('trim', (150, 146, 132))
KFLOOR = Mat('hole', (52, 50, 46))

m = Model('dos')

# ---------------------------------------------------------------- system unit
SX, SH = 25.0, 14.2
ZB, ZF = -20.3, 20.3
m.box(-SX, 0.0, ZB, SX, SH, ZF, BEIGE, faces={'bottom': UNDER})
# the front bezel's seam to the cover, round the top and sides
m.decal_xz(rect(-SX, ZF - 1.5, SX, ZF - 1.38), SH, SEAM)
for s in (-1, 1):
    side_decal(m, s * SX, rect(ZF - 1.5, 0.0, ZF - 1.38, SH), SEAM, lift=0.02)
# the badge's place and the grille of upright slots below it, at the left
m.decal_xy(rect(-21.6, 7.1, -18.5, 10.1), ZF, BADGE)
slots(m, -21.8, -9.0, 3.0, 5.9, ZF, 16, GRILLE, frac=0.45)
# two full-height floppy drives side by side on the right, high up
DY0, DY1 = 3.5, 12.2
for x0 in (-8.4, 6.6):
    x1 = x0 + 14.6
    m.decal_xy(rect(x0 - 0.25, DY0 - 0.25, x1 + 0.25, DY1 + 0.25), ZF, SEAM)
    m.decal_xy(rect(x0, DY0, x1, DY1), ZF, DRIVE, lift=0.04)
    m.decal_xy(rect(x0 + 1.2, 9.7, x1 - 1.2, 10.15), ZF, SLOT, lift=0.07)
    cx = (x0 + x1) / 2
    m.box(cx - 1.7, 6.9, ZF, cx + 1.7, 7.95, ZF + 0.6, LEVER, faces={'back': None})
# the big red switch at the back of the right side
side_decal(m, SX, rect(ZB + 3.4, 5.2, ZB + 7.4, 10.2), PORT)
m.box(SX, 5.8, ZB + 3.9, SX + 1.1, 9.6, ZB + 6.9, SWITCH, faces={'left': None})
# back: the power supply's fan grille and socket, the expansion slots, the keyboard socket
for k in range(7):
    back_decal(m, ZB, rect(14.0 + k * 1.2, 4.0, 14.6 + k * 1.2, 11.5), PORT)
for k in range(5):
    back_decal(m, ZB, rect(-21.0 + k * 2.5, 2.0, -19.8 + k * 2.5, 12.6), PORT)
back_decal(m, ZB, rect(4.0, 2.0, 7.0, 4.4), PORT)
back_decal(m, ZB, rect(-6.6, 3.0, -4.6, 5.0), PORT)

# ---------------------------------------------------------------- the 5151 display on top
MW, MH, MD = 37.5, 28.4, 35.0
MX = 0.0
MZ = ZF - 7.5                                   # the front of its rim
MY = SH + 0.9                                   # it stands on a recessed base (the shadow gap)
n0 = len(m.tris)
plinth(m, -MW / 2 + 2.5, MW / 2 - 2.5, MZ - 24.0, MZ - 2.5, SH, MY, GAP)
hw = MW / 2


def ring(z, x0, x1, y0, y1, r):
    return [(x, y, z) for x, y in rrect(x0, y0, x1, y1, (r, r, 0.6, 0.6), 4)]


# the shell: full size for its front 17 cm, then narrowing to the back, its bottom rising
rings = [ring(MZ, -hw, hw, MY, MY + MH, 1.6), ring(MZ - 26.0, -hw, hw, MY, MY + MH, 1.6),
         ring(MZ - MD, -hw + 3.0, hw - 3.0, MY + 8.0, MY + MH - 1.0, 1.6)]
loft(m, rings, BEIGE, cap0=False, cap1=True)
# the front: the rim, and inside it the panel sunk 0.9 cm
RIM = rrect(-hw + 1.3, MY + 2.6, hw - 1.3, MY + MH - 1.3, (0.6, 0.6, 0.3, 0.3), 4)
face_with_opening(m, [(x, y) for x, y, _ in rings[0]], RIM, MZ, BEIGE)
PZ = MZ - 0.9
SCR = rrect(-hw + 2.0, MY + 3.4, hw - 9.6, MY + MH - 2.2, 0.8, 4)
TUBE = rrect(-hw + 3.2, MY + 4.5, hw - 10.8, MY + MH - 3.3, 1.2, 4)
ZG = PZ - 2.6
sunk_frame(m, [(MZ, RIM), (PZ, RIM)], BEIGE)
face_with_opening(m, RIM, SCR, PZ, BEIGE)
sunk_frame(m, [(PZ, SCR), (ZG, TUBE)], WALL)
m.polygon([(x, y, ZG) for x, y in TUBE], GLASS, normal=(0, 0, 1))
# a DOS prompt and its cursor
TY = MY + MH - 7.6
m.decal_xy(rect(-hw + 5.6, TY, -hw + 8.6, TY + 1.1), ZG, TEXT)
m.decal_xy(rect(-hw + 9.2, TY, -hw + 10.6, TY + 0.4), ZG, TEXT)
# the control column at the right: the badge's place at the top, the two knobs below
CX0, CX1 = hw - 8.7, hw - 2.0
m.decal_xy(rect(CX0, MY + 3.4, CX1, MY + MH - 2.2), PZ, SEAM)
m.decal_xy(rect(CX0 + 0.2, MY + 3.6, CX1 - 0.2, MY + MH - 2.4), PZ, BEIGE, lift=0.04)
CXM = (CX0 + CX1) / 2
m.decal_xy(rect(CXM - 1.3, MY + 22.4, CXM + 1.3, MY + 24.0), PZ, BADGE, lift=0.06)
for ky in (MY + 13.4, MY + 11.1):
    m.cylinder_z(CXM + 0.5, ky, 0.95, PZ, PZ + 1.0, KNOB, segments=14, back=False)
m.transform(range(n0, len(m.tris)), Model.move(MX, 0.0, 0.0))

# ---------------------------------------------------------------- the Model F keyboard in front
KEYS = rows([
    (0, 0.0, [(1, 'm'), (1, 'm')]), (1, 0.0, [(1, 'm'), (1, 'm')]), (2, 0.0, [(1, 'm'), (1, 'm')]),
    (3, 0.0, [(1, 'm'), (1, 'm')]), (4, 0.0, [(1, 'm'), (1, 'm')]),           # F1 .. F10
    (4, 2.5, [(1, 'm')] + [1] * 12 + [(2, 'm')]),                              # Esc 1 .. = Backspace
    (3, 2.5, [(1.5, 'm')] + [1] * 12),                                         # Tab Q .. ]
    (2, 2.5, [(1.75, 'm')] + [1] * 12 + [(1.25, 'm', 2)]),                     # Ctrl A .. ` Enter
    (1, 2.5, [(1.25, 'm')] + [1] * 11 + [(1.75, 'm'), (1, 'm')]),             # Shift \ Z .. / Shift PrtSc
    (0, 3.5, [(1.5, 'm'), 10.0, (1.5, 'm')]),                                  # Alt space Caps Lock
    (4, 18.0, [(2, 'm'), (2, 'm')]),                                           # Num Lock, Scroll Lock
    (3, 18.0, [(1, 'm')] * 4),                                                 # 7 8 9 -
    (2, 18.0, [(1, 'm')] * 3), (1, 18.0, [(1, 'm')] * 3),                      # 4 5 6, 1 2 3
    (0, 18.0, [(2, 'm'), (1, 'm'), (1, 'm', 3)]),                              # 0 . +
])
P = 1.9
KD = 20.5
KZF = ZF + 1.5 + KD
n0 = len(m.tris)
kf = kb_case(m, 24.75, KZF, KD, 3.2, 5.6, KEYS, [(0, 2, 0, 5), (2.5, 17.5, 0, 5), (18, 22, 0, 5)], -11 * P, 6.2,
        {'k': KEY, 'm': GREY}, BEIGE, UNDER, KWALL, KFLOOR, nose=2.0, back=0.8)
# the badge's place at the back left, behind the function keys
kf.decal(m, rect(-22.6, kf.length - 2.6, -19.4, kf.length - 1.4), BADGE)
# turned a little, its right end back, as it lies in the photos
KC = KZF - KD / 2
for f in (Model.move(0.0, 0.0, -KC), Model.rot_y(6.0), Model.move(3.0, 0.0, KC + 2.6)):
    m.transform(range(n0, len(m.tris)), f)
