"""Showroom: a dark, glossy product showroom. Every system is a lit full-colour model on a
brushed-metal plinth with its badge engraved on the front, mirrored in the plinth's glossy
black top, under a soft spotlight; the focused one gets the spotlight turned up, warm."""
import functools
import math
import struct
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import models
import render3d
from models.model import IMAGE
from theme_kit import APPS, GLYPHS, SS, TILES, Pen, Style, hexa, hexc

# ---- palette ------------------------------------------------------------------------------
WALL_TOP = (21, 21, 24)
WALL_BOT = (10, 10, 11)
BAR = (8, 8, 9)
GLASS = (34, 34, 38)           # pop-ups, keys
GLASS_HI = (52, 52, 57)
STEEL = (196, 197, 204)        # brushed metal, light
STEEL_MID = (118, 119, 126)
GUN = (44, 44, 48)             # gunmetal: plinth fronts
GOLD = (226, 170, 98)          # the one warm accent
GOLD_HI = (255, 214, 156)
WARM = (255, 220, 172)         # the focused spotlight
COOL = (214, 220, 232)         # the resting spotlight
TEXT = (242, 238, 230)
SUBTLE = (186, 185, 190)       # hints, inactive tile labels on the plinths
MUTED = (160, 160, 166)        # inactive grid labels
INK = (18, 16, 14)
WHITE = (255, 255, 255)

FONT = "Jost-VariableFont_wght.ttf"

# ---- float canvases (straight colour, 1x, built from supersampled coverage) ------------------


def col(c):
    return np.array(c[:3], dtype=np.float64) / 255.0


