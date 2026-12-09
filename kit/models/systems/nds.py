# SPDX-License-Identifier: GPL-3.0-or-later
"""Nintendo DS (original NTR-001, 2004), silver, opened: low-poly.

Real size closed 14.87 x 2.875 x 8.47 cm (W x H x D): the lower half about 2.0 thick at the
front, falling slightly to the hinge, the lid 14.4 x 7.9 x 0.95. Shape and features from the
owner's photos of a silver and an Electric Blue DS, opened, from the front left and above,
and of the silver one closed. Both halves are built lying face up (x across, y = depth from
the front edge, z up), then posed: the lower half stays on the table, the lid turns about
the hinge. What makes it read as the original DS (not the DS Lite or 3DS):
  * the lid opened to about 135 degrees, its lower edge right down on the lower half: the
    black-framed top screen in the middle, a speaker grille each side, round corners
  * the short hinge on the lower half's back edge, mostly hidden in a notch of the lid:
    a long knuckle, the centre knuckle and two narrow rings
  * the thick lower half with a smooth bulging front edge, big round front corners and a
    dark underside with port blocks; the lighter centre panel from the hinge to the front,
    filled by the pale touch screen, grooves to the flush wings: the D-pad with the POWER
    slot above it on the left, X / Y / A / B with SELECT and START above on the right, the
    dark L / R round the back corners
"""
import math

from model import Mat, Model  # noqa: E402
from models import module  # noqa: E402

h = module('_nintendo_modern')

SUBJECT = "Nintendo DS (original NTR-001, 2004), silver, opened"
REFS = ["owner photo: original DS in silver, opened, front left from above, stylus "
        "(refs/nds/3.jpg)",
        "owner photo: original DS in Electric Blue, opened, front left from above "
        "(refs/nds/4.jpg, shape only)",
        "owner photo: original DS in silver, closed, lid and front edge (refs/nds/5.jpg)"]
VIEW = (-20, 30)
FLAT = (0, 38)
FOV = 20
OPEN = 45                                   # the lid raised this many degrees from the table

SILVER = Mat('shell', (200, 201, 204))      # body and lid (3.jpg, 5.jpg)
PANEL = Mat('shell2', (222, 223, 226))      # the lighter centre panel round the touch screen
UNDER = Mat('trim', (60, 61, 64))           # the dark underside band
BLOCK = Mat('hole', (26, 26, 29))           # the dark port blocks under the front edge
GROOVE = Mat('trim', (112, 114, 120))       # grooves between the wings and the centre panel
HINGE = Mat('shell', (178, 179, 183))        # the hinge knuckles
SEAM = Mat('trim', (70, 72, 76))            # seams between knuckles
FRAME = Mat('trim', (24, 24, 26))           # the top screen's black frame
TFRAME = Mat('trim', (128, 130, 136))       # the touch screen's thin frame
TOUCH = Mat('screen', (206, 210, 218))      # the touch screen, off (pale)
LCD = Mat('screen', (190, 198, 210))        # the top screen
KEY = Mat('button', (50, 51, 56))           # D-pad, X / Y / A / B, START / SELECT
SHOULDER = Mat('button', (82, 84, 90))      # L / R
HOLE = Mat('hole', (30, 30, 34))            # speaker holes, slots, microphone
LAMP = Mat('light', (120, 214, 90))         # power lamp

W2, DL, T = 7.435, 8.47, 1.9                # lower half: half width, depth, thickness
UW2, DU, TU = 7.2, 7.9, 0.95               # lid: half width, depth, thickness
PX = 3.95                                   # half width of the centre panel
HR = 0.55                                   # hinge radius
HYB = DL - 0.62                             # hinge axis, depth in the lower half
NX, NG = 3.4, 1.18                          # the lid's notch round the hinge: half width, depth

# the lower half's side, bottom to top: (z, inset); bulging most a third of the way up
BASE_PROFILE = [(0.36, 0.46), (0.4, 0.369), (0.45, 0.265), (0.51, 0.191), (0.57, 0.137),
                (0.64, 0.089), (0.72, 0.05), (0.82, 0.02), (0.96, 0.003), (1.12, 0.007),
                (1.28, 0.038), (1.4, 0.08), (1.5, 0.131), (1.59, 0.192), (1.67, 0.266),
                (1.74, 0.357), (1.79, 0.435), (1.84, 0.511), (1.87, 0.577), (T, 0.66)]
BASE_R = (1.05, 1.05, 1.75, 1.75)           # plan corners: back right, back left, front left, front right
BASE_SEG = (2, 2, 10, 10)
RISE = 0.12                                 # the top's rise from the hinge to the front edge


