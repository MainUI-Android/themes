# SPDX-License-Identifier: GPL-3.0-or-later
"""Shared parts of the pocket devices (palm, j2me): the slab, keys and decals of _pc_phone and
a stylus. Not a system itself."""
from _pc_phone import circle, decal, offset, pill, rect, rod, round_key, rr, rr_key, rrect, slab  # noqa: F401


def stylus(m, a, b, r, barrel, tip, n=10):
    """A PDA stylus from its point a to its end b: a metal cone and collar, the plastic
    barrel, a metal end cap."""
    def at(t):
        return tuple(a[k] + (b[k] - a[k]) * t for k in range(3))
    rod(m, at(0.0), at(0.06), 0.0, r * 0.55, tip, n=n, cap_a=False, cap_b=False)
    rod(m, at(0.06), at(0.1), r * 0.55, r, tip, n=n, cap_a=False, cap_b=False)
    rod(m, at(0.1), at(0.9), r, r, barrel, n=n, cap_a=False, cap_b=False)
    rod(m, at(0.9), at(1.0), r, r, tip, n=n, cap_a=False)