class Pic:
    """An RGBA picture in floats, premultiplied, painted with coverage masks."""

    def __init__(self, w, h):
        self.w, self.h = w, h
        self.P = np.zeros((h, w, 3))
        self.A = np.zeros((h, w))

    def paint(self, color, a=1.0):
        """[color] (rgb tuple, or (h, w, 3) floats 0..1) over the picture with coverage [a]."""
        a = np.clip(np.broadcast_to(np.asarray(a, dtype=np.float64), (self.h, self.w)), 0, 1)
        c = color if isinstance(color, np.ndarray) else col(color)
        self.P = c * a[..., None] + self.P * (1 - a[..., None])
        self.A = a + self.A * (1 - a)
        return self

    def over(self, rgb, alpha):
        return self.paint(rgb, alpha)

    def image(self):
        """To 8-bit RGBA; opaque colour ordered-dithered (it compresses) so soft light does not band."""
        a = np.clip(self.A, 0, 1)
        rgb = self.P / np.maximum(a, 1e-6)[..., None]
        d = np.tile(BAYER, (self.h // 8 + 1, self.w // 8 + 1))[:self.h, :self.w]
        rgb8 = np.clip(rgb * 255 + (d * smooth((a - 0.35) / 0.5))[..., None], 0, 255)
        return Image.fromarray(np.dstack([rgb8, a * 255]).round().astype(np.uint8), "RGBA")


BAYER = np.array([[0, 32, 8, 40, 2, 34, 10, 42], [48, 16, 56, 24, 50, 18, 58, 26], [12, 44, 4, 36, 14, 46, 6, 38],
                  [60, 28, 52, 20, 62, 30, 54, 22], [3, 35, 11, 43, 1, 33, 9, 41], [51, 19, 59, 27, 49, 17, 57, 25],
                  [15, 47, 7, 39, 13, 45, 5, 37], [63, 31, 55, 23, 61, 29, 53, 21]]) / 64.0 - 0.5 + 1 / 128


def cover(w, h, fn):
    """Coverage (h, w) floats of what [fn](draw, s) draws on a supersampled L canvas; s(v)
    scales 1x coordinates."""
    m = Image.new("L", (w * SS, h * SS), 0)
    fn(ImageDraw.Draw(m), lambda v: v * SS)
    return np.asarray(m.resize((w, h), Image.BOX), dtype=np.float64) / 255.0


def ell(w, h, cx, cy, rx, ry):
    return cover(w, h, lambda d, s: d.ellipse((s(cx - rx), s(cy - ry), s(cx + rx), s(cy + ry)), fill=255))


def rrc(w, h, box, r):
    return cover(w, h, lambda d, s: d.rounded_rectangle([s(v) for v in box], radius=s(max(0.0, r)), fill=255))


def ring(w, h, box, r, width):
    x0, y0, x1, y1 = box
    return np.clip(rrc(w, h, box, r) - rrc(w, h, (x0 + width, y0 + width, x1 - width, y1 - width), max(0.0, r - width)), 0, 1)


def polyc(w, h, pts):
    return cover(w, h, lambda d, s: d.polygon([(s(x), s(y)) for x, y in pts], fill=255))


def _kernel(r):
    n = max(1, int(math.ceil(r * 3)))
    x = np.arange(-n, n + 1, dtype=np.float64)
    k = np.exp(-0.5 * (x / r) ** 2)
    return k / k.sum()


def blurf(a, r, ry=None):
    """Gaussian blur of a float array (h, w) by [r] px (and [ry] vertically), edges clamped."""
    ry = r if ry is None else ry
    out = np.asarray(a, dtype=np.float64)
    for axis, rad in ((1, r), (0, ry)):
        if rad <= 0:
            continue
        k = _kernel(rad)
        n = len(k) // 2
        pad = [(0, 0), (0, 0)]
        pad[axis] = (n, n)
        p = np.pad(out, pad, mode="edge")
        out = sum(k[i] * np.take(p, range(i, i + out.shape[axis]), axis=axis) for i in range(len(k)))
    return out


def grid(w, h):
    y, x = np.mgrid[0:h, 0:w].astype(np.float64)
    return x + 0.5, y + 0.5


def smooth(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def brushed(w, h, seed, k=1.0):
    """Horizontal brushed-metal streaks around 1.0 (h, w)."""
    n = np.random.default_rng(seed).normal(0, 1, (h, w))
    n = blurf(n, 6, 0.35)
    return 1.0 + 0.05 * k * n / max(1e-6, n.std())


def cone(w, h, apex_x, apex_y, half_at, y_at, soft=0.45, fall=None):
    """A spotlight's beam: brightest along its axis, soft at the sides; [half_at] its half
    width at y [y_at]; fades along [fall] (y0, y1) if given."""
    x, y = grid(w, h)
    k = half_at / max(1e-6, (y_at - apex_y))
    half = np.maximum(1e-3, (y - apex_y) * k)
    t = np.abs(x - apex_x) / half
    a = smooth((1 - t) / soft) * (y > apex_y)
    a *= 0.55 + 0.45 * (1 - t.clip(0, 1)) ** 2
    if fall:
        a *= 1 - 0.75 * smooth((y - fall[0]) / max(1e-6, fall[1] - fall[0]))
    return a


def radial(w, h, cx, cy, rx, ry, power=1.6):
    x, y = grid(w, h)
    d = np.sqrt(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2)
    return np.clip(1 - d, 0, 1) ** power


# ---- type -----------------------------------------------------------------------------------

@functools.lru_cache(maxsize=64)
def jost(size, weight=400):
    f = ImageFont.truetype(str(Style().font_path(FONT)), int(round(size * SS)))
    if weight != 400:
        f.set_variation_by_axes([weight])
    return f


def text_cov(w, h, s, cx, cy, size, weight=400, track=0.0, anchor="mm"):
    """Coverage of [s] centred at (cx, cy), letter-spaced by [track] px."""
    f = jost(size, weight)

    def fn(d, sc):
        if not track:
            d.text((sc(cx), sc(cy)), s, font=f, fill=255, anchor=anchor)
            return
        widths = [d.textlength(ch, font=f) for ch in s]
        total = sum(widths) + sc(track) * (len(s) - 1)
        x = sc(cx) - total / 2 if anchor[0] == "m" else sc(cx)
        for ch, cw in zip(s, widths):
            d.text((x, sc(cy)), ch, font=f, fill=255, anchor="l" + anchor[1])
            x += cw + sc(track)
    return cover(w, h, fn)


def text_width(s, size, weight=400, track=0.0):
    f = jost(size, weight)
    d = ImageDraw.Draw(Image.new("L", (1, 1)))
    return (sum(d.textlength(ch, font=f) for ch in s) if track else d.textlength(s, font=f)) / SS + track * (len(s) - 1)


# ---- the models: one camera, the model and its mirror image in the glossy floor -------------

IW, IH = 120, 130              # a system icon
STAND = (60.0, 95.0)           # where a model's foot centre stands
TOP = 3                        # a model's highest point
MAX_W = 108
AREA = 4700.0                  # px a model may cover at most, so slabs and towers weigh alike
DISC_MIN, DISC_MAX = 34.0, 58.0
RSS = 4                        # model supersampling


def _view(sid):
    """The theme's camera: the model's own, a little lower."""
    meta = models.meta(sid)
    yaw, pitch = meta["view"]
    return yaw, min(26.0, max(11.0, pitch - 5.0)), meta["fov"]


def _arrays(m):
    tris = m.tris
    idx = np.array([t[:3] for t in tris], dtype=np.int64)
    P = np.array(m.verts, dtype=np.float64)[idx]
    mats = m.mats()
    key = {k: i for i, k in enumerate(mats)}
    mat = np.array([key[("label", tuple(m.image_fallback)) if t[3] == IMAGE else (t[3].role, tuple(t[3]))] for t in tris],
                   dtype=np.int32)
    rgb = np.array([k[1] for k in mats], dtype=np.float64).reshape(-1, 3) / 255.0
    role = np.array([render3d.ROLE_ID[k[0]] for k in mats], dtype=np.int16)
    return P, mat, rgb, role


class Scene:
    """System [sid]'s model standing at STAND: its G-buffer, its mirror image's, the footprint's
    coverage and the turntable disc under it (an outline polygon, 1x icon pixels)."""

    def __init__(self, sid):
        yaw, pitch, fov = _view(sid)
        P, mat, rgb, role = _arrays(models.load(sid))
        flat = P.reshape(-1, 3)
        lo, hi = flat.min(0), flat.max(0)
        P = P - (lo + hi) / 2
        floor = lo[1] - (lo[1] + hi[1]) / 2
        radius = float(np.linalg.norm(flat - (lo + hi) / 2, axis=1).max()) or 1.0
        d, right, up = render3d.camera(yaw, pitch)
        dist = radius / math.sin(math.radians(fov) / 2)
        cam = (d, right, up, dist)

        def proj(Q):
            zc = dist - Q @ d
            return (Q @ right) / zc, (Q @ up) / zc

        fx0, fy0 = proj(np.array([0.0, floor, 0.0]))
        sx, sy = proj(P)
        u, v = sx - fx0, -(sy - fy0)
        k = min((MAX_W / 2) / max(1e-9, np.abs(u).max()), (STAND[1] - TOP) / max(1e-9, -v.min()))
        kp = 60 / max(np.ptp(sx), np.ptp(sy))
        probe = _raster(P, sx, sy, cam, kp, 32 - (sx.min() + sx.max()) / 2 * kp, 32 + (sy.min() + sy.max()) / 2 * kp, 64, 64, 1)
        k = min(k, math.sqrt(AREA * kp ** 2 / max(1.0, float(probe.cov.sum()))))
        ox, oy = STAND[0] - fx0 * k, STAND[1] + fy0 * k        # where normalised (0, 0) lands
        self.k = k
        self.model = _raster(P, sx, sy, cam, k, ox, oy, IW, IH, RSS, (mat, rgb, role))
        M = P.copy()
        M[..., 1] = 2 * floor - M[..., 1]
        M = M[:, [0, 2, 1]]
        msx, msy = proj(M)
        self.mirror = _raster(M, msx, msy, cam, k, ox, oy, IW, IH, RSS, (mat, rgb, role))
        F = P.copy()
        F[..., 1] = floor
        fx, fy = proj(F)
        ix, iy = fx * k + ox, oy - fy * k
        self.foot = cover(IW, IH, lambda dr, s: [dr.polygon([(s(ix[t, j]), s(iy[t, j])) for j in range(3)], fill=255)
                                                 for t in range(len(ix))])
        # the disc: a circle on the floor around the footprint, within DISC_MIN..DISC_MAX px wide
        reach = float(np.hypot(F[..., 0], F[..., 2]).max())
        a = np.linspace(0, 2 * math.pi, 97)
        unit = np.stack([np.cos(a), np.full_like(a, floor), np.sin(a)], 1)
        ux, _ = proj(unit * [1, 0, 1] + [0, floor, 0])
        per = (ux.max() - ux.min()) / 2 * k                 # px of disc half width per cm
        R = min(DISC_MAX, max(DISC_MIN, (reach * 1.1) * per + 5)) / per
        # a disc much wider than a small model reaches towards the camera, and its near edge (and
        # the 2.6 px rim under it) would run off the icon's foot: drawn smaller, so it all shows
        for _ in range(40):
            cx, cy = proj(unit * [R, 0, R] + [0, floor, 0])
            if (oy - cy * k).max() <= IH - 3.4:
                break
            R *= 0.97
        self.disc = list(zip(cx * k + ox, oy - cy * k))
        xs, ys = zip(*self.disc)
        self.disc_box = (min(xs), min(ys), max(xs), max(ys))


@functools.lru_cache(maxsize=256)
def scene(sid):
    return Scene(sid)


def _raster(P, sx, sy, cam, k, ox, oy, w, h, ss, mats=None):
    """A render3d.GBuffer of triangles P (projected to sx, sy) at k px per unit, (0, 0) at
    (ox, oy); [mats] (mat, rgb, role) for a full buffer, else only coverage."""
    d, right, up, dist = cam
    N = render3d._unit(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]))
    facing = np.einsum("ij,ij->i", N, (d * dist)[None, :] - P.mean(1)) > 1e-9
    zc = dist - P @ d
    W, H = w * ss, h * ss
    tri = render3d._raster(((sx * k + ox) * ss)[facing], ((oy - sy * k) * ss)[facing], (1.0 / zc)[facing], W, H)
    keep = np.flatnonzero(facing)
    tri = np.where(tri >= 0, keep[np.maximum(tri, 0)], -1)
    if mats is None:
        return render3d.GBuffer(tri=tri)
    mat, rgb, role = mats
    cov = tri >= 0
    t0 = np.maximum(tri, 0)
    plane_d = np.einsum("ij,ij->i", N, P[:, 0])
    return render3d.GBuffer(w=w, h=h, ss=ss, W=W, H=H, tri=tri, flat=False,
                            normal=np.where(cov[..., None], N[t0], 0.0), mat=np.where(cov, mat[t0], -1),
                            rgb_table=rgb, role_table=role, role=np.where(cov, role[mat[t0]], -1),
                            plane=np.where(cov, plane_d[t0], 0.0), d=d, right=right, up=up, scale=k * ss)


# ---- lighting: a spotlight from above, rim lights from behind, glossy highlights -------------------

def _dir(gb, v):
    w = v[0] * gb.right + v[1] * gb.up + v[2] * gb.d
    return w / np.linalg.norm(w)


def _lift(role, rgb):
    """Black plastics lifted a little towards cool grey, so they read on the dark floor."""
    c = np.array(rgb, dtype=np.float64) / 255.0
    y = 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]
    f = 0.32 * (1 - y) ** 2 * (0.5 if role == "hole" else 1.0)
    return tuple((c * (1 - f) + np.array([0.42, 0.43, 0.46]) * f) * 255)


