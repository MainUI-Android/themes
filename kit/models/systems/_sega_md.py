# SPDX-License-Identifier: GPL-3.0-or-later
"""Shared parts of the Sega Mega Drive / Genesis models (megadrive, msumd, segacd, sega32x):
the model 1 console and the numbers the add-ons fit to. Not a system itself.

The console (28.0 x 21.2 x 7.0 cm, black), centred on x = 0, z = 0, front +Z, as the
owner's lineup photos show it (Genesis and Mega Drive model 1 from the front right):
  * a low slab on a dark plinth, every top edge softly rounded, the front corners
    rounded in plan; the top is flat over the back half and slopes gently down to a
    3.2 cm front face
  * the big raised disc right of centre (16.4 cm across), level, so its skirt grows
    taller where the top slopes away at the front: a rounded rim, the platform a step
    below its top; the cartridge slot (11.4 x 2.3 cm, two black dust flaps) at the back
    of the platform; the red band over the front of the rim and platform
  * the long ribbed vent at the back left, along the left edge
  * front left on the slope: the control panel with the headphone jack, the volume
    slider, the power slide switch and the light grey reset button; the two controller
    ports in the front face at the right
  * back: EXT, A/V, DC and RF jacks; right side: the expansion port cover
"""
import math

from model import Mat

BODY = Mat('shell', (40, 40, 44))      # black plastic, lifted so it shades
DARK = Mat('trim', (22, 22, 25))       # recesses: vent field, control panel, plinth
FLAP = Mat('trim', (28, 28, 31))       # slot dust flaps
HOLE = Mat('hole', (8, 8, 10))         # slot, vent slits, jacks, ports
KNOB = Mat('button', (84, 84, 90))     # headphone jack
SLIDE = Mat('button', (48, 48, 52))    # power slide switch, black
RESET = Mat('button', (215, 218, 224))  # the light grey reset button
RED = Mat('accent', (190, 30, 38))     # the red band on the disc
PIN = Mat('metal', (128, 128, 136))    # controller port pins

W, D = 28.0, 21.2
X1, Z1 = W / 2, D / 2
BOT = 0.45                 # underside of the body (the plinth below it)
RF, RB = 1.6, 0.7          # plan radii of the front and back corners
RE = 1.2                   # rounding of the top edges
Y_TOP = 5.6                # the flat top at the back
ZA, ZB = 0.5, 3.0          # the bend from the flat top into the slope
Y_FRONT = 3.9              # the top at the front edge, before its rounding
SLOPE = (Y_TOP - Y_FRONT) / ((ZB - ZA) / 2 + (Z1 - ZB))
BENDS = [ZA, ZB]           # two creases of about 5 degrees each

# the disc: a level platform; rim profile (radius, height above Y_TOP) from the skirt in
DCX, DCZ = 3.6, -1.0
RIM = ((8.2, 0.45), (8.08, 0.86), (7.8, 1.18), (7.35, 1.4), (6.95, 1.4))
PLAT_H = 1.28              # the platform inside the rim, a step below its top
SEG = 48
DISC_TOP = Y_TOP + PLAT_H

# the cartridge slot at the back of the platform
SW, SD = 11.4, 2.3
SX0, SX1 = DCX - SW / 2, DCX + SW / 2
SZ1 = DCZ - 2.0
SZ0 = SZ1 - SD
SZ = (SZ0 + SZ1) / 2
LIP = 0.28                 # flaps this far below the platform
Y_FLOOR = 1.2              # cavity floor

# the red band: the platform in front of this chord, within this half width
RED_Z, RED_HX = 5.8, 3.3

EXP_Z, EXP_Y = (-3.5, 5.5), (1.2, 3.4)    # the expansion port cover on the right side


def ytop(z):
    """Height of the top surface at depth z (before the edge rounding)."""
    if z <= ZA:
        return Y_TOP
    if z <= ZB:
        return Y_TOP - SLOPE / 2 * (z - ZA)
    return Y_TOP - SLOPE * (ZB - ZA) / 2 - SLOPE * (z - ZB)