def base_plan(i):
    return h.rrect(-W2 + i, i, W2 - i, DL - i, tuple(r - i for r in BASE_R), BASE_SEG)


def clip(poly, keep):
    """Sutherland-Hodgman: the part of poly where keep(p) >= 0 (keep linear)."""
    out = []
    for k in range(len(poly)):
        a, b = poly[k - 1], poly[k]
        fa, fb = keep(a), keep(b)
        if fa >= 0:
            out.append(a)
        if (fa >= 0) != (fb >= 0):
            t = fa / (fa - fb)
            out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    return out[1:] + out[:1]


def ring_poly(corners, inset, seg=4):
    """A rectilinear polygon with rounded corners [(x, y, r)], counter-clockwise, shrunk by
    inset (convex corners' radii shrink, concave ones grow)."""
    n = len(corners)
    pts = []
    for k in range(n):
        p0, p1, p2 = corners[k - 1], corners[k], corners[(k + 1) % n]
        d1 = _unit(p1[0] - p0[0], p1[1] - p0[1])
        d2 = _unit(p2[0] - p1[0], p2[1] - p1[1])
        n1, n2 = (-d1[1], d1[0]), (-d2[1], d2[0])
        convex = d1[0] * d2[1] - d1[1] * d2[0] > 0
        px, py = p1[0] + inset * (n1[0] + n2[0]), p1[1] + inset * (n1[1] + n2[1])
        r = max(0.02, p1[2] - inset if convex else p1[2] + inset)
        s = 1 if convex else -1
        cx, cy = px + s * r * (n1[0] + n2[0]), py + s * r * (n1[1] + n2[1])
        a0 = math.atan2(-s * n1[1], -s * n1[0])
        a1 = math.atan2(-s * n2[1], -s * n2[0])
        da = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
        cs = seg if p1[2] > 0.3 else 1
        for j in range(cs + 1):
            a = a0 + da * j / cs
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def _unit(x, y):
    l = math.hypot(x, y)
    return (x / l, y / l)


def lower():
    lo = Model('nds_lower')
    rings = [[(x, y, z) for x, y in base_plan(i)] for z, i in BASE_PROFILE]
    h.loft(lo, rings, SILVER)
    # the dark underside below the silver
    h.loft(lo, [[(x, y, z) for x, y in base_plan(i)] for z, i in ((0.0, 0.62), (0.4, 0.44))],
           UNDER, cap1=False)
    # dark port blocks under the front edge: the left one, and the jacks on the right
    for x0, x1 in ((-5.2, -2.3), (3.8, 5.9)):
        lo.box(x0, 0.32, 0.0, x1, 1.6, 0.58, BLOCK, faces=None)
    for sx in (-1, 1):
        for y0 in (1.3, DL - 1.8):
            lo.box(sx * 5.9 - 0.4, y0, 0.0, sx * 5.9 + 0.4, y0 + 0.5, 0.1, BLOCK)

    top = T
    cap = base_plan(BASE_PROFILE[-1][1])
    # the lighter centre panel between the wings, a groove along each side
    lo.polygon([(x, y, top + 0.01) for x, y in clip(clip(cap, lambda p: PX - p[0]), lambda p: p[0] + PX)],
               PANEL, normal=(0, 0, 1))
    for sx in (-1, 1):
        xa, xb = sorted((sx * PX, sx * (PX + 0.12)))
        h.decal(lo, clip(clip(cap, lambda p, xa=xa: p[0] - xa), lambda p, xb=xb: xb - p[0]), top, GROOVE)
    # the touch screen in its thin frame, the lamps and the microphone below it
    h.decal(lo, h.rrect(-3.25, 2.05, 3.25, 7.05, 0.08, 1), top, TFRAME)
    h.decal(lo, h.rect(-3.08, 2.22, 3.08, 6.88), top, TOUCH, lift=0.04)
    h.decal(lo, h.circle(3.45, 1.15, 0.1, 8), top, LAMP)
    h.decal(lo, h.circle(3.1, 1.15, 0.08, 8), top, HOLE)
    h.decal(lo, h.circle(-2.3, 0.95, 0.07, 6), top, HOLE)
    # D-pad, the POWER slide above it
    h.key(lo, h.cross(-5.65, 4.45, 0.95, 0.31), T, 0.18, KEY)
    h.decal(lo, h.rrect(-6.3, 6.6, -5.3, 7.05, 0.12, 2), T, HOLE)
    # X / Y / A / B, SELECT and START above them
    for dx, dy in ((0, 0.78), (-0.78, 0), (0.78, 0), (0, -0.78)):
        h.button(lo, 5.65 + dx, 4.45 + dy, 0.33, T, 0.16, KEY, segments=10)
    for x in (5.15, 6.1):
        h.key(lo, h.pill(x, 6.65, 0.72, 0.32), T, 0.07, KEY)
    # L and R round the back corners
    r0 = BASE_R[0]
    for sx in (-1, 1):
        outer = [(4.3, DL + 0.04)] + h.arc(W2 - r0, DL - r0, r0 + 0.04, 90, 0, 4)[:-1] + \
                [(W2 + 0.04, DL - r0 - 0.15)]
        inner = [(W2 - 0.4, DL - r0 - 0.15)] + h.arc(W2 - r0, DL - r0, r0 - 0.4, 0, 90, 4)[1:] + \
                [(4.3, DL - 0.4)]
        pts = [(sx * x, y) for x, y in outer + inner]
        if sx < 0:
            pts.reverse()
        lo.extrude_xy(pts, T - 0.85, T - 0.12, SHOULDER)
    return lo


