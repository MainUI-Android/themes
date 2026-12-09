# SPDX-License-Identifier: GPL-3.0-or-later
"""Panasonic 3DO Interactive Multiplayer FZ-1 "R.E.A.L." (1993), low-poly.

Real size 38.1 x 9.9 x 31 cm (W x H x D). Front faces +Z, origin at the bottom centre.
What makes it read as the FZ-1:
  * the big, low, nearly square black box standing on four fat corner pods: rounded
    columns with vertical ribs that bulge out past the front, back and sides, with a
    notch where each pod meets the flat wall between them, and a seam round each pod
    just under mid-height
  * the flat top deck with the large raised lid (a rounded square plate, bevelled)
    over most of it; the deck's corners follow the pods (the scalloped top outline)
  * the front between the pods: the wide black CD tray door across its upper half,
    the label band under it with the two small lamps, the lower recessed strip with the
    controller port, and a dark gap under the front at the floor
  * the two bronze lever switches (power, tray) on the fronts of the front pods
  * vent slots in the sides between the pods
No text or logos (the names on the lid and tray door are left out).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import Mat, Model  # noqa: E402
from _consoles_90s import FRONT, SIDE, loft, rect, ribbed, rounded, sweep  # noqa: E402

SUBJECT = "Panasonic 3DO Interactive Multiplayer FZ-1 (1993), black"
REFS = ["File:3DO-FZ-1-Console-FL.jpg",
        "owner-supplied photo: FZ-1 from the front and above",
        "owner-supplied photo: FZ-1 from the front"]
VIEW = (24, 30)
FLAT = (0, 40)
FOV = 24

BODY = Mat('shell', (50, 50, 53))        # black plastic
LID = Mat('shell2', (62, 62, 66))        # the raised top lid (matte, catches more light)
POD = Mat('shell', (47, 47, 50))         # the ribbed corner pods
SEAM = Mat('trim', (20, 20, 22))         # seams round the pods and the lid
DOOR = Mat('trim', (20, 20, 22))         # the CD tray door
LABEL = Mat('trim', (34, 34, 37))        # the label band under the tray
HOLE = Mat('hole', (10, 10, 11))         # tray gap, vents, ports, gap under the front
LEVER = Mat('accent', (156, 144, 122))   # bronze lever switches
LAMP = Mat('light', (90, 200, 90))       # READY lamp
LAMP2 = Mat('light', (230, 150, 40))     # ACCESS lamp
LOGO = Mat('label', (70, 70, 74))        # the 3DO badge's plate (no logo)

m = Model('3do')

W2 = 19.05          # half width over the pods
D2 = 15.5           # half depth over the pods
H = 9.6             # deck
CX, CZ = 17.6, 14.0  # the walls between the pods
PS, PR = 3.6, 2.6   # pod half size and corner radius
Y0 = 1.0            # the walls stop above the floor; the pods are the feet
SEAMY = 5.0         # seam round the pods
CH = 0.4            # chamfer on the deck edge


def pod_outline(sx, sz):
    """The exposed part of a corner pod (outside the walls), ribbed, closed through the
    pod's centre; points (x, z)."""
    cx, cz = sx * (W2 - PS), sz * (D2 - PS)
    inner = PS - PR
    pts = []
    n = 160
    for k in range(n):                                   # rounded square, CCW from +x
        t = 2 * math.pi * k / n
        dx, dz = math.cos(t), math.sin(t)
        # a point on the rounded square in direction t
        lo, hi = 0.0, PS * 2
        for _ in range(30):
            mid = (lo + hi) / 2
            px, pz = dx * mid, dz * mid
            qx, qz = max(abs(px) - inner, 0), max(abs(pz) - inner, 0)
            if math.hypot(qx, qz) > PR:
                hi = mid
            else:
                lo = mid
        pts.append((cx + dx * lo, cz + dz * lo))
    out = [sx * p[0] > CX - 0.02 or sz * p[1] > CZ - 0.02 for p in pts]
    k0 = next(k for k in range(n) if out[k] and not out[k - 1])
    chain = []
    k = k0
    while out[k % n]:
        chain.append(pts[k % n])
        k += 1

    def normal(p):
        qx = p[0] - cx - max(-inner, min(inner, p[0] - cx))
        qz = p[1] - cz - max(-inner, min(inner, p[1] - cz))
        l = math.hypot(qx, qz) or 1.0
        return (qx / l, qz / l)
    return ribbed(chain, 0.9, 0.14, normal) + [(cx, cz)], (cx, cz)


