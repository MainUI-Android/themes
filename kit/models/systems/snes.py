# SPDX-License-Identifier: GPL-3.0-or-later
"""Super Nintendo Entertainment System (North American SNS-001), low poly.

Real size 20.0 wide x 24.2 deep x 7.2 tall, from a studio photo of the console with its
pad (front right, looking down). What makes it read as the North American SNES:

  * a light grey box, square-edged with rounded top edges, on an inset ribbed skirt,
    a parting line running round it
  * the raised cartridge housing in the middle of the back half, its front a slanted face
    (the logo's place, left plain) and the slot with its two dust flaps on top
  * in front of it a lower deck the full width of the console, stepping down from the rear
    block in curved shoulders at the sides; on it the two purple sliders, POWER on the
    left module and RESET on the right, pushed back against the slanted face, and between
    them the darker grey EJECT plate in its recess
  * grooves down the front between the modules and the end blocks, the two controller
    ports (flat at the left, round at the right) under the sliders, below the parting
    line, the power light high at the far left

Moving parts: 'flap_front' and 'flap_back', the slot's dust flaps, hinged on the slot's
long edges; they swing down into it when a cartridge goes in.

Slot: a cartridge (13.0 x 2.0 cm, label to +Z) goes straight down, centred on x = 0,
z = SLOT_Z; its lower SEAT cm go in.
"""
import math

from model import Mat, Model  # noqa: E402

SUBJECT = "Super Nintendo Entertainment System (North American SNS-001), grey with purple sliders"
REFS = ["user-supplied lineup photo: North American SNES with its controller, studio photo on white",
        "user-supplied lineup photo: North American SNES with its pad (small)"]
VIEW = (28, 30)
FLAT = (20, 42)
FOV = 22

BODY = Mat('shell', (204, 203, 209))      # light grey shell
FLAP = Mat('shell', (190, 190, 197))      # dust flaps, a little darker than the shell
SKIRT = Mat('shell2', (180, 179, 186))    # the inset ribbed skirt
EJECT = Mat('button', (172, 170, 176))    # eject plate
SEAM = Mat('trim', (128, 127, 136))       # grooves and parting lines
RIB = Mat('trim', (140, 139, 148))        # skirt ribs, back vents
PURPLE = Mat('accent', (116, 92, 174))    # power / reset sliders
PURPLE_D = Mat('accent', (92, 70, 150))   # the sliders' finger grooves
PORT = Mat('hole', (54, 54, 60))          # controller port rims
PIN = Mat('hole', (24, 24, 28))           # pin holes, slot cavity, back sockets
PORT_IN = Mat('trim', (176, 175, 182))    # the port's plastic insert
LED = Mat('light', (170, 32, 30))

m = Model('snes')

# ------------------------------------------------------------ dimensions
W2 = 10.0                   # half width
ZB, ZF = -12.1, 12.1        # back, front
HK = 0.85                   # top of the inset skirt
INS = 0.4                   # skirt inset
HS = 3.7                    # parting line
HF = 6.1                    # front deck
HR = HP = 7.2               # rear block and cartridge housing top (flush)
R = 0.45                    # rounding of the front top edges
CB = 0.9                    # rounding of the back top edge
PX = 7.0                    # half width of the housing
CX = 1.85                   # half width of the eject recess (inner front grooves)
MX = 6.9                    # outer front grooves (modules | end blocks)
ZL1, ZL0 = 2.4, -0.1        # slanted face: bottom edge (on the deck), top edge
ZR = -3.5                   # front edge of the rear block's top (the housing reaches out of it)
ZS, ZSL = ZL1, ZL1 - ZR     # shoulders: where they leave the deck, how long they are
HC = HF - 0.55              # eject recess floor
ZE1 = ZF - 1.6              # front end of the eject recess

# slot: fits the cartridge (x -6.5..6.5, z -1.0..1.0 around its centre)
SLOT_Z = -1.8
SX = 6.65                   # half width of the opening
SZ = 1.25                   # half depth (room for the open flaps)
SEAT = 4.2                  # how far the cartridge goes in
FLOOR = HP - SEAT - 0.05    # cavity floor
FT = 0.15                   # flap thickness


