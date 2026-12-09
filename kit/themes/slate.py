"""Slate: modern Material-style dark. Tonal surfaces, pill selection and filled-tonal lavender icons."""
import math
from functools import lru_cache

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

import models
import render3d
from theme_kit import (APPS, BADGES, GLYPHS, SS, Pen, S, Style, arc, canvas, circle, finish, hexa, hexc, line, poly,
                       rgba, rrect)

# ---- palette ------------------------------------------------------------------------------
BG_A = (31, 33, 42)          # top left of the diagonal gradient
BG_B = (22, 23, 29)          # bottom right
BG = (27, 29, 35)            # #1B1D23
SURFACE = (37, 40, 48)       # #252830, cards
SURFACE_HI = (45, 48, 59)    # keys, fields, switch track
SHEET = (41, 44, 56)         # pop-up sheets (MainUI's title band is 0.8 x the mainui panel colour)
BAR = (33, 35, 43)           # footer
INDIGO = (108, 124, 255)     # #6C7CFF
INDIGO_DEEP = (86, 100, 232)  # solid indigo under white text (4.8:1)
INDIGO_HI = (186, 195, 255)  # active page dot, page counter
SEL = (51, 57, 90)           # SURFACE + 20 % indigo: the tonal container of a selected card
LAV = (199, 203, 255)        # icon lines
LAV_DIM = (176, 182, 230)    # unselected menu glyphs
ON = (230, 232, 242)         # text
ON_VAR = (163, 168, 186)     # secondary text
ON_SEL = (238, 240, 255)     # text on a selected container
OUTLINE = (141, 147, 166)    # switch off
AMBER = (255, 198, 110)
RED = (255, 118, 118)
WHITE = (255, 255, 255)

R_CARD = 22
NO_BADGE = {"xbox", "wii", "segacd", "neogeo"}


# ---- masks and layers -----------------------------------------------------------------------

def _mask(w, h, paint):
    """Antialiased L mask (1x) of what [paint](ImageDraw, S) draws on a supersampled canvas."""
    m = Image.new("L", (w * SS, h * SS), 0)
    paint(ImageDraw.Draw(m))
    return m.resize((w, h), Image.LANCZOS)


def _rr_mask(w, h, box, r):
    return _mask(w, h, lambda d: d.rounded_rectangle([v * SS for v in box], radius=r * SS, fill=255))


def _ring_mask(w, h, box, r, width):
    """Outline of a rounded rect, [width] wide, just inside [box]."""
    def paint(d):
        d.rounded_rectangle([v * SS for v in box], radius=r * SS, fill=255)
        e = width
        d.rounded_rectangle([(box[0] + e) * SS, (box[1] + e) * SS, (box[2] - e) * SS, (box[3] - e) * SS],
                            radius=max(0, r - e) * SS, fill=0)
    return _mask(w, h, paint)


def _layer(mask, color, k=1.0):
    """[color] (RGB / RGBA) where [mask] is; alpha scaled by [k]."""
    a = color[3] / 255 if len(color) > 3 else 1.0
    im = Image.new("RGBA", mask.size, rgba(color))
    im.putalpha(mask.point(lambda v: int(round(v * a * k))))
    return im


def _shift(mask, dx, dy):
    out = Image.new("L", mask.size, 0)
    out.paste(mask, (dx, dy))
    return out


def _over(*layers):
    out = layers[0]
    for la in layers[1:]:
        out = Image.alpha_composite(out, la)
    return out


def _top_rim(w, h, box, r, inset=0.0):
    """The 1 px highlight along the top edge of a rounded rect (L mask, fading down the corners)."""
    def paint(d):
        b = [(box[0] + inset) * SS, (box[1] + inset) * SS, (box[2] - inset) * SS, (box[3] - inset) * SS]
        d.rounded_rectangle(b, radius=max(1, r - inset) * SS, fill=255)
        b2 = [b[0], b[1] + SS * 1.2, b[2], b[3] + SS * 1.2]
        d.rounded_rectangle(b2, radius=max(1, r - inset) * SS, fill=0)
    return _mask(w, h, paint)


def _vgrad(w, h, top, bottom):
    col = Image.new("RGBA", (1, h))
    for y in range(h):
        t = y / max(1, h - 1)
        col.putpixel((0, y), tuple(int(round(top[i] + (bottom[i] - top[i]) * t)) for i in range(3)) + (255,))
    return col.resize((w, h), Image.NEAREST)


def _tone(c, k):
    return tuple(max(0, min(255, int(round(v * k)))) for v in c[:3])


