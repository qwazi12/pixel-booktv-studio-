# Twelve shots for "Foundation: book vs show" (30.8 s). Each shot(t_local) returns layers, camera, ui and grade.
import math, random, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from pbs.engine.pix import *
from pbs.library.rig import front_char, front_walk
from pbs.library.doll_compat import side_char, walk_pose, idle_pose   # v3: paper-doll side-view characters
from pbs.library import sets as S
from pbs.library.kits import texture   # shared surface texture (rule 31)
from pbs.library.character import gesture_pose
import os
TRY = set(filter(None, os.environ.get('PBS_V3_TRY', '').split(',')))   # preview switches for proposed improvements
def L(col, side, st): return (col, side, st) if 'light' in TRY else None

ASSETS = Path(__file__).parent / 'assets'

W, H = 480, 270

def lay(img, p, cam0):
    return (img, p, img.width / 2 - cam0[0] * p, img.height / 2 - cam0[1] * p)

def canvas(w, h): return Image.new('RGBA', (w, h), (0, 0, 0, 0))

def put_char(cv, img_anchor, x, ground_y, flip=False, darken=None):
    img, (ax, ay) = img_anchor
    if flip: img = img.transpose(Image.FLIP_LEFT_RIGHT); ax = img.width - ax
    if darken is not None:
        a = np.array(img).astype(np.float32); m = a[..., 3] > 0
        a[m, :3] = a[m, :3] * darken[0] + np.array(darken[1]) * (1 - darken[0]); img = Image.fromarray(a.clip(0, 255).astype(np.uint8))
    cv.alpha_composite(img, (int(round(x - ax)), int(round(ground_y - ay))))

def tag(label, sub=None, col=(244, 236, 214), bg=(18, 16, 28)):
    t1 = text_img(label, col); w = t1.width + 10
    t2 = text_img(sub, (170, 160, 190)) if sub else None
    if t2: w = max(w, t2.width + 10)
    h = 20 + (16 if t2 else 0)
    im = Image.new('RGBA', (w, h), bg + (230,)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 1, h - 1), fill=hexc('#d8a640'))
    im.alpha_composite(t1, (6, 2))
    if t2: im.alpha_composite(t2, (6, 17))
    return im

def badge(label, col, fg=(255, 255, 255)):
    t = text_img(label, fg, shadow=None); im = Image.new('RGBA', (t.width + 12, 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, 19), radius=4, fill=hexc(col) + (255,), outline=(255, 255, 255, 255))
    im.alpha_composite(t, (6, 1)); return im

def stepped(x):  # 4-step fade for pixel-faithful appear/disappear
    return math.floor(clamp(x) * 4) / 4

