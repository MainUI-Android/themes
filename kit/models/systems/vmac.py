# SPDX-License-Identifier: GPL-3.0-or-later
"""The original compact Apple Macintosh (128K, 1984) with its M0110 keyboard and mouse,
beige, fitted to the owner's poster photo of the three, low-poly.

Real size of the Macintosh 24.4 x 34.5 x 27.6 cm (W x H x D), the M0110 keyboard about
33.8 x 3.5 x 14.6 cm, the mouse 6.2 x 3.4 x 11 cm. What makes it read as the Macintosh:
  * the tall, narrow all-in-one beige case, its back tapering in, the carrying grip cut
    into the back of the top so the back corners stand up as two humps, the chin under the
    front sloping back to the recessed foot
  * the plain front: the big 9-inch screen high up in its sloping recess with only a narrow
    bezel above and beside it, the desktop on it (grey, the white menu bar, a window with
    its striped title bar, the disk and trash icons), the floppy slot below it at the
    right, the badge's place low at the left
  * the small keyboard without arrow keys or numeric pad in front of it, its keys a little
    darker than the case, and the boxy one-button mouse at its left, its button at the back
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import Mat, Model  # noqa: E402
from _japan_micros import desk_keyboard, rows  # noqa: E402
from _pc_phone import face_with_opening, rect, rr, rrect, sunk_frame  # noqa: E402
from _uk_micros import Slope, case, side_decal  # noqa: E402

SUBJECT = "Apple Macintosh 128K (1984) with its M0110 keyboard and mouse, beige"
REFS = ["user-supplied poster photo: Macintosh 128K with its keyboard and mouse, from the front left (sepia)",
        "user-supplied mural: Apple Macintosh (1984) with its keyboard, from the front right (tiny, blue background)"]
VIEW = (-30, 18)
FLAT = (-24, 20)
FOV = 22

BEIGE = Mat('shell', (216, 208, 186))      # case, keyboard, mouse
UNDER = Mat('shell', (176, 168, 148))
FOOT = Mat('trim', (150, 142, 124))        # the recessed foot
SEAM = Mat('trim', (172, 164, 144))
WALL = Mat('trim', (192, 184, 162))        # the screen recess's sloping walls
GLASS = Mat('screen', (54, 58, 58))        # the dark edge of the picture tube
DESK = Mat('screen', (178, 180, 184))      # the grey desktop
WHITE = Mat('accent', (240, 242, 240))     # menu bar, window, icons
TITLE = Mat('screen', (64, 66, 68))        # the window's title bar
SLOT = Mat('hole', (28, 26, 24))           # floppy slot, vents, ports
KEY = Mat('button', (174, 166, 146))       # key caps, a warm grey darker than the case
KWALL = Mat('trim', (160, 152, 132))
KFLOOR = Mat('hole', (70, 66, 58))

m = Model('vmac')

# ---------------------------------------------------------------- the Macintosh
HX, H = 12.2, 34.5
ZF, ZB = 13.8, -13.8
YF = 1.0                                   # top of the recessed foot
YC = 4.4                                   # the bezel's lower edge: the chin slopes back below it
YT = 33.0                                  # top of the flat front
ZS = ZF - 4.6                              # the seam: the back housing tapers in behind it
TAPER = 0.9                                # how much narrower each side is at the back
GX, GY, GZ = 7.6, H - 2.4, ZB + 6.0        # the carrying grip: half wide, floor, front wall
PROF = [(ZB, YF), (ZS, YF), (ZF - 1.3, YF), (ZF, YC), (ZF, YT), (ZF - 0.45, 34.1), (ZF - 1.5, H), (ZS, H),
        (GZ, H), (ZB + 3.6, H), (ZB + 2.7, 34.2), (ZB + 2.3, 33.2), (ZB + 2.15, GY)]
FRONT = 3                                  # the front face's edge, left to the opening below
GRIP = range(8, 12)                        # the edges the grip cuts through


def half(z):
    return HX if z >= ZS - 1e-6 else HX - TAPER * (ZS - z) / (ZS - ZB)


def sweep():
    """The case from its side profile, the back housing tapering in behind the seam, the
    grip cut out of the back of the top."""
    n = len(PROF)
    for i in range(n):
        if i == FRONT:
            continue
        (za, ya), (zb, yb) = PROF[i], PROF[(i + 1) % n]
        col = UNDER if i < 2 else BEIGE
        nrm = (0.0, zb - za, -(yb - ya)) if i < 2 else (0.0, -(zb - za), yb - ya)
        spans = ((-1.0, -GX / HX), (GX / HX, 1.0)) if i in GRIP else ((-1.0, 1.0),)
        for f0, f1 in spans:
            def x(f, z):
                return f * HX if abs(f) < 0.999 else f * half(z)
            m.polygon([(x(f0, za), ya, za), (x(f1, za), ya, za), (x(f1, zb), yb, zb), (x(f0, zb), yb, zb)], col,
                      normal=nrm)
    front = [p for p in PROF if p[0] >= ZS - 1e-6]
    rear = [p for p in PROF if p[0] <= ZS + 1e-6]
    k = TAPER / (ZS - ZB)
    for s in (1, -1):
        m.polygon([(s * half(z), y, z) for z, y in front], BEIGE, normal=(s, 0, 0))
        m.polygon([(s * half(z), y, z) for z, y in rear], BEIGE, normal=(s, 0, -k))
    # the grip: its floor, its front wall and its two ends
    zg = PROF[-1][0]
    m.polygon([(-GX, GY, zg), (GX, GY, zg), (GX, GY, GZ), (-GX, GY, GZ)], FOOT, normal=(0, 1, 0))
    m.polygon([(-GX, GY, GZ), (GX, GY, GZ), (GX, H, GZ), (-GX, H, GZ)], SEAM, normal=(0, 0, -1))
    end = [(GZ, GY), (GZ, H)] + PROF[9:]
    for s in (1, -1):
        m.polygon([(s * GX, y, z) for z, y in end], SEAM, normal=(-s, 0, 0))


sweep()
m.box(-HX + 1.0, 0.0, ZB + 0.9, HX - 1.0, YF, ZF - 2.0, FOOT, faces={'top': None, 'bottom': UNDER})

# the front, the screen's opening sunk into it
OUTER = rrect(-HX, YC, HX, YT, 0.02, 4)
OPEN = rrect(-10.5, 14.5, 10.5, 32.0, 1.2, 4)
TUBE = rrect(-9.4, 15.5, 9.4, 31.0, 0.9, 4)
ZG = ZF - 1.7
face_with_opening(m, OUTER, OPEN, ZF, BEIGE)
sunk_frame(m, [(ZF, OPEN), (ZG, TUBE)], WALL)
m.polygon([(x, y, ZG) for x, y in TUBE], GLASS, normal=(0, 0, 1))

# the desktop: grey, the menu bar, a window with its striped title bar, the disk and trash
m.decal_xy(rect(-9.0, 17.45, 9.0, 29.45), ZG, DESK)
m.decal_xy(rect(-9.0, 28.8, 9.0, 29.45), ZG, WHITE, lift=0.05)
m.decal_xy(rect(-7.4, 19.0, 3.2, 27.6), ZG, WHITE, lift=0.05)
for k in range(4):
    m.decal_xy(rect(-7.1, 26.62 + k * 0.22, 2.9, 26.72 + k * 0.22), ZG, TITLE, lift=0.08)
m.decal_xy(rect(-7.4, 26.3, 3.2, 26.4), ZG, TITLE, lift=0.08)
m.decal_xy(rect(6.3, 26.4, 7.7, 27.8), ZG, WHITE, lift=0.05)        # disk
m.decal_xy(rect(6.5, 18.0, 7.5, 19.5), ZG, WHITE, lift=0.05)        # trash

# the floppy slot under the screen, at the right
m.decal_xy(rr(1.8, 10.15, 10.4, 11.35, 0.3), ZF, SEAM)
m.decal_xy(rect(2.1, 10.5, 10.1, 11.0), ZF, SLOT, lift=0.05)
# the badge's place low at the left (no logo)
m.decal_xy(rr(-8.2, 6.0, -7.0, 7.3, 0.3), ZF, SEAM)

# the seam between the front bezel and the back housing
m.decal_xz(rect(-HX, ZS - 0.1, HX, ZS), H, SEAM)
for s in (-1, 1):
    side_decal(m, s * HX, rect(ZS - 0.1, YF, ZS, H), SEAM, lift=0.02)

# vents and ports in the back
back = Slope((ZB, YF), (ZB + 2.15, GY))
for k in range(16):
    x = -9.0 + k * 1.2
    back.poly(m, [(x, 21.0, 0.03), (x, 29.0, 0.03), (x + 0.45, 29.0, 0.03), (x + 0.45, 21.0, 0.03)], SLOT)
for x0, x1 in ((-9.0, -6.0), (-5.0, -2.5), (-1.5, 1.0), (2.0, 5.5), (7.0, 9.0)):
    back.poly(m, [(x0, 1.5, 0.03), (x1, 1.5, 0.03), (x1, 3.0, 0.03), (x0, 3.0, 0.03)], SLOT)

# ---------------------------------------------------------------- the M0110 keyboard in front
P = 1.9
KEYS = rows([
    (4, 0.0, [1] * 13 + [2]),                         # ` 1 .. = Backspace
    (3, 0.0, [1.5] + [1] * 12 + [1.5]),               # Tab Q .. ] \
    (2, 0.0, [1.75] + [1] * 11 + [2.25]),             # Caps Lock A .. ' Return
    (1, 0.0, [2.25] + [1] * 10 + [2.75]),             # Shift Z .. / Shift
    (0, 0.0, [1.5, 1.5, 9.0, 1.5, 1.5]),              # Option Command space Enter Option
])
KZF = ZF + 5.0 + 14.6
desk_keyboard(m, 16.9, KZF, 14.6, 2.0, 3.4, KEYS, [(0, 15, 0, 5)], -7.5 * P, {'k': KEY},
              BEIGE, UNDER, KWALL, KFLOOR, ku0=1.7, v1=0.5)

# ---------------------------------------------------------------- the mouse, at the keyboard's left
MX, MZ = -28.0, KZF - 2.6
MPROF = [(MZ - 5.5, 0.0), (MZ + 5.5, 0.0), (MZ + 5.5, 1.6), (MZ + 4.7, 2.9), (MZ - 4.8, 3.4),
         (MZ - 5.5, 2.7)]
n0 = len(m.tris)
case(m, MPROF, 3.1, BEIGE, cols={0: UNDER}, lean=0.25)
top = Slope((MZ + 4.7, 2.9), (MZ - 4.8, 3.4))
top.decal(m, rect(-2.55, top.length - 3.9, 2.55, top.length - 0.25), KWALL)
top.decal(m, rect(-2.4, top.length - 3.75, 2.4, top.length - 0.4), KEY, lift=0.04)
m.transform(range(n0, len(m.tris)), Model.move(MX, 0.0, 0.0))
