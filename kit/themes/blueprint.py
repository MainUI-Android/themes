"""Blueprint: a drafting sheet. Prussian-blue paper with a fine grid, white technical-pen lines,
ruled boxes and corner marks; every system is an orthographic drawing of its model with its
real width dimensioned in millimetres, and the focused item turns into a whiteprint marked in red."""
import math
import struct
import wave
from functools import lru_cache

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

import models
import render3d
from theme_kit import APPS, BADGES, GLYPHS, SS, TILES, Pen, S, Style, canvas, finish, hexc, rgba

PAPER = (24, 72, 146)        # blueprint blue
PAPER_D = (16, 52, 112)      # the sheet's margin: bars, panels
PAPER_DD = (12, 40, 88)      # input field, deep fills
GRID = (150, 200, 245)       # grid lines (drawn faint)
LINE = (236, 246, 255)       # technical-pen white
CYAN = (156, 206, 246)       # thin lines, unselected labels
SHEET = (236, 243, 250)      # the whiteprint a focused item turns into
SHEET_GRID = (150, 184, 222)
INK = (18, 58, 124)          # blue ink on the whiteprint
RED = (255, 126, 94)         # redline pencil, on blue
RED_D = (214, 64, 44)        # redline pencil, on white
CELL = (19, 59, 122)         # an unfocused cell: the paper under its translucent fill


# ---- layers ----------------------------------------------------------------------------------

def clear(w, h):
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


def mask(w, h, fn):
    """An L mask drawn supersampled by fn(ImageDraw) (1x coordinates through S()), box-filtered to 1x."""
    m = Image.new("L", (w * SS, h * SS), 0)
    fn(ImageDraw.Draw(m))
    return m.reduce(SS)


def paint(m, c, k=1.0):
    if k != 1.0:
        m = m.point(lambda v: min(255, int(v * k + 0.5)))
    out = Image.new("RGBA", m.size, rgba(c))
    out.putalpha(m)
    return out


def over(*layers):
    out = layers[0]
    for lay in layers[1:]:
        out = Image.alpha_composite(out, lay)
    return out


def solid(w, h, c, a=255):
    return Image.new("RGBA", (w, h), rgba(c, a))


def alpha_of(im):
    return im.getchannel("A")


# ---- drafting strokes (on a supersampled L ImageDraw, 1x coordinates) ---------------------------

def seg(d, x0, y0, x1, y1, w):
    d.line([(S(x0), S(y0)), (S(x1), S(y1))], fill=255, width=max(1, int(round(S(w)))))


def hrule(d, x0, x1, y, w=1.0):
    """A crisp horizontal rule: [y] is its centre."""
    d.rectangle([S(x0), S(y - w / 2), S(x1) - 1, S(y + w / 2) - 1], fill=255)


def vrule(d, x, y0, y1, w=1.0):
    d.rectangle([S(x - w / 2), S(y0), S(x + w / 2) - 1, S(y1) - 1], fill=255)


def box(d, x0, y0, x1, y1, w=1.0):
    """A ruled rectangle, its lines inside the box."""
    hrule(d, x0, x1, y0 + w / 2, w)
    hrule(d, x0, x1, y1 - w / 2, w)
    vrule(d, x0 + w / 2, y0, y1, w)
    vrule(d, x1 - w / 2, y0, y1, w)


def corners(d, x0, y0, x1, y1, arm, w=2.0):
    """Corner marks: an L at each corner of the box, lines inside it."""
    for x, sx in ((x0, 1), (x1, -1)):
        for y, sy in ((y0, 1), (y1, -1)):
            xa, xb = sorted((x, x + sx * arm))
            ya, yb = sorted((y, y + sy * w))
            d.rectangle([S(xa), S(ya), S(xb) - 1, S(yb) - 1], fill=255)
            xa, xb = sorted((x, x + sx * w))
            ya, yb = sorted((y, y + sy * arm))
            d.rectangle([S(xa), S(ya), S(xb) - 1, S(yb) - 1], fill=255)


def dashed(d, x0, y0, x1, y1, w, pattern):
    """A line in [pattern] (lengths: on, off, on, off...), from (x0, y0)."""
    n = math.hypot(x1 - x0, y1 - y0)
    if n == 0:
        return
    ux, uy = (x1 - x0) / n, (y1 - y0) / n
    t, i = 0.0, 0
    while t < n:
        ln = pattern[i % len(pattern)]
        if i % 2 == 0:
            e = min(n, t + ln)
            seg(d, x0 + ux * t, y0 + uy * t, x0 + ux * e, y0 + uy * e, w)
        t += ln
        i += 1


