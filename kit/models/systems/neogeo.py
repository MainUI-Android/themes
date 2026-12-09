# SPDX-License-Identifier: GPL-3.0-or-later
"""SNK Neo Geo AES (home console, 1990), black.

Real size 32.5 x 6.0 x 23.7 cm. Checked against the owner's photo from above
the front (1.png). What makes it read as an AES:
  * a wide, flat black wedge with rounded back corners: the front face is
    low, the top rises gently to the back;
  * the big racetrack-shaped hump on the back half of the top (the loop round
    the cartridge slot), open at the front where the centre lid panel runs
    from the front edge up into it; the long cartridge slot inside the loop
    (two spring flaps, moving parts "flap_front" / "flap_back");
  * the raised vent block behind the loop, its top the highest line of the
    back edge;
  * the big round dark teal reset button in a recessed dish on the left of
    the top, with the seams of the side panels;
  * on the front: power slider far left, the two controller ports either
    side of the middle, headphone jack and volume slider between them, the
    memory card slit on the right.

Measured from the photo (fractions of the width from the left): lid panel
21%..79%; loop 11%..89%; reset 15% across, 42% deep; ports 31% and 69%;
memory card slit 80%..97%; vent block 22%..78% at the back edge.
"""
import math
import os
import sys
from model import Mat, Model  # noqa: E402

SUBJECT = "SNK Neo Geo AES (1990), black"
REFS = ["owner's photo refs/neogeo/1.png (AES from above the front)"]
VIEW = (24, 34)
FLAT = (0, 48)

BODY = Mat('shell', (50, 54, 50))        # black plastic, a little green
RING = Mat('trim', (62, 66, 60))        # the loop's rounded rim (catches the light)
INNER = Mat('hole', (49, 52, 49))       # floor inside the loop
FLAP = Mat('shell', (33, 36, 33))        # slot flaps
SLOT = Mat('hole', (0, 0, 0))           # cavity inside the slot
GROOVE = Mat('trim', (12, 12, 12))      # seams, vents, recesses
RESET = Mat('button', (52, 76, 72))       # dark teal reset button
DISH = Mat('trim', (78, 82, 78))         # rim of the reset dish
PORT = Mat('hole', (99, 101, 99))     # port frames, jacks
KNOB = Mat('button', (132, 134, 132))     # power slider knob
BOTTOM = Mat('shell', (24, 24, 24))

W, D = 32.5, 23.7
XL, XR = -W / 2, W / 2
ZF, ZB = D / 2, -D / 2
HF = 2.8                   # front face height
HB = 5.4                   # back edge height
RC = 3.0                   # back corner radius (plan)
K = (HB - HF) / D          # top slope (rise per cm towards the back)


def ys(z):
    """height of the main top surface at depth z"""
    return HF + (ZF - z) * K


# loop (racetrack hump)
ZC = -5.6                  # centre line of loop and slot
S = 8.0                    # half length of the straight part
R_BASE, R_MID, R_TOP, RI_TOP, RI = 4.5, 4.15, 3.6, 2.85, 2.65
Y_MID = 5.7                # rounded shoulder of the rim
Y_RIM = 6.1                # top of the rim
Y_IN = 5.65                # floor inside the loop
SEG = 12                   # segments per half circle

# slot (cart 18.5 x 3.4; decals to 18.54 x 3.46)
SLX = 9.35
SLZ = 1.85
Y_FLOOR = 0.4              # the cart rests here

# centre lid: front edge +-LID_F, narrows to +-S where it meets the loop
LID_F = 9.5
LID_H = 0.25               # lid stands this much proud at the front edge
Z_LID_END = ZC + RI        # lid runs up to the loop's inner floor
Z_LID_RAMP = ZC + R_BASE   # flush with the top up to the loop, then ramps up to Y_IN


def yp(z):
    """height of the centre lid top at depth z (meets Y_IN at Z_LID_END)"""
    if z >= Z_LID_RAMP:
        return ys(z) + LID_H
    y0 = ys(Z_LID_RAMP) + LID_H
    return y0 + (Z_LID_RAMP - z) * (Y_IN - y0) / (Z_LID_RAMP - Z_LID_END)


# raised vent block behind the loop
VB = 9.0                   # half width at the back edge
VBF = 7.5                  # half width at its front end (inside the loop)
ZVF = -9.6                 # its front end
Y_VB = 5.8                 # its (level) top

