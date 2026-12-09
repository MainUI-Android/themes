# SPDX-License-Identifier: GPL-3.0-or-later
"""Shared shapes for the odd Nintendo models (virtualboy, gameandwatch). Not a system itself."""
from models import module  # noqa: E402

h = module('_nintendo_handheld')


def raised_ring(m, outer, inner, height, color):
    """A lip [height] high standing on the +Z face between two outlines (3D, equal length, at
    one depth): its top face, its outer wall and its inner wall."""
    up = [(x, y, z + height) for x, y, z in outer]
    ui = [(x, y, z + height) for x, y, z in inner]
    h.ring_face(m, up, ui, color, (0, 0, 1))
    h.band(m, outer, up, color)
    h.band(m, inner, ui, color, inward=True)