def light(gb, focused):
    """(rgb, alpha) at buffer size: the model under the showroom's lights."""
    cov = gb.cov
    n = gb.normal
    base = render3d.colours(gb, _lift)
    spot_c = np.array([1.0, 0.95, 0.88]) if focused else np.array([0.97, 0.98, 1.0])
    key = _dir(gb, (-0.32, 0.86, 0.40))
    fill = _dir(gb, (0.6, 0.05, 0.8))
    rim_l, rim_r = _dir(gb, (-0.85, 0.25, -0.45)), _dir(gb, (0.85, 0.25, -0.45))
    kd = np.clip((n @ key + 0.2) / 1.2, 0, 1) ** 1.2
    amb = 0.30 + 0.12 * (0.5 + 0.5 * n[..., 1])
    lum = (amb[..., None] * np.array([0.92, 0.95, 1.0]) + (0.80 if focused else 0.62) * kd[..., None] * spot_c
           + 0.12 * np.clip(n @ fill, 0, 1)[..., None])
    c = base * lum
    # rim light: a cool edge from behind on both sides, so dark shells keep their outline
    rim = np.clip(n @ rim_l, 0, 1) ** 1.5 + np.clip(n @ rim_r, 0, 1) ** 1.5
    c = c + (0.26 * rim)[..., None] * np.array([0.80, 0.86, 1.0])
    # gloss: plastic a soft sheen, screens and metal a sharp one
    hv = key + gb.d
    hv = hv / np.linalg.norm(hv)
    s = np.clip(n @ hv, 0, 1)
    shiny = np.isin(gb.role, [render3d.ROLE_ID["screen"], render3d.ROLE_ID["metal"]])
    c = c + (np.where(shiny, 0.55 * s ** 40, 0.12 * s ** 14) * (1.15 if focused else 1.0))[..., None] * spot_c
    # screens: dark glass with a diagonal reflection band
    if shiny.any():
        yy, xx = np.mgrid[0:gb.H, 0:gb.W].astype(np.float64)
        band = smooth(1 - np.abs(((xx * 0.55 + yy) / gb.ss) % 60 - 30) / 9)
        scr = gb.role == render3d.ROLE_ID["screen"]
        c = np.where(scr[..., None], c * 0.9 + (0.10 * band)[..., None], c)
    sil, inner = render3d.edges(gb)
    c = np.where((render3d.grow(inner, gb.ss * 0.3) & cov)[..., None], c * 0.82, c)
    return np.clip(c, 0, 1), cov.astype(np.float64)


def _down(gb, rgb, alpha):
    s = gb.ss
    a = alpha.reshape(gb.h, s, gb.w, s).mean((1, 3))
    pre = (rgb * alpha[..., None]).reshape(gb.h, s, gb.w, s, 3).mean((1, 3))
    return pre / np.maximum(a, 1e-6)[..., None], a


def _scaled(pts, cx, cy, kx, ky, dy=0.0):
    return [(cx + (x - cx) * kx, cy + (y - cy) * ky + dy) for x, y in pts]


def turntable(p, disc, focused, foot=None):
    """The disc under a model: polished dark top, the spotlight's pool, a thin metal edge."""
    w, h = p.w, p.h
    x0, y0, x1, y1 = disc_box = (min(x for x, _ in disc), min(y for _, y in disc), max(x for x, _ in disc),
                                 max(y for _, y in disc))
    cx, cy, rx, ry = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
    top = polyc(w, h, disc)
    thick = np.clip(polyc(w, h, _scaled(disc, cx, cy, 1, 1, 2.6)) - top, 0, 1)
    x, y = grid(w, h)
    # the edge: brushed metal, lit from the front left
    side = np.clip(1 - np.abs(x - (cx - rx * 0.25)) / (rx * 1.3), 0, 1)
    edge_c = mix(STEEL_MID, WARM if focused else STEEL, 0.25 + 0.5 * 1)
    p.paint(np.dstack([np.full((h, w), c) for c in col(mix((40, 40, 44), edge_c, 0.25))]) * (0.55 + 0.6 * side)[..., None],
            thick)
    p.paint((13, 13, 15), top * 0.92)
    pool = radial(w, h, cx - rx * 0.08, cy - ry * 0.1, rx * 0.95, ry * 0.95, 1.3)
    p.paint(WARM if focused else COOL, top * pool * (0.30 if focused else 0.12))
    if foot is not None:
        p.paint((0, 0, 0), top * blurf(foot, 1.6) * 0.75)
    inner = polyc(w, h, _scaled(disc, cx, cy, (rx - 1.25) / rx, (ry - 0.9) / ry))
    rim = np.clip(top - inner, 0, 1)
    front = smooth((y - (cy - ry * 0.4)) / (ry * 1.4))
    p.paint(GOLD_HI if focused else STEEL, rim * (0.25 + 0.7 * front))
    return disc_box