def arc(cz, cy, r, a0, a1, n):
    return [(cz + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


FRONT_TOP = arc(ZF - R, HF - R, R, 0, 90, 3)                    # (z, y), front face to deck
BACK_TOP = arc(ZB + CB, HR - CB, CB, 90, 180, 3)                 # rear top to back face
SHOULDER = [(ZS - ZSL * t, HF + (HR - HF) * (1 - math.cos(math.pi * t)) / 2)
            for t in (0, 0.15, 0.3, 0.45, 0.6, 0.75, 0.9, 1.0)]


def strip(prof, x0, x1, col, skip=(), caps=(True, True), sides=None):
    """Extrude a closed (z, y) profile from x0 to x1; edges i in [skip] get no face,
    caps = (left, right) end faces. [sides] maps an edge index to its colour."""
    n = len(prof)
    pts = list(prof)
    if sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n)) > 0:
        pts.reverse()
        skip = {n - 2 - i if i < n - 1 else n - 1 for i in skip}
        sides = {(n - 2 - i if i < n - 1 else n - 1): c for i, c in (sides or {}).items()}
    for i in range(n):
        if i in skip:
            continue
        (za, ya), (zb, yb) = pts[i], pts[(i + 1) % n]
        m.quad((x0, ya, za), (x0, yb, zb), (x1, yb, zb), (x1, ya, za), (sides or {}).get(i, col))
    if caps[0]:
        m.polygon([(x0, y, z) for z, y in pts], col, normal=(-1, 0, 0))
    if caps[1]:
        m.polygon([(x1, y, z) for z, y in pts], col, normal=(1, 0, 0))


# ------------------------------------------------------------ skirt
SK = [(-W2 + INS, ZB + INS), (W2 - INS, ZB + INS), (W2 - INS, ZF - INS), (-W2 + INS, ZF - INS)]
m.prism(SK, 0.0, HK, SKIRT, top=False)
RW = 0.13
for k in range(25):                            # ribs: front and back
    x = -W2 + INS + 0.5 + k * (2 * W2 - 2 * INS - 1.0) / 24
    m.decal_xy([(x - RW, 0.1), (x + RW, 0.1), (x + RW, HK - 0.12), (x - RW, HK - 0.12)], ZF - INS, RIB)
    m.polygon([(x + RW, 0.1, ZB + INS - 0.02), (x - RW, 0.1, ZB + INS - 0.02), (x - RW, HK - 0.12, ZB + INS - 0.02),
               (x + RW, HK - 0.12, ZB + INS - 0.02)], RIB, normal=(0, 0, -1))
for side in (-1, 1):                           # ribs: sides
    xs = side * (W2 - INS + 0.02)
    for k in range(30):
        z = ZB + INS + 0.5 + k * (ZF - ZB - 2 * INS - 1.0) / 29
        m.polygon([(xs, 0.1, z - RW), (xs, 0.1, z + RW), (xs, HK - 0.12, z + RW), (xs, HK - 0.12, z - RW)], RIB,
                  normal=(side, 0, 0))
m.polygon([(-W2, HK, ZB), (W2, HK, ZB), (W2, HK, ZF), (-W2, HK, ZF)], BODY, normal=(0, -1, 0))

# ------------------------------------------------------------ end blocks with the shoulders
outer = [(ZB, HK), (ZF, HK)] + FRONT_TOP + SHOULDER + BACK_TOP
strip(outer, -W2, -PX, BODY, caps=(True, False))
strip(outer, PX, W2, BODY, caps=(False, True))
# the deck between the end blocks and the housing (x MX..PX), in front of the slanted face
deck = [(ZL1, HK), (ZF, HK)] + FRONT_TOP + [(ZL1, HF)]
strip(deck, -PX, -MX, BODY, skip={len(deck) - 1}, caps=(False, True))
strip(deck, MX, PX, BODY, skip={len(deck) - 1}, caps=(True, False))
# the modules (POWER left, RESET right)
strip(deck, -MX, -CX, BODY, skip={len(deck) - 1})
strip(deck, CX, MX, BODY, skip={len(deck) - 1})

