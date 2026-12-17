# Procedural pixel-art sets (backgrounds, props, particles) for the Foundation book-vs-show test.
import math, random
import numpy as np
from PIL import Image, ImageDraw
from pbs.engine.pix import dither_gradient, dither_alpha, hexc, BAYER4, IMap, render_imap
from pbs.library.rig import ramp

def rgba(arr):
    if arr.shape[2] == 3:
        a = np.concatenate([arr, np.full(arr.shape[:2] + (1,), 255, np.uint8)], 2)
    else:
        a = arr
    return Image.fromarray(a)

def sky(w, h, stops):
    return rgba(dither_gradient(w, h, [(p, hexc(c)) for p, c in stops]))

def stars(w, h, n, seed, cols=('#f4f0ff', '#a8a0d8', '#6a64a0'), ymax=1.0):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); px = im.load(); r = random.Random(seed)
    for _ in range(n):
        x, y = r.randrange(w), int(r.random() ** 1.6 * h * ymax)
        c = hexc(r.choice(cols)); px[x, y] = c + (255,)
        if r.random() < 0.06 and 0 < x < w - 1 and 0 < y < h - 1:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)): px[x + dx, y + dy] = hexc(cols[1]) + (255,)
    return im

def towers(w, h, seed, ground, hmin, hmax, wmin, wmax, body, edge, wins, density, gap=(0, 6), spires=0.3, roof=None):
    """Skyline silhouettes with lit windows. Returns image and list of window rects."""
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); r = random.Random(seed)
    x = -r.randrange(10); winlist = []
    while x < w:
        tw = r.randrange(wmin, wmax); th = r.randrange(hmin, hmax); top = ground - th
        d.rectangle((x, top, x + tw, ground), fill=hexc(body))
        d.line((x, top, x, ground), fill=hexc(edge))
        if roof: d.rectangle((x, top, x + tw, top + 1), fill=hexc(roof))
        if r.random() < spires:
            sx = x + tw // 2; sh = r.randrange(6, 22)
            d.line((sx, top - sh, sx, top), fill=hexc(edge)); d.rectangle((sx - 1, top - 3, sx + 1, top), fill=hexc(body))
        if r.random() < 0.25 and tw > 10:
            d.polygon([(x, top), (x + tw // 2, top - r.randrange(4, 12)), (x + tw, top)], fill=hexc(body))
        for yy in range(top + 3, ground - 2, 3):
            for xx in range(x + 2, x + tw - 1, 3):
                if r.random() < density:
                    c = r.choice(wins); d.point((xx, yy), fill=hexc(c)); winlist.append((xx, yy))
        x += tw + r.randrange(*gap)
    return im, winlist

def fog_band(w, h, y0, y1, col, maxa=0.55):
    a = np.zeros((h, w, 4), np.uint8)
    yy = np.arange(h, dtype=np.float32)[:, None].repeat(w, 1)
    cov = np.clip(1 - np.abs((yy - (y0 + y1) / 2) / max(1, (y1 - y0) / 2)), 0, 1) * maxa
    m = dither_alpha(cov)
    a[m, :3] = hexc(col); a[m, 3] = 255
    return Image.fromarray(a)

def light_beam(w, h, x_top, w_top, x_bot, w_bot, col, strength=0.35, y0=0, y1=None):
    y1 = y1 or h
    a = np.zeros((h, w, 4), np.uint8)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    f = np.clip((yy - y0) / max(1, y1 - y0), 0, 1)
    cx = x_top + (x_bot - x_top) * f; hw = (w_top + (w_bot - w_top) * f) / 2
    cov = np.clip(1 - np.abs(xx - cx) / np.maximum(hw, 1), 0, 1) ** 0.8 * strength * (1 - f * 0.5)
    cov[(yy < y0) | (yy > y1)] = 0
    m = dither_alpha(cov)
    a[m, :3] = hexc(col); a[m, 3] = 255
    return Image.fromarray(a)

def particles_dust(w, h, t, seed, n, region, col, drift=(3, -2), size=1):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); px = im.load(); r = random.Random(seed)
    x0, y0, x1, y1 = region
    for i in range(n):
        bx, by = r.uniform(x0, x1), r.uniform(y0, y1); ph = r.random() * 6.28; sp = r.uniform(0.5, 1.5)
        x = x0 + (bx - x0 + drift[0] * t * sp + 2 * math.sin(t * 0.9 + ph)) % (x1 - x0)
        y = y0 + (by - y0 + drift[1] * t * sp) % (y1 - y0)
        tw = 0.5 + 0.5 * math.sin(t * 2.3 + ph)
        if tw > 0.35 and 0 <= int(x) < w and 0 <= int(y) < h:
            px[int(x), int(y)] = hexc(col) + (255,)
    return im

# ---------------------------------------------------------------- traffic
def traffic(w, h, t, seed, lanes):
    """lanes: list of (y, speed px/s, count, colour, trail)."""
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); r = random.Random(seed)
    for y, sp, n, col, trail in lanes:
        for k in range(n):
            off = r.uniform(0, w + 40)
            x = (off + sp * t) % (w + 40) - 20
            c = hexc(col)
            d.point((int(x), int(y)), fill=c + (255,))
            for j in range(1, trail + 1):
                xx = int(x - j * (1 if sp > 0 else -1))
                if j < trail * 0.5: d.point((xx, int(y)), fill=tuple(int(v * 0.6) for v in c) + (255,))
                elif (j + int(t * 12)) % 2: d.point((xx, int(y)), fill=tuple(int(v * 0.35) for v in c) + (255,))
    return im

# ---------------------------------------------------------------- holo glyphs (tiny 3x5 font for numbers/symbols)
GLYPH = {
    '0': ['111', '101', '101', '101', '111'], '1': ['010', '110', '010', '010', '111'], '2': ['111', '001', '111', '100', '111'],
    '3': ['111', '001', '111', '001', '111'], '4': ['101', '101', '111', '001', '001'], '5': ['111', '100', '111', '001', '111'],
    '6': ['111', '100', '111', '101', '111'], '7': ['111', '001', '010', '010', '010'], '8': ['111', '101', '111', '101', '111'],
    '9': ['111', '101', '111', '001', '111'], '+': ['000', '010', '111', '010', '000'], '=': ['000', '111', '000', '111', '000'],
    'x': ['000', '101', '010', '101', '000'], 'S': ['111', '100', '010', '001', '111'], '/': ['001', '001', '010', '100', '100'],
    '(': ['01', '10', '10', '10', '01'], ')': ['10', '01', '01', '01', '10'], '^': ['010', '101', '000', '000', '000'],
    'P': ['110', '101', '110', '100', '100'], '-': ['000', '000', '111', '000', '000'], '.': ['0', '0', '0', '0', '1'],
}
def glyphs(s, col):
    w = sum(len(GLYPH.get(c, ['000'])[0]) + 1 for c in s); im = Image.new('RGBA', (max(1, w), 5), (0, 0, 0, 0)); px = im.load(); x = 0
    for c in s:
        g = GLYPH.get(c, ['000'] * 5)
        for yy, row in enumerate(g):
            for xx, b in enumerate(row):
                if b == '1': px[x + xx, yy] = hexc(col) + (255,)
        x += len(g[0]) + 1
    return im

# ---------------------------------------------------------------- props
def holo_table(scale=1.0):
    im = IMap(70, 40)
    im.poly([(6, 14), (64, 14), (58, 22), (12, 22)], 1)
    im.rect(28, 22, 42, 36, 2); im.rect(20, 35, 50, 38, 2)
    im.ell(35, 14, 10, 2.5, 3)
    return Image.fromarray(render_imap(im.arr(), {1: ramp('#4a5468', '#2a3040', '#7a88a0'), 2: ramp('#343a4a', '#1c2030', '#5a6478'),
                                                   3: ramp('#7af0ff', '#3ab0d0', '#e0ffff')}, light=(-1, -1)))

def crate():
    im = IMap(18, 13); im.rect(1, 1, 16, 11, 1); im.rect(1, 5, 16, 6, 2)
    return Image.fromarray(render_imap(im.arr(), {1: ramp('#9a7a4a', '#5e4626', '#c8a46a'), 2: ramp('#c8b48a', '#8a7a58', '#e8dcb8')}, light=(1, -1)))

def dome(w=90, h=46, lit=0.0):
    im = IMap(w + 4, h + 4)
    im.ell(w / 2 + 2, h + 2, w / 2, h, 1); im.rect(0, h, w + 3, h + 3, 0)
    im.rect(w / 2 - 6, h - 16, w / 2 + 10, h + 1, 2)
    for k in range(-3, 4):
        x = w / 2 + 2 + k * (w / 8)
        im.line([(x, h + 1), (w / 2 + 2 + k * 3, 4)], 3)
    im.rect(w / 2 - 3, h - 12, w / 2 + 6, h + 1, 4 if lit > 0.5 else 5)
    mats = {1: ramp('#8a8fa0', '#4e5262', '#c4c8d4'), 2: ramp('#5a5e6e', '#30323e', '#868a9a'), 3: ramp('#6a6e7e', '#40424e', '#9a9eac'),
            4: ramp('#ffd870', '#c89030', '#fff4c0'), 5: ramp('#2a2c38', '#1a1c24', '#3a3c48')}
    a = render_imap(im.arr(), mats, light=(-1, -1))
    a[:h + 4, :, :][im.arr()[:h + 4, :] == 0] = 0
    return Image.fromarray(a)

def throne(lit=1.0):
    im = IMap(70, 84)
    im.poly([(12, 4), (35, 0), (58, 4), (60, 60), (10, 60)], 1)          # high back
    im.poly([(18, 10), (35, 6), (52, 10), (52, 56), (18, 56)], 2)         # inner panel
    im.rect(4, 48, 66, 62, 1); im.rect(2, 60, 68, 82, 3)                  # seat & base
    im.ell(35, 14, 6, 6, 4)
    mats = {1: ramp('#d8a640', '#8a6020', '#ffe08a'), 2: ramp('#3c1a5a', '#220c36', '#5e3482'), 3: ramp('#2c3654', '#161c30', '#465478'),
            4: ramp('#ff6a6a', '#a02a3a', '#ffd0d0')}
    return Image.fromarray(render_imap(im.arr(), mats, light=(-1, -1)))

def bench(w=300):
    im = IMap(w, 40); im.rect(0, 6, w - 1, 39, 1); im.rect(0, 0, w - 1, 7, 2)
    for x in range(10, w - 10, 30): im.rect(x, 12, x + 22, 34, 3)
    mats = {1: ramp('#6a4228', '#3a2214', '#94623c'), 2: ramp('#8a5a34', '#4e301a', '#b88050'), 3: ramp('#5a361e', '#341c0e', '#7e5030')}
    return Image.fromarray(render_imap(im.arr(), mats, light=(-1, -1)))

def pillar(h, col='#2c3a64', trim='#d8a640'):
    im = IMap(26, h)
    im.rect(4, 6, 21, h - 7, 1); im.rect(0, 0, 25, 6, 2); im.rect(0, h - 7, 25, h - 1, 2)
    for x in (8, 13, 18): im.line([(x, 8), (x, h - 9)], 3)
    mats = {1: ramp(col), 2: ramp(trim), 3: ramp(col, None, None)}
    mats[3] = (mats[1][0],) * 3
    return Image.fromarray(render_imap(im.arr(), mats, light=(-1, -1)))

def tube(h, w, inner=None, t=0.0, seed=0, glow='#5af0a0'):
    """Glass clone tube with liquid, optional inner RGBA figure, bubbles."""
    img = Image.new('RGBA', (w + 4, h + 4), (0, 0, 0, 0))
    liq = dither_gradient(w - 4, h - 12, [(0, hexc('#1c6a5a')), (0.6, hexc('#2a9a78')), (1, hexc('#58e0a8'))])
    img.paste(Image.fromarray(liq), (4, 8))
    if inner is not None:
        img.alpha_composite(inner, (2 + (w - inner.width) // 2 + 2, 10 + int(1.5 * math.sin(t * 1.4 + seed))))
        tint = Image.new('RGBA', img.size, hexc('#2aa080') + (0,))
        a = np.array(img).astype(np.int32); m = a[..., 3] > 0
        a[m, 0] = (a[m, 0] * 0.55 + 20); a[m, 1] = (a[m, 1] * 0.75 + 50); a[m, 2] = (a[m, 2] * 0.6 + 40)
        img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    r = random.Random(seed)
    for k in range(max(3, w // 6)):
        bx = 6 + r.randrange(max(1, w - 10)); sp = r.uniform(8, 20); ph = r.random()
        by = h - 6 - ((t * sp + ph * h) % (h - 16))
        d.point((bx + int(math.sin(t * 3 + k)), int(by)), fill=hexc('#c8ffe8') + (255,))
    # glass
    d.rectangle((1, 6, w + 2, h + 2), outline=hexc('#8ad8e0'))
    d.line((5, 9, 5, h - 2), fill=hexc('#e8ffff')); d.line((7, 9, 7, h - 2), fill=hexc('#a8f0f0'))
    d.rectangle((0, 0, w + 3, 6), fill=hexc('#3a4458')); d.line((0, 0, w + 3, 0), fill=hexc('#7a88a0'))
    d.rectangle((0, h + 2, w + 3, h + 3), fill=hexc('#3a4458'))
    return img