def arrowhead(d, x, y, dx, dy, length=6.0, half=1.7):
    """A filled dimension arrowhead with its tip at (x, y), pointing along (dx, dy)."""
    n = math.hypot(dx, dy) or 1
    ux, uy = dx / n, dy / n
    bx, by = x - ux * length, y - uy * length
    d.polygon([(S(x), S(y)), (S(bx - uy * half), S(by + ux * half)), (S(bx + uy * half), S(by - ux * half))], fill=255)


def hatch(d, x0, y0, x1, y1, step, w=0.8):
    """45 degree section hatching clipped to a box (drawn as segments)."""
    k = -(y1 - y0)
    while k < x1 - x0:
        # the line x = x0 + k + (y - y0), clipped to the box
        ya, yb = y0, y1
        xa, xb = x0 + k, x0 + k + (y1 - y0)
        if xa < x0:
            ya += x0 - xa
            xa = x0
        if xb > x1:
            yb -= xb - x1
            xb = x1
        if yb > ya:
            seg(d, xa, ya, xb, yb, w)
        k += step


def text(d, s, font, x, y, anchor="mm"):
    d.text((S(x), S(y)), s, font=font, fill=255, anchor=anchor)


# ---- the system pictures --------------------------------------------------------------------------

PIC_W, PIC_H = 106, 94    # the box a model's drawing is fitted into (2 px of it a margin)
PIC_AREA = 6300            # px of picture it is held to, so slabs, towers and handhelds weigh alike
ICON_CX, ICON_CY = 60, 64  # where a drawing and its dimension are centred together


def flat_view(sid):
    """The model's own FLAT angle; for a model that sets none and lies flat (a home console), a
    turned view from above the front, as the consoles that set one use."""
    mod = models.module(sid)
    if hasattr(mod, "FLAT"):
        return tuple(mod.FLAT)
    m = models.load(sid)
    v = np.array(m.verts, dtype=np.float64)[sorted({i for t in m.tris for i in t[:3]})]
    span = v.max(0) - v.min(0)
    return (20.0, 40.0) if span[2] > 1.2 * span[1] else (0.0, 0.0)


@lru_cache(maxsize=None)
def model_size(sid):
    """The drawing's buffer size: fitted into PIC_W x PIC_H, held to about PIC_AREA px of picture
    (between its bounding box and what it covers: slanted keyboards and gappy shapes are not
    left small, nor full-face handhelds big)."""
    cov = render3d.gbuffer(sid, 100, 100, flat=True, ss=1, view=flat_view(sid)).cov
    ys, xs = np.nonzero(cov)
    w, h = np.ptp(xs) + 1, np.ptp(ys) + 1
    k = min((PIC_W - 4) / w, (PIC_H - 4) / h, math.sqrt(PIC_AREA / math.sqrt(w * h * cov.sum())))
    return max(8, round(w * k)) + 4, max(8, round(h * k)) + 4


@lru_cache(maxsize=256)
def model_drawing(sid):
    """(G-buffer, A, B, width in mm): the orthographic drawing of [sid] and the ends of its front
    bottom edge in the buffer's 1x pixels, the edge its width is dimensioned along."""
    view = flat_view(sid)
    gb = render3d.gbuffer(sid, *model_size(sid), flat=True, view=view, pad=2)
    m = models.load(sid)
    P = np.array(m.verts, dtype=np.float64)[sorted({i for t in m.tris for i in t[:3]})]
    lo, hi = P.min(0), P.max(0)
    c = (lo + hi) / 2
    X, Y = (P - c) @ gb.right, (P - c) @ gb.up
    xm, ym = (X.min() + X.max()) / 2, (Y.min() + Y.max()) / 2

    def proj(p):
        q = np.asarray(p, dtype=np.float64) - c
        return (((q @ gb.right) - xm) * gb.scale + gb.W / 2) / gb.ss, (gb.H / 2 - ((q @ gb.up) - ym) * gb.scale) / gb.ss
    a = proj((lo[0], lo[1], hi[2]))
    b = proj((hi[0], lo[1], hi[2]))
    return gb, a, b, int(round((hi[0] - lo[0]) * 10))


