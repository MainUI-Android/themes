# SPDX-License-Identifier: GPL-3.0-or-later
"""American Laser Games light gun: the Colt single-action revolver replica of the Mad Dog
McCree (1990) cabinets, with its cable, built from memory (no hardware of the system
itself: ALG games ran on Amiga-based LaserDisc boards).

31 x 15.6 x 4.4 cm (with the cable), the size of a Colt Single Action Army with a
5.5" barrel. Lies on its side, muzzle to the right (+X), seen from +Z. What makes it read
as the Old West light gun, not any pistol:
  * the long thin barrel with the ejector rod housing under it and the blade front sight
  * the round cylinder in the frame, the spur hammer cocked up behind the top strap
  * the curved "plough handle" grip in dark plastic, the round trigger guard
  * the cable leaving the butt, as on every arcade gun
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import Mat, Model  # noqa: E402
from _arcade_cabinets import arc  # noqa: E402

SUBJECT = "American Laser Games light gun (Colt Single Action Army replica, Mad Dog McCree), with cable"
REFS = []
VIEW = (18, 20)
FLAT = (0, 0)

STEEL = Mat('shell', (74, 78, 86))        # frame, barrel: dark gun-grey plastic
CYL = Mat('metal', (128, 132, 140))       # cylinder, ejector rod
GRIP = Mat('shell2', (40, 32, 28))        # near-black grip panels (plastic cabinet guns)
DARK = Mat('trim', (30, 30, 34))          # backstrap, guard, cable
TRIG = Mat('button', (40, 40, 44))
BORE = Mat('hole', (8, 8, 10))
SCREW = Mat('metal', (170, 172, 178))

m = Model('alg')

T = 1.0                       # half thickness of the frame
BY = 10.2                     # barrel axis height
MX = 15.2                     # muzzle (5.5" barrel)

# ---------------------------------------------------------------- barrel
m.cylinder_x(0.0, BY, 0.85, 1.2, MX, STEEL, segments=12, left=False)
m.polygon([(MX + 0.02, BY + 0.4 * math.sin(a), 0.4 * math.cos(a))
           for a in (2 * math.pi * k / 8 for k in range(8))], BORE, normal=(1, 0, 0))
# ejector rod housing under the barrel, with its knob
m.cylinder_x(0.0, BY - 1.2, 0.5, 1.2, 10.6, STEEL, segments=8, left=False)
m.cylinder_x(0.0, BY - 1.2, 0.36, 10.6, 11.3, CYL, segments=8, left=False)
# blade front sight
m.extrude_xy([(13.8, BY + 0.7), (14.8, BY + 0.7), (14.7, BY + 1.35), (14.2, BY + 1.45)], -0.12, 0.12, STEEL)

# ---------------------------------------------------------------- frame
frame = [(-6.0, 11.25), (1.6, 11.25), (1.6, 8.2), (0.6, 7.6), (-2.2, 7.1), (-3.8, 7.3), (-5.2, 8.6),
         (-6.4, 10.0)]
m.extrude_xy(frame, -T, T, STEEL)
# top strap groove (the rear sight)
m.decal_xz([(-5.6, -0.15), (0.8, -0.15), (0.8, 0.15), (-5.6, 0.15)], 11.25, DARK)
# cylinder: six flutes drawn as lighter bands on a round drum
CR, CY, CX0, CX1 = 2.05, 9.35, -3.2, 0.9
m.cylinder_x(0.0, CY, CR, CX0, CX1, CYL, segments=12)
for k in range(6):
    a = 2 * math.pi * (k + 0.5) / 6
    y, z = CY + CR * math.sin(a), CR * math.cos(a)
    if z > 0.3:
        m.polygon([(CX0 + 0.5, y - 0.18, z + 0.03), (CX1 - 0.5, y - 0.18, z + 0.03),
                   (CX1 - 0.5, y + 0.18, z + 0.03), (CX0 + 0.5, y + 0.18, z + 0.03)], STEEL,
                  normal=(0, math.sin(a), math.cos(a)))
# frame screws
for sx, sy in ((-4.6, 8.6), (1.0, 8.4), (-4.2, 10.4)):
    m.cylinder_z(sx, sy, 0.22, T, T + 0.06, SCREW, segments=6, back=False)

# hammer: the spur cocked up and back
hammer = [(-6.1, 10.6), (-5.3, 11.2), (-5.6, 12.0), (-6.6, 12.9), (-7.4, 13.0), (-7.2, 12.6),
          (-6.6, 12.1), (-6.6, 11.0)]
m.extrude_xy(hammer, -0.4, 0.4, DARK)

# ---------------------------------------------------------------- grip
# the backstrap curve (the grip frame) and the two grip panels on it
grip = ([(-3.9, 7.3), (-5.2, 8.6), (-6.4, 10.0), (-6.8, 9.6), (-7.6, 7.6), (-8.6, 5.0), (-9.6, 2.2),
         (-9.8, 1.0), (-9.3, 0.25), (-8.2, 0.0), (-6.6, 0.25), (-5.9, 1.0), (-5.6, 2.6), (-5.0, 5.0)])
m.extrude_xy(grip, -T, T, DARK)
panel = [(-4.4, 7.0), (-5.4, 8.3), (-6.4, 9.4), (-7.3, 7.6), (-8.3, 5.0), (-9.2, 2.2), (-9.3, 1.2),
         (-8.8, 0.6), (-7.0, 0.6), (-6.3, 1.2), (-6.0, 2.6), (-5.4, 5.0)]
m.extrude_xy(panel, -T - 0.45, T + 0.45, GRIP, side=GRIP)
# grip screw
m.cylinder_z(-6.9, 5.0, 0.25, T + 0.45, T + 0.5, SCREW, segments=6, back=False)

# ---------------------------------------------------------------- trigger guard and trigger
outer = arc(-1.9, 7.2, 1.9, 180.0, 360.0, 8)
inner = arc(-1.9, 7.2, 1.5, 360.0, 180.0, 8)
m.extrude_xy([(x, y) for x, y in outer] + [(x, y) for x, y in inner], -0.35, 0.35, DARK)
trig = [(-1.75, 7.2), (-1.35, 7.2), (-1.6, 6.3), (-2.0, 5.9), (-2.2, 6.1), (-1.9, 6.5)]
m.extrude_xy(trig, -0.25, 0.25, TRIG)

# ---------------------------------------------------------------- cable
# the gun is lifted LIFT cm (below); the cable leaves the butt and curls down to the floor
LIFT = 2.6
CR_ = 0.42


def tube(p0, p1, r, color):
    """A round cable piece from p0 to p1 ((x, y) at z = 0)."""
    (xa, ya), (xb, yb) = p0, p1
    ln = math.hypot(xb - xa, yb - ya)
    ang = math.atan2(yb - ya, xb - xa)
    c, sn = math.cos(ang), math.sin(ang)
    ids = m.cylinder_x(0.0, 0.0, r, 0.0, ln, color, segments=8, left=False, right=False)
    m.transform(ids, lambda p: (xa + p[0] * c - p[1] * sn, ya + p[0] * sn + p[1] * c, p[2]))


cable = [(-8.6, 0.5), (-9.6, 0.1), (-10.6, -0.8), (-11.4, -1.6), (-12.4, -2.1), (-13.6, -2.18),
         (-15.0, -2.18)]
for a_, b_ in zip(cable, cable[1:]):
    tube(a_, b_, CR_, DARK)
m.polygon([(-15.0, -2.18 + CR_ * math.sin(a), CR_ * math.cos(a))
           for a in (2 * math.pi * k / 8 for k in range(8))], DARK, normal=(-1, 0, 0))
# strain relief at the butt
m.cylinder_x(0.0, 0.55, 0.6, -10.0, -8.8, DARK, segments=8, right=False)

# stand it on the floor: the cable's end touches y = 0
m.transform(list(range(len(m.tris))), Model.move(0.0, LIFT, 0.0))