def clip(poly, fn):
    """The part of a 2D polygon where the linear function fn(p) >= 0 (Sutherland-Hodgman)."""
    out = []
    for i in range(len(poly)):
        a, b = poly[i], poly[(i + 1) % len(poly)]
        fa, fb = fn(a), fn(b)
        if fa >= 0:
            out.append(a)
        if fa * fb < 0:
            t = fa / (fa - fb)
            out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    return out


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def circle(cx, cy, r, n, a0=0.0):
    return [(cx + r * math.cos(math.radians(a0 + 360.0 * i / n)),
             cy + r * math.sin(math.radians(a0 + 360.0 * i / n))) for i in range(n)]


def face(m, pts, col, ref):
    """A triangle or quad wound to face direction ref."""
    def nrm(a, b, c):
        return ((b[1] - a[1]) * (c[2] - a[2]) - (b[2] - a[2]) * (c[1] - a[1]),
                (b[2] - a[2]) * (c[0] - a[0]) - (b[0] - a[0]) * (c[2] - a[2]),
                (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]))
    n = nrm(pts[0], pts[1], pts[2])
    if len(pts) == 4:
        n2 = nrm(pts[0], pts[2], pts[3])
        n = (n[0] + n2[0], n[1] + n2[1], n[2] + n2[2])
    if n[0] * ref[0] + n[1] * ref[1] + n[2] * ref[2] < 0:
        pts = pts[::-1]
    out = m.tri(pts[0], pts[1], pts[2], col)
    if len(pts) == 4:
        out += m.tri(pts[0], pts[2], pts[3], col)
    return out


def drape(m, poly, h, col, lift=0.0):
    """A flat shape (x, z points) laid on the top surface, h cm above it: cut where the
    top bends, so every piece is planar."""
    zs = BENDS
    bands = [(-1e9, zs[0])] + list(zip(zs, zs[1:])) + [(zs[-1], 1e9)]
    out = []
    for za, zb in bands:
        piece = clip(clip(poly, lambda p: p[1] - za), lambda p: zb - p[1])
        if len(piece) < 3:
            continue
        if za < -1e8:
            s = 0.0
        elif zb > 1e8:
            s = -SLOPE
        else:
            s = (ytop(zb) - ytop(za)) / (zb - za)
        out += m.polygon([(x, ytop(z) + h + lift, z) for x, z in piece], col, normal=(0, 1, -s))
    return out


def wall(m, p, q, h0, h1, col, ref):
    """An upright wall along the top surface from p to q (x, z), h0 to h1 above it."""
    return face(m, [(p[0], ytop(p[1]) + h0, p[1]), (q[0], ytop(q[1]) + h0, q[1]),
                    (q[0], ytop(q[1]) + h1, q[1]), (p[0], ytop(p[1]) + h1, p[1])], col, ref)


def block(m, x0, z0, x1, z1, h, col, h0=-0.05):
    """A block standing on the top surface: its top h above it, upright sides."""
    out = drape(m, rect(x0, z0, x1, z1), h, col)
    out += wall(m, (x0, z0), (x1, z0), h0, h, col, (0, 0, -1))
    out += wall(m, (x1, z1), (x0, z1), h0, h, col, (0, 0, 1))
    out += wall(m, (x0, z1), (x0, z0), h0, h, col, (-1, 0, 0))
    out += wall(m, (x1, z0), (x1, z1), h0, h, col, (1, 0, 0))
    return out


def outline(o, seg=4):
    """The body in plan, pulled o cm in: (x, z, kind) going round from the back right,
    with points on the straight sides where the top bends. Same structure for every o."""
    pts = []

    def arc(cx, cz, r, a0, a1):
        r = max(0.0, r - o)
        for s in range(seg + 1):
            a = math.radians(a0 + (a1 - a0) * s / seg)
            pts.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    arc(X1 - RB, -Z1 + RB, RB, -90, 0)
    for z in BENDS:
        pts.append((X1 - o, z))
    arc(X1 - RF, Z1 - RF, RF, 0, 90)
    arc(-X1 + RF, Z1 - RF, RF, 90, 180)
    for z in reversed(BENDS):
        pts.append((-X1 + o, z))
    arc(-X1 + RB, -Z1 + RB, RB, 180, 270)
    return pts


