# SPDX-License-Identifier: GPL-3.0-or-later
"""Sony PlayStation 3, the original "fat" piano-black console (CECHA01, 60 GB), lying flat;
low-poly.

Real size 32.5 x 9.8 x 27.4 cm (W x H x D). Fitted to Evan Amos's photos of its back corners
and the front three-quarter view in the PS3 montage (the slim models there and in the other
photos were left out). What makes it read as the fat PS3:
  * the thick glossy black top shell: seen from the side an arch, 9.8 cm high a little behind
    the middle, 6.9 cm at the front edge and 6 cm at the back, where it overhangs the body
  * the right end is a lens-shaped side under that arch, nearly as tall as the console in
    the middle, covered by two long perforated grille bands; the body under it is set in
  * the front: on the left half the glossy black flap, its top sloping down from a chrome
    line across the top, its right end cut back to the set-back silver panel that fills the
    right half, with the long Blu-ray slot near its top; under the flap a black bar, under
    the panel a black strip; under them the dark vent grid set in right across the bottom
  * the left side: a plain glossy band under the shell edge, the matt side panel with a row
    of slot vents along the bottom
  * the back, under the shell: the exhaust grille with the serial label, HDMI, LAN, optical
    and AV multi out over a second grille, and the AC box with its switch at the left end
"""
from models import module
from model import Mat, Model

H = module('_sony_home')
S = H.S

SUBJECT = "Sony PlayStation 3 (CECHA01, 60 GB), piano black"
REFS = ["File:PS3 consoles montage HQ.png",
        "File:Sony-PlayStation-3-CECHA01-Console-BR.jpg",
        "File:Sony-PlayStation-3-CECHA01-Console-BL.jpg"]
VIEW = (28, 26)
FLAT = (26, 26)
FOV = 20

SHELL = Mat('shell', (36, 36, 40))         # piano black shell, flap, fender bands
BODY = Mat('shell2', (52, 52, 56))         # matt body: side panel, back
BAR = Mat('trim', (22, 22, 25))            # black bar under the flap, strip under the panel
SEAM = Mat('trim', (12, 12, 14))           # seams
GRILLE = Mat('hole', (18, 18, 20))         # vents
MESH = Mat('hole', (84, 84, 88))           # the perforated grille bands on the right
GAP = Mat('hole', (6, 6, 8))               # slots, ports, the underside
SILVER = Mat('metal', (226, 227, 231))     # the slot panel
CHROME = Mat('metal', (230, 230, 234))     # the chrome line
LABEL = Mat('label', (222, 222, 216))      # serial label on the back
PIN = Mat('metal', (120, 120, 124))        # contacts in the ports

HX, HZ = 16.25, 13.7
YPK = 9.8
ZPK = -4.0                    # top of the arch
YBK = 6.0                     # shell top at the back edge
ZS = 10.3                     # chrome line: front edge of the shell
YS = 6.9
T = 0.9                       # shell edge thickness
YFT = 5.5                     # flap: top front edge
YFB = 4.85                    # seam between the flap and the bar under it
YB0 = 3.6                     # bottom of the bar and of the strip under the slot panel
XF0 = -0.4                    # flap's right end at the front
XF1 = 0.1                     # flap's right end at the back
ZP = ZS + 0.15                # slot panel face
YSB = 4.1                     # slot panel bottom
ZV = ZS + 0.4                 # front vent face
YV = 0.3                      # front vent bottom
ZBK = -13.0                   # back of the body under the shell
YLM = 1.0                     # right fender: lowest point of its lower edge
ZLM = -4.0
YLF = 2.0                     # right fender: lower edge at the front
INR = 5.0                     # body under the fender: set in from the right
XR = HX - INR


def top(z):
    """Height of the shell top at z (back edge .. chrome line)."""
    if z <= ZPK:
        u = (ZPK - z) / (ZPK + HZ)
        return YPK - (YPK - YBK) * u * u
    u = (z - ZPK) / (ZS - ZPK)
    return YPK - (YPK - YS) * u * u


def low(z):
    """Lower edge of the right fender at z."""
    if z <= ZLM:
        u = (ZLM - z) / (ZLM + HZ)
        return YLM + (top(-HZ) - T - YLM) * u * u
    u = (z - ZLM) / (ZS - ZLM)
    return YLM + (YLF - YLM) * u * u


def band(f0, f1, z0=-HZ, z1=ZS, n=16):
    """A strip on the right fender between the fractions f0 and f1 of the way from its top
    edge (0) to its lower edge (1)."""
    zz = [z0 + k * (z1 - z0) / n for k in range(n + 1)]

    def at(z, f):
        return top(z) + (low(z) - top(z)) * f
    return [(z, at(z, f0)) for z in reversed(zz)] + [(z, at(z, f1)) for z in zz]