def reflection(p, gb, focused, length=14.0, strength=0.55):
    rgb, a = light(gb, focused)
    rgb, a = _down(gb, rgb, a)
    seen = a > 0.35
    first = np.where(seen.any(0), seen.argmax(0), p.h)
    y = np.arange(p.h)[:, None]
    fade = np.exp(-np.clip(y - first[None, :], 0, None) / length)
    # a tall model's reflection runs past the disc: gone before the icon's foot, not cut off by it
    foot = np.clip((p.h - 1 - y) / 10.0, 0, 1)
    fade = fade * foot * foot * (3 - 2 * foot)
    a = blurf(a * fade, 0.5) * strength
    p.paint(np.dstack([blurf(rgb[..., i], 0.5) for i in range(3)]) * 0.85, a)


# ---- metal and glass sculptures of line drawings (menu objects, systems without a model) ----------

def enclosed(L, w, h):
    """What the lines L (supersampled coverage) close in completely: supersampled coverage."""
    small = Image.fromarray((L * 255).astype(np.uint8)).resize((w, h), Image.BOX).point(lambda v: 255 if v > 60 else 0)
    pad = Image.new("L", (w + 2, h + 2), 0)
    pad.paste(small, (1, 1))
    ImageDraw.floodfill(pad, (0, 0), 128)
    inside = pad.crop((1, 1, w + 1, h + 1)).point(lambda v: 255 if v == 0 else 0).filter(ImageFilter.MaxFilter(3))
    return np.asarray(inside.resize((w * SS, h * SS), Image.BILINEAR), dtype=np.float64) / 255.0


