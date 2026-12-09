# SPDX-License-Identifier: GPL-3.0-or-later
"""Nintendo Entertainment System (NES-001), the North American front-loader, low-poly.

Real size 25.4 x 8.9 x 20.3 cm (W x H x D). Proportions, layout and colours follow the owner's
studio photo (2.jpg, from the front right, with its controller beside it); the details it
cannot show come from the hardware's known layout. What makes it read as the NES:
  * a flat, square-edged box in two greys: the warm light grey upper shell over the top, the
    sides and the upper front, the mid grey lower band (about half the height) all round, set
    in a little under it and bevelled in at the floor, steeply at the ends
  * the near-black strip near the right end of the front, about as wide as the grey beyond it:
    from the floor, with the two controller ports at its foot, up the front and 3.3 cm back
    over the top edge
  * behind it on the top, the darker ribbed band running back to a black block at the back
    edge; flat grey on both sides of it
  * the hinged cartridge door from 3 cm in from the left end almost to the strip: an
    L-shaped flap, its front reaching from the top edge down to just above the lower band and
    its top part 4 cm back over the top, outlined by a groove
  * lower left front: the red power LED, then POWER and RESET, grey buttons in a shallow recess
  * the AV jacks (yellow video, red audio) on the right side toward the back, RF out, channel
    switch and power jack on the back

Behind the door: a dark panel with the cartridge slot and the well the Game Pak slides into.
The door is the moving part "door", hinged at the back edge of its top part (y H, z ZD).
"""
from model import Mat, Model  # noqa: E402
from models import module  # noqa: E402

E = module('_nintendo_8bit')
N = module('_nintendo_home')

SUBJECT = "Nintendo Entertainment System (NES-001), the North American front-loader, two-tone grey"
REFS = ["user-supplied studio photo 2.jpg: NES-001 with its controller, from the front right, on white",
        "user-supplied lineup photo 1.png: the same view, tiny"]
VIEW = (30, 30)
FLAT = (20, 40)

LIGHT = Mat('shell', (205, 203, 195))     # upper shell, door, the ribs
LOWER = Mat('shell2', (112, 111, 112))       # lower band
GROOVE = Mat('trim', (128, 128, 126))     # the groove round the door
STRIPE = Mat('accent', (52, 52, 55))      # the black strip, its cap and the block at the back
TRAY = Mat('trim', (120, 120, 118))       # the floor between the ribs
VENT = Mat('hole', (12, 12, 14))          # port openings, the slot's well
PANEL = Mat('trim', (86, 86, 88))         # the recess round POWER / RESET, jack plates
PORT = Mat('trim', (70, 70, 74))          # controller port rims
BUTTON = Mat('button', (104, 103, 100))      # POWER, RESET
LED = Mat('light', (226, 34, 30))         # power LED
INNER = Mat('hole', (58, 58, 62))         # the panel behind the door, inside the shell
METAL = Mat('metal', (176, 176, 182))     # jack pins, RF connector
VIDEO = Mat('accent', (230, 190, 40))     # the video jack's ring
AUDIO = Mat('accent', (200, 40, 35))      # the audio jack's ring

HX, HZ, H = 12.7, 10.15, 8.9      # half width, half depth, height
SEAM = 4.4                        # top of the lower band
IN = 0.15                         # the lower band is set in this much under the upper shell
LX, LZ = HX - IN, HZ - IN
CH, CI, CE = 1.6, 0.45, 1.2       # bevel at the floor: height, inset at the front and back, at the ends

BX0, BX1 = 4.3, 8.7               # the black strip
ZC = HZ - 3.3                     # back edge of its cap over the top
ZB = -HZ + 3.0                    # front edge of the black block at the back
G = 0.4                           # flat margin round the ribbed tray
RX0, RX1, ZR0, ZR1 = BX0 + G, BX1 - G, ZC - G, ZB + G
VD = 0.18                         # tray depth (the ribs' tops are flush with the top)

DX0, DX1 = -9.7, BX0 - 0.25       # door
DY0 = SEAM + 0.9                  # its bottom edge on the front
ZD = HZ - 4.0                     # back edge of its top part (the hinge line)
T = 0.3                           # its thickness
ZI, YI = HZ - T, H - T            # the panel and the floor behind it