def surface(w, h, box, r, fill, rim=20, shadow=(3, 6, 120), outline=None, ow=2.0, halo=None, lift=0.0):
    """An elevated rounded surface: ambient shadow, fill (a touch lighter at the top by [lift]),
    1 px top highlight, optional outline."""
    m = _rr_mask(w, h, box, r)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    if halo:  # coloured ambient light around a focused surface
        col, blur, a = halo
        out = _over(out, _layer(m.filter(ImageFilter.GaussianBlur(blur)), col, a / 255))
    if shadow:
        dy, blur, a = shadow
        sh = _shift(m, 0, dy).filter(ImageFilter.GaussianBlur(blur))
        out = _over(out, _layer(sh, (0, 0, 0), a / 255))
    if halo or shadow:
        # fade the light out before the image edge, or MainUI shows a hard-edged rectangle
        fade = Image.new("L", (w, h), 0)
        ImageDraw.Draw(fade).rectangle((4, 4, w - 5, h - 5), fill=255)
        out.putalpha(ImageChops.multiply(out.getchannel("A"), fade.filter(ImageFilter.GaussianBlur(2))))
    if lift:
        body = _vgrad(w, h, _tone(fill, 1 + lift), _tone(fill, 1 - lift * 0.6))
        body.putalpha(m)
        out = _over(out, body)
    else:
        out = _over(out, _layer(m, fill))
    if outline:
        out = _over(out, _layer(_ring_mask(w, h, box, r, ow), outline))
    if rim:
        out = _over(out, _layer(_top_rim(w, h, box, r, ow if outline else 0), WHITE, rim / 255))
    return out


def silhouette(alpha, thresh=80):
    """Everything inside a line drawing's outer outlines (L 0/255): the drawing's alpha [alpha]
    flooded from outside; what the flood cannot reach is the inside."""
    w, h = alpha.size
    pad = Image.new("L", (w + 2, h + 2), 0)
    pad.paste(alpha.point(lambda v: 255 if v >= thresh else 0), (1, 1))
    ImageDraw.floodfill(pad, (0, 0), 128)
    return pad.crop((1, 1, w + 1, h + 1)).point(lambda v: 0 if v == 128 else 255)


def tonal(lines, color, k):
    """A line drawing (RGBA) with its enclosed areas washed in [color] at [k] under the lines."""
    inside = silhouette(lines.getchannel("A")).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.5))
    return Image.alpha_composite(_layer(inside, color, k), lines)


def spaced(d, xy, txt, font, fill, track, anchor_y="m"):
    """Text with extra letter spacing [track] (1x px), drawn from x (left) at y."""
    x, y = xy
    for ch in txt:
        d.text((S(x), S(y)), ch, font=font, fill=fill, anchor="l" + anchor_y)
        x += d.textlength(ch, font=font) / SS + track


def spaced_width(font, txt, track):
    d = ImageDraw.Draw(Image.new("L", (1, 1)))
    return sum(d.textlength(ch, font=font) / SS for ch in txt) + track * (len(txt) - 1)


# ---- menu glyphs: filled tonal (fill [f] under rounded lines [c]) ------------------------------

def _star_pts(cx, cy, s, inner=0.5):
    pts = []
    for i in range(10):
        r = s if i % 2 == 0 else s * inner
        a = math.radians(-90 + i * 36)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def g_recent(d, cx, cy, s, c, f, w):
    r = s * 0.92
    circle(d, cx, cy, r, fill=f)
    arc(d, cx, cy, r, 212, 512, c, w)
    a = math.radians(212)
    tx, ty = cx + r * math.cos(a), cy + r * math.sin(a)
    # arrow head pointing back (counter-clockwise) at the open end
    dx, dy = math.sin(a), -math.cos(a)
    nx, ny = math.cos(a), math.sin(a)
    k = s * 0.3
    poly(d, [(tx + dx * k * 0.9, ty + dy * k * 0.9), (tx - nx * k * 0.8, ty - ny * k * 0.8),
             (tx + nx * k * 0.8, ty + ny * k * 0.8)], c, w * 0.5, fill=c)
    line(d, [(cx, cy - s * 0.5), (cx, cy), (cx + s * 0.36, cy + s * 0.24)], c, w)


def g_favorite(d, cx, cy, s, c, f, w):
    pts = _star_pts(cx, cy + s * 0.06, s * 1.02, 0.5)
    poly(d, pts, fill=f)
    poly(d, pts, c, w)


def _rrect_path(x0, y0, x1, y1, r, step=0.4):
    """Closed outline of a rounded rect as points about [step] px apart (clockwise from top left)."""
    pts = []
    for (ax, ay), a0 in (((x1 - r, y0 + r), -90), ((x1 - r, y1 - r), 0), ((x0 + r, y1 - r), 90), ((x0 + r, y0 + r), 180)):
        n = max(2, int(math.pi * r / 2 / step))
        pts += [(ax + r * math.cos(math.radians(a0 + 90 * k / n)), ay + r * math.sin(math.radians(a0 + 90 * k / n)))
                for k in range(n + 1)]
    out = []
    for p, q in zip(pts, pts[1:] + pts[:1]):  # fill the straight sides in
        n = max(1, int(math.hypot(q[0] - p[0], q[1] - p[1]) / step))
        out += [(p[0] + (q[0] - p[0]) * k / n, p[1] + (q[1] - p[1]) * k / n) for k in range(n)]
    return out


