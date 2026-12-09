# SPDX-License-Identifier: GPL-3.0-or-later
"""The Android robot, low-poly: Google's mascot, shared by Google under CC BY 3.0 (credit
in ../README.md).

Built from Google's flat artwork, turned round its upright axis the way Google's own 3D
robots are: stands upright, the face to +Z. What makes it read as the robot:
  * the cylinder body as wide as the head, its bottom edge well rounded
  * the dome head over a thin gap, the two antennae leaning out at 30 degrees
  * two small round eyes, set wide apart, a little above the dome's middle
  * the capsule arms beside the body (their tops at its top), the two short capsule
    legs under it at a third of its width from each side
  * all one green, Android green #3DDC84
"""
import math

from model import Mat, Model  # noqa: E402

SUBJECT = "The Android robot (Google's mascot, CC BY 3.0)"
REFS = ["Google's Android robot artwork, CC BY 3.0 (Android brand guidelines)"]
VIEW = (24, 12)
FLAT = (0, 0)
FOV = 24

GREEN = Mat('shell', (61, 220, 132))
EYE = Mat('screen', (255, 255, 255))

S = 0.1                         # Google's artwork units (body 51 wide) to model units
R = 25.5                        # body and head radius
BODY_Y0, BODY_Y1 = 19.0, 62.0   # body bottom, top
FOOT_R = 7.0                    # the body's rounded bottom edge
HEAD_Y = 65.0                   # the dome's flat bottom
LIMB = 6.0                      # arm and leg radius

m = Model('android')


def arc(cx, cy, r, a0, a1, steps):
    """(r, y) profile points on a circle in the (r, y) plane, from a0 to a1 degrees."""
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / steps)),
             cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / steps))) for i in range(steps + 1)]


def lathe(prof, color, seg):
    """A closed surface of revolution round the Y axis; prof (r, y) runs from top to bottom."""
    out = []
    for j in range(seg):
        a0, a1 = 2 * math.pi * j / seg, 2 * math.pi * (j + 1) / seg
        for (r0, y0), (r1, y1) in zip(prof, prof[1:]):
            out += m.quad((r0 * math.cos(a0) * S, y0 * S, r0 * math.sin(a0) * S),
                          (r0 * math.cos(a1) * S, y0 * S, r0 * math.sin(a1) * S),
                          (r1 * math.cos(a1) * S, y1 * S, r1 * math.sin(a1) * S),
                          (r1 * math.cos(a0) * S, y1 * S, r1 * math.sin(a0) * S), color)
    return out


def capsule(r, y0, y1, seg=16, steps=4):
    """A capsule round the Y axis, its cylinder from y0 to y1."""
    return lathe([(0.0, y1 + r)] + arc(0, y1, r, 90, 0, steps)[1:] + arc(0, y0, r, 0, -90, steps)[1:],
                 GREEN, seg)


def rot_z(deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return lambda p: (p[0] * c - p[1] * s, p[0] * s + p[1] * c, p[2])


# ---------------------------------------------------------------- body and head
lathe([(0.0, BODY_Y1), (R, BODY_Y1)] + arc(R - FOOT_R, BODY_Y0 + FOOT_R, FOOT_R, 0, -90, 6)
      + [(0.0, BODY_Y0)], GREEN, 32)
lathe(arc(0, HEAD_Y, R, 90, 0, 9) + [(0.0, HEAD_Y)], GREEN, 32)

# ---------------------------------------------------------------- arms and legs
for sx in (-1, 1):
    m.transform(capsule(LIMB, 34.0, 58.0), Model.move(sx * 33.5 * S, 0, 0))
    m.transform(capsule(LIMB, 6.0, 30.0), Model.move(sx * 9.5 * S, 0, 0))

# ---------------------------------------------------------------- antennae
for sx in (-1, 1):
    t = lathe([(0.0, 33.5 + 1.4)] + arc(0, 33.5, 1.4, 90, 0, 3)[1:] + [(1.4, 17.0), (0.0, 17.0)],
              GREEN, 10)
    m.transform(t, lambda p, f=rot_z(sx * -30): Model.move(0, HEAD_Y * S, 0)(f(p)))

# ---------------------------------------------------------------- eyes: discs on the dome
for sx in (-1, 1):
    dx, dy = sx * 11.5, 11.0
    n = (dx / R, dy / R, math.sqrt(R * R - dx * dx - dy * dy) / R)
    u = (n[2], 0.0, -n[0])
    ul = math.hypot(u[0], u[2])
    u = (u[0] / ul, 0.0, u[2] / ul)
    v = (n[1] * u[2] - n[2] * u[1], n[2] * u[0] - n[0] * u[2], n[0] * u[1] - n[1] * u[0])
    c = [(R + 0.25) * k for k in n]
    c[1] += HEAD_Y
    pts = []
    for i in range(14):
        a = 2 * math.pi * i / 14
        pts.append(tuple((c[k] + 3.0 * (math.cos(a) * u[k] + math.sin(a) * v[k])) * S for k in range(3)))
    m.polygon(pts, EYE, normal=n)