def console(m):
    """The Mega Drive / Genesis model 1 into Model m."""
    # ---------------------------------------------------------- body
    steps = (90, 67.5, 45, 22.5, 0)               # the edge rounding, side to top
    rings = []
    for phi in steps:
        a = math.radians(phi)
        o = RE * (1 - math.sin(a))
        dy = -RE + RE * math.cos(a)
        rings.append([(x, ytop(z) + dy, z) for x, z in outline(o)])
    base = [(x, BOT, z) for x, z in outline(0)]
    n = len(base)

    def outward(p, q):
        return (q[2] - p[2], 0, -(q[0] - p[0]))  # perpendicular in plan, pointing out

    for i in range(n):
        j = (i + 1) % n
        p, q = base[i], base[j]
        ref = outward(p, q)
        if abs(ref[0]) + abs(ref[2]) < 1e-9:
            continue
        face(m, [p, q, rings[0][j], rings[0][i]], BODY, ref)
        for k in range(len(rings) - 1):
            a, b, c, d = rings[k][i], rings[k][j], rings[k + 1][j], rings[k + 1][i]
            face(m, [a, b, c, d], BODY, (ref[0], 1.2 * (k + 1) / len(rings), ref[2]))
    drape(m, outline(RE), 0.0, BODY)
    m.polygon(base, DARK, normal=(0, -1, 0))
    plinth = outline(0.55)
    m.prism(plinth, 0.0, BOT, DARK, top=False)

    # ---------------------------------------------------------- the disc
    ang = [2 * math.pi * (i + 0.5) / SEG for i in range(SEG)]

    def ring(r, h):
        return [(DCX + r * math.cos(a), Y_TOP + h, DCZ + r * math.sin(a)) for a in ang]

    def front_band(i):
        a = ang[i]
        return math.sin(a) > 0 and abs(r_mid * math.cos(a)) < RED_HX
    r_mid = 7.7
    skirt = ring(*RIM[0])
    for i in range(SEG):                              # skirt, down to the top surface
        j = (i + 1) % SEG
        p, q = skirt[i], skirt[j]
        lo_p = (p[0], ytop(p[2]) - 0.05, p[2])
        lo_q = (q[0], ytop(q[2]) - 0.05, q[2])
        face(m, [lo_p, lo_q, q, p], BODY, ((p[0] + q[0]) / 2 - DCX, 0, (p[2] + q[2]) / 2 - DCZ))
    rr = [ring(r, h) for r, h in RIM]
    for k in range(len(RIM) - 1):                     # the rounded rim
        for i in range(SEG):
            j = (i + 1) % SEG
            ref = ((rr[k][i][0] + rr[k][j][0]) / 2 - DCX, 0.6 * (k + 1), (rr[k][i][2] + rr[k][j][2]) / 2 - DCZ)
            col = RED if k >= 1 and front_band(i) else BODY
            face(m, [rr[k][i], rr[k][j], rr[k + 1][j], rr[k + 1][i]], col, ref)
    top = ring(RIM[-1][0], PLAT_H)
    for i in range(SEG):                              # the step down to the platform
        j = (i + 1) % SEG
        col = RED if front_band(i) else BODY
        face(m, [top[i], top[j], rr[-1][j], rr[-1][i]], col,
             (DCX - (top[i][0] + top[j][0]) / 2, 0, DCZ - (top[i][2] + top[j][2]) / 2))

    # the platform round the slot, the red band at the front
    def flat(poly, col, lift=0.0):
        if len(poly) >= 3:
            m.polygon([(x, DISC_TOP + lift, z) for x, z in poly], col, normal=(0, 1, 0))
    inner = [(x, z) for x, _, z in top]
    front = clip(inner, lambda p: p[1] - (DCZ + RED_Z))
    red = clip(clip(front, lambda p: RED_HX - (p[0] - DCX)), lambda p: RED_HX + (p[0] - DCX))
    rest = clip(inner, lambda p: (DCZ + RED_Z) - p[1])
    flat(red, RED)
    flat(clip(front, lambda p: (p[0] - DCX) - RED_HX), BODY)
    flat(clip(front, lambda p: -(p[0] - DCX) - RED_HX), BODY)
    flat(clip(rest, lambda p: SZ0 - p[1]), BODY)
    mid = clip(rest, lambda p: p[1] - SZ0)
    flat(clip(mid, lambda p: p[1] - SZ1), BODY)
    mid = clip(mid, lambda p: SZ1 - p[1])
    flat(clip(mid, lambda p: SX0 - p[0]), BODY)
    flat(clip(mid, lambda p: p[0] - SX1), BODY)

    # ---------------------------------------------------------- the slot
    yt, yl = DISC_TOP, DISC_TOP - LIP
    for (x0, z0, x1, z1, ref) in ((SX0, SZ0, SX1, SZ0, (0, 0, 1)), (SX1, SZ1, SX0, SZ1, (0, 0, -1)),
                                  (SX0, SZ1, SX0, SZ0, (1, 0, 0)), (SX1, SZ0, SX1, SZ1, (-1, 0, 0))):
        face(m, [(x0, yl, z0), (x1, yl, z1), (x1, yt, z1), (x0, yt, z0)], DARK, ref)
        face(m, [(x0, Y_FLOOR, z0), (x1, Y_FLOOR, z1), (x1, yl, z1), (x0, yl, z0)], HOLE, ref)
    m.polygon([(SX0, Y_FLOOR, SZ0), (SX1, Y_FLOOR, SZ0), (SX1, Y_FLOOR, SZ1), (SX0, Y_FLOOR, SZ1)], HOLE,
              normal=(0, 1, 0))
    with m.part('flap_back'):
        m.box(SX0 + 0.03, yl - 0.08, SZ0, SX1 - 0.03, yl, SZ - 0.04, FLAP)
    with m.part('flap_front'):
        m.box(SX0 + 0.03, yl - 0.08, SZ + 0.04, SX1 - 0.03, yl, SZ1, FLAP)

    # ---------------------------------------------------------- the vent, back left
    vx0, vz0, vx1, vz1 = -X1 + RE + 0.15, -Z1 + RE + 0.15, -9.4, 1.0
    drape(m, rect(vx0, vz0, vx1, vz1), 0.0, DARK, lift=0.02)
    for k in range(9):
        z = vz0 + 0.6 + k * 1.12
        drape(m, rect(vx0 + 0.35, z, vx1 - 0.35, z + 0.26), 0.0, HOLE, lift=0.04)

    # ---------------------------------------------------------- controls, front left
    drape(m, rect(-12.6, 4.6, -5.6, 9.1), 0.0, DARK, lift=0.02)          # control panel
    drape(m, circle(-11.95, 8.35, 0.42, 12), 0.0, KNOB, lift=0.04)       # headphone jack
    drape(m, rect(-11.0, 5.0, -9.75, 8.75), 0.0, HOLE, lift=0.04)        # volume slider
    drape(m, rect(-9.25, 5.0, -6.15, 6.95), 0.0, HOLE, lift=0.04)        # power switch
    block(m, -8.6, 5.35, -7.25, 6.6, 0.24, SLIDE)
    block(m, -9.0, 7.45, -6.4, 8.55, 0.26, RESET)                         # reset button

    # ---------------------------------------------------------- front face
    def front(pts, col, lift):
        m.polygon([(x, y, Z1 + lift) for x, y in pts], col, normal=(0, 0, 1))

    for px in (4.7, 7.8):                                                  # controller ports
        front([(px - 0.95, 2.2), (px - 0.8, 1.35), (px + 0.8, 1.35), (px + 0.95, 2.2)], HOLE, 0.02)
        front(rect(px - 0.62, 1.68, px + 0.62, 1.86), PIN, 0.04)

    # ---------------------------------------------------------- back and right side
    def back(pts, col, lift):
        m.polygon([(x, y, -Z1 - lift) for x, y in pts], col, normal=(0, 0, -1))

    back([(-9.8, 3.4), (-9.6, 2.5), (-7.4, 2.5), (-7.2, 3.4)], HOLE, 0.02)    # EXT
    back(circle(-3.4, 2.9, 0.75, 12), HOLE, 0.02)                           # A/V out
    back(circle(1.2, 2.9, 0.45, 10), HOLE, 0.02)                            # DC in
    back(circle(6.0, 2.9, 0.4, 10), DARK, 0.02)                             # RF out
    back(rect(8.4, 2.6, 9.6, 3.2), HOLE, 0.02)                              # channel switch
    m.polygon([(X1 + 0.02, y, z) for z, y in rect(EXP_Z[0], EXP_Y[0], EXP_Z[1], EXP_Y[1])], DARK,
              normal=(1, 0, 0))
    return m