FLAP_T = 0.07              # flap thickness
FLAP_Y = Y_IN - 0.1        # flap top
FLAP_X = 9.30
FLAP_Z0, FLAP_Z1 = 0.16, 1.80   # each flap spans zc +- (0.16..1.80); the gap between shows the slot

m = Model('neogeo')


def _n(v):
    l = math.sqrt(sum(a * a for a in v))
    return tuple(a / l for a in v)


def face(pts, color, normal):
    return m.polygon(pts, color, normal=normal)


def plane_decal(pts2, fy, normal, color, lift=0.03):
    """decal on a sloped top plane: pts2 are (x, z), fy(z) the plane height"""
    n = _n(normal)
    return m.polygon([(x + n[0] * lift, fy(z) + n[1] * lift, z + n[2] * lift) for x, z in pts2], color, normal=n)


def rect(x0, a0, x1, a1):
    return [(x0, a0), (x1, a0), (x1, a1), (x0, a1)]


def octagon(cx, cy, r, n=8):
    return [(cx + r * math.cos(2 * math.pi * (i + 0.5) / n), cy + r * math.sin(2 * math.pi * (i + 0.5) / n)) for i in range(n)]


def loop_pts(r, seg=SEG):
    """U-shaped part of the racetrack outline (radius r): front-left
    junction, round the left end, along the back, round the right end to the
    front-right junction."""
    pts = []
    for i in range(seg + 1):
        a = math.radians(90 + 180 * i / seg)
        pts.append((-S + r * math.cos(a), ZC + r * math.sin(a)))
    for i in range(seg + 1):
        a = math.radians(270 + 180 * i / seg)
        pts.append((S + r * math.cos(a), ZC + r * math.sin(a)))
    return pts


def outward(x, z):
    cx = max(-S, min(S, x))
    return _n((x - cx, 0.0, z - ZC))


N_TOP = _n((0, 1, K))                       # main top plane normal
N_RAMP = _n((0, 1, (Y_IN - yp(Z_LID_RAMP)) / (Z_LID_RAMP - Z_LID_END)))

# ---------------------------------------------------------------- body shell
def corner(sx):
    """plan points of a rounded back corner, from the side to the back"""
    cx, cz = sx * (W / 2 - RC), ZB + RC
    pts = []
    for i in range(5):
        a = math.radians(90 * i / 4)
        pts.append((cx + sx * RC * math.cos(a), cz - RC * math.sin(a)))
    return pts


CL, CR = corner(-1), corner(1)
# side walls (wedge profile) and the rounded corners
plan = [(XR, ZF)] + CR + CL[::-1] + [(XL, ZF)]
for i in range(len(plan) - 1):
    (x0, z0), (x1, z1) = plan[i], plan[i + 1]
    face([(x0, 0, z0), (x1, 0, z1), (x1, ys(z1), z1), (x0, ys(z0), z0)], BODY, (z0 - z1, 0, x1 - x0))
# front face and the lid's front lip
face([(XL, 0, ZF), (XR, 0, ZF), (XR, HF, ZF), (XL, HF, ZF)], BODY, (0, 0, 1))
face([(-LID_F, HF, ZF), (LID_F, HF, ZF), (LID_F, HF + LID_H, ZF), (-LID_F, HF + LID_H, ZF)], BODY, (0, 0, 1))
# bottom
face([(x, 0, z) for x, z in plan], BOTTOM, (0, -1, 0))

# main top: left and right of the lid / loop / vent block, and the strip behind the loop
base = loop_pts(R_BASE)
left_cap = base[1:SEG]                      # left end points between the junctions
right_cap = base[SEG + 2:-1]
lt = [(XL, ZF), (-LID_F, ZF), (-S, ZC + R_BASE)] + left_cap + [(-S, ZC - R_BASE), (-VB, ZB)] + CL[::-1][1:]
rt = CR[:-1] + [(VB, ZB), (S, ZC - R_BASE)] + right_cap + [(S, ZC + R_BASE), (LID_F, ZF), (XR, ZF)]
for poly in (lt, rt, [(-VB, ZB), (-S, ZC - R_BASE), (S, ZC - R_BASE), (VB, ZB)]):
    face([(x, ys(z), z) for x, z in poly], BODY, (0, 1, 0))