def fade_img(img, a):
    if a >= 1: return img
    if a <= 0: return None
    arr = np.array(img); h, w = arr.shape[:2]
    th = np.tile(BAYER4, (h // 4 + 1, w // 4 + 1))[:h, :w]
    arr[th > a, 3] = 0
    return Image.fromarray(arr)

# ====================================================================== caches
_C = {}
def cache(key, fn):
    if key not in _C: _C[key] = fn()
    return _C[key]

TRANTOR_SKY = [(0, '#07081c'), (0.35, '#141238'), (0.6, '#2e1a52'), (0.8, '#6a2a66'), (0.93, '#b8466a'), (1, '#e07a5a')]

# ====================================================================== S1  Trantor wide, push toward one window
def s1(t):
    cam0 = (320, 150)
    def build():
        sky = S.sky(640, 320, TRANTOR_SKY); sky.alpha_composite(S.stars(640, 320, 300, 1, ymax=0.5))
        far, _ = S.towers(900, 300, 11, 236, 30, 96, 8, 20, '#2a2152', '#3c2e6a', ['#6a5aa0', '#8a6ab0', '#b07ab8'], 0.10, spires=0.4)
        far.alpha_composite(S.fog_band(900, 300, 196, 246, '#7a3a72', 0.5))
        mid, _ = S.towers(1000, 300, 12, 262, 70, 160, 14, 34, '#19163a', '#2c2660', ['#ffcf6a', '#ffb050', '#6ad0ff', '#ffe8a8'], 0.2, spires=0.35)
        mid.alpha_composite(S.fog_band(1000, 300, 236, 280, '#3a1e52', 0.45))
        near = canvas(760, 300); d = ImageDraw.Draw(near); r = random.Random(5)
        for (x0, x1, top) in ((360, 470, 34), (520, 590, 90), (-10, 40, 60)):
            d.rectangle((x0, top, x1, 300), fill=hexc('#0e0c20')); d.line((x0, top, x0, 300), fill=hexc('#2a2450'))
            for yy in range(top + 6, 296, 4):
                for xx in range(x0 + 4, x1 - 3, 4):
                    if r.random() < 0.18: d.rectangle((xx, yy, xx + 1, yy), fill=hexc(r.choice(['#ffcf6a', '#6ad0ff', '#c89a50'])))
        d.polygon([(360, 34), (415, 6), (470, 34)], fill=hexc('#0e0c20')); d.line((415, 0, 415, 8), fill=hexc('#2a2450'))
        return sky, far, mid, near
    sky, far, mid, near = cache('s1', build)
    k = ease_io(lin(t, 0.0, 2.2))
    cam = (300 + 125 * k, 150 - 22 * k, 1.0 + 0.42 * k)
    farL = far.copy(); farL.alpha_composite(S.traffic(900, 300, t, 21, [(150, 9, 10, '#ffd8a0', 3), (170, -7, 8, '#9ad8ff', 3)]))
    midL = mid.copy(); midL.alpha_composite(S.traffic(1000, 300, t, 22, [(120, 26, 6, '#ffe0a0', 6), (200, -20, 7, '#a0e8ff', 6), (95, 14, 4, '#ff9a9a', 4)]))
    nearL = near.copy(); d = ImageDraw.Draw(nearL)
    # the one lit study window: warms up as the narration reaches "one mathematician"
    on = stepped(lin(t, 0.45, 1.1))
    if on > 0:
        nearL = glow_disc(nearL, 421, 122, 10 + 6 * on, hexc('#ffb860'), on)
        d = ImageDraw.Draw(nearL); d.rectangle((418, 120, 424, 124), fill=hexc('#fff0b8')); d.line((418, 122, 424, 122), fill=hexc('#c88a40'))
    nearL.alpha_composite(S.traffic(760, 300, t, 23, [(250, 60, 4, '#ffffff', 10), (70, -45, 3, '#ffd0a0', 8)]))
    layers = [lay(sky, 0.05, cam0), lay(farL, 0.25, cam0), lay(midL, 0.55, cam0), lay(nearL, 1.0, cam0)]
    a = stepped(lin(t, 0.25, 0.55))
    ui = [(fade_img(tag('TRANTOR', 'IMPERIAL CAPITAL'), a), 10, 10)] if a > 0 else []
    return dict(layers=layers, cam=cam, ui=ui, gain=(1.0, 0.95, 1.08), lift=(4, 0, 10), bloom=0.5)

# ====================================================================== S2  Seldon in his study: the gesture starts the maths
def s2(t):
    cam0 = (280, 150)
    def build():
        wall = S.sky(520, 300, [(0, '#0c1a22'), (0.7, '#142a32'), (1, '#0a1418')]); d = ImageDraw.Draw(wall)
        # window onto the city
        win = S.sky(150, 120, TRANTOR_SKY[1:]); t2, _ = S.towers(150, 120, 31, 120, 20, 80, 6, 14, '#120e28', '#241e48', ['#ffcf6a', '#6ad0ff'], 0.25)
        win.alpha_composite(t2); wall.alpha_composite(win, (40, 40))
        d.rectangle((38, 38, 191, 161), outline=hexc('#2a3a44')); d.line((115, 40, 115, 160), fill=hexc('#2a3a44')); d.line((40, 100, 190, 100), fill=hexc('#2a3a44'))
        d.rectangle((30, 160, 200, 166), fill=hexc('#24343c'))
        # shelves of books
        r = random.Random(3)
        for row in range(5):
            y = 50 + row * 34; d.rectangle((330, y + 28, 500, y + 31), fill=hexc('#3a2a20'))
            x = 334
            while x < 494:
                bw = r.randrange(3, 6); bh = r.randrange(16, 27)
                d.rectangle((x, y + 28 - bh, x + bw - 1, y + 27), fill=hexc(r.choice(['#7a3a32', '#3a5a6a', '#8a7a4a', '#4a3a6a', '#6a6a5a'])))
                d.line((x, y + 28 - bh, x, y + 27), fill=hexc('#20181a')); x += bw + (1 if r.random() < 0.2 else 0)
        floor = S.sky(520, 60, [(0, '#16242a'), (1, '#0a1014')]); wall.alpha_composite(floor, (0, 240))
        wall = texture(wall, (0, 0, 520, 240), 'panel', 0.05, 2); wall = texture(wall, (0, 240, 520, 300), 'wood', 0.05, 3)
        fg = canvas(700, 300); dd = ImageDraw.Draw(fg)
        dd.polygon([(0, 300), (0, 228), (40, 222), (90, 240), (130, 300)], fill=hexc('#05080a'))  # dark desk corner, foreground depth
        return wall, fg, S.holo_table()
    wall, fg, table = cache('s2', build)
    flick = 0.85 + 0.15 * math.sin(t * 23) * math.sin(t * 7)
    bg = wall.copy(); bg = glow_disc(bg, 300, 150, 90 * flick, hexc('#2a8aa0'), 0.55)
    act = canvas(520, 300)
    # beam of the projector, then the table on top
    act.alpha_composite(S.light_beam(520, 300, 335, 90, 335, 18, '#5ad8f0', 0.45, y0=110, y1=214))
    act.alpha_composite(table, (300, 200))
    # Seldon: idle -> anticipation -> arm sweeps up to start the projection -> settles
    tt = step12(t)
    pose = idle_pose(tt)
    g = anticip(lin(tt, 0.2, 0.9), 0.12)
    pose['uaf'] = 6 + (128 - 6) * g; pose['elf'] = 16 - 10 * clamp(g)
    pose['lean'] = 1 + 4 * clamp(g)
    blink = 1.45 < tt < 1.55
    put_char(act, side_char('seldon', pose, s=1.25, blink=blink, light=L('#5ad8f0', 'right', 0.32)), 262, 238)
    # equations emitted from the projector once the hand is up
    eqs = ['P=S(x)', '9.8x+3', '1/S', '(x^2)', '300', 'S=1-P']
    for i, e in enumerate(eqs):
        t0 = 0.75 + i * 0.09
        k = ease_out(lin(t, t0, t0 + 0.7))
        if k <= 0: continue
        ang = -2.6 + i * 0.9 + t * 0.35
        tx = 335 + math.cos(ang) * 64 * k; ty = 170 - 46 * k + math.sin(ang) * 18 * k
        im = S.glyphs(e, '#bff8ff' if (i + int(t * 10)) % 4 else '#ffffff')
        im = im.resize((im.width * 2, im.height * 2), Image.NEAREST)
        act.alpha_composite(im, (int(tx - im.width / 2), int(ty)))
    act.alpha_composite(S.particles_dust(520, 300, t, 9, 26, (300, 110, 370, 210), '#9af0ff', drift=(1, -6)))
    k = ease_io(lin(t, 0, 1.8))
    cam = (262 + 22 * k, 176 - 6 * k, 1.18 + 0.12 * k)
    return dict(layers=[lay(bg, 0.7, cam0), lay(act, 1.0, cam0), lay(fg, 1.35, cam0)], cam=cam, ui=[],
                gain=(0.9, 1.02, 1.08), lift=(0, 6, 10), bloom=0.75)

# ====================================================================== S3  the projection: Trantor cracks
_rng = np.random.default_rng(4)
def city_tex():
    w, h = 360, 180
    tex = np.zeros((h, w, 3), np.uint8); tex[:] = hexc('#123050')
    r = random.Random(8)
    for _ in range(2400):
        x, y = r.randrange(w), r.randrange(h); tex[y, x] = hexc(r.choice(['#ffd27a', '#7ae8ff', '#2a6a9a', '#ffd27a']))
    for y in range(0, h, 9): tex[y, :] = hexc('#1e4a70')
    for x in range(0, w, 12): tex[:, x] = hexc('#1e4a70')
    return tex
def cracks():
    r = random.Random(17); out = []
    for k in range(7):
        x, y = 222.0, 118.0; ang = r.uniform(0, 6.28); pts = [(x, y)]
        for i in range(26):
            ang += r.uniform(-0.6, 0.6); x += math.cos(ang) * 3.2; y += math.sin(ang) * 3.2; pts.append((x, y))
        out.append(pts)
    return out
def s3(t):
    cam0 = (240, 135)
    tex = cache('tex', city_tex); crs = cache('cracks', cracks)
    def build():
        bg = S.sky(480, 270, [(0, '#03060e'), (1, '#071424')]); d = ImageDraw.Draw(bg)
        for i in range(12):  # holo floor grid in perspective
            y = 200 + int(70 * (i / 11) ** 1.8); d.line((0, y, 480, y), fill=hexc('#0e2a3a'))
        for i in range(-12, 13):
            d.line((240 + i * 6, 200, 240 + i * 60, 270), fill=hexc('#0e2a3a'))
        return bg
    bg = cache('s3bg', build)
    act = canvas(480, 270)
    cx, cy, R0 = 240, 116, 70
    yy, xx = np.mgrid[-R0:R0 + 1, -R0:R0 + 1].astype(np.float32)
    rr = np.sqrt(xx ** 2 + yy ** 2); m = rr <= R0
    nx, ny = xx / R0, yy / R0; nz = np.sqrt(np.clip(1 - nx ** 2 - ny ** 2, 0, 1))
    rot = step12(t) * 0.35
    lon = (np.arctan2(nx, nz) + rot) / (2 * np.pi) % 1.0; lat = np.arcsin(np.clip(ny, -1, 1)) / np.pi + 0.5
    col = tex[(lat * 179).astype(int).clip(0, 179), (lon * 359).astype(int).clip(0, 359)].astype(np.float32)
    lam = np.clip(-0.5 * nx - 0.55 * ny + 0.67 * nz, 0, 1)
    lamq = np.floor(lam * 4) / 4 + 0.25
    col = col * lamq[..., None] * 1.1
    col = col * 0.75 + np.array([40, 150, 190]) * 0.25 * (1 - nz[..., None]) ** 0.5
    col[(np.arange(col.shape[0]) % 2 == 1)] *= 0.82
    rim = m & (rr > R0 - 2)
    col[rim] = hexc('#8af4ff')
    sph = np.zeros(col.shape[:2] + (4,), np.uint8); sph[..., :3] = col.clip(0, 255); sph[..., 3] = (m * 255).astype(np.uint8)
    act.alpha_composite(Image.fromarray(sph), (cx - R0, cy - R0))
    d = ImageDraw.Draw(act)
    # cracks grow from the impact point once the narration says "falls"
    g = ease_out(lin(t, 1.2, 2.4))
    if g > 0:
        for pts in crs:
            n = int(len(pts) * g)
            seg = [p for p in pts[:max(2, n)] if (p[0] - cx) ** 2 + (p[1] - cy) ** 2 < (R0 - 2) ** 2]
            if len(seg) > 1:
                d.line(seg, fill=hexc('#ff5a3a'), width=2); d.line(seg, fill=hexc('#ffd0a0'), width=1)
        act = glow_disc(act, 222, 118, 14 + 10 * g, hexc('#ff6a3a'), 0.7 * g)
        rr2 = random.Random(int(step12(t) * 12))
        d = ImageDraw.Draw(act)
        for i in range(int(18 * g)):
            a = rr2.uniform(0, 6.28); dist = rr2.uniform(10, 60) * g
            d.point((222 + math.cos(a) * dist, 118 + math.sin(a) * dist), fill=hexc('#ffb070'))
    # readout: number counts as it is spoken
    ui = []
    k = lin(t, 1.85, 2.5)
    if k > 0:
        box = Image.new('RGBA', (170, 44), (6, 14, 24, 220)); dd = ImageDraw.Draw(box); dd.rectangle((0, 0, 169, 43), outline=hexc('#3ab0d0'))
        box.alpha_composite(text_img('COLLAPSE IN', (138, 230, 250)), (8, 2))
        n = int(300 * ease_out(k)); box.alpha_composite(text_img(f'{n} YEARS', (255, 110, 80)), (8, 22))
        ui.append((box, 155, 210))
    shake = (1 if 1.2 < t < 1.45 and int(t * 30) % 2 else 0)
    kk = ease_io(lin(t, 0, 3.2))
    cam = (240 + shake, 128 - 6 * kk, 1.0 + 0.1 * kk)
    return dict(layers=[lay(bg, 0.5, cam0), lay(act, 1.0, cam0)], cam=cam, ui=ui, gain=(0.95, 1.0, 1.08), lift=(0, 4, 10), bloom=0.9, scan=True)

# ====================================================================== S4  galaxy goes dark
def galaxy_stars():
    r = random.Random(42); st = []
    for i in range(2600):
        arm = i % 2; tt = r.random() ** 0.8
        th = arm * math.pi + tt * 3.4 * math.pi + r.gauss(0, 0.28)
        rad = 8 + 160 * tt + r.gauss(0, 6)
        x = 320 + rad * math.cos(th); y = 180 + rad * math.sin(th) * 0.55
        b = r.choice(['#ffffff', '#cfe0ff', '#ffe8b0', '#9ab0ff']) if r.random() < 0.6 else '#6a78b0'
        st.append((x, y, rad + r.gauss(0, 8), b))
    for i in range(500):
        rad = abs(r.gauss(0, 14)); a = r.uniform(0, 6.28)
        st.append((320 + rad * math.cos(a), 180 + rad * math.sin(a) * 0.6, rad, '#fff4d0'))
    return st
def s4(t):
    cam0 = (320, 180)
    stars = cache('gal', galaxy_stars)
    bgs = cache('s4bg', lambda: S.stars(640, 360, 300, 77, cols=('#3a3a5a', '#2a2a44', '#4a4a6a')))
    R = 190 * ease_io(lin(t, 0.3, 2.5))
    act = canvas(640, 360)
    core = 1 - clamp(R / 40)
    if core > 0: act = glow_disc(act, 320, 180, 34, hexc('#ffe0a0'), core)
    a = np.array(act)
    for x, y, rr, c in stars:
        dt = (R - rr) / 190 * 2.2
        if dt > 0.45: continue
        col = hexc(c)
        if dt > 0: col = tuple(int(v * f) for v, f in zip(hexc('#ff6a4a'), (1, 1, 1))) if dt < 0.15 else (hexc('#5a1a2a') if dt < 0.3 else hexc('#24101a'))
        xi, yi = int(x), int(y)
        if 0 <= xi < 640 and 0 <= yi < 360: a[yi, xi, :3] = col; a[yi, xi, 3] = 255
    act = Image.fromarray(a)
    # darkness front: a dithered smoky ring riding the wave
    if R > 4:
        yy, xx = np.mgrid[0:360, 0:640].astype(np.float32)
        dd = np.sqrt((xx - 320) ** 2 + ((yy - 180) / 0.55) ** 2)
        cov = np.clip(1 - np.abs(dd - R) / 14, 0, 1) * 0.5
        mm = dither_alpha(cov); ring = np.zeros((360, 640, 4), np.uint8); ring[mm] = hexc('#3a1030') + (255,)
        act.alpha_composite(Image.fromarray(ring))
    ui = []
    k = lin(t, 0.15, 1.5)
    if k > 0:
        n = int(30000 * ease_out(k)); n = int(round(n, -2))
        num = text_img(f'{n:,}', (255, 236, 220) if k < 1 else (255, 120, 90), scale=3)
        ui.append((num, 240 - num.width // 2, 188))
        if k >= 0.6:
            sub = fade_img(text_img('YEARS OF DARKNESS', (200, 180, 200)), stepped(lin(k, 0.6, 1.0)))
            if sub: ui.append((sub, 240 - sub.width // 2, 240))
    kk = ease_io(lin(t, 0, 2.8))
    cam = (320, 180 - 18 * kk, 1.45 - 0.4 * kk)
    return dict(layers=[lay(bgs, 0.4, cam0), lay(act, 1.0, cam0)], cam=cam, ui=ui, gain=(1.0, 0.95, 1.05), lift=(2, 0, 6), bloom=0.8)

# ====================================================================== S5  launch into exile
SHIP = {}
def ship_img(angle):
    a = int(angle) % 360
    if a not in SHIP:
        from pbs.library.sprite_stack import render_stack_image
        strip = np.array(Image.open(ASSETS / 'ship_slices.png').convert('RGBA'))
        n = 16; sw = strip.shape[1] // n
        vol = np.stack([strip[:, i * sw:(i + 1) * sw] for i in range(n)])
        SHIP[a] = render_stack_image(vol, a, squash=0.7, spacing=1.0, shadow=False, outline=True)
    return SHIP[a]
def s5(t):
    cam0 = (260, 240)
    def build():
        sky = S.sky(640, 380, TRANTOR_SKY); sky.alpha_composite(S.stars(640, 380, 300, 5, ymax=0.6))
        far, _ = S.towers(800, 380, 41, 330, 40, 120, 8, 22, '#2a2152', '#3c2e6a', ['#6a5aa0', '#b07ab8'], 0.1, spires=0.4)
        far.alpha_composite(S.fog_band(800, 380, 290, 340, '#7a3a72', 0.5))
        mid, _ = S.towers(900, 380, 42, 350, 80, 190, 16, 34, '#19163a', '#2c2660', ['#ffcf6a', '#6ad0ff'], 0.18, spires=0.3)
        pad = canvas(620, 380); d = ImageDraw.Draw(pad)
        d.rectangle((0, 300, 620, 380), fill=hexc('#20263a')); d.rectangle((0, 300, 620, 302), fill=hexc('#5a6a8a'))
        for x in range(0, 620, 24): d.line((x, 303, x - 30, 380), fill=hexc('#2a3248'))
        d.rectangle((150, 296, 370, 300), fill=hexc('#3a4462'))
        return sky, far, mid, pad
    sky, far, mid, pad = cache('s5', build)
    tt = t
    lift = lin(tt, 0.35, 2.3)
    dip = 1 if 0.25 < tt < 0.38 else 0
    sx = 262 + 150 * ease_in(lift) ** 1.1
    sy = 262 + dip - 300 * ease_in(lift) ** 1.25
    ang = 270 + 32 * ease_io(lin(tt, 0.6, 1.8))
    sh = ship_img(ang)
    act = pad.copy()
    # engine light pooling on the pad (bright while low)
    near_pad = clamp(1 - (262 - sy) / 120)
    if near_pad > 0: act = glow_disc(act, sx - 10, 300, 70 * near_pad, hexc('#6ad8ff'), 0.6 * near_pad)
    d = ImageDraw.Draw(act)
    for x in range(160, 370, 20):  # pad lights chase
        on = (int(t * 10) + x // 20) % 5 == 0
        d.point((x, 298), fill=hexc('#ff7a5a' if on else '#5a2a2a'))
    # exhaust particles, each born from the engine position at its spawn time
    r = random.Random(3)
    for i in range(160):
        ts = r.uniform(0, max(0.01, t)); age = t - ts
        if age > 0.7: continue
        l2 = lin(ts, 0.35, 2.3); ex = 262 + 150 * ease_in(l2) ** 1.1 - 30; ey = 262 - 300 * ease_in(l2) ** 1.25 + 10
        vx = r.uniform(-40, -10) - 30 * l2; vy = r.uniform(20, 60)
        px, py = ex + vx * age, min(298, ey + vy * age)
        c = '#ffffff' if age < 0.08 else ('#9af0ff' if age < 0.2 else ('#3a8ad0' if age < 0.4 else '#2a3a6a'))
        if ts < 0.3: continue
        d.point((int(px), int(py)), fill=hexc(c))
    # pad dust thrown sideways at lift-off
    if 0.3 < t < 1.6:
        for i in range(40):
            rr = random.Random(i); dirn = -1 if i % 2 else 1; sp = rr.uniform(30, 90)
            age = t - 0.3; x = 262 + dirn * sp * age; y = 296 - rr.uniform(0, 8) * age
            if age < 1.0: d.point((int(x), int(y)), fill=hexc('#8a90a8' if age < 0.5 else '#5a6078'))
    act.alpha_composite(sh, (int(sx - sh.width / 2), int(sy - sh.height / 2)))
    # camera follows the ship with lag (75% of its climb), so the ship slowly rises out of frame
    shake = 1 if 0.35 < t < 0.75 and int(t * 30) % 2 else 0
    cam = (262 + (sx - 262) * 0.55, 232 + (sy - 262) * 0.72 + shake, 1.12 - 0.12 * ease_io(lin(t, 0, 2.3)))
    return dict(layers=[lay(sky, 0.08, cam0), lay(far, 0.3, cam0), lay(mid, 0.55, cam0), lay(act, 1.0, cam0)], cam=cam, ui=[],
                gain=(1.0, 0.97, 1.06), lift=(4, 0, 10), bloom=0.8)

# ====================================================================== S6  Terminus: the Foundation begins
def s6(t, lt_tag=True):
    cam0 = (330, 150)
    def build():
        sky = S.sky(520, 300, [(0, '#04040a'), (0.7, '#0a0a18'), (1, '#1a1426')])
        yy, xx = np.mgrid[0:300, 0:520].astype(np.float32)
        dist = np.abs((xx - 40) * 0.5 - (yy - 0) * 0.9 + 20) / 60
        cov = np.clip(1 - dist, 0, 1) ** 1.5 * np.clip(1 - xx / 420, 0, 1) * 0.95
        a = np.array(sky); m1 = dither_alpha(cov * 0.6); m2 = dither_alpha(cov * 0.25)
        a[m1, :3] = hexc('#4a3a6a'); a[m2, :3] = hexc('#a890c0')
        sky = Image.fromarray(a); sky.alpha_composite(S.stars(520, 300, 240, 9, ymax=0.85))
        sky = glow_disc(sky, 70, 40, 46, hexc('#c8b0e0'), 0.6)
        mesa = canvas(760, 300); d = ImageDraw.Draw(mesa); r = random.Random(4)
        x = 0
        while x < 760:
            w = r.randrange(40, 110); h = r.randrange(16, 50)
            d.polygon([(x, 232), (x + 8, 232 - h), (x + w - 10, 232 - h), (x + w, 232)], fill=hexc('#2a1e2e'))
            d.line((x + 8, 232 - h, x + w - 10, 232 - h), fill=hexc('#5a4466')); x += w + r.randrange(-10, 30)
        ground = canvas(820, 300)
        g = S.sky(820, 80, [(0, '#3a2a2a'), (0.3, '#5a3e34'), (1, '#2a1c1c')]); ground.alpha_composite(g, (0, 228))
        d = ImageDraw.Draw(ground); r = random.Random(7)
        for i in range(260):
            x, y = r.randrange(820), r.randrange(232, 300); d.point((x, y), fill=hexc(r.choice(['#7a5a4a', '#2a1a1a', '#6a4a3e'])))
        for i in range(10):
            x, y = r.randrange(820), r.randrange(240, 290); w = r.randrange(4, 12)
            d.ellipse((x, y, x + w, y + w // 2), fill=hexc('#4a3430')); d.line((x + 1, y, x + w - 2, y), fill=hexc('#8a6a58'))
        return sky, mesa, ground
    sky, mesa, ground = cache('s6', build)
    act = ground.copy()
    lit = stepped(lin(t, 1.75, 1.95))
    dm = S.dome(lit=lit)
    if lit > 0:
        act = glow_disc(act, 517, 200, 40 * lit, hexc('#ffc860'), 0.7 * lit)
        act.alpha_composite(S.light_beam(820, 300, 517, 3, 517, 10, '#ffe0a0', 0.5 * lit, y0=0, y1=194))
    act.alpha_composite(dm, (470, 232 - dm.height + 4))
    # two settlers carry crates in, set them down (walk -> slow -> set down -> stand)
    for name, x0, x1, tstop, delay in (('settler1', 300, 400, 1.35, 0.0), ('settler2', 250, 352, 1.55, 0.12)):
        te = step12(max(0, t - delay))
        stop = tstop - delay
        if te < stop:
            u = te / stop; xpos = x0 + (x1 - x0) * (u if u < 0.8 else 0.8 + 0.2 * ease_out((u - 0.8) / 0.2))
            pose = walk_pose((te * 1.5) % 1.0, carry=True)
            put_char(act, side_char(name, pose, s=1.0, carry=True), xpos, 262)
        else:
            k = lin(te, stop, stop + 0.25)
            put_char(act, side_char(name, idle_pose(te), s=1.0), x1, 262)
            cr = S.crate(); fall = ease_in(k)
            act.alpha_composite(cr, (int(x1 + 6), int(262 - 18 - cr.height + 6 + 16 * fall)))
            if 0.9 < k < 1 or (0 < te - stop - 0.25 < 0.3):
                dd = ImageDraw.Draw(act); age = te - stop - 0.25
                for i in range(8):
                    rr = random.Random(i + x1); dx = rr.uniform(-1, 1) * 30 * max(0, age)
                    dd.point((int(x1 + 15 + dx), int(262 - rr.uniform(0, 4))), fill=hexc('#8a6a58'))
    ui = []
    if lt_tag:
        a = stepped(lin(t, 0.15, 0.45))
        if a > 0: ui.append((fade_img(tag('TERMINUS', "GALAXY'S EDGE"), a), 10, 10))
    k = lin(t, 1.45, 2.2)
    box = Image.new('RGBA', (124, 40), (14, 10, 18, 220)); dd = ImageDraw.Draw(box); dd.rectangle((0, 0, 123, 39), outline=hexc('#d8a640'))
    box.alpha_composite(text_img('DARK AGE', (200, 190, 170)), (6, 2))
    n = int(round(30000 - 29000 * ease_io(k), -2)); col = (255, 120, 90) if k < 1 else (255, 210, 110)
    box.alpha_composite(text_img(f'{n:,} YRS', col), (6, 20))
    ui.append((box, 346, 10))
    kk = ease_io(lin(t, 0, 2.55))
    cam = (300 + 70 * kk, 170, 1.3)                 # closer: figures read on a phone
    return dict(layers=[lay(sky, 0.05, cam0), lay(mesa, 0.35, cam0), lay(act, 1.0, cam0)], cam=cam, ui=ui,
                gain=(1.05, 0.96, 0.98), lift=(6, 2, 8), bloom=0.6)

# ====================================================================== S7  THE BOOK: the Commission puts Seldon on trial
def s7(t):
    cam0 = (260, 160)
    def build():
        wall = S.sky(520, 320, [(0, '#24180f'), (0.6, '#3e2a1c'), (1, '#2a1c12')]); d = ImageDraw.Draw(wall)
        for x0 in (90, 230, 370):
            d.rectangle((x0, 30, x0 + 60, 140), fill=hexc('#e8d0a0')); d.rectangle((x0, 30, x0 + 60, 140), outline=hexc('#5a3e24'))
            d.line((x0 + 30, 30, x0 + 30, 140), fill=hexc('#5a3e24')); d.line((x0, 70, x0 + 60, 70), fill=hexc('#5a3e24'))
            d.pieslice((x0, 10, x0 + 60, 50), 180, 360, fill=hexc('#e8d0a0'), outline=hexc('#5a3e24'))
        for y in range(150, 230, 10):
            for x in range((y // 10 % 2) * 12, 520, 24): d.rectangle((x, y, x + 22, y + 8), outline=hexc('#4a3424'))
        floor = S.sky(520, 90, [(0, '#5a3e28'), (1, '#24160c')]); wall.alpha_composite(floor, (0, 230))
        wall = texture(wall, (0, 0, 520, 150), 'plaster', 0.05, 4); wall = texture(wall, (0, 230, 520, 320), 'wood', 0.05, 5)
        beams = canvas(520, 320)
        for x0 in (90, 230, 370):
            beams.alpha_composite(S.light_beam(520, 320, x0 + 30, 50, x0 + 110, 90, '#ffe6b0', 0.38, y0=40, y1=300))
        return wall, beams, S.bench(300)
    wall, beams, bench = cache('s7', build)
    act = canvas(520, 320)
    act.alpha_composite(S.particles_dust(520, 320, t, 3, 60, (100, 40, 480, 300), '#fff0c8', drift=(2, 3)))
    tt = step12(t)
    # three commissioners behind the bench; the centre one points as the verdict lands
    for name, x, blinkt in (('off1', 190, 0.9), ('off2', 270, 2.6), ('off3', 350, 1.7)):
        pt = None
        if name == 'off2':
            g = anticip(lin(tt, 1.75, 2.35), 0.1)
            if g != 0: pt = 180 - (180 - 62) * clamp(g, -0.2, 1.2)
        im = front_char(name, breath=math.sin(tt * 2.1 + x) * 1.0, blink=abs(tt - blinkt) < 0.06, point=pt if pt is not None and pt < 175 else None)
        put_char(act, im, x, 192)
    act.alpha_composite(bench, (110, 168))
    # Seldon answers the verdict: hand to his chest as the centre commissioner points (spring timing, shared rig)
    sel = side_char('seldon', gesture_pose('hand_on_chest', lin(tt, 2.2, 2.9), tt, base=idle_pose(tt)), s=1.5, blink=abs(tt - 1.2) < 0.06, light=L('#ffe6b0', 'right', 0.25))
    fg = canvas(620, 320); put_char(fg, sel, 190, 318)
    kk = ease_io(lin(t, 0, 3.6))
    cam = (260 + 10 * kk, 176 - 10 * kk, 1.0 + 0.08 * kk) if 'framing' not in TRY else (232 + 10 * kk, 196 - 6 * kk, 1.4 + 0.08 * kk)
    ui = [(badge('THE BOOK', '#8a5a2a'), 384, 10)]
    wipe = lin(t, 0, 0.25)
    return dict(layers=[lay(wall, 0.75, cam0), lay(beams, 0.85, cam0), lay(act, 1.0, cam0), lay(fg, 1.3, cam0)], cam=cam, ui=ui,
                gain=(1.08, 0.98, 0.84), lift=(10, 6, 0), bloom=0.55, wipe=('page', wipe))

# ====================================================================== throne room set (S8, S12)
def throne_set():
    wall = S.sky(600, 360, [(0, '#060814'), (0.6, '#0e1430'), (1, '#141c3e')]); d = ImageDraw.Draw(wall)
    win = S.sky(140, 170, [(0, '#05060e'), (1, '#1a1e46')]); win.alpha_composite(S.stars(140, 170, 80, 3))
    win = glow_disc(win, 70, 120, 30, hexc('#6a5ab0'), 0.6)
    wall.alpha_composite(win, (230, 20))
    d.rectangle((228, 88, 371, 192), outline=hexc('#d8a640')); d.pieslice((228, 18, 371, 160), 180, 360, outline=hexc('#d8a640'))
    for x in range(0, 600, 40): d.line((x, 196, x, 210), fill=hexc('#2a3460'))
    d.rectangle((0, 192, 600, 196), fill=hexc('#d8a640'))
    floor = S.sky(600, 160, [(0, '#1a2244'), (1, '#0a0e1e')]); fl = ImageDraw.Draw(floor)
    for i in range(14):
        y = int(160 * (i / 13) ** 1.7); fl.line((0, y, 600, y), fill=hexc('#24305a'))
    for i in range(-10, 11): fl.line((300 + i * 14, 0, 300 + i * 70, 160), fill=hexc('#24305a'))
    fl.polygon([(286, 0), (314, 0), (380, 160), (220, 160)], fill=hexc('#6e2727'))   # v3: crimson carpet so the purple emperor stands out; fl.line((286, 0, 220, 160), fill=hexc('#d8a640')); fl.line((314, 0, 380, 160), fill=hexc('#d8a640'))
    wall.alpha_composite(floor, (0, 200))
    wall = texture(wall, (0, 0, 600, 192), 'stone', 0.12 if 'throne' in TRY else 0.05, 6); d = ImageDraw.Draw(wall)
    if 'throne' in TRY:
        for bx in (150, 410):                    # imperial banners
            d.rectangle((bx, 30, bx + 40, 150), fill=hexc('#5a2f7a')); d.rectangle((bx + 30, 30, bx + 40, 150), fill=hexc('#341650'))
            d.polygon([(bx, 150), (bx + 40, 150), (bx + 20, 166)], fill=hexc('#5a2f7a')); d.line((bx - 4, 30, bx + 44, 30), fill=hexc('#d8a640'), width=2)
            d.ellipse((bx + 10, 70, bx + 30, 90), outline=hexc('#d8a640'), width=2); d.line((bx + 20, 74, bx + 20, 86), fill=hexc('#d8a640'))
        for fx in (205, 395):                    # braziers either side of the carpet, with their glow
            wall = glow_disc(wall, fx, 168, 46, hexc('#ff9a3a'), 0.55); d = ImageDraw.Draw(wall)
            d.rectangle((fx - 4, 172, fx + 4, 196), fill=hexc('#2c3654')); d.polygon([(fx - 12, 164), (fx + 12, 164), (fx + 7, 174), (fx - 7, 174)], fill=hexc('#d8a640'))
            d.polygon([(fx - 6, 164), (fx, 148), (fx + 6, 164)], fill=hexc('#ffd27a')); d.polygon([(fx - 3, 164), (fx, 154), (fx + 3, 164)], fill=hexc('#fff2b0'))
    for k in range(4):  # steps up to the throne
        y = 196 - k * 5; d.rectangle((250 + k * 8, y, 350 - k * 8, y + 5), fill=hexc('#2c3654')); d.line((250 + k * 8, y, 350 - k * 8, y), fill=hexc('#6a78a8'))
    mid = canvas(700, 360)
    for x in (120, 200, 470, 550):
        p = S.pillar(190); mid.alpha_composite(p, (x, 20))
    near = canvas(860, 360)
    for x in (40, 790):
        p = S.pillar(330, '#1c2648'); near.alpha_composite(p.resize((p.width * 2, p.height), Image.NEAREST), (x - 26, 20))
    beam = S.light_beam(600, 360, 300, 120, 300, 200, '#b8a8ff', 0.35, y0=40, y1=360)
    return wall, mid, near, beam

def s8(t):
    cam0 = (300, 180)
    wall, mid, near, beam = cache('throne', throne_set)
    thr = cache('thr', S.throne)
    act = canvas(600, 360)
    act.alpha_composite(beam)
    act.alpha_composite(thr, (300 - thr.width // 2, 192 - thr.height + 4))
    tt = step12(t)
    ph = (tt * 1.4) % 1.0
    k = lin(t, 0.15, 2.15)
    y = 206 + 74 * (k if k < 0.85 else 0.85 + 0.15 * ease_out((k - 0.85) / 0.15))
    sc = 1.3 if 'emperors' in TRY else None
    if k <= 0 or k >= 1: im = front_char('day', breath=math.sin(tt * 2) * 1.0, cape_dx=0, scale=sc)
    else: im = front_walk('day', ph, cape_dx=2.5 * math.sin(2 * math.pi * ph - 0.9), scale=sc)
    if 'emperors' in TRY:
        from pbs.library.doll_compat import lit
        im = (lit(im[0], ('#d8c8ff', 'top', 0.3)), im[1])
    put_char(act, im, 300, y)
    act.alpha_composite(S.particles_dust(600, 360, t, 5, 50, (200, 40, 400, 340), '#e8d8ff', drift=(1, 4)))
    kk = ease_io(lin(t, 0, 2.15))
    cam = (300, 170 + 40 * kk, 1.0 + 0.12 * kk) if 'framing' not in TRY else (300, 196 + 70 * kk, 1.5 + 0.25 * kk)
    ui = [(badge('THE SHOW', '#2a5ab0'), 390, 10)]
    return dict(layers=[lay(wall, 0.85, cam0), lay(mid, 0.92, cam0), lay(act, 1.0, cam0), lay(near, 1.35, cam0)], cam=cam, ui=ui,
                gain=(0.95, 0.95, 1.1), lift=(2, 2, 14), bloom=0.65, wipe=('bars', lin(t, 0, 0.3)))

# ====================================================================== S9  cloned again and again
def s9(t):
    cam0 = (320, 135)
    def build():
        wall = S.sky(560, 270, [(0, '#040a0c'), (1, '#0a1a1c')]); d = ImageDraw.Draw(wall)
        for y in (30, 46, 230): d.rectangle((0, y, 560, y + 4), fill=hexc('#14262a')); d.line((0, y, 560, y), fill=hexc('#2a4a4e'))
        heads = {}
        for i in range(7):
            sc = 1.5 * 0.82 ** i
            heads[i] = front_char('day', eyes_closed=True, scale=sc, crop_to=0.55)[0]
        return wall, heads
    wall, heads = cache('s9', build)
    act = canvas(720, 270)
    tubes = []
    x = 40
    for i in range(7):
        sc = 0.82 ** i; h = int(220 * sc); w = int(80 * sc)
        tubes.append((x, h, w, i)); x += int(w * 1.25 + 6)
    for x, h, w, i in reversed(tubes):
        tb = S.tube(h, w, inner=heads[i].crop((0, 0, heads[i].width, int(heads[i].height * 0.6))), t=t, seed=i)
        y = 130 - h // 2
        act = glow_disc(act, x + w // 2, 130, w * 0.9, hexc('#2ad090'), 0.35)
        act.alpha_composite(tb, (x, y))
        d = ImageDraw.Draw(act)
        on = (int(t * 8) - i) % 7 == 0 or t * 8 > i + 2  # the wake-up light travels down the row
        d.rectangle((x + w // 2 - 2, y + h + 6, x + w // 2 + 2, y + h + 8), fill=hexc('#7affc0' if on else '#1a4a3a'))
    kk = ease_io(lin(t, 0, 2.15))
    cam = (230 + 95 * kk, 135, 1.05)
    return dict(layers=[lay(wall, 0.6, cam0), lay(act, 1.0, (360, 135))], cam=cam, ui=[], gain=(0.88, 1.05, 1.0), lift=(0, 8, 6), bloom=0.85)

# ====================================================================== S10 Dawn. Day. Dusk.
def s10(t, cues):
    cam0 = (240, 135)
    def build():
        bg = S.sky(480, 270, [(0, '#05040c'), (1, '#120e22')]); d = ImageDraw.Draw(bg)
        d.ellipse((60, 214, 420, 250), fill=hexc('#0e0c1a'))
        return bg
    bg = cache('s10', build)
    act = canvas(480, 270); tt = step12(t)
    lab = []
    for idx, (name, x, label) in enumerate((('dawn', 150, 'DAWN'), ('day', 240, 'DAY'), ('dusk', 330, 'DUSK'))):
        c = cues[idx]
        k = stepped(lin(t, c, c + 0.12))
        if k > 0:
            act.alpha_composite(S.light_beam(480, 270, x, 10, x, 60, '#ffe6a8', 0.42 * k, y0=0, y1=228))
            d = ImageDraw.Draw(act); d.ellipse((x - 30, 220, x + 30, 232), fill=hexc('#3a3020'))
        im = front_char(name, breath=math.sin(tt * 2 + idx) * 1.0, blink=abs(tt - (c + 0.9)) < 0.06)
        put_char(act, im, x, 226, darken=None if k >= 1 else (0.25 + 0.75 * k, (10, 8, 30)))
        if k >= 1: lab.append((text_img(label, (255, 230, 170)), x - text_img(label, (0, 0, 0)).width // 2, 236))
    for im_, x_, y_ in lab: act.alpha_composite(im_, (int(x_), int(y_)))
    kk = ease_io(lin(t, 0, 2.0))
    return dict(layers=[lay(bg, 0.8, cam0), lay(act, 1.0, cam0)], cam=(240, 186, 1.5 + 0.06 * kk), ui=[],
                gain=(1.0, 0.96, 1.0), lift=(4, 2, 8), bloom=0.7)

# ====================================================================== S11 the same face, ruling forever
def s11(t):
    cam0 = (240, 135)
    def build():
        bg = S.sky(560, 320, [(0, '#0a0818'), (1, '#1a1030')])
        r = random.Random(2)
        for i in range(14):
            bg = glow_disc(bg, r.randrange(560), r.randrange(320), r.randrange(14, 34), hexc(r.choice(['#5a3a8a', '#8a6a30', '#3a4a8a'])), 0.5)
        return bg
    bg = cache('s11', build)
    tt = step12(t)
    im, (ax, ay) = front_char('day', scale=3.6, breath=math.sin(tt * 2) * 1.0, blink=0.55 < tt < 0.66)
    a = np.array(im); m = a[..., 3] > 0
    # cool rim light on the right edge of the silhouette (back light from the window)
    right = m & ~np.roll(m, -2, axis=1)
    a[right & (np.arange(a.shape[0])[:, None] < a.shape[0] * 0.6), :3] = hexc('#9ad8ff')
    im = Image.fromarray(a)
    act = canvas(480, 270)
    bb = im.getbbox(); act.alpha_composite(im, (300 - (bb[0] + bb[2]) // 2, 26 - bb[1]))
    kk = ease_io(lin(t, 0, 1.4))
    return dict(layers=[lay(bg, 0.6, cam0), lay(act, 1.0, cam0)], cam=(268, 94, 1.75 + 0.12 * kk), ui=[],
                gain=(1.02, 0.96, 1.02), lift=(4, 0, 8), bloom=0.6)

# ====================================================================== S12 final two-shot + title
def s12(t, total):
    cam0 = (300, 180)
    wall, mid, near, beam = cache('throne', throne_set)
    thr = cache('thr', S.throne)
    act = canvas(600, 360); act.alpha_composite(beam)
    act.alpha_composite(thr, (300 - thr.width // 2, 192 - thr.height + 4))
    tt = step12(t)
    im, (ax, ay) = front_char('day', breath=math.sin(tt * 2) * 1.0, blink=abs(tt - 1.6) < 0.06)
    act.alpha_composite(im.crop((0, 0, im.width, int(im.height * 0.78))), (300 - ax, 176 - ay + int(im.height * 0.22)))
    fg = canvas(760, 360)
    put_char(fg, side_char('seldon', gesture_pose('reach', lin(tt, 0.6, 1.4), tt, base=idle_pose(tt)), s=1.6, blink=abs(tt - 2.4) < 0.06, light=L('#b8a8ff', 'right', 0.3)), 205, 322)
    kk = ease_io(lin(t, 0, total - 1.4))
    cam = (215 + 85 * kk, 240 - 70 * kk, 1.45 - 0.45 * kk)
    ui = []
    tl = t - (total - 1.55)
    lb = 0
    if tl > 0:
        lb = int(26 * ease_out(lin(tl, 0, 0.4)))
        ttl = text_img('FOUNDATION', (255, 214, 120), scale=3)
        a = stepped(lin(tl, 0.15, 0.5))
        f = fade_img(ttl, a)
        if f: ui.append((f, 240 - ttl.width // 2, 168))
        if tl > 0.45:
            b1 = badge('THE BOOK', '#8a5a2a'); b2 = badge('THE SHOW', '#2a5ab0'); vs = text_img('vs', (230, 230, 240))
            x0 = 240 - (b1.width + b2.width + vs.width + 16) // 2
            ui += [(b1, x0, 218), (vs, x0 + b1.width + 8, 220), (b2, x0 + b1.width + vs.width + 16, 218)]
    end = stepped(lin(t, total - 0.45, total))
    return dict(layers=[lay(wall, 0.85, cam0), lay(mid, 0.92, cam0), lay(act, 1.0, cam0), lay(fg, 1.12, cam0)], cam=cam, ui=ui,
                gain=(0.97, 0.95, 1.08), lift=(2, 2, 12), bloom=0.65, letterbox=lb, fade_out=end)