# ------------------------------------------------------------ housing and rear block (x -PX..PX)
z0, z1 = SLOT_Z - SZ, SLOT_Z + SZ
hous = [(ZL1, HK), (ZL1, HF), (ZL0, HP)] + BACK_TOP + [(ZB, HK)]
# edges: 0 inside (deck), 1 slanted face, 2 the top (drawn below, with the slot), 3.. back
strip(hous, -PX, PX, BODY, skip={0, 2}, caps=(False, False))
ZT = BACK_TOP[0][0]
m.polygon([(-PX, HP, ZT), (PX, HP, ZT), (PX, HP, z0), (-PX, HP, z0)], BODY, normal=(0, 1, 0))
m.polygon([(-PX, HP, z1), (PX, HP, z1), (PX, HP, ZL0), (-PX, HP, ZL0)], BODY, normal=(0, 1, 0))
m.polygon([(-PX, HP, z0), (-SX, HP, z0), (-SX, HP, z1), (-PX, HP, z1)], BODY, normal=(0, 1, 0))
m.polygon([(SX, HP, z0), (PX, HP, z0), (PX, HP, z1), (SX, HP, z1)], BODY, normal=(0, 1, 0))
# the housing's sides above the shoulders
for side in (-1, 1):
    m.polygon([(side * PX, y, z) for z, y in [(ZL1, HF), (ZL0, HP), (ZR, HP)] + SHOULDER[-2:0:-1]],
              BODY, normal=(side, 0, 0))
# seam where the housing meets the rear block
m.decal_xz([(-PX, ZR - 0.05), (PX, ZR - 0.05), (PX, ZR + 0.05), (-PX, ZR + 0.05)], HP, SEAM, lift=0.015)
# the cavity
m.polygon([(SX, FLOOR, z1), (-SX, FLOOR, z1), (-SX, HP, z1), (SX, HP, z1)], PIN, normal=(0, 0, -1))
m.polygon([(-SX, FLOOR, z0), (SX, FLOOR, z0), (SX, HP, z0), (-SX, HP, z0)], PIN, normal=(0, 0, 1))
m.polygon([(-SX, FLOOR, z0), (-SX, FLOOR, z1), (-SX, HP, z1), (-SX, HP, z0)], PIN, normal=(1, 0, 0))
m.polygon([(SX, FLOOR, z1), (SX, FLOOR, z0), (SX, HP, z0), (SX, HP, z1)], PIN, normal=(-1, 0, 0))
m.polygon([(-SX, FLOOR, z0), (SX, FLOOR, z0), (SX, FLOOR, z1), (-SX, FLOOR, z1)], PIN, normal=(0, 1, 0))
FG = 0.03
with m.part('flap_front'):
    m.box(-SX + 0.05, HP - FT, SLOT_Z + FG, SX - 0.05, HP, z1, FLAP)
with m.part('flap_back'):
    m.box(-SX + 0.05, HP - FT, z0, SX - 0.05, HP, SLOT_Z - FG, FLAP)

# ------------------------------------------------------------ eject recess between the modules
zc = ZL1 + (HF - HC) * (ZL1 - ZL0) / (HP - HF)          # the slanted face reaches the recess floor
lip = [(zc, HK), (ZF, HK)] + FRONT_TOP + [(ZE1, HF), (ZE1, HC), (zc, HC)]
strip(lip, -CX, CX, BODY, skip={0}, caps=(False, False))
m.polygon([(-CX, HC, zc), (CX, HC, zc), (CX, HF, ZL1), (-CX, HF, ZL1)], BODY)   # slanted face, down to the floor
# the eject plate, rising a little to the back
EY0, EY1 = HC + 0.12, HC + 0.32
ez0, ez1 = zc + 0.25, ZE1 - 0.15
m.quad((-CX + 0.08, EY1, ez0), (-CX + 0.08, EY0, ez1), (CX - 0.08, EY0, ez1), (CX - 0.08, EY1, ez0), EJECT)
m.quad((-CX + 0.08, HC, ez1), (CX - 0.08, HC, ez1), (CX - 0.08, EY0, ez1), (-CX + 0.08, EY0, ez1), EJECT)