# vent block: level top, sloping ends, three grilles
vb = [(-VB, ZB), (VB, ZB), (VBF, ZVF), (-VBF, ZVF)]
face([(x, Y_VB, z) for x, z in vb], BODY, (0, 1, 0))
face([(-VB, HB, ZB), (VB, HB, ZB), (VB, Y_VB, ZB), (-VB, Y_VB, ZB)], BODY, (0, 0, -1))
for sx in (-1, 1):
    face([(sx * VB, ys(ZB), ZB), (sx * VBF, ys(ZVF), ZVF), (sx * VBF, Y_VB, ZVF), (sx * VB, Y_VB, ZB)], BODY,
         (sx * (ZVF - ZB), 0, VB - VBF))
for gx in (-4.6, 0.0, 4.6):
    for k in range(4):
        z0 = ZB + 0.35 + k * 0.38
        m.decal_xz(rect(gx - 2.0, z0, gx + 2.0, z0 + 0.18), Y_VB, GROOVE)

# ---------------------------------------------------------------- centre lid
lid = [(-LID_F, ZF), (LID_F, ZF), (S, Z_LID_RAMP), (-S, Z_LID_RAMP)]
face([(x, yp(z), z) for x, z in lid], BODY, N_TOP)
ramp = [(-S, Z_LID_RAMP), (S, Z_LID_RAMP), (S, Z_LID_END), (-S, Z_LID_END)]
face([(x, yp(z), z) for x, z in ramp], BODY, N_RAMP)
for sx in (-1, 1):
    face([(sx * LID_F, HF, ZF), (sx * S, ys(ZC + R_BASE), ZC + R_BASE),
          (sx * S, yp(ZC + R_BASE), ZC + R_BASE), (sx * LID_F, HF + LID_H, ZF)], BODY, (sx, 0, 0))

# ---------------------------------------------------------------- the loop
top_o = loop_pts(R_TOP)
mid_o = loop_pts(R_MID)
top_i = loop_pts(RI_TOP)
bot_i = loop_pts(RI)
for i in range(len(base) - 1):
    j = i + 1
    mx, mz = (base[i][0] + base[j][0]) / 2, (base[i][1] + base[j][1]) / 2
    o = outward(mx, mz)
    # outer wall: steep lower band, rounded upper band
    face([(base[i][0], ys(base[i][1]), base[i][1]), (base[j][0], ys(base[j][1]), base[j][1]),
          (mid_o[j][0], Y_MID, mid_o[j][1]), (mid_o[i][0], Y_MID, mid_o[i][1])], RING, (o[0], 0.3, o[2]))
    face([(mid_o[i][0], Y_MID, mid_o[i][1]), (mid_o[j][0], Y_MID, mid_o[j][1]),
          (top_o[j][0], Y_RIM, top_o[j][1]), (top_o[i][0], Y_RIM, top_o[i][1])], RING, (o[0], 1.2, o[2]))
    # rim top
    face([(top_o[i][0], Y_RIM, top_o[i][1]), (top_o[j][0], Y_RIM, top_o[j][1]),
          (top_i[j][0], Y_RIM, top_i[j][1]), (top_i[i][0], Y_RIM, top_i[i][1])], RING, (0, 1, 0))
    # inner wall
    face([(top_i[i][0], Y_RIM, top_i[i][1]), (top_i[j][0], Y_RIM, top_i[j][1]),
          (bot_i[j][0], Y_IN, bot_i[j][1]), (bot_i[i][0], Y_IN, bot_i[i][1])], RING, (-o[0], 0.6, -o[2]))


def cross_lid(z0, y0, z1, y1):
    """where the line (z0,y0)-(z1,y1) meets the lid top"""
    lo, hi = 0.0, 1.0
    for _ in range(60):
        t = (lo + hi) / 2
        z, y = z0 + (z1 - z0) * t, y0 + (y1 - y0) * t
        if y < yp(z):
            lo = t
        else:
            hi = t
    t = (lo + hi) / 2
    return z0 + (z1 - z0) * t, y0 + (y1 - y0) * t


# end faces where the loop meets the lid (the part above the lid top)
prof = [(ZC + R_BASE, ys(ZC + R_BASE)), (ZC + R_MID, Y_MID), (ZC + R_TOP, Y_RIM), (ZC + RI_TOP, Y_RIM), (ZC + RI, Y_IN)]
end = None
for k in range(len(prof) - 1):
    (z0, y0), (z1, y1) = prof[k], prof[k + 1]
    if y0 < yp(z0) and y1 >= yp(z1):
        end = [cross_lid(z0, y0, z1, y1)] + prof[k + 1:]
        break