def _circle_path(cx, cy, r, step=0.4):
    n = max(8, int(2 * math.pi * r / step))
    return [(cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def _in_rrect(x, y, box, r):
    x0, y0, x1, y1 = box
    qx, qy = min(max(x, x0 + r), x1 - r), min(max(y, y0 + r), y1 - r)
    return math.hypot(x - qx, y - qy) < r - 0.05


def _union_outline(d, paths, insides, c, w):
    """Strokes the outline of a union of shapes: each shape's closed [paths] where no other shape covers it."""
    for k, pts in enumerate(paths):
        out = [not any(inside(x, y) for j, inside in enumerate(insides) if j != k) for x, y in pts]
        if all(out):
            line(d, pts + pts[:1], c, w)
            continue
        start = next(i for i in range(len(pts)) if out[i] and not out[i - 1])
        run = []
        for i in list(range(start, len(pts))) + list(range(start)):
            if out[i]:
                run.append(pts[i])
            elif run:
                line(d, run, c, w) if len(run) > 1 else None
                run = []
        if len(run) > 1:
            line(d, run, c, w)


def g_game(d, cx, cy, s, c, f, w):
    """A rounded pad body with two round grips, filled as one shape and outlined around the union."""
    body = (cx - s, cy - s * 0.5, cx + s, cy + s * 0.26)
    rb = s * 0.36
    grips = [(cx + k * s * 0.68, cy + s * 0.3, s * 0.33) for k in (-1, 1)]
    rrect(d, body, rb, fill=f)
    for x, y, r in grips:
        circle(d, x, y, r, fill=f)
    _union_outline(d, [_rrect_path(*body, rb)] + [_circle_path(*g) for g in grips],
                   [lambda x, y: _in_rrect(x, y, body, rb)]
                   + [lambda x, y, g=g: math.hypot(x - g[0], y - g[1]) < g[2] - 0.05 for g in grips], c, w)
    x, y, k = cx - s * 0.52, cy - s * 0.1, s * 0.2
    line(d, [(x - k, y), (x + k, y)], c, w * 0.85)
    line(d, [(x, y - k), (x, y + k)], c, w * 0.85)
    circle(d, cx + s * 0.66, cy - s * 0.2, s * 0.11, fill=c)
    circle(d, cx + s * 0.42, cy + s * 0.01, s * 0.11, fill=c)


def g_emulators(d, cx, cy, s, c, f, w):
    rrect(d, (cx - s * 0.62, cy - s, cx + s * 0.62, cy + s), s * 0.2, fill=f)
    rrect(d, (cx - s * 0.62, cy - s, cx + s * 0.62, cy + s), s * 0.2, c, w)
    rrect(d, (cx - s * 0.38, cy - s * 0.72, cx + s * 0.38, cy - s * 0.12), s * 0.08, fill=f)
    rrect(d, (cx - s * 0.38, cy - s * 0.72, cx + s * 0.38, cy - s * 0.12), s * 0.08, c, w * 0.75)
    x, y, k = cx - s * 0.25, cy + s * 0.42, s * 0.15
    line(d, [(x - k, y), (x + k, y)], c, w * 0.8)
    line(d, [(x, y - k), (x, y + k)], c, w * 0.8)
    circle(d, cx + s * 0.34, cy + s * 0.32, s * 0.09, fill=c)
    circle(d, cx + s * 0.2, cy + s * 0.52, s * 0.09, fill=c)


INVADER = ["..X.....X..", "...X...X...", "..XXXXXXX..", ".XX.XXX.XX.", "XXXXXXXXXXX",
           "X.XXXXXXX.X", "X.X.....X.X", "...XX.XX..."]


def g_expert(d, cx, cy, s, c, f, w):
    """The pixel invader as one silhouette: a [w]-wide outline just inside its edge over a tonal fill."""
    px = s * 2.1 / 11
    w = min(w, px * 0.5)  # (one-pixel legs and antennae come out solid)
    x0, y0 = cx - px * 5.5, cy - px * 4
    cells = [(i, j) for j, row in enumerate(INVADER) for i, ch in enumerate(row) if ch == "X"]

    def on(i, j):
        return (i, j) in cells

    def rect(box, fill):
        if box[2] - box[0] > 0.5 and box[3] - box[1] > 0.5:
            d.rectangle([S(v) for v in box], fill=fill)
    for i, j in cells:
        rect((x0 + i * px, y0 + j * px, x0 + (i + 1) * px, y0 + (j + 1) * px), c)
    # (ImageDraw replaces pixels: the fill drawn over the line colour leaves only the outline)
    for i, j in cells:
        a, b = x0 + i * px, y0 + j * px
        rect((a + (0 if on(i - 1, j) else w), b + (0 if on(i, j - 1) else w),
              a + px - (0 if on(i + 1, j) else w), b + px - (0 if on(i, j + 1) else w)), f)
    for i, j in cells:  # inner corners
        for di in (-1, 1):
            for dj in (-1, 1):
                if on(i + di, j) and on(i, j + dj) and not on(i + di, j + dj):
                    a = x0 + i * px + (px - w if di > 0 else 0)
                    b = y0 + j * px + (px - w if dj > 0 else 0)
                    rect((a, b, a + w, b + w), c)


def g_app(d, cx, cy, s, c, f, w):
    h = s * 0.4
    for dx in (-1, 1):
        for dy in (-1, 1):
            x, y = cx + dx * s * 0.54, cy + dy * s * 0.54
            if dx == 1 and dy == -1:
                circle(d, x, y, h + w * 0.5, fill=c)
            else:
                rrect(d, (x - h, y - h, x + h, y + h), h * 0.4, fill=f)
                rrect(d, (x - h, y - h, x + h, y + h), h * 0.4, c, w)


def _gear_pts(cx, cy, s, teeth=8):
    pts = []
    for i in range(teeth * 4):
        a = math.radians(i * 360 / (teeth * 4) - 90 + 360 / teeth / 8)
        r = s if (i % 4) in (1, 2) else s * 0.76
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def g_setting(d, cx, cy, s, c, f, w):
    pts = _gear_pts(cx, cy, s)
    poly(d, pts, fill=f)
    circle(d, cx, cy, s * 0.3, fill=(0, 0, 0, 0))  # (ImageDraw replaces pixels: a real hole)
    poly(d, pts, c, w)
    circle(d, cx, cy, s * 0.3, c, w)


MENU = {"recent": g_recent, "favorite": g_favorite, "game": g_game, "emulators": g_emulators,
        "retroarch": g_expert, "app": g_app, "setting": g_setting}


class _Pen(Pen):
    """Pen with every stroke (explicit widths too) a little finer, never hairline."""

    def _w(self, w):
        w = self.w if w is None else w
        return max(1, int(round(max(1.4, w * 0.9) * self.ss)))


def _android(p):
    """A friendly robot head and body, drawn tonal (the shared glyph is solid)."""
    p.d.pieslice([*p.p(-32, -28), *p.p(32, 36)], 180, 360, fill=p.soft_c)
    p.arc(0, 4, 32, 180, 360)
    p.ln((-32, 4), (32, 4))
    p.dots([(-12, -8), (12, -8)], 3.6)
    p.ln((-18, -24), (-27, -38))
    p.ln((18, -24), (27, -38))
    p.rr(-32, 12, 32, 40, 7, soft=True)


# ---- system pictures: solid one-colour silhouettes, details cut out ----------------------------
ROLE = render3d.ROLE_ID
PIC_BOX, PIC_AREA = (112, 88), 6800   # under a badge; squarish pictures held to about PIC_AREA px
OPEN_GLYPHS = {"search"}   # glyphs whose outlines stay open (a lens, not a disc)


@lru_cache(maxsize=None)
def model_view(sid):
    """The model's flat view; without one, a handheld (thin, a screen on its face) from the front,
    a tall one from its 3D view and anything else from well above."""
    if hasattr(models.module(sid), "FLAT"):
        return models.meta(sid)["flat"]
    m = models.load(sid)
    ext = np.ptp(np.array(m.verts)[sorted({i for t in m.tris for i in t[:3]})], axis=0)
    if ext[2] <= 0.5 * min(ext[0], ext[1]):
        gb = render3d.gbuffer(sid, 60, 60, flat=True, ss=1, view=(0.0, 0.0))
        if (gb.role == ROLE["screen"]).sum() > 0.05 * gb.cov.sum():
            return (0.0, 0.0)
    if ext[1] > max(ext[0], ext[2]):
        return models.meta(sid)["view"]
    return (15.0, 52.0)


@lru_cache(maxsize=None)
def model_size(sid, box, area):
    """The picture's size: fitted into [box], held to about [area] px of picture (between its
    bounding box and what it covers, so slanted and gappy ones are not left small)."""
    cov = render3d.gbuffer(sid, 100, 100, flat=True, ss=1, view=model_view(sid)).cov
    ys, xs = np.nonzero(cov)
    w, h = np.ptp(xs) + 1, np.ptp(ys) + 1
    k = min(box[0] / w, box[1] / h, math.sqrt(area / math.sqrt(w * h * cov.sum())))
    return max(8, round(w * k)), max(8, round(h * k))


def model_edges(gb, crease=40.0, step=0.25, dl=0.12):
    """The silhouette and the inner edges worth a cut: role and clear tone changes, real creases
    and steps between parallel faces."""
    cov, n, role, plane = gb.cov, gb.normal, gb.role, gb.plane
    lum = (gb.rgb_table @ np.array([0.299, 0.587, 0.114]))[np.maximum(gb.mat, 0)]
    sil, inner = np.zeros_like(cov), np.zeros_like(cov)
    cc = math.cos(math.radians(crease))
    for dy, dx in ((0, 1), (1, 0)):
        a, b = render3d._pair(gb.H, gb.W, dy, dx)
        ca, cb = cov[a], cov[b]
        sil[a] |= ca & ~cb
        sil[b] |= cb & ~ca
        dot = (n[a] * n[b]).sum(-1)
        e = ca & cb & ((role[a] != role[b]) | (np.abs(lum[a] - lum[b]) > dl) | (dot < cc)
                       | ((dot > 0.99999) & (np.abs(plane[a] - plane[b]) > step)))
        inner[a] |= e
    return sil, inner


def small_regions(mask, ss, limit):
    """[mask] less its 4-connected regions over [limit] px (labelled at 1x, [ss] times coarser)."""
    h, w = mask.shape[0] // ss, mask.shape[1] // ss
    m = mask.reshape(h, ss, w, ss).any((1, 3))
    big = h * w
    lab = np.where(m, np.arange(big).reshape(h, w), big)
    while True:
        n = lab.copy()
        n[1:] = np.minimum(n[1:], lab[:-1])
        n[:-1] = np.minimum(n[:-1], lab[1:])
        n[:, 1:] = np.minimum(n[:, 1:], lab[:, :-1])
        n[:, :-1] = np.minimum(n[:, :-1], lab[:, 1:])
        n = np.where(m, n, big)
        if (n == lab).all():
            break
        lab = n
    ids, counts = np.unique(lab[m], return_counts=True)
    keep = np.isin(lab, ids[counts * ss * ss <= limit])
    return mask & keep.repeat(ss, 0).repeat(ss, 1)


def model_picture(sid, color, cy, box=PIC_BOX, area=PIC_AREA, gap=1.25, rim=1.8, line_rim=2.6, max_hole=0.1):
    """[sid]'s model as one solid colour: inner edges cut [gap] px wide (not within [line_rim] px
    of the outline: bevels would draw a second one), screens and holes (up to [max_hole] of the
    picture: a bigger one is a body coloured like a hole) cut out inside a [rim] px edge."""
    w, h = model_size(sid, box, area)
    gb = render3d.gbuffer(sid, w + 2, h + 2, flat=True, view=model_view(sid), pad=1)
    ss, cov, grow = gb.ss, gb.cov, render3d.grow
    sil, inner = model_edges(gb)
    holes = (gb.role == ROLE["screen"]) | small_regions(gb.role == ROLE["hole"], ss, max_hole * cov.sum())
    cut = (grow(inner, (ss * gap - 1) / 2) & ~grow(sil, ss * line_rim)) | (holes & ~grow(sil, ss * rim))
    alpha = (cov & ~cut).astype(np.float64)
    pic = render3d.down(gb, np.broadcast_to(np.array(color[:3]) / 255.0, cov.shape + (3,)), alpha)
    return render3d.place(pic, 60, cy)


class _ThinPen(_Pen):
    """Every stroke at [k] of its width (explicit widths too)."""

    def __init__(self, *a, k=1.0):
        super().__init__(*a)
        self.k = k

    def _w(self, w):
        w = self.w if w is None else w
        return max(1, int(round(max(1.2, w * self.k) * self.ss)))


def _glyph_ink(sid, cy, k):
    im = canvas(120, 130)
    pen = _ThinPen(ImageDraw.Draw(im), 60, cy, (255, 255, 255, 255), SS, k=k)
    _android(pen) if sid == "android" else (GLYPHS.get(sid) or GLYPHS["fallback"])(pen)
    return im.getchannel("A").point(lambda v: 255 if v >= 160 else 0)


def _fit(ink, cy, k, mid):
    """[ink] scaled by [k] about [mid] (supersampled px), which goes to (60, cy)."""
    a = 1 / k
    out = ink.transform(ink.size, Image.AFFINE, (a, 0, mid[0] - 60 * SS * a, 0, a, mid[1] - cy * SS * a),
                        resample=Image.BICUBIC)
    return out.point(lambda v: 255 if v >= 128 else 0)


def _fill(ink):
    """[ink] with everything inside its outlines filled (found at 1x for speed: pulled 1 px in,
    the fill's steps stay under the outline)."""
    inside = silhouette(ink.resize((ink.width // SS, ink.height // SS), Image.BOX))
    return ImageChops.lighter(ink, inside.filter(ImageFilter.MinFilter(3)).resize(ink.size, Image.NEAREST))


@lru_cache(maxsize=None)
def glyph_shape(sid, cy, box=PIC_BOX, area=PIC_AREA, gap=0.4, rim=2.6):
    """A line-art glyph as a solid shape (L, supersampled) sized like the model pictures: everything
    inside its outlines filled, and its lines drawn at [gap] of their width cut where more than
    [rim] px in. Open glyphs keep their outlines open."""
    w0 = 1.2 if sid in OPEN_GLYPHS else 0.9
    m = silhouette(_glyph_ink(sid, cy, w0).resize((120, 130), Image.BOX))
    x0, y0, x1, y1 = m.getbbox()
    w, h = x1 - x0, y1 - y0
    k = min(box[0] / w, box[1] / h, math.sqrt(area / math.sqrt(w * h * (np.asarray(m) > 0).sum())))
    mid = ((x0 + x1) / 2 * SS, (y0 + y1) / 2 * SS)
    ink = _fit(_glyph_ink(sid, cy, w0 / k), cy, k, mid)
    solid = ink if sid in OPEN_GLYPHS else _fill(ink)
    core = solid
    for _ in range(int(SS * rim)):
        core = core.filter(ImageFilter.MinFilter(3))
    return ImageChops.subtract(solid, ImageChops.multiply(_fit(_glyph_ink(sid, cy, gap / k), cy, k, mid), core))


def glyph_picture(sid, color, cy):
    col = Image.new("RGBA", (120 * SS, 130 * SS), rgba(color))
    col.putalpha(glyph_shape(sid, cy))
    return finish(col)


class Theme(Style):
    name = "Slate"
    author = "MainUI"
    description = "Modern Material-style dark: slate tonal surfaces, indigo pill selection and filled-tonal lavender icons."

    bg_top, bg_bottom = BG_A, BG_B
    accent = INDIGO
    accent2 = SEL
    highlight = INDIGO_HI
    text = ON
    muted = ON_VAR
    glyph_n = LAV_DIM
    glyph_f = WHITE
    panel = (52, 56, 70)       # toasts; 0.8 x this is the pop-up title band (= SHEET)
    panel_alpha = 250
    bar = BAR

    font_file = "Poppins-SemiBold.ttf"
    list_font = "Poppins-Regular.ttf"  # MainUI bolds list text itself: Regular comes out about SemiBold
    font_license = "OFL-Poppins.txt"
    title_size, hint_size, list_size, grid1x4, grid3x4, battery_size = 23, 19, 22, 19, 14, 16

    icon_quant = 64
    sel_icons = True

    # ---- big pictures ---------------------------------------------------------------------
    def background(self, w=640, h=480):
        bayer = (0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5)
        im = Image.new("RGB", (w, h))
        px = im.load()
        for y in range(h):
            for x in range(w):
                t = x / w * 0.55 + y / h * 0.45
                dith = (bayer[(y & 3) * 4 + (x & 3)] + 0.5) / 16
                px[x, y] = tuple(int(BG_A[i] + (BG_B[i] - BG_A[i]) * t + dith) for i in range(3))
        return im.convert("RGBA")

    def header_bar(self):
        # The background's own top rows: invisible over it, but a bar over game screenshots.
        im = self.background().crop((0, 0, 640, 60))
        im.putalpha(240)
        return im

    def footer_bar(self):
        im = Image.new("RGBA", (640, 60), rgba(BAR, 250))
        d = ImageDraw.Draw(im)
        d.line((0, 0, 639, 0), fill=(255, 255, 255, 22))
        return im

    def logo(self):
        w, h = 150, 42
        im = canvas(w, h)
        d = ImageDraw.Draw(im)
        rrect(d, (4, 8, 30, 34), 9, fill=rgba(INDIGO))
        for i, (x, y) in enumerate(((10.5, 14.5), (18.5, 14.5), (10.5, 22.5), (18.5, 22.5))):
            # (dim squares opaque: white at 59 % over the indigo; ImageDraw would punch holes)
            rrect(d, (x, y, x + 6.5, y + 6.5), 2, fill=rgba(WHITE if i == 1 else (194, 201, 255)))
        f = self.font(21)
        d.text((S(39), S(22.5)), "Main", font=f, fill=rgba(ON), anchor="lm")
        tw = d.textlength("Main", font=f) / SS
        d.text((S(39 + tw), S(22.5)), "UI", font=f, fill=rgba(INDIGO_HI), anchor="lm")
        return finish(im)

    # ---- lists --------------------------------------------------------------------------
    def selection(self, h):
        w = 640
        box = (6, 6, w - 6, h - 6)
        r = (h - 12) / 2 if h < 70 else R_CARD
        m = _rr_mask(w, h, box, r)
        return _over(_layer(m, INDIGO, 0.26), _layer(_ring_mask(w, h, box, r, 1.75), INDIGO, 0.85))

    def divider(self):
        return Image.new("RGBA", (640, 4), (0, 0, 0, 0))

    # ---- tiles --------------------------------------------------------------------------
    def card(self, w, h, focused, inset=6, r=R_CARD):
        box = (inset, inset, w - inset, h - inset)
        if focused:
            return surface(w, h, box, r, SEL, rim=0, shadow=(2, 4, 100), outline=rgba(INDIGO), ow=2,
                           halo=(INDIGO, 4, 64), lift=0.07)
        return surface(w, h, box, r, SURFACE, rim=22, shadow=(2, 4, 100), lift=0.08)

    def tile_base(self, focused):
        return self.card(156, 278, focused, inset=7, r=26)

    def tile_glyph(self, key, focused):
        w, h = 156, 278
        cy = 114
        pill = canvas(w, h)
        if focused:
            rrect(ImageDraw.Draw(pill), (78 - 58, cy - 38, 78 + 58, cy + 38), 38, fill=rgba(INDIGO))
            c, f = rgba(WHITE), rgba(WHITE, 72)
        else:
            c, f = rgba(LAV_DIM), rgba(LAV_DIM, 56)
        # (the glyph on its own layer: ImageDraw replaces pixels, so a tonal fill drawn straight
        # onto the pill would punch a hole in it)
        g = canvas(w, h)
        MENU[key](ImageDraw.Draw(g), 78, cy, 30, c, f, 3.8)
        return finish(Image.alpha_composite(pill, g))

    def home_tile(self, key, focused):
        base = self.tile_base(focused)
        return Image.alpha_composite(base, self.tile_glyph(key, focused)) if key else base

    # ---- buttons and small parts ----------------------------------------------------------
    def button(self, label, primary):
        # A / B are drawn at their own size and X / Y scaled to 44 high: the same 30 px disc in both.
        w, h = 36, (36 if label in "AB" else 44)
        im = canvas(w, h)
        d = ImageDraw.Draw(im)
        cx, cy, r = w / 2, h / 2, 15
        if primary:
            circle(d, cx, cy, r, fill=rgba(INDIGO_DEEP))
            ink = rgba(WHITE)
        else:
            circle(d, cx, cy, r, fill=rgba(LAV, 40))
            ink = rgba(LAV)
        d.text((S(cx), S(cy + 0.6)), label, font=self.font(15), fill=ink, anchor="mm")
        return finish(im)

    def pill(self, label, w, h=44):
        f = self.font(11.5)
        tw = spaced_width(f, label, 0.9)
        w = int(math.ceil(tw + 26))
        im = canvas(w, h)
        d = ImageDraw.Draw(im)
        rrect(d, (1, h / 2 - 13, w - 1, h / 2 + 13), 13, fill=rgba(LAV, 40))
        spaced(d, ((w - tw) / 2, h / 2 + 0.8), label, f, rgba(LAV), 0.9)
        return finish(im)

    def dot(self, active):
        im = canvas(22, 12)
        d = ImageDraw.Draw(im)
        if active:
            rrect(d, (1, 3, 21, 9), 3, fill=rgba(INDIGO_HI))
        else:
            circle(d, 11, 6, 3, fill=rgba(LAV, 70))
        return finish(im)

    def toggle(self, on):
        w, h = 92, 44
        im = canvas(w, h)
        d = ImageDraw.Draw(im)
        x0, x1, y0, y1 = 32, 84, 6, 38
        r = (y1 - y0) / 2
        if on:
            rrect(d, (x0, y0, x1, y1), r, fill=rgba(INDIGO))
            cx = x1 - r
            circle(d, cx, h / 2, 12, fill=rgba(ON_SEL))
            line(d, [(cx - 5, h / 2 + 0.5), (cx - 1.5, h / 2 + 4), (cx + 5, h / 2 - 3.5)], rgba(INDIGO), 2.4)
        else:
            rrect(d, (x0, y0, x1, y1), r, fill=rgba(SURFACE_HI))
            rrect(d, (x0, y0, x1, y1), r, rgba(OUTLINE), 2)
            circle(d, x0 + r, h / 2, 8, fill=rgba(OUTLINE))
        return finish(im)

    def arrow(self, left, size=24):
        im = canvas(size, size)
        d = ImageDraw.Draw(im)
        c = size / 2
        if size > 30:
            circle(d, c, c, c - 2, fill=rgba(LAV, 36))
        k = size * (0.16 if size > 30 else 0.2)
        sx = -1 if left else 1
        line(d, [(c - sx * k * 0.5, c - k), (c + sx * k * 0.5, c), (c - sx * k * 0.5, c + k)], rgba(LAV), 2.6)
        return finish(im)

    def panel_image(self, w, h):
        if w == 640:  # dialog: a centred sheet with every corner rounded
            box = (40, 8, 600, 292)
            return surface(w, h, box, 28, SHEET, rim=24, shadow=(4, 8, 150))
        # Pop-up menus hang under MainUI's square title band (0.8 x mainui panel = SHEET):
        # square top corners, rounded bottom, a hairline between title and items.
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        m = _mask(w, h, lambda d: (d.rounded_rectangle((0, 0, w * SS, h * SS), radius=24 * SS, fill=255),
                                   d.rectangle((0, 0, w * SS, 30 * SS), fill=255)))
        im = _over(im, _layer(m, SHEET))
        d = ImageDraw.Draw(im)
        d.line((16, 0, w - 17, 0), fill=(255, 255, 255, 26))
        return im

    def folder_icon(self):
        im = canvas(60, 60)
        d = ImageDraw.Draw(im)
        pts = [(9, 46), (9, 15), (23, 15), (28, 20), (51, 20), (51, 46)]
        poly(d, pts, fill=rgba(LAV, 60))
        line(d, pts + [pts[0]], rgba(LAV), 3)
        line(d, [(9, 27), (51, 27)], rgba(LAV), 2.2)
        return finish(im)

    def favorite_mark(self):
        im = canvas(34, 39)
        d = ImageDraw.Draw(im)
        pts = _star_pts(17, 20.5, 11.5, 0.5)
        poly(d, pts, rgba(AMBER), 2.4, fill=rgba(AMBER))
        return finish(im)

    def battery(self, level, charging=False):
        im = canvas(48, 48)
        d = ImageDraw.Draw(im)
        body = (7, 16, 38, 32)
        rrect(d, body, 5, fill=rgba(ON, 34))
        rrect(d, body, 5, rgba(ON, 225), 1.8)
        rrect(d, (39.5, 21, 42.5, 27), 1.3, fill=rgba(ON, 225))
        if level > 0:
            col = rgba(RED) if level <= 0.2 else rgba(LAV)
            rrect(d, (10, 19, 10 + 25 * level, 29), 2.4, fill=col)
        if charging:
            bolt = [(25.5, 10), (16.5, 25), (22.5, 25), (20.5, 38), (30, 22), (24, 22)]
            poly(d, bolt, rgba(BG), 3.2, fill=rgba(BG))
            poly(d, bolt, fill=rgba(AMBER))
        return finish(im)

    def preview_frame(self):
        return surface(250, 360, (0, 0, 250, 360), 14, SURFACE, rim=24, shadow=None)

    def key(self, focused):
        w, h = 52, 38
        if focused:
            return surface(w, h, (1, 1, w - 1, h - 1), 10, INDIGO_DEEP, rim=40, shadow=None)
        return surface(w, h, (1, 1, w - 1, h - 1), 10, SURFACE_HI, rim=20, shadow=None)

    def input_box(self):
        w, h = 560, 60
        m = _mask(w, h, lambda d: (d.rounded_rectangle((0, 0, w * SS, h * SS), radius=14 * SS, fill=255),
                                   d.rectangle((0, 30 * SS, w * SS, h * SS), fill=255)))
        im = _layer(m, SURFACE_HI)
        ImageDraw.Draw(im).rectangle((0, h - 3, w - 1, h - 1), fill=rgba(INDIGO))
        return _over(im, _layer(_top_rim(w, h, (0, 0, w, h), 14), WHITE, 0.08))

    # ---- system and app icons ---------------------------------------------------------------
    def icon_picture(self, sid, selected, cy):
        color = INDIGO if selected else LAV_DIM
        if sid != "search" and models.has(sid):
            return model_picture(sid, color, cy)
        return glyph_picture(sid, color, cy)

    def badge(self, label, selected):
        im = canvas(120, 130)
        d = ImageDraw.Draw(im)
        f = self.font(12.5)
        tw = spaced_width(f, label, 0.5)
        bw = min(116, tw + 16)
        x0 = (120 - bw) / 2
        rrect(d, (x0, 105, x0 + bw, 126), 10.5, fill=rgba(INDIGO_DEEP) if selected else rgba(LAV, 38))
        spaced(d, (60 - tw / 2, 116.1), label, f, rgba(WHITE if selected else LAV), 0.5)
        return finish(im)

    def system_icon(self, sid, selected):
        # badges that would spell a brand name: picture alone, centred (MainUI writes the name below)
        label = None if sid in NO_BADGE else BADGES.get(sid, sid[:7].upper())
        out = self.icon_picture(sid, selected, 52 if label else 62)
        if label:
            out = Image.alpha_composite(out, self.badge(label, selected))
        return out

    def app_icon(self, key):
        n = 96
        base = surface(n, n, (6, 6, n - 6, n - 6), 26, (52, 58, 99), rim=30, shadow=None)
        g = canvas(n, n)
        d = ImageDraw.Draw(g)
        if key == "retroarch":
            g_expert(d, n / 2, n / 2, n * 0.26, rgba(LAV), rgba(LAV, 60), 3)
        else:
            APPS[key](d, n / 2, n / 2, n * 0.25, rgba(LAV), 3.4)
        return Image.alpha_composite(base, tonal(finish(g), LAV, 0.22))

    # ---- sound ----------------------------------------------------------------------------
    def sound(self, path):
        self.change_sound(path, freq=1250, decay=210, length=0.03, volume=7000)

    # ---- config ---------------------------------------------------------------------------
    def config(self):
        cfg = super().config()
        cfg["list"]["font"] = self.list_font
        cfg["grid"]["selectedcolor"] = hexc(ON_SEL)
        cfg["currentpage"]["color"] = hexc(INDIGO_HI)
        cfg["total"]["color"] = hexc(ON_VAR)
        cfg["mainui"] = {"accent": hexc(INDIGO), "panel": hexa(self.panel, self.panel_alpha), "background": hexc(BG)}
        return cfg