def scaled(pts, c, d):
    """pts pulled d cm in towards c (the ribs keep their depth)."""
    out = []
    for x, z in pts:
        vx, vz = x - c[0], z - c[1]
        l = math.hypot(vx, vz)
        k = max(l - d, 0.0) / l if l > 1e-9 else 0.0
        out.append((c[0] + vx * k, c[1] + vz * k))
    return out


# ---------------------------------------------------------------- corner pods
for sx in (-1, 1):
    for sz in (-1, 1):
        o, c = pod_outline(sx, sz)
        loft(m, [(0.0, scaled(o, c, 0.45)), (0.5, o), (SEAMY - 0.08, o), (SEAMY, scaled(o, c, 0.12)),
                 (SEAMY + 0.08, o), (H - CH, o), (H, scaled(o, c, CH))],
             POD, cols={2: SEAM, 3: SEAM, 5: BODY}, top_col=BODY)

# ---------------------------------------------------------------- walls and deck
# the core between the pods: its side profile swept across x
prof = [(CZ - 0.7, Y0), (CZ - 0.7, 2.0), (CZ, 2.0), (CZ, H - CH), (CZ - CH, H),
        (-(CZ - CH), H), (-CZ, H - CH), (-CZ, Y0)]
sweep(m, prof, -CX, CX, BODY, cols={0: LABEL, 7: HOLE})

# side vents between the pods: two rows of slots in a shallow panel
for sx in (-1, 1):
    fr = SIDE(sx * CX)
    fr.decal(m, rect(-7.6, 1.3, 7.6, 7.7), LABEL, lift=0.02)
    for row, (b0, b1) in enumerate(((1.7, 4.3), (4.7, 7.3))):
        for k in range(17):
            a = -6.8 + 0.85 * k
            fr.decal(m, rect(a - 0.2, b0, a + 0.2, b1), HOLE, lift=0.04)

# ---------------------------------------------------------------- top lid
LX, LZ0, LZ1 = 16.3, -14.0, 13.3
lid = rounded(-LX, LZ0, LX, LZ1, 2.4, seg=4)
lid_top = rounded(-LX + 0.45, LZ0 + 0.45, LX - 0.45, LZ1 - 0.45, 1.95, seg=4)
loft(m, [(H, lid), (H + 0.12, lid), (H + 0.7, lid_top)], LID, cols={0: SEAM}, bottom=False)

# ---------------------------------------------------------------- front panel
fr = FRONT(CZ)
fr.decal(m, rect(-9.1, 5.45, 9.1, 8.65), HOLE, lift=0.01)                 # the tray's opening
fr.box(m, -8.85, 5.65, 8.85, 8.45, 0.0, 0.14, DOOR)               # tray door
fr.decal(m, rect(-11.5, 2.3, 11.5, 5.2), LABEL, lift=0.02)        # label band
fr.decal(m, rect(-10.6, 2.9, -9.8, 4.3), LOGO, lift=0.04)         # 3DO badge
fr.disc(m, -10.2, 4.75, 0.13, 0, 0.06, LAMP, n=6)                   # READY
fr.disc(m, 10.2, 4.75, 0.13, 0, 0.06, LAMP2, n=6)                   # ACCESS
fr2 = FRONT(CZ - 0.7)                                               # lower recessed strip
fr2.box(m, 2.0, 0.85, 4.0, 1.65, 0.0, 0.08, SEAM)                   # controller port
fr2.decal(m, rect(2.3, 1.05, 3.7, 1.45), HOLE, lift=0.1)

# ---------------------------------------------------------------- lever switches
for sx in (-1, 1):
    x = sx * (W2 - PS)
    fz = D2 - 0.05
    m.box(x - 1.3, SEAMY + 0.5, fz - 0.5, x + 1.3, SEAMY + 1.0, fz + 0.45, LEVER)