for sx in (-1, 1):
    face([(sx * S, y, z) for z, y in end], RING, (-sx, 0, 0))


# floor inside the loop, round the slot opening
def quarter(r, a0, a1, side):
    pts = []
    for i in range(SEG // 2 + 1):
        a = math.radians(a0 + (a1 - a0) * i / (SEG // 2))
        pts.append((side * S + r * math.cos(a), ZC + r * math.sin(a)))
    return pts


front_floor = quarter(RI, 180, 90, -1) + quarter(RI, 90, 0, 1) + [(SLX, ZC), (SLX, ZC + SLZ), (-SLX, ZC + SLZ), (-SLX, ZC)]
back_floor = quarter(RI, 180, 270, -1) + quarter(RI, 270, 360, 1) + [(SLX, ZC), (SLX, ZC - SLZ), (-SLX, ZC - SLZ), (-SLX, ZC)]
for poly in (front_floor, back_floor):
    face([(x, Y_IN, z) for x, z in poly], INNER, (0, 1, 0))

# the slot cavity (faces point inwards)
c = [(-SLX, ZC - SLZ), (SLX, ZC - SLZ), (SLX, ZC + SLZ), (-SLX, ZC + SLZ)]
for i in range(4):
    (x0, z0), (x1, z1) = c[i], c[(i + 1) % 4]
    mx, mz = (x0 + x1) / 2, (z0 + z1) / 2
    face([(x0, Y_FLOOR, z0), (x1, Y_FLOOR, z1), (x1, Y_IN, z1), (x0, Y_IN, z0)], SLOT, (-mx, 0, -(mz - ZC)))
face([(x, Y_FLOOR, z) for x, z in c], SLOT, (0, 1, 0))

# the two spring flaps, closed
with m.part('flap_front'):
    m.box(-FLAP_X, FLAP_Y - FLAP_T, ZC + FLAP_Z0, FLAP_X, FLAP_Y, ZC + FLAP_Z1, FLAP)
with m.part('flap_back'):
    m.box(-FLAP_X, FLAP_Y - FLAP_T, ZC - FLAP_Z1, FLAP_X, FLAP_Y, ZC - FLAP_Z0, FLAP)

# the lid's seams, carried over the back of the loop to the vent block
seam = [(ZC - RI, Y_IN), (ZC - RI_TOP, Y_RIM), (ZC - R_TOP, Y_RIM),
        (ZVF, Y_MID + (Y_RIM - Y_MID) * (ZVF - (ZC - R_MID)) / (R_MID - R_TOP))]
for sx in (-1, 1):
    for k in range(len(seam) - 1):
        (z0, y0), (z1, y1) = seam[k], seam[k + 1]
        n = _n((0, abs(z1 - z0), (y1 - y0) if z1 < z0 else (y0 - y1)))
        x0 = sx * (S - (S - VBF) * (ZC - RI - z0) / (ZC - RI - ZVF))
        x1 = sx * (S - (S - VBF) * (ZC - RI - z1) / (ZC - RI - ZVF))
        m.polygon([(x0 - 0.07 + n[0] * 0.03, y0 + n[1] * 0.03, z0 + n[2] * 0.03),
                   (x0 + 0.07 + n[0] * 0.03, y0 + n[1] * 0.03, z0 + n[2] * 0.03),
                   (x1 + 0.07 + n[0] * 0.03, y1 + n[1] * 0.03, z1 + n[2] * 0.03),
                   (x1 - 0.07 + n[0] * 0.03, y1 + n[1] * 0.03, z1 + n[2] * 0.03)], GROOVE, normal=n)

# ---------------------------------------------------------------- top left: reset button, seams
RX, RZ = -10.8, 1.6


def top_disc(cx, cz, r, h, color, segs=8):
    """a round button standing on the main top plane"""
    ring = [(cx + r * math.cos(2 * math.pi * (i + 0.5) / segs), cz + r * math.sin(2 * math.pi * (i + 0.5) / segs))
            for i in range(segs)]
    top = [(x + N_TOP[0] * h, ys(z) + N_TOP[1] * h, z + N_TOP[2] * h) for x, z in ring]
    bot = [(x, ys(z) - 0.05, z) for x, z in ring]
    face(top, color, N_TOP)
    for i in range(segs):
        j = (i + 1) % segs
        mx, mz = (ring[i][0] + ring[j][0]) / 2 - cx, (ring[i][1] + ring[j][1]) / 2 - cz
        face([bot[i], bot[j], top[j], top[i]], color, (mx, 0, mz))


plane_decal(octagon(RX, RZ, 1.7, 16), ys, N_TOP, DISH, lift=0.02)
plane_decal(octagon(RX, RZ, 1.4, 16), ys, N_TOP, GROOVE, lift=0.03)
top_disc(RX, RZ, 1.05, 0.3, RESET, segs=14)
# seams of the left panel: from the reset dish to the left edge and to the front
plane_decal([(XL, 4.3), (RX - 1.45, RZ + 0.59), (RX - 1.4, RZ + 0.79), (XL, 4.5)], ys, N_TOP, GROOVE, lift=0.02)
plane_decal([(RX - 0.2, RZ + 1.6), (-11.1, ZF), (-11.3, ZF), (RX - 0.4, RZ + 1.58)], ys, N_TOP, GROOVE, lift=0.02)

# ---------------------------------------------------------------- front face
FZ = ZF
# power slider (far left)
m.decal_xy(rect(-15.3, 0.7, -12.3, 1.75), FZ, GROOVE, lift=0.03)
m.box(-14.9, 0.85, FZ, -13.7, 1.6, FZ + 0.25, KNOB, faces={'back': None})
# controller ports 1 and 2 (D-sub, wider at the top)
for px in (-6.0, 6.0):
    m.decal_xy([(px - 1.35, 0.75), (px + 1.35, 0.75), (px + 1.5, 2.05), (px - 1.5, 2.05)], FZ, PORT, lift=0.03)
    m.decal_xy([(px - 1.05, 0.95), (px + 1.05, 0.95), (px + 1.2, 1.85), (px - 1.2, 1.85)], FZ, GROOVE, lift=0.05)
# headphone jack and volume slider
m.decal_xy(octagon(-2.6, 1.4, 0.32), FZ, PORT, lift=0.03)
m.decal_xy(octagon(-2.6, 1.4, 0.16), FZ, GROOVE, lift=0.05)
m.decal_xy(rect(-0.6, 1.25, 2.2, 1.5), FZ, GROOVE, lift=0.03)
# memory card slit (front right)
m.decal_xy(rect(9.8, 0.8, 15.4, 1.55), FZ, GROOVE, lift=0.03)
m.decal_xy(rect(10.0, 1.05, 15.2, 1.3), FZ, SLOT, lift=0.05)
# seam between the lid section and the side sections of the front
for sx in (-1, 1):
    m.decal_xy(rect(sx * LID_F - 0.08, 0.2, sx * LID_F + 0.08, HF), FZ, GROOVE, lift=0.02)

# ---------------------------------------------------------------- back and sides
BZ = ZB - 0.03
for sx in (-1, 1):
    for k in range(4):
        x0 = sx * (9.6 + k * 0.85)
        m.polygon([(x0, 4.35, BZ), (x0 + sx * 0.35, 4.35, BZ), (x0 + sx * 0.35, 5.05, BZ), (x0, 5.05, BZ)],
                  GROOVE, normal=(0, 0, -1))
# A/V and power sockets (back left)
m.polygon([(-7.6, 1.2, BZ), (-12.8, 1.2, BZ), (-12.8, 3.2, BZ), (-7.6, 3.2, BZ)], GROOVE, normal=(0, 0, -1))
for cx, r in ((-9.2, 0.6), (-11.6, 0.4)):
    m.polygon([(x, y, BZ - 0.03) for x, y in octagon(cx, 2.2, r)], PORT, normal=(0, 0, -1))
for sx in (-1, 1):
    x = sx * (W / 2 + 0.03)
    for k in range(5):
        z0 = ZB + RC + 0.4 + k * 0.7
        top = ys(z0) - 0.5
        m.polygon([(x, top - 0.6, z0), (x, top - 0.6, z0 + 0.3), (x, top, z0 + 0.3), (x, top, z0)],
                  GROOVE, normal=(sx, 0, 0))
