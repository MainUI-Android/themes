"""System icons from the 3D models (kit/models): one G-buffer per model and view, then styles.

    gb = gbuffer(sid, w, h)                       the 3D view (models.meta(sid)["view"])
    gb = gbuffer(sid, w, h, flat=True)            the flat view, orthographic
    shaded(gb)  -> RGBA w x h                     lit, full colour (3D icons)
    flat(gb)    -> RGBA                           flat colours with ink lines (2D colour icons)
    mono(gb, (r, g, b))  -> RGBA                  one colour, details cut out (2D mono icons)
    lines(gb, (r, g, b)) -> RGBA                  line drawing of the model's edges
    toon(gb) -> RGBA                              cel shading with ink lines
    wire(gb, (r, g, b)) -> RGBA                   the triangle mesh itself
    ramp(palette) -> colors                       recolour by brightness onto a palette
    icon(sid, style, ...) -> RGBA 120 x 130       a ready system icon, drawn in the usual box

Buffers are `ss` times the output size; every style draws at that size and box-filters down.
A style's `colors` recolours by role: {role: (r, g, b)} or a function (role, (r, g, b)) -> (r, g, b).
"""
import functools
import math

import numpy as np
from PIL import Image, ImageFilter

import models
from models.model import IMAGE, ROLES

ROLE_ID = {r: i for i, r in enumerate(ROLES)}


def _unit(v):
    v = np.asarray(v, dtype=np.float64)
    n = np.linalg.norm(v, axis=-1, keepdims=True)
    return v / np.where(n == 0, 1, n)


class GBuffer:
    """Per pixel (at w*ss x h*ss): the triangle (-1 = empty), its world normal, colour, role,
    material, depth (larger = nearer) and the camera, for styles."""

    def __init__(self, **kw):
        self.__dict__.update(kw)

    @property
    def cov(self):
        return self.tri >= 0


def _arrays(m):
    tris = m.tris
    T = len(tris)
    idx = np.array([t[:3] for t in tris], dtype=np.int64)
    V = np.array(m.verts, dtype=np.float64)
    P = V[idx]                                            # (T, 3, 3)
    mats = m.mats()
    key = {k: i for i, k in enumerate(mats)}
    mat = np.empty(T, dtype=np.int32)
    for i, t in enumerate(tris):
        c = t[3]
        mat[i] = key[("label", tuple(m.image_fallback)) if c == IMAGE else (c.role, tuple(c))]
    rgb = np.array([k[1] for k in mats], dtype=np.float64).reshape(-1, 3) / 255.0
    role = np.array([ROLE_ID[k[0]] for k in mats], dtype=np.int16)
    N = _unit(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]))
    return P, N, mat, rgb, role


def camera(yaw, pitch):
    """(d, right, up): d points from the model to the camera."""
    a, b = math.radians(yaw), math.radians(pitch)
    d = np.array([math.sin(a) * math.cos(b), math.sin(b), math.cos(a) * math.cos(b)])
    right = np.array([math.cos(a), 0.0, -math.sin(a)])
    up = np.cross(d, right)
    return d, right, up


@functools.lru_cache(maxsize=1024)
def gbuffer(sid, w, h, flat=False, ss=4, pad=0.0, view=None, fov=None):
    """The model of [sid] fitted (keeping its shape) into w x h less [pad] px on each side."""
    meta = models.meta(sid)
    yaw, pitch = view or (meta["flat"] if flat else meta["view"])
    fov = fov or meta["fov"]
    m = models.load(sid)
    P, N, mat, rgb, role = _arrays(m)
    used = P.reshape(-1, 3)
    lo, hi = used.min(0), used.max(0)
    centre = (lo + hi) / 2
    P = P - centre
    radius = float(np.linalg.norm(P.reshape(-1, 3), axis=1).max()) or 1.0
    d, right, up = camera(yaw, pitch)
    X = P @ right
    Y = P @ up
    Z = P @ d                                           # towards the camera
    if flat:
        sx, sy, key = X, Y, Z
        facing = N @ d > 1e-6
    else:
        dist = radius / math.sin(math.radians(fov) / 2)
        zc = dist - Z                                   # distance in front of the camera
        sx, sy, key = X / zc, Y / zc, 1.0 / zc
        cam = d * dist
        facing = np.einsum("ij,ij->i", N, cam[None, :] - P.mean(1)) > 1e-9
    W, H = w * ss, h * ss
    x0, x1, y0, y1 = sx.min(), sx.max(), sy.min(), sy.max()
    span = max(1e-9, x1 - x0), max(1e-9, y1 - y0)
    scale = min((w - 2 * pad) * ss / span[0], (h - 2 * pad) * ss / span[1])
    px = (sx - (x0 + x1) / 2) * scale + W / 2
    py = H / 2 - (sy - (y0 + y1) / 2) * scale

    tri = _raster(px[facing], py[facing], key[facing], W, H)
    keep = np.flatnonzero(facing)
    tri = np.where(tri >= 0, keep[np.maximum(tri, 0)], -1)
    cov = tri >= 0
    t0 = np.maximum(tri, 0)
    # depth along the view per pixel (cm, larger = nearer), from the triangle's plane
    plane_d = np.einsum("ij,ij->i", N, P[:, 0])
    return GBuffer(sid=sid, w=w, h=h, ss=ss, W=W, H=H, tri=tri, flat=flat,
                   normal=np.where(cov[..., None], N[t0], 0.0), mat=np.where(cov, mat[t0], -1),
                   rgb_table=rgb, role_table=role, role=np.where(cov, role[mat[t0]], -1),
                   plane=np.where(cov, plane_d[t0], 0.0), d=d, right=right, up=up, scale=scale,
                   view=(yaw, pitch))