def sculpt(L, G, focused, tube=1.4, seed=3):
    """Brushed metal lines L over smoked glass G (both supersampled coverage):
    (rgb, alpha) supersampled."""
    H, W = L.shape
    hgt = blurf(L, tube * SS)
    hgt = hgt / max(1e-6, hgt.max())
    gy, gx = np.gradient(hgt)
    k = 3.2 * SS
    n = np.dstack([-gx * k, -gy * k, np.ones_like(hgt)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    env = smooth((-n[..., 1]) * 0.9 + 0.45)                      # the bright ceiling reflected
    tone = (0.30 + 0.62 * env) * (1.0 if focused else 0.86)
    lt = np.array([-0.35, -0.8, 0.5])
    hv = lt / np.linalg.norm(lt) + np.array([0, 0, 1.0])
    hv /= np.linalg.norm(hv)
    spec = np.clip(n @ hv, 0, 1) ** 26
    base = col(GOLD_HI) * 0.92 if focused else col(STEEL) * 0.95
    streak = brushed(W, H, seed, 1.6)
    metal = base * (tone * streak)[..., None] + (0.55 * spec)[..., None] * (col(WARM) if focused else 1.0)
    # glass: dark, with a soft diagonal sheen
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float64) / SS
    sheen = smooth(1 - np.abs((xx * 0.7 + yy) % 90 - 40) / 18) * 0.08
    glass = np.dstack([np.full((H, W), c) for c in (0.075, 0.08, 0.095)]) + sheen[..., None]
    ga = np.clip(G - L, 0, 1) * 0.9
    a = np.clip(L + ga * (1 - L), 0, 1)
    rgb = (metal * L[..., None] + glass * (ga * (1 - L))[..., None]) / np.maximum(a, 1e-6)[..., None]
    return np.clip(rgb, 0, 1), a


def ss_down(rgb, a, w, h):
    pre = (rgb * a[..., None]).reshape(h, SS, w, SS, 3).mean((1, 3))
    al = a.reshape(h, SS, w, SS).mean((1, 3))
    return pre / np.maximum(al, 1e-6)[..., None], al


def drawing(w, h, fn):
    """Supersampled coverage of a line drawing made by fn(draw) on an SS canvas."""
    im = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
    fn(ImageDraw.Draw(im))
    return np.asarray(im.getchannel("A"), dtype=np.float64) / 255.0


def bbox(a, thr=0.3):
    ys, xs = np.nonzero(a > thr)
    if len(xs) == 0:
        return 0, 0, 1, 1
    return xs.min(), ys.min(), xs.max() + 1, ys.max() + 1


def mirror_below(p, rgb, a, base_y, length, strength):
    """A faint reflection of (rgb, a) (1x) flipped about the line y = base_y."""
    h = p.h
    y = np.arange(h)
    src = np.clip(np.round(2 * base_y - y - 1).astype(int), 0, h - 1)
    valid = (y >= base_y)[:, None]
    ma = a[src] * valid * np.exp(-np.clip(y - base_y, 0, None) / length)[:, None]
    p.paint(rgb[src] * 0.8, blurf(ma, 0.6) * strength)


# ---- plinths ------------------------------------------------------------------------------------

def plinth(p, cx, top_y, rx, ry, height, focused, seed=5, plaque=None):
    """A round brushed-metal plinth: its glossy top centred at (cx, top_y), its front [height] high.
    Returns the top's coverage."""
    w, h = p.w, p.h
    x, y = grid(w, h)
    bot_y = top_y + height
    body = np.clip(ell(w, h, cx, bot_y, rx, ry) + cover(w, h, lambda d, s: d.rectangle(
        (s(cx - rx), s(top_y), s(cx + rx), s(bot_y)), fill=255)), 0, 1)
    top = ell(w, h, cx, top_y, rx, ry)
    # the front: gunmetal, lit from the front left, dark at the sides, brushed
    t = np.clip((x - cx) / rx, -1, 1)
    curve = np.sqrt(np.clip(1 - t * t, 0, 1))
    shade = 0.42 + 0.58 * curve * (1 - 0.35 * np.clip(t + 0.3, 0, 1))
    vert = 1.0 - 0.5 * smooth((y - top_y) / max(1.0, height + ry))
    tint = mix(GUN, WARM, 0.1) if focused else GUN
    front = col(tint) * (shade * vert * brushed(w, h, seed, 1.2))[..., None]
    lip = np.clip(ell(w, h, cx, top_y + 1.6, rx, ry) - top, 0, 1)            # a bright bevel under the top
    p.paint(front, body)
    if plaque:
        pm = rrc(w, h, (cx - rx * 0.86, plaque - 12, cx + rx * 0.86, plaque + 12), 3)
        p.paint((0, 0, 0), pm * 0.32)
        p.paint(GOLD if focused else STEEL, np.clip(pm - np.roll(pm, -1, axis=0), 0, 1) * (0.55 if focused else 0.3))
        p.paint((0, 0, 0), np.clip(pm - np.roll(pm, 1, axis=0), 0, 1) * 0.5)
    p.paint(GOLD if focused else STEEL_MID, lip * (0.35 + 0.65 * curve) * (0.9 if focused else 0.7))
    p.paint((12, 12, 14), top)
    pool = radial(w, h, cx - rx * 0.05, top_y - ry * 0.15, rx * 0.9, ry * 0.95, 1.2)
    p.paint(WARM if focused else COOL, top * pool * (0.36 if focused else 0.10))
    inner = ell(w, h, cx, top_y, rx - 1.3, ry - 1.0)
    front_t = smooth((y - (top_y - ry * 0.4)) / (ry * 1.4))
    p.paint(GOLD_HI if focused else STEEL, np.clip(top - inner, 0, 1) * (0.3 + 0.7 * front_t) * (1.0 if focused else 0.75))
    return top


def floor_echo(p, cx, y0, rx, length, focused, strength=0.16):
    """The plinth's faint reflection on the glossy floor under it."""
    w, h = p.w, p.h
    x, y = grid(w, h)
    t = np.clip((x - cx) / rx, -1, 1)
    a = np.sqrt(np.clip(1 - t * t, 0, 1)) * np.exp(-np.clip(y - y0, 0, None) / length) * (y >= y0)
    a *= np.abs(x - cx) < rx
    p.paint(mix(GUN, WARM, 0.25) if focused else mix(GUN, COOL, 0.2), a * strength)


def spotlight(p, cx, top, spread, y_at, focused, k=1.0, fall=None):
    a = cone(p.w, p.h, cx, top, spread, y_at, fall=fall)
    p.paint(WARM if focused else COOL, a * (0.16 if focused else 0.05) * k)


# ---- the menu's objects ----------------------------------------------------------------------------

TILE_W, TILE_H = 156, 278
PLINTH = dict(cx=78, top_y=164, rx=60, ry=13, height=76)
PLAQUE = 195                   # MainUI writes the tile's label here: a plaque on the plinth


def menu_object(key, focused, w=TILE_W, h=TILE_H, cx=78, size=35, stand=160, width=6.2):
    """A tile's menu glyph as a metal-and-glass object whose foot rests at y [stand]: Pic layer."""
    probe = drawing(w, h, lambda d: TILES[key](d, cx, h / 2, size, (255, 255, 255, 255), width))
    x0, y0, x1, y1 = bbox(probe)
    dy = stand - y1 / SS
    L = drawing(w, h, lambda d: TILES[key](d, cx, h / 2 + dy, size, (255, 255, 255, 255), width))
    G = enclosed(L, w, h)
    rgb, a = ss_down(*sculpt(L, G, focused), w, h)
    return rgb, a


# ---- the theme ------------------------------------------------------------------------------------

class Theme(Style):
    name = "Showroom"
    author = "MainUI"
    description = ("A dark, glossy showroom: every system a lit 3D model on a turntable under a soft "
                   "spotlight, mirrored in black glass; the chosen one gets the warm light.")

    bg_top, bg_bottom = WALL_TOP, WALL_BOT
    accent = GOLD
    accent2 = GUN
    highlight = GOLD
    text = TEXT
    muted = MUTED
    glyph_n = SUBTLE
    glyph_f = TEXT
    panel = (40, 40, 44)
    panel_alpha = 250
    bar = BAR

    font_file = FONT
    font_license = "OFL-Jost.txt"
    title_size, hint_size, list_size, grid1x4, grid3x4, battery_size = 25, 20, 22, 21, 16, 16

    sel_icons = True
    icon_quant = 112

    # ---- big pictures ---------------------------------------------------------------------
    def background(self, w=640, h=480):
        p = Pic(w, h)
        x, y = grid(w, h)
        t = y / h
        wall = np.dstack([WALL_TOP[i] + (WALL_BOT[i] - WALL_TOP[i]) * smooth(t * 1.1) for i in range(3)]) / 255.0
        p.paint(wall)
        # wall washes: the downlights' scallops over each column
        for cx in (86, 242, 398, 554):
            a = cone(w, h, cx, 40, 70, 200, soft=0.9, fall=(60, 330))
            p.paint(COOL, a * 0.045)
        # the glossy floor: a soft band of reflected light low on the screen
        p.paint(COOL, np.exp(-((y - 404) / 26) ** 2) * 0.025)
        vig = np.clip(np.hypot((x - w / 2) / (w * 0.62), (y - h * 0.45) / (h * 0.75)), 0, 1)
        p.paint((0, 0, 0), smooth(vig) * 0.45)
        return p.image()

    def _bar(self, top):
        w, h = 640, 60
        p = Pic(w, h)
        x, y = grid(w, h)
        p.paint(BAR, 0.93)
        edge = 59 if top else 0
        hair = cover(w, h, lambda d, s: d.rectangle((0, s(edge), s(w), s(edge + 1)), fill=255))
        along = np.exp(-((x - w / 2) / 240) ** 2)
        p.paint(STEEL, hair * (0.08 + 0.32 * along))
        shade = cover(w, h, lambda d, s: d.rectangle((0, s(edge - 1 if top else edge + 1), s(w), s(edge if top else edge + 2)),
                                                    fill=255))
        p.paint((0, 0, 0), shade * 0.6)
        # a breath of light along the glass
        g = np.exp(-((y - (6 if top else 54)) / 10) ** 2)
        p.paint(WHITE, g * 0.025)
        return p.image()

    def header_bar(self):
        return self._bar(True)

    def footer_bar(self):
        return self._bar(False)

    def logo(self):
        w, h = 176, 42
        p = Pic(w, h)
        # the mark: a small turntable under its spotlight, a gold cube on it
        p.paint(WARM, cone(w, h, 14, 2, 9, 30, soft=0.8) * 0.32)
        disc = ell(w, h, 14, 31, 11, 3.4)
        p.paint((24, 24, 27), disc)
        p.paint(GOLD, np.clip(disc - ell(w, h, 14, 30.6, 9.8, 2.5), 0, 1))
        p.paint(GOLD_HI, polyc(w, h, [(14, 18.5), (20, 21.5), (14, 24.5), (8, 21.5)]))
        p.paint(GOLD, polyc(w, h, [(8, 21.5), (14, 24.5), (14, 31), (8, 28)]))
        p.paint((168, 118, 62), polyc(w, h, [(14, 24.5), (20, 21.5), (20, 28), (14, 31)]))
        p.paint(TEXT, text_cov(w, h, "SHOWROOM", 34, 22, 17, 350, 3.2, "lm"))
        return p.image()

    # ---- lists --------------------------------------------------------------------------
    def selection(self, h):
        w = 640
        p = Pic(w, h)
        x, y = grid(w, h)
        box = (6, 4, w - 6, h - 4)
        m = rrc(w, h, box, 9)
        body = np.dstack([np.interp(y, [box[1], box[3]], [a, b]) for a, b in zip((62, 60, 58), (38, 38, 40))]) / 255.0
        p.paint(body, m * 0.94)
        warm = np.exp(-((x - 6) / 160) ** 2) * m
        p.paint(WARM, warm * 0.09)
        top = np.clip(m - np.roll(m, 1, axis=0), 0, 1)
        p.paint(WHITE, top * 0.22)
        p.paint(GOLD, rrc(w, h, (9, h / 2 - (h - 26) / 2, 12, h / 2 + (h - 26) / 2), 1.5))
        p.paint(GOLD, blurf(rrc(w, h, (9, h / 2 - (h - 26) / 2, 12, h / 2 + (h - 26) / 2), 1.5), 3) * m * 0.35)
        return p.image()

    def divider(self):
        w, h = 640, 4
        p = Pic(w, h)
        x, _ = grid(w, h)
        hair = cover(w, h, lambda d, s: d.rectangle((s(20), s(1.5), s(w - 20), s(2.5)), fill=255))
        p.paint(STEEL, hair * (0.04 + 0.07 * np.exp(-((x - w / 2) / 220) ** 2)))
        return p.image()

    # ---- tiles --------------------------------------------------------------------------
    def card(self, w, h, focused):
        """A Games grid cell: a spotlight over the turntable the icon brings, the floor's glow."""
        p = Pic(w, h)
        sx, sy = w / 155, h / 170
        cx = 77.5 * sx
        spotlight(p, cx, -26 * sy, 52 * sx, 96 * sy, focused, fall=(40 * sy, 150 * sy))
        if focused:
            p.paint(WARM, radial(w, h, cx, 58 * sy, 62 * sx, 58 * sy, 1.8) * 0.20)
            p.paint(WARM, radial(w, h, cx, 96 * sy, 66 * sx, 18 * sy, 1.4) * 0.22)
            bar = rrc(w, h, (cx - 16, h - 6.5, cx + 16, h - 4.5), 1)
            p.paint(GOLD, blurf(bar, 2.5) * 0.5)
            p.paint(GOLD, bar)
        else:
            p.paint(COOL, radial(w, h, cx, 96 * sy, 60 * sx, 15 * sy, 1.4) * 0.06)
        return p.image()

    def tile_base(self, focused, plinth_y=None):
        w, h = TILE_W, TILE_H
        p = Pic(w, h)
        pl = dict(PLINTH)
        if plinth_y is not None:
            pl["height"] += pl["top_y"] - plinth_y
            pl["top_y"] = plinth_y
        spotlight(p, 78, -40, 70, pl["top_y"], focused, 1.15, fall=(60, 260))
        if focused:
            p.paint(WARM, radial(w, h, 78, pl["top_y"] - 58, 72, 76, 1.6) * 0.26)
        floor_echo(p, 78, pl["top_y"] + pl["height"] + pl["ry"], pl["rx"], 9, focused, 0.22)
        plinth(p, pl["cx"], pl["top_y"], pl["rx"], pl["ry"], pl["height"], focused, plaque=PLAQUE)
        return p

    def home_tile(self, key, focused):
        if not key:
            # the row view puts a system icon (its own turntable) on this: a lower plinth top
            return self.tile_base(focused, 151).image()
        p = self.tile_base(focused)
        rgb, a = menu_object(key, focused, stand=PLINTH["top_y"] + 1)
        top = ell(TILE_W, TILE_H, 78, PLINTH["top_y"], PLINTH["rx"] - 1.5, PLINTH["ry"] - 1)
        shadow = blurf(a, 2.5) * 0
        refl = Pic(TILE_W, TILE_H)
        mirror_below(refl, rgb, a, PLINTH["top_y"] + 1, 7, 0.4)
        p.paint(refl.P / np.maximum(refl.A, 1e-6)[..., None], refl.A * top)
        p.paint((0, 0, 0), blurf(ell(TILE_W, TILE_H, 78, PLINTH["top_y"] + 1, 26, 4), 2.5) * top * 0.6 + shadow)
        p.paint(rgb, a)
        return p.image()

    def preview_frame(self):
        w, h = 250, 360
        p = Pic(w, h)
        box = (2, 2, w - 2, h - 2)
        p.paint(GLASS, rrc(w, h, box, 12) * 0.55)
        p.paint(STEEL, ring(w, h, box, 12, 1) * 0.3)
        return p.image()

    def key(self, focused):
        w, h = 64, 52
        p = Pic(w, h)
        box = (2, 2, w - 2, h - 2)
        m = rrc(w, h, box, 8)
        x, y = grid(w, h)
        if focused:
            body = np.dstack([np.interp(y, [2, h - 2], [a, b]) for a, b in zip((120, 92, 58), (82, 60, 36))]) / 255.0
            p.paint(body, m)
            p.paint(GOLD_HI, ring(w, h, box, 8, 1.2))
        else:
            body = np.dstack([np.interp(y, [2, h - 2], [a, b]) for a, b in zip((50, 50, 55), (34, 34, 38))]) / 255.0
            p.paint(body, m * 0.95)
            p.paint(STEEL, np.clip(m - np.roll(m, 1, axis=0), 0, 1) * 0.25)
        return p.image()

    def input_box(self):
        w, h = 560, 60
        p = Pic(w, h)
        box = (2, 3, w - 2, h - 3)
        p.paint((22, 22, 25), rrc(w, h, box, 10) * 0.96)
        p.paint(STEEL, ring(w, h, box, 10, 1) * 0.3)
        p.paint(GOLD, cover(w, h, lambda d, s: d.rectangle((s(14), s(h - 6), s(w - 14), s(h - 4.6)), fill=255)))
        return p.image()

    # ---- buttons and small parts ----------------------------------------------------------
    def button(self, label, primary):
        w, h = 36, (36 if label in "AB" else 44)
        p = Pic(w, h)
        cx, cy, r = w / 2, h / 2, 15
        x, y = grid(w, h)
        disc = ell(w, h, cx, cy, r, r)
        if primary:
            body = np.dstack([np.interp(y, [cy - r, cy + r], [a, b]) for a, b in zip(GOLD_HI, (190, 132, 70))]) / 255.0
            p.paint(body, disc)
            p.paint(INK, text_cov(w, h, label, cx, cy + 0.5, 16, 560))
        else:
            body = np.dstack([np.interp(y, [cy - r, cy + r], [a, b]) for a, b in zip((62, 62, 67), (30, 30, 33))]) / 255.0
            p.paint(body, disc)
            p.paint(STEEL, np.clip(disc - ell(w, h, cx, cy, r - 1.2, r - 1.2), 0, 1) * 0.55)
            p.paint(TEXT, text_cov(w, h, label, cx, cy + 0.5, 16, 480))
        return p.image()

    def pill(self, label, w, h=44):
        tw = text_width(label, 11.5, 520, 1.2)
        w = int(math.ceil(tw + 26))
        p = Pic(w, h)
        box = (1, h / 2 - 12, w - 1, h / 2 + 12)
        p.paint((30, 30, 33), rrc(w, h, box, 12))
        p.paint(STEEL, ring(w, h, box, 12, 1.1) * 0.6)
        p.paint(TEXT, text_cov(w, h, label, w / 2, h / 2 + 0.5, 11.5, 520, 1.2))
        return p.image()

    def dot(self, active):
        w, h = 24, 12
        p = Pic(w, h)
        if active:
            m = rrc(w, h, (3, 4, 21, 8), 2)
            p.paint(GOLD, blurf(m, 2) * 0.5)
            p.paint(GOLD, m)
        else:
            p.paint((96, 96, 102), ell(w, h, 12, 6, 2.6, 2.6))
        return p.image()

    def toggle(self, on):
        w, h = 92, 44
        p = Pic(w, h)
        x0, x1, y0, y1 = 30, 84, 9, 35
        r = (y1 - y0) / 2
        x, y = grid(w, h)
        track = rrc(w, h, (x0, y0, x1, y1), r)
        if on:
            body = np.dstack([np.interp(y, [y0, y1], [a, b]) for a, b in zip((214, 158, 88), (172, 118, 60))]) / 255.0
        else:
            body = np.dstack([np.interp(y, [y0, y1], [a, b]) for a, b in zip((34, 34, 38), (52, 52, 57))]) / 255.0
        p.paint(body, track)
        p.paint(STEEL, ring(w, h, (x0, y0, x1, y1), r, 1) * (0.0 if on else 0.35))
        kx = x1 - r if on else x0 + r
        knob = ell(w, h, kx, h / 2, r - 3, r - 3)
        p.paint((0, 0, 0), blurf(ell(w, h, kx, h / 2 + 1.5, r - 3, r - 3), 1.5) * 0.5)
        kb = np.dstack([np.interp(y, [h / 2 - r, h / 2 + r], [a, b]) for a, b in zip((250, 250, 252), (168, 170, 178))]) / 255.0
        p.paint(kb * brushed(w, h, 7, 0.6)[..., None], knob)
        return p.image()

    def arrow(self, left, size=24):
        p = Pic(size, size)
        c, k = size / 2, size * 0.2
        sx = -1 if left else 1
        pts = [(c - sx * k * 0.5, c - k), (c + sx * k * 0.5, c), (c - sx * k * 0.5, c + k)]
        p.paint(TEXT, cover(size, size, lambda d, s: d.line([(s(a), s(b)) for a, b in pts], fill=255, width=int(s(size * 0.085)),
                                                         joint="curve")))
        return p.image()

    def panel_image(self, w, h):
        p = Pic(w, h)
        x, y = grid(w, h)
        if w >= 600:  # dialog: a glass sheet on a soft shadow
            box = (26, 10, w - 26, h - 12)
            m = rrc(w, h, box, 16)
            p.paint((0, 0, 0), blurf(np.roll(m, 4, axis=0), 7) * 0.55)
            body = np.dstack([np.interp(y, [box[1], box[3]], [a, b]) for a, b in zip((44, 44, 48), (30, 30, 33))]) / 255.0
            p.paint(body, m * 0.98)
            p.paint(STEEL, ring(w, h, box, 16, 1) * (0.18 + 0.25 * np.exp(-((x - w / 2) / 200) ** 2)))
            p.paint(WARM, np.exp(-((y - box[1]) / 40) ** 2) * m * 0.04)
            return p.image()
        # pop-up menus hang under MainUI's square title band: square top, rounded bottom
        m = rrc(w, h, (0, -20, w, h), 14)
        body = np.dstack([np.interp(y, [0, h], [a, b]) for a, b in zip((40, 40, 44), (30, 30, 33))]) / 255.0
        p.paint(body, m * 0.98)
        edge = np.clip(m - rrc(w, h, (1, -20, w - 1, h - 1), 13), 0, 1)
        p.paint(STEEL, edge * 0.22)
        p.paint(STEEL, cover(w, h, lambda d, s: d.rectangle((s(12), 0, s(w - 12), s(1)), fill=255)) *
                (0.1 + 0.3 * np.exp(-((x - w / 2) / 120) ** 2)))
        return p.image()

    def folder_icon(self):
        w = h = 60
        L = drawing(w, h, lambda d: self._folder(d))
        G = enclosed(L, w, h)
        rgb, a = ss_down(*sculpt(L, G, True, 1.0), w, h)
        p = Pic(w, h)
        p.paint(rgb, a)
        return p.image()

    def _folder(self, d):
        s = SS
        d.rounded_rectangle((s * 9, s * 17, s * 51, s * 45), radius=s * 4, outline=(255, 255, 255, 255), width=int(s * 3.4))
        d.line([(s * 10, s * 18), (s * 10, s * 14), (s * 24, s * 14), (s * 28, s * 18)], fill=(255, 255, 255, 255),
               width=int(s * 3.4), joint="curve")

    def favorite_mark(self):
        w, h = 34, 39
        p = Pic(w, h)
        cx, cy = 17, 20
        pts = [(cx + (13 if i % 2 == 0 else 5.6) * math.cos(math.radians(-90 + 36 * i)),
                cy + (13 if i % 2 == 0 else 5.6) * math.sin(math.radians(-90 + 36 * i))) for i in range(10)]
        p.paint((0, 0, 0), blurf(polyc(w, h, [(a, b + 1.5) for a, b in pts]), 1.2) * 0.5)
        p.paint(GOLD, polyc(w, h, pts))
        for i in range(0, 10, 2):    # facets: each point's left half lighter
            a = pts[i]
            b = pts[(i + 1) % 10]
            p.paint(GOLD_HI, polyc(w, h, [(cx, cy), a, b]) * 0.8)
        return p.image()

    def battery(self, level, charging=False):
        w = h = 48
        p = Pic(w, h)
        p.paint(TEXT, ring(w, h, (6, 16, 40, 32), 4, 1.6) * 0.9)
        p.paint(TEXT, rrc(w, h, (41, 21, 43.5, 27), 1) * 0.9)
        if level > 0:
            c = (228, 86, 78) if level <= 0.2 else (232, 230, 224)
            p.paint(c, rrc(w, h, (9, 19, 9 + 28 * level, 29), 1.5))
        if charging:
            pts = [(26, 9), (16, 26), (23, 26), (20.5, 39), (31, 21.5), (24, 21.5)]
            p.paint(BAR, cover(w, h, lambda d, s: d.line([(s(a), s(b)) for a, b in pts + [pts[0]]], fill=255, width=int(s(3)),
                                                         joint="curve")))
            p.paint(GOLD_HI, polyc(w, h, pts))
        return p.image()

    # ---- system and app icons -----------------------------------------------------------
    def icon_picture(self, sid, selected, cy):
        if models.has(sid):
            sc = scene(sid)
            p = Pic(IW, IH)
            turntable(p, sc.disc, selected, sc.foot)
            reflection(p, sc.mirror, selected)
            p.paint(*_down(sc.model, *light(sc.model, selected)))
            return p
        return self.glyph_picture(sid, selected)

    def glyph_picture(self, sid, selected):
        """A system without a model: its line drawing as a metal-and-glass object on a turntable."""
        draw = GLYPHS.get(sid) or GLYPHS["fallback"]
        probe = drawing(IW, IH, lambda d: draw(Pen(d, 60, 65, (255, 255, 255, 255), SS, w=3.6)))
        x0, y0, x1, y1 = [v / SS for v in bbox(probe)]
        k = min(1.0, 96 / max(1, x1 - x0), (STAND[1] - TOP) / max(1, y1 - y0))
        cx, foot = 60 - ((x0 + x1) / 2 - 60) * k, STAND[1] + 2
        oy = foot - (y1 - 65) * k
        ox = 60 - ((x0 + x1) / 2 - 60) * k
        L = drawing(IW, IH, lambda d: draw(_ZPen(d, ox, oy, k)))
        G = enclosed(L, IW, IH)
        rgb, a = ss_down(*sculpt(L, G, selected, 1.1, seed=len(sid)), IW, IH)
        p = Pic(IW, IH)
        rx = 46
        disc = [(60 + rx * math.cos(t), STAND[1] + 4 + rx * 0.3 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 97)]
        turntable(p, disc, selected)
        top = polyc(IW, IH, disc)
        refl = Pic(IW, IH)
        mirror_below(refl, rgb, a, foot, 9, 0.38)
        p.paint(refl.P / np.maximum(refl.A, 1e-6)[..., None], refl.A)
        p.paint((0, 0, 0), blurf(ell(IW, IH, 60, foot, (x1 - x0) * k * 0.42, 3), 2) * top * 0.6)
        p.paint(rgb, a)
        return p

    def system_icon(self, sid, selected):
        # no name badge: the models speak for themselves, and MainUI writes the name under them
        return self.icon_picture(sid, selected, 0).image()

    def app_icon(self, key):
        n = 96
        p = Pic(n, n)
        x, y = grid(n, n)
        box = (8, 7, n - 8, n - 9)
        m = rrc(n, n, box, 22)
        p.paint((0, 0, 0), blurf(np.roll(m, 3, axis=0), 3) * 0.5)
        body = np.dstack([np.interp(y, [box[1], box[3]], [a, b]) for a, b in zip((58, 58, 63), (26, 26, 29))]) / 255.0
        p.paint(body, m)
        p.paint(WARM, radial(n, n, 48, 10, 50, 40, 1.5) * m * 0.12)
        p.paint(STEEL, np.clip(m - rrc(n, n, (box[0] + 1, box[1] + 1, box[2] - 1, box[3] - 1), 21), 0, 1) * 0.3)
        L = drawing(n, n, lambda d: APPS[key](d, n / 2, n / 2 - 1, n * 0.23, (255, 255, 255, 255), 5.2))
        rgb, a = ss_down(*sculpt(L, np.zeros_like(L), key in ("search", "themes", "pacman"), 1.0, seed=11), n, n)
        p.paint((0, 0, 0), blurf(np.roll(a, 2, axis=0), 1.5) * m * 0.5)
        p.paint(rgb, a)
        return p.image()

    # ---- sound and config -----------------------------------------------------------------
    def sound(self, path):
        """A soft glassy 'tink', faded in and out (no click)."""
        rate, length = 22050, 0.08
        frames = bytearray()
        for i in range(int(rate * length)):
            t = i / rate
            env = min(1.0, t / 0.0015, (length - t) / 0.01) * math.exp(-t * 55)
            s = 0.7 * math.sin(2 * math.pi * 1760 * t) + 0.22 * math.sin(2 * math.pi * 2637 * t) + 0.08 * math.sin(2 * math.pi * 3520 * t)
            frames += struct.pack("<h", int(5200 * env * s))
        path.parent.mkdir(parents=True, exist_ok=True)
        with wave.open(str(path), "wb") as wv:
            wv.setnchannels(1)
            wv.setsampwidth(2)
            wv.setframerate(rate)
            wv.writeframes(bytes(frames))

    def config(self):
        cfg = super().config()
        cfg["hint"]["color"] = hexc(SUBTLE)
        cfg["grid"]["selectedcolor"] = hexc(WHITE)
        cfg["total"]["color"] = hexc(SUBTLE)
        cfg["currentpage"]["color"] = hexc(GOLD)
        cfg["mainui"] = {"accent": hexc(GOLD), "panel": hexa(self.panel, self.panel_alpha), "background": hexc(WALL_BOT)}
        return cfg


class _ZPen(Pen):
    """A Pen drawing a system glyph [k] times its size with its (0, 0) at (ox, oy)."""

    def __init__(self, d, ox, oy, k):
        super().__init__(d, ox / k, oy / k, (255, 255, 255, 255), SS * k, w=3.6)
        self.k = k

    def _w(self, w):
        w = self.w if w is None else w
        return max(1, int(round(w * SS * max(0.85, self.k))))
