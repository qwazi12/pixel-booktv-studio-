# Core pixel-art helpers: palettes, dithering, index-map drawing, auto shading, outlines, text, easing.
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import os
def _find_font():
    # GNU Unifont gives the crisp 16px pixel text. Install it (Debian/Ubuntu: apt install fonts-unifont) or set PBS_FONT.
    for f in (os.environ.get('PBS_FONT'), '/usr/share/fonts/opentype/unifont/unifont.otf',
              '/usr/share/fonts/truetype/unifont/unifont.ttf', '/opt/homebrew/share/fonts/unifont.otf'):
        if f and os.path.exists(f): return f
    raise SystemExit('Pixel font not found: install GNU Unifont (fonts-unifont) or set PBS_FONT to its .otf/.ttf path')
FONT16 = ImageFont.truetype(_find_font(), 16)

BAYER4 = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], dtype=np.float32) / 16.0 + 1 / 32

def hexc(h):
    h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

# ---------------- easing ----------------
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def lin(t, t0, t1): return clamp((t - t0) / (t1 - t0)) if t1 > t0 else (1.0 if t >= t1 else 0.0)
def ease_io(x): x = clamp(x); return x * x * (3 - 2 * x)                    # smoothstep
def ease_io3(x): x = clamp(x); return 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2
def ease_out(x): x = clamp(x); return 1 - (1 - x) ** 3
def ease_in(x): x = clamp(x); return x ** 3
def back_out(x, s=1.7):  # overshoot then settle
    x = clamp(x) - 1; return 1 + (s + 1) * x ** 3 + s * x ** 2
def anticip(x, a=0.15):  # small move backwards, then eased move forward with a slight overshoot
    x = clamp(x)
    if x < 0.25: return -a * ease_io(x / 0.25)
    return -a + (1 + a) * back_out((x - 0.25) / 0.75, 1.2)
def tri(x):  # triangle wave 0..1..0 over period 1
    x = x % 1.0; return 1 - abs(2 * x - 1)
def step12(t): return math.floor(t * 12) / 12.0   # animate "on twos" at 12 fps