def front_details(side):
    xa, xb = sorted((side * CX, side * MX))
    # grooves: on the deck and down the front face, at the outer module edges
    xg = side * MX
    m.decal_xz([(xg - 0.06, ZL1), (xg + 0.06, ZL1), (xg + 0.06, ZF - R), (xg - 0.06, ZF - R)], HF, SEAM, lift=0.015)
    m.decal_xy([(xg - 0.06, HK + 0.05), (xg + 0.06, HK + 0.05), (xg + 0.06, HF - R), (xg - 0.06, HF - R)], ZF, SEAM,
               lift=0.015)
    # slider pushed back against the slanted face, with its finger groove
    sx0, sx1 = xa + 0.3, xb - 0.3
    sz0, sz1 = ZL1 + 0.15, ZL1 + 2.55
    m.box(sx0, HF, sz0, sx1, HF + 0.45, sz1, PURPLE, faces={'bottom': None})
    m.decal_xz([(sx0 + 0.3, sz0 + 0.5), (sx1 - 0.3, sz0 + 0.5), (sx1 - 0.3, sz0 + 0.85), (sx0 + 0.3, sz0 + 0.85)],
               HF + 0.45, PURPLE_D)
    # controller port: flat at the left, round at the right
    cxp = (xa + xb) / 2
    py0, py1 = 1.75, 2.85
    r = (py1 - py0) / 2

    def port(x0, x1, y0, y1):
        rr = (y1 - y0) / 2
        return [(x0, y0), (x1 - rr, y0)] + [(x1 - rr + rr * math.cos(math.radians(a)), (y0 + y1) / 2 + rr * math.sin(
            math.radians(a))) for a in (-60, -30, 0, 30, 60)] + [(x1 - rr, y1), (x0, y1)]
    m.decal_xy(port(cxp - 1.7, cxp + 1.7, py0, py1), ZF, PORT, lift=0.02)
    m.decal_xy(port(cxp - 1.52, cxp + 1.52, py0 + 0.17, py1 - 0.17), ZF, PORT_IN, lift=0.035)
    for k in range(7):
        x = cxp - 1.3 + k * 0.4
        m.decal_xy([(x - 0.08, py0 + 0.32), (x + 0.08, py0 + 0.32), (x + 0.08, py1 - 0.32), (x - 0.08, py1 - 0.32)], ZF, PIN,
                   lift=0.05)
    # parting line on the front, above the port
    m.decal_xy([(xa + 0.06, HS - 0.05), (xb - 0.06, HS - 0.05), (xb - 0.06, HS + 0.05), (xa + 0.06, HS + 0.05)], ZF, SEAM,
               lift=0.015)


for s in (-1, 1):
    front_details(s)
# the deep groove left of the recess lip (the lip belongs to the RESET module's piece)
m.decal_xz([(-CX - 0.06, ZE1), (-CX + 0.06, ZE1), (-CX + 0.06, ZF - R), (-CX - 0.06, ZF - R)], HF, SEAM, lift=0.015)
m.decal_xy([(-CX - 0.06, HK + 0.05), (-CX + 0.06, HK + 0.05), (-CX + 0.06, HF - R), (-CX - 0.06, HF - R)], ZF, SEAM,
           lift=0.015)
# parting line: front of the end blocks and the lip, the sides, the back
for x0, x1 in ((-W2 + 0.02, -MX - 0.06), (MX + 0.06, W2 - 0.02), (-CX + 0.06, CX - 0.06)):
    m.decal_xy([(x0, HS - 0.05), (x1, HS - 0.05), (x1, HS + 0.05), (x0, HS + 0.05)], ZF, SEAM, lift=0.015)
for side in (-1, 1):
    xs = side * (W2 + 0.015)
    m.polygon([(xs, HS - 0.05, ZB + 0.02), (xs, HS - 0.05, ZF - 0.02), (xs, HS + 0.05, ZF - 0.02),
               (xs, HS + 0.05, ZB + 0.02)], SEAM, normal=(side, 0, 0))
m.polygon([(W2 - 0.02, HS - 0.05, ZB - 0.015), (-W2 + 0.02, HS - 0.05, ZB - 0.015), (-W2 + 0.02, HS + 0.05, ZB - 0.015),
           (W2 - 0.02, HS + 0.05, ZB - 0.015)], SEAM, normal=(0, 0, -1))
# power light, high on the left end block
m.decal_xy([(-8.75, 5.0), (-8.45, 5.0), (-8.45, 5.3), (-8.75, 5.3)], ZF, LED, lift=0.03)

# ------------------------------------------------------------ back: vents and sockets
ZBK = ZB - 0.03


def back_rect(x0, x1, y0, y1, col):
    m.polygon([(x0, y0, ZBK), (x1, y0, ZBK), (x1, y1, ZBK), (x0, y1, ZBK)], col, normal=(0, 0, -1))


for k in range(16):                            # vents across the upper back
    x = 6.0 - k * 0.8
    back_rect(x - 0.14, x + 0.14, 3.7, 5.3, RIB)
back_rect(-2.6, -0.6, 1.6, 2.4, PIN)           # multi-out
back_rect(-3.75, -3.15, 1.7, 2.3, PIN)         # RF out
back_rect(-7.1, -6.6, 1.7, 2.3, PIN)           # power in