def pen_lines(gb, color, width=2.2, inner_w=1.1, crowd=0.42):
    """render3d.lines, but where inner edges crowd closer than the pen can draw them (ribs, vents,
    keyboards) they fade to a lighter tone, as a draughtsman would draw them, instead of a solid mass."""
    sil, inner = render3d.edges(gb)
    outer = render3d.grow(sil, gb.ss * width / 2) & gb.cov
    inn = render3d.grow(inner, gb.ss * inner_w / 2) & gb.cov & ~outer
    dens = Image.fromarray((inn * 255).astype(np.uint8)).filter(ImageFilter.BoxBlur(gb.ss * 2.5))
    dens = np.asarray(dens, dtype=np.float64) / 255.0
    fade = 1.0 - 0.6 * np.clip((dens - crowd) / 0.25, 0, 1)
    alpha = np.maximum(outer.astype(np.float64), inn * fade)
    rgb = np.broadcast_to(np.array(color[:3], dtype=np.float64) / 255.0, alpha.shape + (3,))
    return render3d.down(gb, rgb, alpha)


def dimension_mask(w, h, a, b, off, label, font):
    """L mask: an aligned dimension of the edge a-b, [off] px below it: extension lines straight
    down from its ends, the dimension line parallel to the edge with arrowheads, [label] set in a
    break in the line."""
    (ax, ay), (bx, by) = a, b
    pa, pb = (ax, ay + off), (bx, by + off)
    ang = math.atan2(by - ay, bx - ax)
    n = math.hypot(bx - ax, by - ay) or 1.0
    ux, uy = (bx - ax) / n, (by - ay) / n
    mx, my = (pa[0] + pb[0]) / 2, (pa[1] + pb[1]) / 2
    half = font.getlength(label) / SS / 2 + 3.0
    below = half > n / 2 - 6.5       # no room between the arrows: the label goes under the line
    if below:
        half = 0.0

    def fn(d):
        for (x, y0), (_, y1) in ((a, pa), (b, pb)):
            seg(d, x, y0 + 2.5, x, y1 + 3.5, 0.9)
        if below:
            seg(d, *pa, *pb, 0.9)
        else:
            seg(d, *pa, mx - ux * half, my - uy * half, 0.9)
            seg(d, mx + ux * half, my + uy * half, *pb, 0.9)
        arrowhead(d, *pa, ax - bx, ay - by, 5.0, 1.6)
        arrowhead(d, *pb, bx - ax, by - ay, 5.0, 1.6)
    m = mask(w, h, fn)
    tw = int(font.getlength(label)) + 8 * SS
    th = int(font.size * 1.6)
    t = Image.new("L", (tw, th), 0)
    ImageDraw.Draw(t).text((tw / 2, th / 2), label, font=font, fill=255, anchor="mm")
    if abs(ang) > 0.01:
        t = t.rotate(-math.degrees(ang), resample=Image.BICUBIC, expand=True)
    big = Image.new("L", (w * SS, h * SS), 0)
    if below:
        mx, my = mx - math.sin(ang) * 7.5, my + math.cos(ang) * 7.5
    big.paste(t, (int(round(mx * SS - t.width / 2)), int(round((my + 0.3) * SS - t.height / 2))))
    return ImageChops.lighter(m, big.reduce(SS))


def lowest_below(cov, a, b):
    """How far the covered pixels of [cov] (bool, 1x) reach below the line through a and b."""
    ys, xs = np.nonzero(cov)
    if len(xs) == 0:
        return 0.0
    slope = (b[1] - a[1]) / ((b[0] - a[0]) or 1e-9)
    return float(((ys + 1.0) - (a[1] + slope * (xs + 0.5 - a[0]))).max())


def _morph(a, r, op):
    """Erosion (np.min) or dilation (np.max) of bool array [a] by a (2r+1) square, separably."""
    if r <= 0:
        return a
    win = np.lib.stride_tricks.sliding_window_view
    pad = np.pad(a, r, constant_values=False)
    a = op(win(pad, 2 * r + 1, axis=0), axis=-1)
    return op(win(a, 2 * r + 1, axis=1), axis=-1)


def section_lined(alpha_ss, r=2.6, rim=1.3, step=3.2, w=0.9):
    """A glyph's solid areas (thicker than 2 [r] px; dots and strokes stay as drawn) as an outline
    with 45 degree section lining, the way a drawing shows a cut. [alpha_ss]: L at SS scale."""
    a = np.asarray(alpha_ss) > 127
    solid = _morph(_morph(a, int(r * SS), np.min), int(r * SS), np.max)
    if not solid.any():
        return alpha_ss
    inner = Image.fromarray((_morph(solid, int(rim * SS), np.min) * 255).astype(np.uint8))
    W, H = alpha_ss.size
    lines = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(lines)
    k = -float(H)
    while k < W:
        d.line([(k, H), (k + H, 0)], fill=255, width=max(1, int(round(w * SS))))
        k += step * SS
    keep = ImageChops.subtract(alpha_ss, inner)
    return ImageChops.lighter(keep, ImageChops.multiply(lines, inner))


