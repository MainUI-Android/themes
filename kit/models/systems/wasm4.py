# SPDX-License-Identifier: GPL-3.0-or-later
"""WASM-4 (the WebAssembly fantasy console): its four-colour palette as four chunky tiles
in a 2 x 2 grid on a tray, low-poly.

WASM-4 has no hardware; the object standing for it is its line-art icon's 2 x 2 palette
made solid. About 11 x 2 x 11 cm, lying flat. What makes it read as WASM-4:
  * exactly four colours, as WASM-4 draws everything with four: its default palette,
    lightest (#E0F8CF), light (#86C06C), dark (#306850) and darkest (#071821), in
    reading order
  * chunky square tiles with bevelled edges, a clear groove between them
  * a tray in WebAssembly's purple holding them
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import Mat, Model  # noqa: E402
from _fantasy import slab  # noqa: E402

SUBJECT = "WASM-4 fantasy console: its four palette colours as tiles on a purple tray"
REFS = ["search: WASM-4 fantasy console",
        "search: WebAssembly logo"]
VIEW = (24, 48)
FLAT = (0, 62)

TRAY = Mat('shell', (101, 79, 240))        # WebAssembly purple
TILES = [Mat('accent', (224, 248, 207)),   # palette colour 1 (lightest)
         Mat('accent', (134, 192, 108)),   # 2
         Mat('accent', (48, 104, 80)),     # 3
         Mat('accent', (7, 24, 33))]       # 4 (darkest)

H = 5.5                      # half size of the tray
YP = 1.0                     # tray top
T = 4.3                      # tile size
G = 0.3                      # half the groove between tiles
YT = 2.1                     # tile top

m = Model('wasm4')

slab(m, -H, -H, H, H, 1.2, 0.0, YP, TRAY, bevel=0.35, drop=0.18, bottom=True, seg=6)
# the four tiles, reading order: top left, top right, bottom left, bottom right
for k, (sx, sz) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
    x0 = G if sx > 0 else -G - T
    z0 = G if sz > 0 else -G - T
    slab(m, x0, z0, x0 + T, z0 + T, 0.35, YP, YT, TILES[k], bevel=0.32, drop=0.17, seg=3)