def _raster(px, py, key, W, H, batch=3_000_000):
    """The nearest triangle per pixel centre (-1 = none). px, py, key: (T, 3); key grows nearer
    and is linear in screen space (1/z in perspective, z in orthographic)."""
    T = len(px)
    out_t = np.full(W * H, -1, dtype=np.int64)
    out_z = np.full(W * H, -np.inf)
    if T == 0:
        return out_t.reshape(H, W)
    xmin = np.clip(np.floor(px.min(1) - 0.5), 0, W - 1).astype(np.int64)
    xmax = np.clip(np.ceil(px.max(1) - 0.5), 0, W - 1).astype(np.int64)
    ymin = np.clip(np.floor(py.min(1) - 0.5), 0, H - 1).astype(np.int64)
    ymax = np.clip(np.ceil(py.max(1) - 0.5), 0, H - 1).astype(np.int64)
    area = (px[:, 1] - px[:, 0]) * (py[:, 2] - py[:, 0]) - (px[:, 2] - px[:, 0]) * (py[:, 1] - py[:, 0])
    ok = (np.abs(area) > 1e-9) & (px.max(1) >= 0) & (px.min(1) < W) & (py.max(1) >= 0) & (py.min(1) < H)
    bw = xmax - xmin + 1
    bh = ymax - ymin + 1
    cw = np.maximum(4, 2 ** np.ceil(np.log2(np.maximum(bw, 1)))).astype(np.int64)
    ch = np.maximum(4, 2 ** np.ceil(np.log2(np.maximum(bh, 1)))).astype(np.int64)
    zlo, zhi = key.min(), key.max()
    zr = max(zhi - zlo, 1e-12)
    for cwv, chv in sorted(set(zip(cw[ok].tolist(), ch[ok].tolist()))):
        ids = np.flatnonzero(ok & (cw == cwv) & (ch == chv))
        per = max(1, batch // (cwv * chv))
        gx = np.arange(cwv)[None, None, :]
        gy = np.arange(chv)[None, :, None]
        for s in range(0, len(ids), per):
            t = ids[s:s + per]
            X = xmin[t][:, None, None] + gx
            Y = ymin[t][:, None, None] + gy
            cx, cy = X + 0.5, Y + 0.5
            ax, ay = px[t, 0][:, None, None], py[t, 0][:, None, None]
            bx, by = px[t, 1][:, None, None], py[t, 1][:, None, None]
            qx, qy = px[t, 2][:, None, None], py[t, 2][:, None, None]
            ar = area[t][:, None, None]
            w0 = ((bx - cx) * (qy - cy) - (qx - cx) * (by - cy)) / ar
            w1 = ((qx - cx) * (ay - cy) - (ax - cx) * (qy - cy)) / ar
            w2 = 1.0 - w0 - w1
            inside = (w0 >= -1e-9) & (w1 >= -1e-9) & (w2 >= -1e-9) & (X <= xmax[t][:, None, None]) & (Y <= ymax[t][:, None, None])
            if not inside.any():
                continue
            z = w0 * key[t, 0][:, None, None] + w1 * key[t, 1][:, None, None] + w2 * key[t, 2][:, None, None]
            ti, yi, xi = np.nonzero(inside)
            pix = Y[ti, yi, 0] * W + X[ti, 0, xi]
            zz = z[ti, yi, xi]
            better = zz > out_z[pix]
            if not better.any():
                continue
            pix, zz, tt = pix[better], zz[better], t[ti[better]]
            order = np.argsort(pix + (zz - zlo) / zr * 0.999, kind="stable")
            pix, zz, tt = pix[order], zz[order], tt[order]
            last = np.flatnonzero(np.diff(pix, append=-1) != 0)
            out_t[pix[last]] = tt[last]
            out_z[pix[last]] = zz[last]
    return out_t.reshape(H, W)


# ---- helpers ---------------------------------------------------------------------------------
def colours(gb, colors=None):
    """(H, W, 3) floats 0..1: each pixel's material colour, recoloured by [colors]."""
    table = gb.rgb_table.copy()
    if colors:
        for i in range(len(table)):
            role = ROLES[gb.role_table[i]]
            rgb = tuple(int(round(c * 255)) for c in table[i])
            new = colors(role, rgb) if callable(colors) else colors.get(role)
            if new is not None:
                table[i] = np.array(new[:3], dtype=np.float64) / 255.0
    return table[np.maximum(gb.mat, 0)]


def _pair(H, W, dy, dx):
    """Slices (a, b) so that b is a shifted by (dy, dx) pixels."""
    ya, yb = slice(0, H - dy), slice(dy, H)
    if dx >= 0:
        xa, xb = slice(0, W - dx), slice(dx, W)
    else:
        xa, xb = slice(-dx, W), slice(0, W + dx)
    return (ya, xa), (yb, xb)


def edges(gb, crease=38.0, step=0.06):
    """Two boolean masks (H, W): the silhouette (covered pixels next to empty ones) and inner
    edges: material changes, creases sharper than [crease] degrees and steps between parallel
    faces more than [step] cm apart (which also catches most occlusion)."""
    cov = gb.cov
    sil = np.zeros_like(cov)
    inner = np.zeros_like(cov)
    n, mat, plane = gb.normal, gb.mat, gb.plane
    cc = math.cos(math.radians(crease))
    for dy, dx in ((0, 1), (1, 0)):
        a, b = _pair(gb.H, gb.W, dy, dx)
        ca, cb = cov[a], cov[b]
        s = ca != cb
        sil[a] |= s & ca
        sil[b] |= s & cb
        dot = (n[a] * n[b]).sum(-1)
        e = ca & cb & ((mat[a] != mat[b]) | (dot < cc) | ((dot > 0.9986) & (np.abs(plane[a] - plane[b]) > step)))
        inner[a] |= e
    return sil, inner


def grow(mask, radius):
    """[mask] widened by [radius] px (at buffer scale), round-ish."""
    if radius <= 0.25:
        return mask
    im = Image.fromarray((mask * 255).astype(np.uint8))
    r = int(round(radius))
    size = 2 * r + 1
    im = im.filter(ImageFilter.MaxFilter(min(size, 3)))
    k = 1
    while 2 * k + 1 < size:
        im = im.filter(ImageFilter.MaxFilter(3))
        k += 1
    if size > 3:  # soften the square corners of repeated 3x3 max filters
        im = im.filter(ImageFilter.GaussianBlur(radius * 0.25)).point(lambda v: 255 if v > 90 else 0)
    return np.asarray(im) > 127


def down(gb, rgb, alpha):
    """Box filter from buffer scale to the output: rgb (H, W, 3) 0..1, alpha (H, W) 0..1 -> RGBA."""
    s = gb.ss
    a = alpha.reshape(gb.h, s, gb.w, s).mean((1, 3))
    pre = (rgb * alpha[..., None]).reshape(gb.h, s, gb.w, s, 3).mean((1, 3))
    col = pre / np.maximum(a, 1e-6)[..., None]
    out = np.dstack([np.clip(col, 0, 1) * 255, np.clip(a, 0, 1) * 255]).round().astype(np.uint8)
    return Image.fromarray(out, "RGBA")


def light_dirs(gb, key=(-0.5, 0.78, 0.55), fill=(0.75, 0.1, 0.35)):
    """Lights given in the camera's frame (x right, y up, z towards the viewer), in world space."""
    out = []
    for v in (key, fill):
        v = np.asarray(v, dtype=np.float64)
        w = v[0] * gb.right + v[1] * gb.up + v[2] * gb.d
        out.append(w / np.linalg.norm(w))
    return out


# ---- styles ----------------------------------------------------------------------------------
def shaded(gb, colors=None, ambient=0.42, key=0.62, fill=0.16, rim=0.0, gamma=1.0,
           ink=0.35, ink_w=0.9, inner_ink=0.10, spec=0.18, light=None, tint=None):
    """Lit full colour: hemisphere ambient, a key light from the upper left, a weak fill;
    screens and metal get a soft highlight. [ink] darkens the silhouette ([ink_w] output px),
    [inner_ink] the inner edges. [tint] (r, g, b, amount) mixes every colour toward a colour."""
    base = colours(gb, colors)
    if tint:
        base = base * (1 - tint[3]) + np.array(tint[:3]) / 255.0 * tint[3]
    n = gb.normal
    lk, lf = light or light_dirs(gb)
    up = (n[..., 1] * 0.5 + 0.5)
    lum = ambient * (0.75 + 0.25 * up) + key * np.clip(n @ lk, 0, 1) + fill * np.clip(n @ lf, 0, 1)
    if rim:
        lum += rim * np.clip(1 - np.abs(n @ gb.d), 0, 1) ** 2
    col = base * lum[..., None]
    if spec:
        h = lk + gb.d
        h = h / np.linalg.norm(h)
        sp = np.clip(n @ h, 0, 1) ** 24
        shiny = np.isin(gb.role, [ROLE_ID["screen"], ROLE_ID["metal"]])
        col = col + (spec * sp * np.where(shiny, 2.2, 0.6))[..., None]
    col = np.clip(col, 0, 1) ** gamma
    sil, inner = edges(gb)
    if inner_ink:
        col = np.where(grow(inner, gb.ss * 0.35)[..., None], col * (1 - inner_ink), col)
    if ink:
        col = np.where(grow(sil, gb.ss * ink_w)[..., None] & gb.cov[..., None], col * (1 - ink), col)
    return down(gb, col, gb.cov.astype(np.float64))


def flat(gb, colors=None, tones=(1.0, 0.86, 0.74), ink=None, ink_w=1.2, inner_w=0.7, outline=True):
    """Flat colours, no lighting: faces toward the viewer at tones[0], others darker by how far
    they turn away. Inner edges and the outline in [ink] (None: each colour darkened)."""
    base = colours(gb, colors)
    f = np.abs(gb.normal @ gb.d)
    tone = np.where(f > 0.9, tones[0], np.where(f > 0.5, tones[1], tones[2]))
    col = base * tone[..., None]
    sil, inner = edges(gb)
    lines_m = grow(inner, gb.ss * inner_w / 2) & gb.cov
    if outline:
        lines_m |= grow(sil, gb.ss * ink_w) & gb.cov
    inkc = (np.array(ink[:3]) / 255.0)[None, None, :] if ink is not None else base * 0.45
    col = np.where(lines_m[..., None], inkc, col)
    return down(gb, col, gb.cov.astype(np.float64))


def mono(gb, color, gap=1.0, cut_roles=("screen",), keep_outline=1.6, inner=True, detail=None):
    """One colour: the silhouette, with inner edges cut [gap] output px wide; areas of
    [cut_roles] are cut out inside a [keep_outline] px rim. [detail] (r, g, b, alpha): instead
    of cutting, inner lines are drawn in that colour (two-tone)."""
    cov = gb.cov
    sil, inner_e = edges(gb)
    alpha = cov.astype(np.float64)
    rgb = np.broadcast_to(np.array(color[:3], dtype=np.float64) / 255.0, cov.shape + (3,)).copy()
    cut = np.zeros_like(cov)
    if inner:
        cut |= grow(inner_e, gb.ss * gap / 2)
    if cut_roles:
        hole = np.isin(gb.role, [ROLE_ID[r] for r in cut_roles])
        rim = grow(sil, gb.ss * keep_outline)
        cut |= hole & ~rim
    cut &= cov
    if detail is not None:
        rgb[cut] = np.array(detail[:3], dtype=np.float64) / 255.0
        alpha[cut] = detail[3] / 255.0 if len(detail) > 3 else 1.0
    else:
        alpha[cut] = 0.0
    a = alpha * (color[3] / 255.0 if len(color) > 3 else 1.0)
    return down(gb, rgb, a)


def lines(gb, color, width=2.6, inner_w=1.0, fill=None, crease=38.0):
    """A line drawing of the model: the outline [width] output px, inner edges [inner_w];
    [fill] (r, g, b, a) fills the silhouette under the lines."""
    sil, inner = edges(gb, crease=crease)
    outer = grow(sil, gb.ss * width / 2) & gb.cov
    inn = grow(inner, gb.ss * inner_w / 2) & gb.cov
    m = outer | inn
    alpha = m.astype(np.float64)
    rgb = np.broadcast_to(np.array(color[:3], dtype=np.float64) / 255.0, m.shape + (3,)).copy()
    if fill is not None:
        fa = (gb.cov & ~m) * (fill[3] / 255.0 if len(fill) > 3 else 1.0)
        rgb = np.where(m[..., None], rgb, np.array(fill[:3], dtype=np.float64) / 255.0)
        alpha = np.maximum(alpha, fa)
    a = alpha * (color[3] / 255.0 if len(color) > 3 else 1.0)
    return down(gb, rgb, a)


def toon(gb, colors=None, bands=((0.0, 0.62), (0.35, 0.84), (0.75, 1.0)), ink=(20, 20, 26), ink_w=1.6,
         inner_w=0.8, light=None):
    """Cel shading: the key light's strength picks a band ((from, brightness), ...), with ink
    outlines ([ink] None: none) and inner lines."""
    base = colours(gb, colors)
    lk, _ = light or light_dirs(gb)
    k = np.clip(gb.normal @ lk, 0, 1) * 0.75 + np.clip(gb.normal @ gb.d, 0, 1) * 0.25
    tone = np.full(k.shape, bands[0][1])
    for start, val in bands:
        tone = np.where(k >= start, val, tone)
    col = base * tone[..., None]
    if ink is not None:
        sil, inner = edges(gb)
        m = (grow(sil, gb.ss * ink_w) | grow(inner, gb.ss * inner_w / 2)) & gb.cov
        col = np.where(m[..., None], np.array(ink[:3]) / 255.0, col)
    return down(gb, col, gb.cov.astype(np.float64))


def wire(gb, color, width=1.0, outline=2.0, fill=None):
    """The mesh itself: every triangle's edges [width] px, the outline [outline] px;
    [fill] (r, g, b, a) under them."""
    t = gb.tri
    e = np.zeros_like(gb.cov)
    for dy, dx in ((0, 1), (1, 0)):
        a, b = _pair(gb.H, gb.W, dy, dx)
        d = (t[a] != t[b]) & (t[a] >= 0) & (t[b] >= 0)
        e[a] |= d
    sil, _ = edges(gb)
    m = (grow(e, gb.ss * width / 2) | grow(sil, gb.ss * outline / 2)) & gb.cov
    alpha = m.astype(np.float64)
    rgb = np.broadcast_to(np.array(color[:3], dtype=np.float64) / 255.0, m.shape + (3,)).copy()
    if fill is not None:
        rgb = np.where(m[..., None], rgb, np.array(fill[:3], dtype=np.float64) / 255.0)
        alpha = np.maximum(alpha, (gb.cov & ~m) * (fill[3] / 255.0 if len(fill) > 3 else 1.0))
    return down(gb, rgb, alpha * (color[3] / 255.0 if len(color) > 3 else 1.0))


def ramp(palette, by_role=None):
    """A `colors` function mapping each colour by its brightness onto [palette] (dark to light
    (r, g, b) list, picked by nearest step); [by_role] {role: (r, g, b)} wins for those roles."""
    pal = [tuple(c) for c in palette]

    def f(role, rgb):
        if by_role and role in by_role:
            return by_role[role]
        y = (0.299 * rgb[0] + 0.587 * rgb[1] + 0.114 * rgb[2]) / 255.0
        return pal[min(len(pal) - 1, int(y * len(pal)))]
    return f


# ---- ready icons ----------------------------------------------------------------------------
def place(pic, cx, cy, w=120, h=130):
    """[pic] centred at (cx, cy) on a transparent w x h layer."""
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    out.alpha_composite(pic, (int(round(cx - pic.width / 2)), int(round(cy - pic.height / 2))))
    return out


def icon(sid, style="shaded", cy=62, box=(106, 92), **kw):
    """A 120 x 130 system icon: [style] ('shaded', 'flat', 'mono', 'lines') of [sid]'s model,
    fitted into [box] centred at (60, cy). Keywords go to the style."""
    flat_view = style in ("flat", "mono", "lines") and not kw.pop("view3d", False)
    if kw.pop("flatview", False):
        flat_view = True
    gb = gbuffer(sid, box[0], box[1], flat=flat_view)
    fn = {"shaded": shaded, "flat": flat, "mono": mono, "lines": lines, "toon": toon, "wire": wire}[style]
    return place(fn(gb, **kw), 60, cy)