CX = (DX0 + DX1) / 2              # the cartridge slot (12.0 cm Game Pak, 0.1 cm play)
SX0, SX1 = CX - 6.1, CX + 6.1
SY0, SY1 = DY0 + 0.35, YI - 0.3   # the well's floor and roof
SO = SY0 + 1.35                   # bottom edge of the slot opening
SZ0 = -3.8                        # back wall of the well

m = Model('nes')


def top(x0, x1, z0, z1, col):
    m.decal_xz([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], H, col, lift=0)


def front(x0, x1, y0, y1, col, z=HZ, lift=0):
    m.decal_xy([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z, col, lift=lift)


# ------------------------------------------------------------ lower band
rect = lambda i, k: [(-HX + i, -HZ + k), (HX - i, -HZ + k), (HX - i, HZ - k), (-HX + i, HZ - k)]  # noqa: E731
rings = [[(x, y, z) for x, z in rect(i, k)] for i, k, y in ((IN + CE, IN + CI, 0.0), (IN, IN, CH), (IN, IN, SEAM))]
N.loft(m, rings, LOWER, cap0=True, cap1=False)

# ------------------------------------------------------------ upper shell
# sides and back, the front round the door's notch, the top tiled round the notch and the tray
m.quad((-HX, SEAM, -HZ), (-HX, SEAM, HZ), (-HX, H, HZ), (-HX, H, -HZ), LIGHT)
m.quad((HX, SEAM, HZ), (HX, SEAM, -HZ), (HX, H, -HZ), (HX, H, HZ), LIGHT)
m.quad((HX, SEAM, -HZ), (-HX, SEAM, -HZ), (-HX, H, -HZ), (HX, H, -HZ), LIGHT)
front(-HX, DX0, SEAM, H, LIGHT)
front(DX0, DX1, SEAM, DY0, LIGHT)
front(DX1, BX0, SEAM, H, LIGHT)
front(BX1, HX, SEAM, H, LIGHT)
front(BX0, BX1, SEAM, H, STRIPE)

top(-HX, DX0, -HZ, HZ, LIGHT)
top(DX0, DX1, -HZ, ZD, LIGHT)
top(DX1, BX0, -HZ, HZ, LIGHT)
top(BX1, HX, -HZ, HZ, LIGHT)
top(BX0, BX1, ZC, HZ, STRIPE)
top(BX0, BX1, -HZ, ZB, STRIPE)
top(BX0, RX0, ZB, ZC, LIGHT)
top(RX1, BX1, ZB, ZC, LIGHT)
top(RX0, RX1, ZR0, ZC, LIGHT)
top(RX0, RX1, ZB, ZR1, LIGHT)

# the ribbed tray: walls, floor and ribs; their tops flush with the top
E.inward(m, m.box(RX0, H - VD, ZR1, RX1, H, ZR0, LIGHT, faces={'top': None, 'bottom': None}))
E.ribs_xz(m, RX0, RX1, ZR0, ZR1, 19, H - VD, VD, LIGHT, TRAY, fill=0.7)

# the door's notch: its walls, the floor under its top part, the panel with the slot, the well
m.quad((DX0, DY0, HZ), (DX0, DY0, ZD), (DX0, H, ZD), (DX0, H, HZ), LIGHT)
m.quad((DX1, DY0, ZD), (DX1, DY0, HZ), (DX1, H, HZ), (DX1, H, ZD), LIGHT)
m.quad((DX0, DY0, HZ), (DX1, DY0, HZ), (DX1, DY0, ZI), (DX0, DY0, ZI), LIGHT)
m.quad((DX0, YI, ZI), (DX1, YI, ZI), (DX1, YI, ZD), (DX0, YI, ZD), INNER)
m.decal_xy([(DX0, DY0), (DX1, DY0), (DX1, SO), (DX0, SO)], ZI, INNER, lift=0)
m.decal_xy([(DX0, SY1), (DX1, SY1), (DX1, YI), (DX0, YI)], ZI, INNER, lift=0)
m.decal_xy([(DX0, SO), (SX0, SO), (SX0, SY1), (DX0, SY1)], ZI, INNER, lift=0)
m.decal_xy([(SX1, SO), (DX1, SO), (DX1, SY1), (SX1, SY1)], ZI, INNER, lift=0)
E.inward(m, m.box(SX0, SY0, SZ0, SX1, SY1, ZI, VENT, faces={'front': None}))

# the groove round the door, on the shell (it stays when the door opens)
g = 0.16
front(DX0 - g, DX1 + g, DY0 - g, DY0, GROOVE, lift=0.02)
front(DX0 - g, DX0, DY0, H, GROOVE, lift=0.02)
front(DX1, DX1 + g, DY0, H, GROOVE, lift=0.02)
m.decal_xz([(DX0 - g, ZD), (DX1 + g, ZD), (DX1 + g, ZD - g), (DX0 - g, ZD - g)], H, GROOVE)
m.decal_xz([(DX0 - g, HZ), (DX0, HZ), (DX0, ZD), (DX0 - g, ZD)], H, GROOVE)
m.decal_xz([(DX1, HZ), (DX1 + g, HZ), (DX1 + g, ZD), (DX1, ZD)], H, GROOVE)

# ------------------------------------------------------------ the strip's foot and the ports
# a black block flush with the upper front, over the lower band and its bevel
m.extrude_yz([(LZ - 0.6, 0), (HZ - 0.45, 0), (HZ, 0.6), (HZ, SEAM), (LZ - 0.6, SEAM)], BX0, BX1, STRIPE)
# controller ports 1 and 2: a rim with one corner cut, the opening in it
pw, pg = 1.55, 0.45
for x0 in ((BX0 + BX1) / 2 - pg / 2 - pw, (BX0 + BX1) / 2 + pg / 2):
    x1, y0, y1, c = x0 + pw, 1.0, 3.4, 0.5
    m.decal_xy([(x0, y0), (x1, y0), (x1, y1 - c), (x1 - c, y1), (x0, y1)], HZ, PORT)
    k = 0.22
    m.decal_xy([(x0 + k, y0 + k), (x1 - k, y0 + k), (x1 - k, y1 - c - k * 0.4), (x1 - c - k * 0.4, y1 - k),
                (x0 + k, y1 - k)], HZ, VENT, lift=0.04)

# ------------------------------------------------------------ POWER, RESET, the LED
m.decal_xy([(-11.4, 1.2), (-4.3, 1.2), (-4.3, 3.4), (-11.4, 3.4)], LZ, PANEL)
m.decal_xy([(-10.95, 2.4), (-10.45, 2.4), (-10.45, 2.8), (-10.95, 2.8)], LZ, LED, lift=0.04)
for x0 in (-9.9, -7.1):
    m.box(x0, 1.6, LZ, x0 + 2.3, 2.9, LZ + 0.1, BUTTON, faces={'back': None})

# ------------------------------------------------------------ sides and back
# right side: the AV jacks (video, audio) in a dark plate
E.side(m, LX, 1, -7.2, 1.6, -3.6, 2.9, PANEL)
for zc, ring in ((-6.3, VIDEO), (-4.5, AUDIO)):
    m.cylinder_x(zc, 2.25, 0.42, LX, LX + 0.06, ring, segments=10)
    m.cylinder_x(zc, 2.25, 0.2, LX + 0.06, LX + 0.08, VENT, segments=8)
# back, lower band: RF out, the channel switch, the power jack
E.back(m, -LZ, -9.6, 0.9, -7.6, 2.5, PANEL)
m.cylinder_z(-8.6, 1.7, 0.35, -LZ - 0.25, -LZ, METAL, segments=10)
E.back(m, -LZ, -6.6, 1.3, -5.6, 2.1, VENT)
E.back(m, -LZ, 7.4, 1.0, 9.2, 2.4, PANEL)
m.cylinder_z(8.3, 1.7, 0.32, -LZ - 0.04, -LZ, VENT, segments=10)

# ------------------------------------------------------------ the door
# L-shaped: a top part flush with the top, a front part flush with the front, filling its
# notch exactly. Hinge: the back edge of the top part (y H, z ZD), axis X.
with m.part('door'):
    a, b = DX0, DX1
    m.box(a, YI, ZD, b, H, HZ, LIGHT, faces={'bottom': INNER, 'back': GROOVE, 'left': GROOVE, 'right': GROOVE})
    m.box(a, DY0, ZI, b, YI, HZ, LIGHT, faces={'top': None, 'bottom': GROOVE, 'back': INNER,
                                               'left': GROOVE, 'right': GROOVE})