# ---------------- gradients with ordered dithering ----------------
def dither_gradient(w, h, stops, vertical=True):
    """stops: list of (pos 0..1, rgb). Returns RGB uint8 array with 4x4 Bayer dithering between adjacent stops."""
    pos = np.linspace(0, 1, h if vertical else w, dtype=np.float32)
    cols = np.array([c for _, c in stops], np.float32); ps = np.array([p for p, _ in stops], np.float32)
    idx = np.clip(np.searchsorted(ps, pos, side='right') - 1, 0, len(stops) - 2)
    f = (pos - ps[idx]) / np.maximum(1e-6, ps[idx + 1] - ps[idx])
    if vertical:
        F = np.repeat(f[:, None], w, 1); I = np.repeat(idx[:, None], w, 1)
    else:
        F = np.repeat(f[None, :], h, 0); I = np.repeat(idx[None, :], h, 0)
    th = np.tile(BAYER4, (h // 4 + 1, w // 4 + 1))[:h, :w]
    pick = np.where(F > th, I + 1, I)
    return cols[pick].astype(np.uint8)

def dither_alpha(mask_float, seed=0):
    """float 0..1 coverage -> boolean via Bayer threshold (pixel-art translucency)."""
    h, w = mask_float.shape
    th = np.tile(BAYER4, (h // 4 + 1, w // 4 + 1))[:h, :w]
    return mask_float > th

# ---------------- index-map drawing for characters/props ----------------
class IMap:
    """Draw flat material ids into an index map, then shade + outline into RGBA."""
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.img = Image.new('L', (w, h), 0); self.d = ImageDraw.Draw(self.img)
    def poly(self, pts, m): self.d.polygon([(round(x), round(y)) for x, y in pts], fill=m)
    def ell(self, cx, cy, rx, ry, m): self.d.ellipse((round(cx - rx), round(cy - ry), round(cx + rx), round(cy + ry)), fill=m)
    def rect(self, x0, y0, x1, y1, m): self.d.rectangle((round(x0), round(y0), round(x1), round(y1)), fill=m)
    def line(self, pts, m, w=1): self.d.line([(round(x), round(y)) for x, y in pts], fill=m, width=w)
    def px(self, x, y, m):
        if 0 <= x < self.w and 0 <= y < self.h: self.img.putpixel((int(x), int(y)), m)
    def capsule(self, p0, p1, w, m):
        x0, y0 = p0; x1, y1 = p1; dx, dy = x1 - x0, y1 - y0; L = math.hypot(dx, dy) or 1
        nx, ny = -dy / L * w / 2, dx / L * w / 2
        self.poly([(x0 + nx, y0 + ny), (x1 + nx, y1 + ny), (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)], m)
        r = w / 2 - 0.01
        if r >= 0.8:
            self.ell(x0, y0, r, r, m); self.ell(x1, y1, r, r, m)
    def arr(self): return np.array(self.img)

def shift(a, dx, dy, fill=False):
    out = np.full_like(a, fill)
    h, w = a.shape
    xs0, xs1 = max(0, dx), min(w, w + dx); ys0, ys1 = max(0, dy), min(h, h + dy)
    out[ys0:ys1, xs0:xs1] = a[ys0 - dy:ys1 - dy, xs0 - dx:xs1 - dx]
    return out

def render_imap(ix, mats, light=(-1, -1), outline=(18, 14, 28), hi_w=1, sh_w=2, outline_inner=True):
    """ix: uint8 material map. mats: {id: (shadow, base, highlight[, deep])}.
    Highlight on edges facing the light, shadow band on the far side, dithered transition. Returns RGBA uint8."""
    h, w = ix.shape
    out = np.zeros((h, w, 4), np.uint8)
    lx, ly = light
    th = np.tile(BAYER4, (h // 4 + 1, w // 4 + 1))[:h, :w]
    for m, ramp in mats.items():
        mk = ix == m
        if not mk.any(): continue
        sh, base, hi = [np.array(c, np.uint8) for c in ramp[:3]]
        col = np.zeros((h, w, 3), np.uint8); col[:] = base
        # shadow: pixels whose neighbour k steps away from the light is outside the material
        # neighbour away from the light is (x - lx*k, y - ly*k); shift(a, dx, dy)[y, x] == a[y - dy, x - dx]
        far = np.zeros_like(mk)
        for k in range(1, sh_w + 1):
            nb = shift(mk, int(lx * k), int(ly * k), False)   # value at (x - lx*k) shifted onto x
            far |= ~nb
        near = ~shift(mk, int(-lx * hi_w), int(-ly * hi_w), False)
        band2 = ~shift(mk, int(lx * (sh_w + 1)), int(ly * (sh_w + 1)), False) & ~far
        col[far & mk] = sh
        if len(ramp) > 3:
            deep = np.array(ramp[3], np.uint8)
            far1 = ~shift(mk, int(lx), int(ly), False)
            col[far1 & mk] = deep
        # dithered half band between shadow and base
        col[band2 & mk & (th > 0.5)] = sh
        col[near & mk & ~far] = hi
        out[mk, :3] = col[mk]; out[mk, 3] = 255
    solid = ix > 0
    if outline is not None:
        pad = np.pad(solid, 1)
        ring = ~solid & (pad[:-2, 1:-1] | pad[2:, 1:-1] | pad[1:-1, :-2] | pad[1:-1, 2:])
        out[ring, :3] = outline; out[ring, 3] = 255
    return out

# ---------------- text ----------------
def text_img(s, fill, scale=1, shadow=(10, 8, 16), font=FONT16):
    w = int(font.getlength(s)) + 2
    layer = Image.new('RGBA', (max(1, w), 18), (0, 0, 0, 0)); d = ImageDraw.Draw(layer); d.fontmode = '1'
    if shadow: d.text((1, 1), s, font=font, fill=shadow + (255,))
    d.text((0, 0), s, font=font, fill=tuple(fill) + (255,))
    if scale != 1: layer = layer.resize((layer.width * scale, layer.height * scale), Image.NEAREST)
    return layer

def paste(dst, src, x, y):
    dst.alpha_composite(src, (int(round(x)), int(round(y))))

def glow_disc(img, cx, cy, r, col, strength=1.0):
    """Pixel-art radial glow: concentric dithered rings additive-ish via alpha layers."""
    w, h = img.size
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / max(1, r)
    cov = np.clip(1 - d, 0, 1) ** 1.6 * strength
    m = dither_alpha(cov * 0.9)
    a = np.array(img)
    c = np.array(col, np.int32)
    a[m, :3] = np.clip((a[m, :3].astype(np.int32) + c) // 2 + c // 4, 0, 255)
    a[m, 3] = np.maximum(a[m, 3], 255)
    return Image.fromarray(a)