def fill_holes(alpha, th=60):
    """The silhouette of a line drawing: everything the outside cannot reach."""
    m = alpha.point(lambda v: 255 if v > th else 0)
    pad = Image.new("L", (m.width + 2, m.height + 2), 0)
    pad.paste(m, (1, 1))
    ImageDraw.floodfill(pad, (0, 0), 128)
    return pad.point(lambda v: 0 if v == 128 else 255).crop((1, 1, m.width + 1, m.height + 1))


# ---- the sheet's lettering ---------------------------------------------------------------------

TILE_NO = {"recent": "01", "favorite": "02", "game": "03", "emulators": "04", "retroarch": "05", "app": "06",
           "setting": "07"}


class Theme(Style):
    name = "Blueprint"
    author = "MainUI"
    description = ("A drafting sheet: white technical-pen drawings of every console on gridded blueprint blue, "
                   "dimensioned in millimetres, with ruled boxes, corner marks and whiteprint focus.")

    bg_top = PAPER
    bg_bottom = PAPER
    accent = RED_D               # toasts and progress (MainUI writes white on it)
    accent2 = PAPER_D
    highlight = RED              # the page counter's current page
    text = LINE
    muted = CYAN
    glyph_n = LINE
    glyph_f = INK
    panel = PAPER_D
    panel_alpha = 248
    bar = PAPER_D

    font_file = "AllertaStencil-Regular.ttf"
    font_license = "OFL-AllertaStencil.txt"
    title_size, hint_size, list_size, grid1x4, grid3x4, battery_size = 26, 22, 23, 20, 15, 17
    icon_quant = 64
    sel_icons = True

    # ---- the paper ------------------------------------------------------------------------
    def grid_layer(self, w, h, ox=0, oy=0, minor=10, major=50, c=GRID, ka=26, kb=64):
        """The fine grid: 1 px lines every [minor] px, stronger every [major] px."""
        im = clear(w, h)
        d = ImageDraw.Draw(im)
        for x in range(-ox % minor, w, minor):
            a = kb if (x + ox) % major == 0 else ka
            d.line([(x, 0), (x, h - 1)], fill=rgba(c, a))
        for y in range(-oy % minor, h, minor):
            a = kb if (y + oy) % major == 0 else ka
            d.line([(0, y), (w - 1, y)], fill=rgba(c, a))
        # crossings were drawn twice: put them back to one line's strength
        for x in range(-ox % minor, w, minor):
            for y in range(-oy % minor, h, minor):
                a = kb if (x + ox) % major == 0 or (y + oy) % major == 0 else ka
                im.putpixel((x, y), rgba(c, a))
        return im

    def background(self, w=640, h=480):
        # a cyanotype is never quite even: a soft, slightly darker edge
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float64)
        r = np.hypot((xx - w / 2) / (w / 2), (yy - h / 2) / (h / 2))
        k = 1.0 - 0.10 * np.clip(r - 0.35, 0, None) ** 1.6
        base = np.array(PAPER, dtype=np.float64)[None, None, :] * k[..., None]
        im = Image.fromarray(np.dstack([base.round().astype(np.uint8), np.full((h, w), 255, np.uint8)]), "RGBA")
        im = over(im, self.grid_layer(w, h, ox=0, oy=0))

        # the drawing frame and its zone marks, in the margins the screens leave free
        def frame(d):
            vrule(d, 3, 60, 420, 1.6)
            vrule(d, w - 3, 60, 420, 1.6)
            for y in range(100, 420, 80):
                hrule(d, 0, 8, y, 1.2)
                hrule(d, w - 8, w, y, 1.2)
        im = over(im, paint(mask(w, h, frame), LINE, 0.75))
        f = self.font(9)

        def zones(d):
            for i, y in enumerate(range(60, 420, 80)):
                ch = "ABCDE"[i]
                text(d, ch, f, 9.5, y + 40)
                text(d, ch, f, w - 9.5, y + 40)
        im = over(im, paint(mask(w, h, zones), CYAN, 0.7))
        # the title block, in the corner above the footer
        x0, y0, x1, y1 = 458, 398, 632, 418
        cells = ((x0, 520, "MAINUI"), (520, 578, "SCALE 1:1"), (578, x1, "SHEET 1/1"))
        fs = self.font(9)

        def block(d):
            box(d, x0, y0, x1, y1, 1.2)
            for a, _, _ in cells[1:]:
                vrule(d, a, y0, y1, 0.8)

        def block_text(d):
            for a, b, t in cells:
                text(d, t, fs, (a + b) / 2, (y0 + y1) / 2 + 0.5)
        im = over(im, paint(mask(w, h, lambda d: d.rectangle([S(x0), S(y0), S(x1), S(y1)], fill=255)), PAPER_D, 0.5),
                  paint(mask(w, h, block), LINE, 0.6), paint(mask(w, h, block_text), CYAN, 0.8))
        return im.convert("RGB").convert("RGBA")

    # ---- bars ---------------------------------------------------------------------------------
    def _bar(self, top):
        """The sheet's margin: plain paper, the frame's double rule along the drawing and its zone ticks."""
        w, h = 640, 60
        im = solid(w, h, PAPER_D)
        y = 57 if top else 3          # the heavy border, on the drawing's side

        def rules(d):
            hrule(d, 0, w, y, 2.0)
            yt = y - 4.5 if top else y + 4.5
            hrule(d, 0, w, yt, 0.8)
            for x in range(80, w, 80):
                if x == 320:
                    continue
                if top:
                    vrule(d, x, yt - 4, y, 1.0)
                else:
                    vrule(d, x, y, yt + 4, 1.0)
            # centring mark at the middle of the edge
            if top:
                vrule(d, 320, yt - 7, y + 1, 2.0)
            else:
                vrule(d, 320, y - 1, yt + 7, 2.0)
        return over(im, paint(mask(w, h, rules), LINE, 0.85))

    def header_bar(self):
        return self._bar(True)

    def footer_bar(self):
        return self._bar(False)

    # ---- logo ---------------------------------------------------------------------------------
    def logo(self):
        """A title block cell: the first-angle projection symbol beside the name."""
        w, h = 196, 42
        f = self.font(20)
        cy = 21

        def fn(d):
            box(d, 1, 4, w - 1, 38, 1.4)
            vrule(d, 46, 4, 38, 1.2)
            # a truncated cone seen from the side, then from its end
            d.polygon([(S(8), S(cy - 4.5)), (S(21), S(cy - 9)), (S(21), S(cy + 9)), (S(8), S(cy + 4.5))], outline=255,
                      width=int(S(1.4)))
            d.ellipse([S(26), S(cy - 9), S(40), S(cy + 9)], outline=255, width=int(S(1.4)))
            d.ellipse([S(29.5), S(cy - 4.5), S(36.5), S(cy + 4.5)], outline=255, width=int(S(1.2)))
            text(d, "BLUEPRINT", f, (46 + w) / 2, 22)

        def centre(d):
            dashed(d, 5, cy, 43, cy, 0.8, (7, 1.6, 1.2, 1.6))
            dashed(d, 33, cy - 12, 33, cy + 12, 0.8, (7, 1.6, 1.2, 1.6))
        return over(paint(mask(w, h, centre), RED), paint(mask(w, h, fn), LINE))

    # ---- lists ----------------------------------------------------------------------------------
    def selection(self, h):
        """The selected row: a ruled box over a lighter wash, its ends marked with section arrows."""
        w = 640
        y0, y1 = 3, h - 3
        cy = h / 2
        wash = mask(w, h, lambda d: d.rectangle([S(5), S(y0), S(w - 5) - 1, S(y1) - 1], fill=255))
        rule = mask(w, h, lambda d: box(d, 5, y0, w - 5, y1, 1.6))

        def marks(d):
            for x, sx in ((5, 1), (w - 5, -1)):
                d.polygon([(S(x + sx * 1.5), S(cy - 6)), (S(x + sx * 9), S(cy)), (S(x + sx * 1.5), S(cy + 6))], fill=255)
        return over(paint(wash, (60, 120, 200), 0.72), paint(rule, LINE), paint(mask(w, h, marks), RED))

    def divider(self):
        w = 640
        return paint(mask(w, 4, lambda d: dashed(d, 20, 2, 620, 2, 1.0, (14, 3, 2, 3))), CYAN, 0.55)

    # ---- cards and tiles ------------------------------------------------------------------------
    def _sheet(self, w, h, bx, focused, arm=12):
        """A ruled box with corner marks; focused, a whiteprint: pale gridded paper, blue rules, red corners."""
        x0, y0, x1, y1 = bx
        shape = mask(w, h, lambda d: d.rectangle([S(x0), S(y0), S(x1) - 1, S(y1) - 1], fill=255))
        rule = mask(w, h, lambda d: box(d, x0, y0, x1, y1, 1.2))
        marks = mask(w, h, lambda d: corners(d, x0 - 3, y0 - 3, x1 + 3, y1 + 3, arm, 2.0))
        if focused:
            paper = solid(w, h, SHEET)
            paper = over(paper, self.grid_layer(w, h, -int(x0), -int(y0), 10, 50, SHEET_GRID, 56, 120))
            paper.putalpha(shape)
            return over(clear(w, h), paper, paint(rule, INK), paint(marks, RED))
        return over(paint(shape, PAPER_DD, 0.42), paint(rule, CYAN, 0.75), paint(marks, LINE))

    def card(self, w, h, focused):
        return self._sheet(w, h, (8, 7, w - 8, h - 6), focused, arm=11)

    def tile_base(self, focused):
        return self._sheet(156, 278, (12, 12, 144, 266), focused, arm=14)

    def _detail(self, key, focused):
        """The tile's picture: its glyph inside a detail circle with centre marks, and a title block."""
        w, h = 156, 278
        cx, cy, r = 78, 104, 46
        ink = INK if focused else LINE
        thin = INK if focused else CYAN
        g = canvas(w, h)
        TILES[key](ImageDraw.Draw(g), cx, cy, 29, (255, 255, 255, 255), 3.4)
        gm = alpha_of(finish(g))

        def circle_fn(d):
            d.ellipse([S(cx - r), S(cy - r), S(cx + r), S(cy + r)], outline=255, width=int(S(1.1)))

        def centre_fn(d):
            for ax, ay in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                seg(d, cx + ax * (r - 7), cy + ay * (r - 7), cx + ax * (r + 9), cy + ay * (r + 9), 1.0)

        f = self.font(11)
        no = TILE_NO.get(key, "00")

        def block_fn(d):
            box(d, 18, 226, 138, 256, 1.1)
            vrule(d, 62, 226, 256, 1.0)
            vrule(d, 102, 226, 256, 1.0)

        def block_text(d):
            text(d, "DWG", f, 40, 241.5)
            text(d, no, f, 82, 241.5)
            text(d, "1:1", f, 120, 241.5)
        return over(clear(w, h), paint(mask(w, h, circle_fn), thin, 0.9),
                    paint(mask(w, h, centre_fn), RED_D if focused else RED, 0.95),
                    paint(mask(w, h, block_fn), thin, 0.9), paint(mask(w, h, block_text), ink, 0.95), paint(gm, ink))

    def home_tile(self, key, focused):
        base = self.tile_base(focused)
        return over(base, self._detail(key, focused)) if key else base

    # ---- buttons and small parts ------------------------------------------------------------------
    def button(self, label, primary):
        """An item balloon: A filled white, the others ringed."""
        n = 54
        f = self.font(24)
        ring = mask(n, n, lambda d: d.ellipse([S(5), S(5), S(49), S(49)], outline=255, width=int(S(2.2))))
        disc = mask(n, n, lambda d: d.ellipse([S(5), S(5), S(49), S(49)], fill=255))
        letter = mask(n, n, lambda d: text(d, label, f, 27, 28))
        if primary:
            return over(paint(disc, LINE), paint(letter, INK))
        return over(paint(disc, PAPER_D), paint(ring, LINE), paint(letter, LINE))

    def pill(self, label, w, h=48):
        """A title-block cell."""
        f = self.font(15)

        def fn(d):
            box(d, 3, 9, w - 3, h - 9, 1.6)
            text(d, label, f, w / 2, h / 2 + 0.5)
        return over(paint(mask(w, h, lambda d: d.rectangle([S(3), S(9), S(w - 3) - 1, S(h - 9) - 1], fill=255)), PAPER_D),
                    paint(mask(w, h, fn), LINE))

    def dot(self, active):
        w, h = 24, 14
        if active:
            return paint(mask(w, h, lambda d: d.rectangle([S(5), S(4), S(19) - 1, S(10) - 1], fill=255)), RED)
        return paint(mask(w, h, lambda d: box(d, 9, 4, 15, 10, 1.2)), CYAN, 0.85)

    def toggle(self, on):
        """A slide switch drawn in plan: a ruled slot, the knob a hatched block (filled red when on)."""
        w, h = 92, 44
        x0, y0, x1, y1 = 8, 11, 84, 33
        kx0, kx1 = (50, 82) if on else (10, 42)
        slot = mask(w, h, lambda d: box(d, x0, y0, x1, y1, 1.6))
        knob = mask(w, h, lambda d: d.rectangle([S(kx0 + 1), S(y0 + 3), S(kx1 - 1) - 1, S(y1 - 3) - 1], fill=255))
        knob_rule = mask(w, h, lambda d: box(d, kx0 + 1, y0 + 3, kx1 - 1, y1 - 3, 1.3))
        if on:
            fill = paint(mask(w, h, lambda d: d.rectangle([S(x0), S(y0), S(x1) - 1, S(y1) - 1], fill=255)), (60, 120, 200), 0.7)
            return over(clear(w, h), fill, paint(slot, LINE), paint(knob, RED), paint(knob_rule, LINE))
        hat = ImageChops.multiply(mask(w, h, lambda d: hatch(d, kx0 + 1, y0 + 3, kx1 - 1, y1 - 3, 3.5, 0.8)), knob)
        return over(clear(w, h), paint(slot, CYAN, 0.9), paint(knob, PAPER_D), paint(hat, CYAN, 0.8),
                    paint(knob_rule, CYAN))

    def arrow(self, left, size=24):
        s = size
        if left:
            fn = lambda d: arrowhead(d, s * 0.2, s * 0.5, -1, 0, s * 0.62, s * 0.22)  # noqa: E731
        else:
            fn = lambda d: arrowhead(d, s * 0.8, s * 0.5, 1, 0, s * 0.62, s * 0.22)  # noqa: E731
        return paint(mask(s, s, fn), LINE)

    def panel_image(self, w, h):
        """A detail sheet: margin-blue paper with a heavy border, a thin inner rule and corner marks."""
        im = paint(mask(w, h, lambda d: d.rectangle([S(2), S(2), S(w - 2) - 1, S(h - 2) - 1], fill=255)), PAPER_D)
        g = self.grid_layer(w, h, 0, 0, 10, 50, GRID, 16, 34)
        g.putalpha(ImageChops.multiply(alpha_of(g), mask(w, h, lambda d: d.rectangle([S(9), S(9), S(w - 9) - 1,
                                                                                         S(h - 9) - 1], fill=255))))
        rules = mask(w, h, lambda d: (box(d, 2, 2, w - 2, h - 2, 2.0), box(d, 6, 6, w - 6, h - 6, 0.8)))
        marks = mask(w, h, lambda d: corners(d, 1, 1, w - 1, h - 1, 16, 3.0))
        return over(im, g, paint(rules, LINE, 0.9), paint(marks, RED))

    def folder_icon(self):
        n = 60

        def fn(d):
            pts = [(9, 48), (9, 14), (24, 14), (28, 19), (51, 19), (51, 48)]
            d.line([(S(x), S(y)) for x, y in pts + [pts[0]]], fill=255, width=int(S(2.2)), joint="curve")
            hrule(d, 9, 51, 25, 1.4)
        hat = mask(n, n, lambda d: hatch(d, 11, 27, 49, 46, 4.5, 0.9))
        return over(clear(n, n), paint(hat, CYAN, 0.7), paint(mask(n, n, fn), LINE))

    def favorite_mark(self):
        w, h = 34, 39
        pts = []
        for i in range(10):
            r = 14 if i % 2 == 0 else 6.0
            a = math.radians(-90 + i * 36)
            pts.append((17 + r * math.cos(a), 20 + r * math.sin(a)))
        return paint(mask(w, h, lambda d: d.polygon([(S(x), S(y)) for x, y in pts], fill=255)), RED)

    def battery(self, level, charging=False):
        n = 48

        def shell(d):
            box(d, 5, 15, 41, 33, 2.0)
            d.rectangle([S(41), S(20), S(44.5) - 1, S(28) - 1], fill=255)
        out = paint(mask(n, n, shell), LINE)
        k = max(1, int(round(level * 5))) if level > 0 else 0
        if k:
            c = RED if level <= 0.2 else LINE
            cells = mask(n, n, lambda d: [d.rectangle([S(8.5 + i * 6.4), S(18.5), S(13.2 + i * 6.4) - 1, S(29.5) - 1],
                                                      fill=255) for i in range(k)])
            out = over(out, paint(cells, c))
        if charging:
            pts = [(26, 7), (15, 26), (22, 26), (19, 41), (32, 20), (25, 20)]
            b = mask(n, n, lambda d: d.polygon([(S(x), S(y)) for x, y in pts], fill=255))
            edge = mask(n, n, lambda d: d.polygon([(S(x), S(y)) for x, y in pts], outline=255, width=int(S(3))))
            out = over(out, paint(edge, PAPER_D), paint(b, RED))
        return out

    def preview_frame(self):
        w, h = 250, 360
        return self._sheet(w, h, (6, 6, w - 6, h - 6), False, arm=16)

    def key(self, focused):
        w, h = 52, 40
        return self._sheet(w, h, (4, 4, w - 4, h - 4), focused, arm=7)

    def input_box(self):
        w, h = 560, 60
        sh = mask(w, h, lambda d: d.rectangle([S(3), S(3), S(w - 3) - 1, S(h - 3) - 1], fill=255))
        return over(paint(sh, SHEET), paint(mask(w, h, lambda d: box(d, 3, 3, w - 3, h - 3, 2.0)), INK),
                    paint(mask(w, h, lambda d: corners(d, 0, 0, w, h, 12, 2.0)), RED_D))

    # ---- system and app icons ---------------------------------------------------------------------
    def icon_picture(self, sid, selected, cy=ICON_CY):
        """The system as a technical drawing: its model in orthographic projection (the glyph for
        systems without one) on a paper-coloured silhouette, its width dimensioned in red."""
        w, h = 120, 130
        ink, paper, red = (INK, SHEET, RED_D) if selected else (LINE, CELL, RED)
        font = self.font(10.5)
        lay_lines, lay_fill = clear(w, h), Image.new("L", (w, h), 0)
        if sid != "search" and models.has(sid):
            gb, a, b, mm = model_drawing(sid)
            ox, oy = int(round(ICON_CX - gb.w / 2)), int(round(ICON_CY - gb.h / 2))
            lay_lines.alpha_composite(pen_lines(gb, ink), (ox, oy))
            cov = np.asarray(render3d.down(gb, np.zeros(gb.cov.shape + (3,)), gb.cov.astype(np.float64)))[..., 3]
            lay_fill.paste(Image.fromarray(cov), (ox, oy))
            a, b = (a[0] + ox, a[1] + oy), (b[0] + ox, b[1] + oy)
            label = str(mm)
        else:
            g = canvas(w, h)
            pen = Pen(ImageDraw.Draw(g), ICON_CX, 60, (255, 255, 255, 255), SS, w=2.3)
            pen.soft_c = (255, 255, 255, 0)
            (GLYPHS.get(sid) or GLYPHS["fallback"])(pen)
            ga = alpha_of(g)
            gm = alpha_of(finish(g))
            lay_lines = paint(section_lined(ga).reduce(SS), ink)
            lay_fill = fill_holes(gm)
            bb = gm.point(lambda v: 255 if v > 40 else 0).getbbox() or (10, 10, 110, 100)
            a, b = (bb[0] + 0.5, bb[3] - 0.5), (bb[2] - 0.5, bb[3] - 0.5)
            label = BADGES.get(sid) or "N.T.S."
        off = max(0.0, lowest_below(np.asarray(lay_fill) > 90, a, b)) + 9.0
        dim = dimension_mask(w, h, a, b, off, label, font)
        # centre the drawing and its dimension together
        x0, y0, x1, y1 = ImageChops.lighter(alpha_of(lay_lines), dim).getbbox()
        dx = int(round(ICON_CX - (x0 + x1) / 2))
        dy = int(round(cy - (y0 + y1) / 2))
        dy = max(dy, 2 - y0)
        dy = min(dy, h - 2 - y1)
        out = over(paint(lay_fill, paper), lay_lines, paint(dim, red))
        return ImageChops.offset(out, dx, dy)

    def system_icon(self, sid, selected):
        # (no name badge: MainUI writes the name under each picture; the dimension is the caption)
        return self.icon_picture(sid, selected)

    def app_icon(self, key):
        """A small drawing sheet: ruled square, corner marks, the glyph in white pen."""
        n = 96
        base = self._sheet(n, n, (8, 8, n - 8, n - 8), False, arm=10)
        g = canvas(n, n)
        APPS[key](ImageDraw.Draw(g), n / 2, n / 2, 21, (255, 255, 255, 255), 3.4)

        def ticks(d):  # centring marks on the frame
            vrule(d, n / 2, 4, 13, 1.4)
            vrule(d, n / 2, n - 13, n - 4, 1.4)
            hrule(d, 4, 13, n / 2, 1.4)
            hrule(d, n - 13, n - 4, n / 2, 1.4)
        return over(base, paint(mask(n, n, ticks), RED), paint(alpha_of(finish(g)), LINE))

    # ---- sound and config -------------------------------------------------------------------------
    def sound(self, path):
        """A drafting pen's click on the straightedge: a short dry tick with a little body."""
        rate = 22050
        frames = bytearray()
        n = int(rate * 0.04)
        for i in range(n):
            t = i / rate
            env = min(1.0, t / 0.0006) * math.exp(-t * 120)
            s = 0.7 * math.sin(2 * math.pi * 1180 * t) + 0.3 * math.sin(2 * math.pi * 2950 * t) * math.exp(-t * 200)
            frames += struct.pack("<h", int(7000 * env * s))
        path.parent.mkdir(parents=True, exist_ok=True)
        with wave.open(str(path), "wb") as wv:
            wv.setnchannels(1)
            wv.setsampwidth(2)
            wv.setframerate(rate)
            wv.writeframes(bytes(frames))

    def config(self):
        cfg = super().config()
        cfg["grid"]["selectedcolor"] = hexc(INK)
        return cfg