def lid():
    up = Model('nds_lid')
    corners = [(UW2, 0.0, 0.5), (UW2, DU, 0.95), (-UW2, DU, 0.95), (-UW2, 0.0, 0.5),
               (-NX, 0.0, 0.08), (-NX, NG, 0.12), (NX, NG, 0.12), (NX, 0.0, 0.08)]
    segs = 4
    h.slab(up, lambda i: ring_poly(corners, i, segs), -TU / 2 + 0.12, TU / 2, SILVER,
           back_bevel=0.25, front_bevel=0.22)
    zf = TU / 2
    # the outside: a raised band down the middle, from the hinge to the front edge
    h.slab(up, lambda i: h.rrect(-4.1 + i, NG + i, 4.1 - i, DU - 0.03 - i, 0.25 - i / 2, 2),
           -TU / 2, -TU / 2 + 0.2, SILVER, back_bevel=0.12, front=False)
    # the top screen in its thick black frame, the speaker grilles, the bumpers
    h.decal(up, h.rrect(-3.6, 1.9, 3.6, 6.95, 0.12, 2), zf, FRAME)
    h.decal(up, h.rect(-3.08, 2.17, 3.08, 6.7), zf, LCD, lift=0.04)
    for sx in (-1, 1):
        h.dot_grid(up, sx * 5.6, 3.0, 6, 4, 0.31, 0.055, zf, HOLE)
        h.decal(up, h.rect(sx * 4.75 - 0.13, 1.4, sx * 4.75 + 0.13, 1.6), zf, GROOVE)
        h.button(up, sx * 4.65, DU - 0.6, 0.11, zf, 0.04, GROOVE, segments=8)
    return up


def hinge(m, ax, ay, az):
    """The hinge barrel along x on the axis (y = ay, z = az, model space after posing)."""
    for x0, x1, r in ((-3.3, -2.88, HR), (-2.82, 0.06, HR), (0.14, 2.28, HR + 0.03),
                      (2.36, 2.8, HR), (2.86, 3.3, HR)):
        m.cylinder_x(az, ay, r, x0, x1, HINGE, segments=10)
    m.cylinder_x(az, ay, HR - 0.07, -3.3, 3.3, SEAM, segments=8)


def build(name, open_deg):
    """The DS with its lid raised open_deg degrees from the table (180 = closed)."""
    m = Model(name)
    front_z = DL / 2

    def lay(p):                                         # lower-half frame -> model
        z = p[2] + RISE * (1 - p[1] / DL) * min(1.0, max(0.0, (p[2] - 1.0) / (T - 1.0)))
        return (p[0], z, front_z - p[1])
    m.merge(lower(), lay)
    b = math.radians(open_deg)
    dy, dz = math.sin(b), -math.cos(b)                  # up the lid, model y / z
    ny, nz = math.cos(b), math.sin(b)                   # out of its screen
    if open_deg >= 179:
        # closed: the lid face down on the lower half, the hinge in its notch
        ay, az = T + TU / 2 - 0.3, front_z - HYB
        cy, cz = T + TU, az - NG / 2
    else:
        ay, az = T + HR + 0.05, front_z - HYB           # hinge axis
        # the lid's lower back corner, so the hinge sits in its notch
        cy = ay - NG / 2 * dy - 0.22 * ny
        cz = az - NG / 2 * dz - 0.22 * nz

    def pose(p):
        d, s = p[1], p[2] + TU / 2
        return (p[0], cy + d * dy + s * ny, cz + d * dz + s * nz)
    m.merge(lid(), pose)
    hinge(m, 0, ay, az)
    h.recentre(m)
    return m


m = build('nds', OPEN)
