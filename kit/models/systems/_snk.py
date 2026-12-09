# SPDX-License-Identifier: GPL-3.0-or-later
"""Shared parts of the SNK models: the Neo Geo controller port and the Neo Geo
Pocket body (the monochrome and the Color share one shell and layout)."""
import math

from model import Model  # noqa: E402


def dsub_port(m, px, py, z, frame, hole, w=1.5, h=0.65):
    """The Neo Geo's 15-pin controller port on a front face at depth z: a
    frame wider at the top, the dark socket inside."""
    m.decal_xy([(px - w + 0.15, py - h), (px + w - 0.15, py - h), (px + w, py + h), (px - w, py + h)], z, frame,
               lift=0.03)
    m.decal_xy([(px - w + 0.4, py - h + 0.2), (px + w - 0.4, py - h + 0.2), (px + w - 0.3, py + h - 0.2),
                (px - w + 0.3, py + h - 0.2)], z, hole, lift=0.05)


def ngon(cx, cy, r, n, rot=0.0, ry=None):
    ry = r if ry is None else ry
    return [(cx + r * math.cos(math.radians(rot + 360 * i / n)), cy + ry * math.sin(math.radians(rot + 360 * i / n)))
            for i in range(n)]


def tilted(pts, cx, cy, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return [(cx + (x - cx) * c - (y - cy) * s, cy + (x - cx) * s + (y - cy) * c) for x, y in pts]


def pocket_outline(x0, y0, x1, y1, rt, rb, bow):
    """Front outline of the Neo Geo Pocket (CCW): flat top with small corners,
    big round bottom corners and a bottom edge bowed down by `bow`."""
    pts = []
    for cx, cy, r, a0, n in ((x1 - rt, y1 - rt, rt, 0, 3), (x0 + rt, y1 - rt, rt, 90, 3),
                             (x0 + rb, y0 + rb, rb, 180, 5), (x1 - rb, y0 + rb, rb, 270, 5)):
        for s in range(n + 1):
            a = math.radians(a0 + 90 * s / n)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        if a0 == 180:
            xa, xb = x0 + rb, x1 - rb
            for t in (0.25, 0.5, 0.75):
                pts.append((xa + (xb - xa) * t, y0 - bow * math.sin(math.pi * t)))
    return pts


def clip_left(pts, xc):
    """the part of a convex outline left of x = xc"""
    out = []
    for i in range(len(pts)):
        p, q = pts[i], pts[(i + 1) % len(pts)]
        if p[0] <= xc:
            out.append(p)
        if (p[0] <= xc) != (q[0] <= xc):
            t = (xc - p[0]) / (q[0] - p[0])
            out.append((xc, p[1] + (q[1] - p[1]) * t))
    return out


def pocket(m, P):
    """Neo Geo Pocket / Pocket Color, upright, screen facing +Z, bottom at y = 0.

    P: dict of sizes and Mats: W, H, D; BODY, CHIN, BACK, BEZEL, FRAME (frame
    round the LCD, or None), LCD, GATE, WELL, STICK, BTN, RIM (ring round A/B),
    PLATE (the crescent behind A/B, or None), HOLE, LED, DOOR; optional
    LEFT_PANEL (the face left of the screen window) and DOT (stick centre,
    default GATE); SPEAKER 'slots'
    or 'dots'; and the layout: SCREEN (x0, y0, x1, y1) of the bezel, LCD_BOX,
    JOY (x, y, r of the gate), POWER (x, y), LAMP (x, y), A, B, OPTION (x, y),
    SPK (x, y)."""
    W, H, D = P['W'], P['H'], P['D']
    X0, X1 = -W / 2, W / 2
    ZB, ZF = -D / 2, D / 2
    BOW = 0.12
    RT, RB = 0.55, 1.7
    ZS = ZF - 0.55              # where the front's rounded chin starts on the sides

    def outline(ix=0.0, it=0.0, ib=0.0, bow=BOW):
        return pocket_outline(X0 + ix, BOW + ib, X1 - ix, H - it, RT - min(ix, it) * 0.8, RB - ix, bow)

    def ring(outer, oz, inner, iz, col):
        n = len(outer)
        for i in range(n):
            a, b = outer[i], outer[(i + 1) % n]
            c, d = inner[(i + 1) % n], inner[i]
            if iz > oz:
                m.quad((a[0], a[1], oz), (b[0], b[1], oz), (c[0], c[1], iz), (d[0], d[1], iz), col)
            else:
                m.quad((b[0], b[1], oz), (a[0], a[1], oz), (d[0], d[1], iz), (c[0], c[1], iz), col)

    out = outline()
    # sides, back bevel and back
    m.extrude_xy(out, ZB + 0.3, ZS, P['BODY'], front=False, back=False)
    back_in = outline(0.25, 0.25, 0.3, BOW * 0.5)
    ring(out, ZB + 0.3, back_in, ZB, P['BACK'])
    m.polygon([(x, y, ZB) for x, y in back_in], P['BACK'], normal=(0, 0, -1))
    # front: two bands round to the flat face; deep at the bottom (the chin)
    mid = outline(0.1, 0.06, 0.55, BOW * 0.8)
    face = outline(0.2, 0.12, 1.25, BOW * 0.6)
    ring(out, ZS, mid, ZF - 0.14, P['CHIN'])
    ring(mid, ZF - 0.14, face, ZF, P['CHIN'])
    m.polygon([(x, y, ZF) for x, y in face], P['BODY'], normal=(0, 0, 1))
    if P.get('LEFT_PANEL'):
        m.decal_xy(clip_left(face, P['SCREEN'][0]), ZF, P['LEFT_PANEL'], lift=0.015)

    # screen
    sx0, sy0, sx1, sy1 = P['SCREEN']
    m.decal_xy(Model.rounded_rect(sx0, sy0, sx1, sy1, 0.3, 2), ZF, P['BEZEL'], lift=0.02)
    lx0, ly0, lx1, ly1 = P['LCD_BOX']
    if P.get('FRAME'):
        m.decal_xy(Model.rounded_rect(lx0 - 0.3, ly0 - 0.3, lx1 + 0.3, ly1 + 0.3, 0.12, 2), ZF, P['FRAME'],
                   lift=0.03)
    m.decal_xy([(lx0, ly0), (lx1, ly0), (lx1, ly1), (lx0, ly1)], ZF, P['LCD'], lift=0.04)

    # stick: gate ring, well, cap
    jx, jy, jr = P['JOY']
    m.decal_xy(ngon(jx, jy, jr, 16), ZF, P['GATE'], lift=0.02)
    m.decal_xy(ngon(jx, jy, jr * 0.78, 16), ZF, P['WELL'], lift=0.03)
    m.cylinder_z(jx, jy, jr * 0.58, ZF, ZF + 0.32, P['STICK'], segments=14, back=False)
    m.decal_xy(ngon(jx, jy, jr * 0.28, 12), ZF + 0.32, P.get('DOT', P['GATE']), lift=0.02)

    # power switch (pill) and lamp
    px, py = P['POWER']
    m.decal_xy(Model.rounded_rect(px - 0.48, py - 0.2, px + 0.48, py + 0.2, 0.2, 3), ZF, P['BTN'], lift=0.04)
    lx, ly = P['LAMP']
    m.decal_xy(ngon(lx, ly, 0.12, 8), ZF, P['LED'], lift=0.03)

    # speaker
    spx, spy = P['SPK']
    if P['SPEAKER'] == 'slots':
        m.decal_xy(Model.rounded_rect(spx - 0.62, spy - 0.5, spx + 0.62, spy + 0.5, 0.1, 1), ZF, P['RIM'],
                   lift=0.02)
        for row in (0.24, -0.24):
            for k in range(5):
                x = spx - 0.44 + 0.22 * k
                m.decal_xy([(x - 0.05, spy + row - 0.19), (x + 0.05, spy + row - 0.19),
                            (x + 0.05, spy + row + 0.19), (x - 0.05, spy + row + 0.19)], ZF, P['HOLE'], lift=0.03)
    else:
        for i in range(4):
            for j in range(4):
                x, y = spx - 0.39 + 0.26 * i, spy - 0.39 + 0.26 * j
                m.decal_xy(ngon(x, y, 0.07, 4, 45), ZF, P['HOLE'], lift=0.02)

    # A / B on a slant, option button
    (ax, ay), (bx, by) = P['A'], P['B']
    ang = math.degrees(math.atan2(by - ay, bx - ax))
    if P.get('PLATE'):
        cx, cy = (ax + bx) / 2, (ay + by) / 2
        half = math.hypot(bx - ax, by - ay) / 2
        pill = tilted(Model.rounded_rect(cx - half - 0.8, cy - 0.78, cx + half + 0.8, cy + 0.78, 0.78, 4),
                      cx, cy, ang)
        m.decal_xy(pill, ZF, P['RIM'], lift=0.02)
        inner = tilted(Model.rounded_rect(cx - half - 0.68, cy - 0.66, cx + half + 0.68, cy + 0.66, 0.66, 4),
                       cx, cy, ang)
        m.decal_xy(inner, ZF, P['PLATE'], lift=0.03)
    for bxx, byy in ((ax, ay), (bx, by)):
        m.decal_xy(tilted(ngon(bxx, byy, 0.68, 14, ry=0.58), bxx, byy, ang), ZF, P['RIM'], lift=0.04)
        m.cylinder_z(bxx, byy, 0.47, ZF, ZF + 0.26, P['BTN'], segments=12, back=False)
    ox, oy = P['OPTION']
    m.decal_xy(ngon(ox, oy, 0.33, 10), ZF, P['RIM'], lift=0.03)
    m.cylinder_z(ox, oy, 0.24, ZF, ZF + 0.12, P['BTN'], segments=10, back=False)

    # top edge: cartridge slot at the back, link port at the front right
    m.decal_xz([(-2.95, ZB + 0.9), (2.95, ZB + 0.9), (2.95, ZB + 0.3), (-2.95, ZB + 0.3)], H, P['HOLE'], lift=0.02)
    m.decal_xz([(3.7, ZF - 0.75), (4.7, ZF - 0.75), (4.7, ZF - 1.1), (3.7, ZF - 1.1)], H, P['HOLE'], lift=0.02)

    # back (seen from behind, +x is on the left): AA battery door, coin-cell cover, screws
    def back(pts, col, lift=0.02):
        m.polygon([(x, y, ZB - lift) for x, y in pts], col, normal=(0, 0, -1))

    back(Model.rounded_rect(2.9, 1.3, 6.0, 7.2, 0.3, 2), P['DOOR'])
    back(Model.rounded_rect(3.05, 1.45, 5.85, 7.05, 0.25, 2), P['BACK'], lift=0.04)
    back(ngon(-4.7, 2.4, 1.3, 16), P['DOOR'])
    back(ngon(-4.7, 2.4, 1.15, 16), P['BACK'], lift=0.04)
    for x, y in ((-3.6, 6.9), (-5.7, 4.6), (-2.4, 1.0)):
        back(ngon(x, y, 0.18, 8), P['HOLE'])