m = Model('ps3')
# facets at least 3 degrees apart, so the line styles draw no creases across the arch
zs = [-HZ + k * (ZPK + HZ) / 9 for k in range(9)] + [ZPK + k * (ZS - ZPK) / 5 for k in range(6)]
N = len(zs) - 1

# ---------------------------------------------------------------- shell: the arch, its edge band, chrome line
prof = [(z, top(z)) for z in reversed(zs)] + [(z, top(z) - T) for z in zs]
H.profile_x(m, prof, -HX, HX, SHELL, ends=False)
m.polygon([(-HX, y, z) for z, y in prof], SHELL, normal=(-1, 0, 0))
y1 = top(ZS - 0.35)
m.polygon([(-HX, y1 + 0.02, ZS - 0.35), (-HX, YS + 0.02, ZS), (XF1, YS + 0.02, ZS), (XF1, y1 + 0.02, ZS - 0.35)],
          CHROME, normal=(0, 1, 0.2))
H.side(m, [(z, top(z) - T) for z in reversed(zs[1:])] + [(z, top(z) - T - 0.08) for z in zs[1:]], -HX, SEAM)

# ---------------------------------------------------------------- right fender: grille bands under the arch
m.polygon([(HX, y, z) for z, y in band(0.0, 1.0)], BODY, normal=(1, 0, 0))
for f0, f1 in ((0.05, 0.45), (0.53, 0.88)):
    H.side(m, band(f0, f1, -HZ + 0.8, ZS - 0.4), HX, MESH)
for k in range(N):
    za, zb = zs[k], zs[k + 1]
    m.quad((HX, low(za), za), (XR, low(za), za), (XR, low(zb), zb), (HX, low(zb), zb), BODY)
    m.quad((XR, top(za) - T, za), (XR, top(zb) - T, zb), (HX, top(zb) - T, zb), (HX, top(za) - T, za), SHELL)

# ---------------------------------------------------------------- body under the shell
for k in range(N):
    za, zb = zs[k], zs[k + 1]
    if zb <= ZBK:
        m.quad((-HX, top(za) - T, za), (-HX, top(zb) - T, zb), (XR, top(zb) - T, zb), (XR, top(za) - T, za), SHELL)
        m.quad((XR, low(za), za), (XR, low(zb), zb), (XR, top(zb) - T, zb), (XR, top(za) - T, za), BODY)
        continue
    if za < ZBK:
        m.quad((-HX, top(za) - T, za), (-HX, top(ZBK) - T, ZBK), (XR, top(ZBK) - T, ZBK), (XR, top(za) - T, za), SHELL)
        m.quad((XR, low(za), za), (XR, low(ZBK), ZBK), (XR, top(ZBK) - T, ZBK), (XR, top(za) - T, za), BODY)
        za = ZBK
    m.quad((-HX, 0, za), (-HX, 0, zb), (-HX, top(zb) - T, zb), (-HX, top(za) - T, za), BODY)
    m.quad((XR, 0, za), (XR, low(za), za), (XR, low(zb), zb), (XR, 0, zb), BODY)
yb = top(ZBK) - T
m.polygon([(-HX, 0, ZBK), (XR, 0, ZBK), (XR, yb, ZBK), (-HX, yb, ZBK)], BODY, normal=(0, 0, -1))
m.polygon([(-HX, 0, ZBK), (XR, 0, ZBK), (XR, 0, ZS), (-HX, 0, ZS)], GAP, normal=(0, -1, 0))

# left side: the row of slot vents rising along the bottom of the side panel
def rise(z):
    return 1.0 + 0.087 * (z + 6.0)


H.side(m, [(-6.6, rise(-6.6) + 0.5), (8.6, rise(8.6) + 0.5), (8.6, rise(8.6) + 0.56), (-6.6, rise(-6.6) + 0.56)],
       -HX, SEAM)
for z0, z1 in H.slots(14, -6.0, 8.0, 0.5):
    H.side(m, [(z0, rise(z0)), (z1, rise(z1)), (z1, rise(z1) + 0.34), (z0, rise(z0) + 0.34)], -HX, GAP, lift=0.04)

# ---------------------------------------------------------------- front: flap and bar, slot panel, vent
m.polygon([(-HX, YS, ZS), (-HX, YFT, HZ), (XF0, YFT, HZ), (XF1, YS, ZS)], SHELL, normal=(0, HZ - ZS, YS - YFT))
m.polygon([(-HX, YFB, HZ), (XF0, YFB, HZ), (XF0, YFT, HZ), (-HX, YFT, HZ)], SHELL, normal=(0, 0, 1))
m.polygon([(-HX, YB0, HZ), (XF0, YB0, HZ), (XF0, YFB, HZ), (-HX, YFB, HZ)], BAR, normal=(0, 0, 1))
H.front(m, S.rect(-HX, YFB - 0.07, XF0, YFB + 0.03), HZ, SEAM)
m.polygon([(XF0, YB0, HZ), (XF1, YB0, ZS), (XF1, YS, ZS), (XF0, YFT, HZ)], SHELL, normal=(HZ - ZS, 0, XF1 - XF0))
m.polygon([(-HX, YB0, ZS), (-HX, YB0, HZ), (-HX, YFT, HZ), (-HX, YS, ZS)], SHELL, normal=(-1, 0, 0))
m.polygon([(-HX, YB0, ZS), (XF1, YB0, ZS), (XF0, YB0, HZ), (-HX, YB0, HZ)], GAP, normal=(0, -1, 0))
m.box(-16.0, 3.25, ZV, -13.5, YB0, HZ, SILVER, faces={'back': None, 'top': None})   # card reader flap edge
for k in range(4):                                                     # USB ports in the bar
    H.front(m, S.rect(-14.6 + 1.55 * k, YB0 + 0.45, -13.5 + 1.55 * k, YB0 + 0.85), HZ, GAP)

XP1 = HX - 0.3
m.box(XF1, YSB, ZS, XP1, YS, ZP, SILVER, faces={'back': None, 'left': None})
m.box(XF1, YB0, ZS, XP1, YSB, ZP, BAR, faces={'back': None, 'left': None, 'top': None})
H.front(m, S.rect(XF1 + 0.9, YS - 0.5, XP1 - 2.1, YS - 0.28), ZP, GAP)          # Blu-ray slot
H.front(m, S.rect(XF1 + 0.9, YSB + 0.38, 6.6, YSB + 0.48), ZP, SEAM)              # line under the slot
m.polygon([(XR, low(ZS), ZS), (HX, low(ZS), ZS), (HX, YS, ZS), (XR, YS, ZS)], SHELL, normal=(0, 0, 1))

m.box(-HX + 0.8, YV, ZS, XR, YB0, ZV, GRILLE, faces={'back': None, 'right': BODY})
m.box(-HX + 2.0, 0.0, ZS - 1.5, XR - 1.0, YV, ZV - 0.6, GAP, faces={'back': None, 'top': None})

# ---------------------------------------------------------------- back
H.back(m, S.rect(-HX, top(-HZ) - 0.18, HX, top(-HZ) - 0.06), -HZ, CHROME)      # light line on the shell edge
m.box(-HX + 0.3, yb - 0.7, -HZ + 0.15, XR, yb, ZBK, BODY, faces={'front': None, 'top': None})   # lip under the shell
ZE = ZBK - 0.4                                                         # the exhaust block stands out
m.box(0.0, 0.5, ZE, XR - 0.3, yb - 0.6, ZBK, BODY, faces={'front': None})
H.back(m, S.rect(0.4, 0.9, XR - 0.7, yb - 1.5), ZE, GRILLE)
for k in range(1, 6):
    y = 0.9 + k * (yb - 1.5 - 0.9) / 6
    H.back(m, S.rect(0.4, y - 0.06, XR - 0.7, y + 0.06), ZE, BODY, lift=0.04)
H.back(m, S.rect(0.4, yb - 1.35, 8.6, yb - 0.85), ZE, LABEL)
H.back(m, S.rect(-10.0, 0.9, -1.0, 2.5), ZBK, GRILLE)                  # second grille
for x in (-8.2, -6.4, -4.6, -2.8):
    H.back(m, S.rect(x - 0.06, 0.9, x + 0.06, 2.5), ZBK, BODY, lift=0.04)
H.back(m, S.rect(-2.6, 3.0, -1.3, 3.45), ZBK, GAP)                     # HDMI
H.back(m, S.rect(-5.6, 2.8, -4.3, 3.8), ZBK, GAP)                      # LAN
H.back(m, S.rect(-7.1, 3.0, -6.4, 3.6), ZBK, GAP)                      # optical
H.back(m, S.rect(-10.0, 3.0, -7.8, 3.5), ZBK, GAP)                     # AV multi out
m.box(-15.9, 0.4, ZE, -12.3, yb - 0.3, ZBK, BODY, faces={'front': None})   # the AC box
H.back(m, S.rect(-15.2, 3.0, -13.2, 4.1), ZE, GAP)                     # main power switch
H.back(m, S.rect(-14.75, 3.2, -14.25, 3.9), ZE, BODY, lift=0.04)
H.back(m, S.rect(-15.1, 0.9, -13.3, 2.5), ZE, GAP)                     # AC IN
for x in (-14.6, -13.8):
    H.back(m, S.rect(x - 0.1, 1.5, x + 0.1, 2.0), ZE, PIN, lift=0.04)
