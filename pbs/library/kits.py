# Set kits: reusable, show-agnostic places, drawn only in palette colours (rule 6).
# A kit is a function (options) -> Set. A show pack picks a kit and its options (materials, time of day, props),
# so the same kit serves a crime drama, a period piece or a sitcom.
# Every set has layers back to front with a parallax factor (rule 16: what stands on the ground moves with it).
import random
from dataclasses import dataclass, field
import numpy as np
from PIL import Image, ImageDraw
from pbs.engine.pix import dither_gradient, dither_alpha
import math
from pbs.engine import palette as PAL

def col(mat, step):
    r = PAL.MATERIALS[mat]; step = max(-len(r), min(len(r) - 1, step)); return tuple(r[step])

def grad(w, h, stops):
    """Vertical dithered gradient between palette colours: stops = [(pos, mat, step), ...]."""
    a = dither_gradient(w, h, [(p, col(m, s)) for p, m, s in stops])
    return Image.fromarray(np.dstack([a, np.full((h, w), 255, np.uint8)]))

def blank(w, h): return Image.new('RGBA', (w, h), (0, 0, 0, 0))

@dataclass
class Set:
    layers: list                 # [(RGBA image, parallax)] back to front; parallax 1.0 = the ground the cast stands on
    ground: int                  # y of the floor line in the action layer
    cam0: tuple = (240, 135)     # world point the camera centres on at rest
    lights: list = field(default_factory=list)   # [(x, y, radius, material)] glows the compositor may add

SKIES = {   # time of day -> sky gradient (palette materials only)
    'day':   [(0, 'sky_day', 0), (0.7, 'sky_day', 1), (1, 'sky_day', 2)],
    'dusk':  [(0, 'night_sky', 4), (0.5, 'neon_pink', 0), (0.85, 'fire', 2), (1, 'fire', 4)],
    'night': [(0, 'night_sky', 0), (0.7, 'night_sky', 2), (1, 'night_sky', 4)],
    'dawn':  [(0, 'night_sky', 4), (0.6, 'robe_purple', 3), (1, 'sand', 4)],
}

def _buildings(w, h, base_y, seed, mats, lit, min_h=40, max_h=110, gap=(2, 10)):
    im = blank(w, h); d = ImageDraw.Draw(im); r = random.Random(seed); x = -10
    while x < w:
        bw = r.randrange(36, 80); bh = r.randrange(min_h, max_h); m = r.choice(mats)
        d.rectangle((x, base_y - bh, x + bw, base_y), fill=col(m, 2)); d.line((x, base_y - bh, x + bw, base_y - bh), fill=col(m, 4))
        d.line((x + bw, base_y - bh, x + bw, base_y), fill=col(m, 1))
        for wy in range(base_y - bh + 6, base_y - 10, 10):          # windows
            for wx in range(x + 5, x + bw - 6, 9):
                on = r.random() < lit
                d.rectangle((wx, wy, wx + 4, wy + 5), fill=col('fire', 5) if on else col(m, 1))
        x += bw + r.randrange(*gap)
    return im

# ------------------------------------------------------------------ kits
def street(time='day', seed=3, facade=('brick', 'concrete', 'car_cream'), signs=('neon_pink', 'screen'), lamps=True, width=760):
    """Small-town main street: sky, far buildings, storefronts, sidewalk, road."""
    H = 300; night = time in ('night', 'dusk')
    sky = grad(600, H, SKIES[time])
    far = _buildings(700, H, 170, seed, ['concrete', 'stone'], 0.35 if night else 0.0, 30, 70)
    near = blank(width, H); d = ImageDraw.Draw(near); r = random.Random(seed + 1); x = -20
    while x < width:
        bw = r.randrange(90, 150); bh = r.randrange(90, 130); m = r.choice(facade)
        d.rectangle((x, 228 - bh, x + bw, 228), fill=col(m, 2))
        d.rectangle((x, 228 - bh, x + bw, 228 - bh + 4), fill=col(m, 4))                 # cornice
        d.rectangle((x + 8, 228 - 52, x + bw - 8, 228 - 6), fill=col('glass', 1 if not night else 2))   # shop window
        d.line((x + 8, 228 - 52, x + bw - 8, 228 - 52), fill=col('glass', 4))
        sm = r.choice(signs); d.rectangle((x + 14, 228 - 66, x + bw - 14, 228 - 56), fill=col(sm, 2)); d.line((x + 14, 228 - 66, x + bw - 14, 228 - 66), fill=col(sm, 4))
        for wy in range(228 - bh + 12, 228 - 72, 16):
            for wx in range(x + 12, x + bw - 12, 22): d.rectangle((wx, wy, wx + 10, wy + 9), fill=col('glass', 1))
        x += bw + r.randrange(0, 6)
    ground = blank(width, H); d = ImageDraw.Draw(ground)
    ground.alpha_composite(grad(width, 16, [(0, 'concrete', 3), (1, 'concrete', 2)]), (0, 228))      # sidewalk
    d.line((0, 228, width, 228), fill=col('concrete', 5))
    ground.alpha_composite(grad(width, H - 244, [(0, 'asphalt', 3), (1, 'asphalt', 1)]), (0, 244))  # road
    d.line((0, 244, width, 244), fill=col('concrete', 1))
    for xx in range(10, width, 60): d.rectangle((xx, 272, xx + 28, 274), fill=col('field_dry', 3))  # lane marks
    lights = []
    if lamps:
        for xx in range(60, width, 220):
            d.rectangle((xx, 150, xx + 2, 236), fill=col('chrome', 1)); d.rectangle((xx - 6, 148, xx + 6, 151), fill=col('chrome', 3))
            d.rectangle((xx - 4, 151, xx + 4, 153), fill=col('fire', 6 if night else 4))
            if night: lights.append((xx, 152, 40, 'fire'))
    return Set([(sky, 0.05), (far, 0.3), (near, 0.7), (ground, 1.0)], ground=236, cam0=(width // 2, 150), lights=lights)

def diner(time='day', seed=5, wall='car_cream', trim='car_red', counter=None, floor=('plastic_white', 'asphalt'), width=640):
    """Roadside diner interior: window to the outside, counter, stools, booths."""
    H = 300
    outside = grad(600, H, SKIES[time])
    back = blank(width, H); d = ImageDraw.Draw(back)
    d.rectangle((0, 0, width, 236), fill=col(wall, 2)); d.rectangle((0, 150, width, 156), fill=col(trim, 2))
    for wx in range(30, width - 80, 150):                       # windows show the sky behind (cut-outs)
        d.rectangle((wx, 50, wx + 100, 140), fill=(0, 0, 0, 0)); d.rectangle((wx - 3, 47, wx + 103, 50), fill=col('chrome', 3))
        d.rectangle((wx - 3, 140, wx + 103, 143), fill=col('chrome', 3)); d.line((wx + 50, 50, wx + 50, 140), fill=col('chrome', 2))
    for px in range(60, width, 120):                            # pendant lamps
        d.line((px, 0, px, 30), fill=col('chrome', 1)); d.pieslice((px - 9, 26, px + 9, 42), 180, 360, fill=col(trim, 3))
    act = blank(width, H); d = ImageDraw.Draw(act)
    tiles = np.indices((H - 236, width)).sum(0) // 8 % 2                       # checker floor
    fl = np.where(tiles[..., None] == 0, col(floor[0], 2), col(floor[1], 3)).astype(np.uint8)
    act.paste(Image.fromarray(np.dstack([fl, np.full(tiles.shape, 255, np.uint8)])), (0, 236))
    cm = counter or trim
    d.rectangle((0, 196, width, 236), fill=col(cm, 2)); d.rectangle((0, 192, width, 197), fill=col('chrome', 4))   # counter
    for sx in range(30, width, 60):                                            # stools
        d.rectangle((sx - 1, 236, sx + 1, 252), fill=col('chrome', 2)); d.ellipse((sx - 8, 230, sx + 8, 238), fill=col(trim, 3))
    lights = [(px, 40, 30, 'fire') for px in range(60, width, 120)]
    return Set([(outside, 0.1), (back, 0.85), (act, 1.0)], ground=262, cam0=(width // 2, 150), lights=lights)

def office(time='day', seed=7, wall='concrete', wall_step=3, floor='tee_green', desk='wood', blinds=True, width=640):
    """Police station / office interior: blinds, desks, filing cabinets, notice board."""
    H = 300
    outside = grad(600, H, SKIES[time])
    back = blank(width, H); d = ImageDraw.Draw(back)
    d.rectangle((0, 0, width, 240), fill=col(wall, wall_step)); d.rectangle((0, 200, width, 240), fill=col(wall, wall_step - 1))
    for wx in range(40, width - 120, 200):
        d.rectangle((wx, 40, wx + 120, 140), fill=(0, 0, 0, 0))
        if blinds:
            for by in range(40, 140, 5): d.rectangle((wx, by, wx + 120, by + 2), fill=col('plastic_white', 1))
        d.rectangle((wx - 3, 37, wx + 123, 40), fill=col(wall, 5)); d.rectangle((wx - 3, 140, wx + 123, 143), fill=col(wall, 5))
    d.rectangle((width - 110, 60, width - 40, 120), fill=col('wood', 3))                  # notice board
    r = random.Random(seed)
    for i in range(7):
        x, y = r.randrange(width - 106, width - 54), r.randrange(64, 108); d.rectangle((x, y, x + 12, y + 9), fill=col('plastic_white', 3))
    act = blank(width, H); d = ImageDraw.Draw(act)
    act.paste(grad(width, H - 240, [(0, floor, 1), (1, floor, 0)]), (0, 240))   # floor
    for dx in range(120, width, 260):                                               # desks
        d.rectangle((dx, 214, dx + 90, 220), fill=col(desk, 4)); d.rectangle((dx + 4, 220, dx + 8, 250), fill=col(desk, 1))
        d.rectangle((dx + 82, 220, dx + 86, 250), fill=col(desk, 1)); d.rectangle((dx + 20, 204, dx + 40, 214), fill=col('screen', 1))
    d.rectangle((20, 180, 60, 250), fill=col('chrome', 2)); d.line((20, 204, 60, 204), fill=col('chrome', 0)); d.line((20, 228, 60, 228), fill=col('chrome', 0))
    return Set([(outside, 0.1), (back, 0.85), (act, 1.0)], ground=262, cam0=(width // 2, 150))

def country_road(time='day', seed=11, field_mat='field_dry', road='asphalt', road_steps=(3, 1), width=900):
    """Two-lane road through fields: distant trees, telephone poles, a bus stop sign."""
    H = 300
    sky = grad(600, H, SKIES[time])
    trees = blank(800, H); d = ImageDraw.Draw(trees); r = random.Random(seed)
    for x in range(-10, 800, 7):
        h = r.randrange(10, 26); d.ellipse((x, 176 - h, x + 14, 182), fill=col('leaf', 1 if time != 'night' else 0))
    fields = blank(width, H); fields.alpha_composite(grad(width, 60, [(0, field_mat, 3), (1, field_mat, 1)]), (0, 178))
    act = blank(width, H); d = ImageDraw.Draw(act)
    act.alpha_composite(grad(width, H - 236, [(0, road, road_steps[0]), (1, road, road_steps[1])]), (0, 236))
    d.line((0, 236, width, 236), fill=col('concrete', 3))
    for xx in range(0, width, 54): d.rectangle((xx, 266, xx + 26, 267), fill=col('field_dry', 4))
    for xx in range(40, width, 180):                                            # telephone poles and wire
        d.rectangle((xx, 120, xx + 3, 236), fill=col('wood', 2)); d.rectangle((xx - 10, 126, xx + 13, 128), fill=col('wood', 2))
    for xx in range(40, width - 180, 180):
        d.line((xx - 8, 128, xx + 180 - 8, 128), fill=col('asphalt', 0))
    d.rectangle((300, 196, 302, 236), fill=col('chrome', 2)); d.rectangle((292, 186, 310, 198), fill=col('car_red', 2))   # bus stop sign
    return Set([(sky, 0.05), (trees, 0.25), (fields, 0.5), (act, 1.0)], ground=250, cam0=(width // 2, 150))

def backdrop(material='night_sky', steps=(0, 3), width=520):
    """Plain dithered backdrop for title cards and comparisons."""
    return Set([(grad(width, 300, [(0, material, steps[0]), (1, material, steps[1])]), 0.0)], ground=250, cam0=(width // 2, 150))

def _dunes(w, h, base_y, amp, seed, mat, steps=(2, 4), wl=(180, 320)):
    """A ridge of smooth dunes: the face turned to the light one step brighter, a crest line on top."""
    im = blank(w, h); d = ImageDraw.Draw(im); r = random.Random(seed)
    xs = np.arange(w, dtype=float); L1, L2 = r.uniform(*wl), r.uniform(*wl) * 0.45; p1, p2 = r.random() * 6, r.random() * 6
    y = base_y - amp * (0.65 * (0.5 + 0.5 * np.sin(xs / L1 * 2 * np.pi + p1)) + 0.35 * (0.5 + 0.5 * np.sin(xs / L2 * 2 * np.pi + p2)))
    yi = np.round(y).astype(int); slope = np.gradient(y)
    n = len(PAL.MATERIALS[mat])
    for x in range(w):
        lit = slope[x] > 0.02                        # light from the right: faces sloping down to the right are lit
        d.line((x, yi[x], x, h), fill=col(mat, steps[1] if lit else steps[0]))
        d.point((x, yi[x]), fill=col(mat, min(steps[1] + 1, n - 1)))
    return im

DESERT_SKIES = {'day': [(0, 'sky_day', 1), (0.55, 'sky_day', 2), (1, 'sand_dune', 5)],
                'dusk': SKIES['dusk'], 'night': SKIES['night'], 'dawn': SKIES['dawn']}

def glow(w, h, cx, cy, rx, ry, mat, step=-1, strength=0.6):
    """Dithered pool of light (palette colour, ordered dither so it stays pixel art)."""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    cov = np.clip(1 - np.sqrt(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2), 0, 1) ** 1.4 * strength
    m = dither_alpha(cov); a = np.zeros((h, w, 4), np.uint8); a[m, :3] = col(mat, step); a[m, 3] = 255
    return Image.fromarray(a)

def beam(w, h, x_top, w_top, x_bot, w_bot, mat, step=-1, strength=0.35, y0=0, y1=None):
    """Shaft of light from a window, narrowing or widening toward the floor (as in the v3 council and throne sets)."""
    y1 = y1 or h; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    f = np.clip((yy - y0) / max(1, y1 - y0), 0, 1); cx = x_top + (x_bot - x_top) * f; hw = (w_top + (w_bot - w_top) * f) / 2
    cov = np.clip(1 - np.abs(xx - cx) / np.maximum(hw, 1), 0, 1) ** 0.8 * strength * (1 - f * 0.4); cov[(yy < y0) | (yy > y1)] = 0
    m = dither_alpha(cov); a = np.zeros((h, w, 4), np.uint8); a[m, :3] = col(mat, step); a[m, 3] = 255
    return Image.fromarray(a)

def haze(w, h, y0, y1, mat, step, maxa=0.5):
    yy = np.arange(h, dtype=np.float32)[:, None].repeat(w, 1)
    cov = np.clip(1 - np.abs((yy - (y0 + y1) / 2) / max(1, (y1 - y0) / 2)), 0, 1) * maxa
    m = dither_alpha(cov); a = np.zeros((h, w, 4), np.uint8); a[m, :3] = col(mat, step); a[m, 3] = 255
    return Image.fromarray(a)

def _rock(d, x, y, w, h, mat, r):
    """A weathered boulder: dark base, lit top-right face, a crack."""
    pts = [(x, y), (x + w * 0.15, y - h * 0.8), (x + w * 0.5, y - h), (x + w * 0.85, y - h * 0.7), (x + w, y)]
    d.polygon(pts, fill=col(mat, 1)); d.polygon([(x + w * 0.5, y - h), (x + w * 0.85, y - h * 0.7), (x + w, y), (x + w * 0.55, y)], fill=col(mat, 2))
    d.line((x + w * 0.15, y - h * 0.8, x + w * 0.5, y - h), fill=col(mat, 3)); d.line((x + w * 0.5, y - h, x + w * 0.85, y - h * 0.7), fill=col(mat, 4))
    d.line((x + w * 0.4, y - h * 0.6, x + w * 0.46, y - h * 0.2), fill=col(mat, 0))
    d.line((x - 2, y, x + w + 6, y), fill=col(mat, 0))                                   # contact shadow

def _dunes(w, h, base_y, amp, seed, mat, steps=(2, 4), wl=(180, 320), streaks=0):
    """A ridge of smooth dunes: the face turned to the light brighter, a crest line, wind ripples on the lit faces."""
    im = blank(w, h); d = ImageDraw.Draw(im); r = random.Random(seed)
    xs = np.arange(w, dtype=float); L1, L2 = r.uniform(*wl), r.uniform(*wl) * 0.45; p1, p2 = r.random() * 6, r.random() * 6
    y = base_y - amp * (0.65 * (0.5 + 0.5 * np.sin(xs / L1 * 2 * np.pi + p1)) + 0.35 * (0.5 + 0.5 * np.sin(xs / L2 * 2 * np.pi + p2)))
    yi = np.round(y).astype(int); slope = np.gradient(y)
    n = len(PAL.MATERIALS[mat])
    for x in range(w):
        lit = slope[x] > 0.02
        d.line((x, yi[x], x, h), fill=col(mat, steps[1] if lit else steps[0]))
        d.point((x, yi[x]), fill=col(mat, min(steps[1] + 1, n - 1)))
    for _ in range(streaks):                                                               # wind ripples
        x = r.randrange(w - 30); yy = yi[x] + r.randrange(6, 40); ln = r.randrange(8, 26)
        if yy < h: d.line((x, yy, x + ln, yy + r.choice((-1, 0, 1))), fill=col(mat, max(0, steps[0] - 1)) if r.random() < 0.5 else col(mat, min(n - 1, steps[1] + 1)))
    return im

DESERT_SKIES = {'day': [(0, 'sky_day', 1), (0.55, 'sky_day', 2), (1, 'sand_dune', 5)],
                'dusk': SKIES['dusk'], 'night': SKIES['night'], 'dawn': SKIES['dawn']}

def desert(time='day', seed=17, sand='sand', rock='stone', width=900, rocks=True, sun=True):
    """Open desert in depth: sky with sun and halo, hazy far mesas, three dune ridges with wind ripples,
    boulders on the ground the cast stands on, and a dark dune lip in the foreground (parallax over 1)."""
    H = 300; night = time == 'night'
    sky = grad(600, H, DESERT_SKIES.get(time, SKIES[time]))
    if sun:
        sx, sy = (420, 70) if time == 'day' else (300, 150)
        sky.alpha_composite(glow(600, H, sx, sy, 90, 70, 'fire' if time != 'day' else 'shirt_white', -1, 0.55))
        ImageDraw.Draw(sky).ellipse((sx - 13, sy - 13, sx + 13, sy + 13), fill=col('shirt_white', -1) if time == 'day' else col('fire', -1))
        if night: ImageDraw.Draw(sky).ellipse((sx - 9, sy - 9, sx + 9, sy + 9), fill=col('metal', -1))
    far = blank(800, H); d = ImageDraw.Draw(far); r = random.Random(seed)
    if rocks:
        x = 0
        while x < 800:
            w = r.randrange(60, 170); hh = r.randrange(16, 46)
            d.polygon([(x, 178), (x + 10, 178 - hh), (x + w - 14, 178 - hh), (x + w, 178)], fill=col(rock, 1))
            d.polygon([(x + w // 2, 178 - hh), (x + w - 14, 178 - hh), (x + w, 178), (x + w // 2 + 6, 178)], fill=col(rock, 2))
            for sy_ in range(178 - hh + 6, 176, 7): d.line((x + 6, sy_, x + w - 6, sy_), fill=col(rock, 0))   # strata
            d.line((x + 10, 178 - hh, x + w - 14, 178 - hh), fill=col(rock, 3)); x += w + r.randrange(20, 90)
    far.alpha_composite(haze(800, H, 150, 196, sand, -1, 0.55))                            # heat haze softens the far edge
    back = _dunes(820, H, 198, 20, seed + 1, sand, (1, 2), streaks=30)
    back.alpha_composite(haze(820, H, 186, 214, sand, -2, 0.35))
    mid = _dunes(860, H, 222, 24, seed + 2, sand, (2, 3), streaks=60)
    act = _dunes(width, H, 246, 5, seed + 3, sand, (3, 4), wl=(400, 700), streaks=90)
    da = ImageDraw.Draw(act); rr = random.Random(seed + 9)
    for x in (rr.randrange(30, 140), rr.randrange(width - 200, width - 60)):              # boulders away from centre stage
        _rock(da, x, 258, rr.randrange(34, 60), rr.randrange(18, 30), rock, rr)
    lip = blank(width + 200, H); dl = ImageDraw.Draw(lip)                                  # foreground dune lip
    xs = np.arange(width + 200)
    for x in xs:
        yb = 292 - 16 * max(0, math.sin(x / 140.0)) - 10 * max(0, math.sin(x / 61.0 + 1))
        if x % 420 < 150 or x % 420 > 360: dl.line((x, int(yb), x, H), fill=col(sand, 1)); dl.point((x, int(yb)), fill=col(sand, 2))
    return Set([(sky, 0.04), (far, 0.2), (back, 0.4), (mid, 0.65), (act, 1.0), (lip, 1.25)], ground=250, cam0=(width // 2, 150))

def cave(time='night', seed=19, rock='stone', lamp='fire', width=640, cloth='robe_red'):
    """Sietch interior: dark sandstone strata, lamp niches throwing warm pools of light, hanging cloth, rugs,
    water jars, and a dark rock arch in the foreground for depth."""
    H = 300
    back = blank(width, H); d = ImageDraw.Draw(back); r = random.Random(seed)
    back.paste(grad(width, 240, [(0, rock, 1), (0.7, rock, 2), (1, rock, 3)]), (0, 0))
    y = 8
    while y < 236:                                   # sandstone strata
        hgt = r.randrange(10, 26); ph = r.random() * 6; tone = r.choice((1, 2, 2, 3))
        for x in range(width):
            top = y + int(3 * np.sin(x / 40 + ph))
            d.line((x, top, x, top + hgt), fill=col(rock, tone)); d.point((x, top), fill=col(rock, tone + 1))
        y += hgt
    for i in range(18):                              # cracks
        x = r.randrange(width); y0 = r.randrange(10, 200)
        d.line((x, y0, x + r.randrange(-6, 7), y0 + r.randrange(14, 40)), fill=col(rock, 0))
    for lx in range(80, width, 160):                 # lamp niches and their light
        back.alpha_composite(glow(width, H, lx, 128, 95, 80, lamp, -2, 0.5))
        d.rounded_rectangle((lx - 10, 116, lx + 10, 142), 5, fill=col(rock, 0)); d.ellipse((lx - 4, 126, lx + 4, 134), fill=col(lamp, -1))
        d.point((lx, 124), fill=col('shirt_white', -1))
    for cx in (150, 470):                            # hanging cloth with folds
        for j in range(5):
            d.line((cx + j * 6, 24, cx + j * 6 + (j % 2), 90 + (j % 2) * 6), fill=col(cloth, 1 + (j % 2)), width=6)
        d.line((cx - 3, 22, cx + 33, 22), fill=col('wood', 2), width=3)
    act = blank(width, H); act.paste(grad(width, H - 240, [(0, rock, 2), (1, rock, 0)]), (0, 240))
    da = ImageDraw.Draw(act)
    for rx in (90, 400):                             # rugs on the floor
        da.polygon([(rx, 268), (rx + 150, 268), (rx + 170, 284), (rx - 20, 284)], fill=col(cloth, 1))
        da.line((rx - 18, 282, rx + 168, 282), fill=col('gold', 2))
    for jx in (40, 580):                             # water jars
        da.ellipse((jx - 10, 224, jx + 10, 252), fill=col('wood', 2)); da.rectangle((jx - 5, 218, jx + 5, 226), fill=col('wood', 1))
        da.arc((jx - 10, 224, jx + 10, 252), 290, 360, fill=col('wood', 4))
    arch = blank(width + 160, H); dr = ImageDraw.Draw(arch)
    dr.polygon([(0, 0), (150, 0), (90, 40), (50, 140), (30, 300), (0, 300)], fill=col('deep_shadow', 0))
    dr.polygon([(width + 160, 0), (width + 10, 0), (width + 60, 50), (width + 110, 300), (width + 160, 300)], fill=col('deep_shadow', 0))
    return Set([(back, 0.85), (act, 1.0), (arch, 1.2)], ground=262, cam0=(width // 2, 150))

def hall(time='day', seed=23, wall='stone', trim='gold', floor='stone', banners=None, width=700, light='shirt_white',
         throne=True, dark=True):
    """Great hall: block-stone wall, tall windows throwing shafts of light to the floor, pillars with lit and shadow
    sides, banners, a dais and throne at the back, and a tiled floor in perspective."""
    H = 300; w0 = 1 if dark else 3
    back = blank(width, H); d = ImageDraw.Draw(back); r = random.Random(seed)
    back.paste(grad(width, 240, [(0, wall, w0 - 1 if dark else w0), (1, wall, w0 + 1)]), (0, 0))
    for yy in range(8, 240, 12):                     # stone blocks
        d.line((0, yy, width, yy), fill=col(wall, max(0, w0 - 1)))
        off = 0 if (yy // 12) % 2 else 14
        for xx in range(off, width, 28): d.line((xx, yy, xx, yy + 12), fill=col(wall, max(0, w0 - 1)))
    wins = list(range(95, width, 210))
    for wx in wins:                                  # tall arched windows
        d.rectangle((wx - 16, 30, wx + 16, 150), fill=col(light, -2)); d.ellipse((wx - 16, 14, wx + 16, 46), fill=col(light, -2))
        d.rectangle((wx - 11, 36, wx + 11, 146), fill=col(light, -1)); d.line((wx, 26, wx, 150), fill=col(wall, 0), width=2)
        d.line((wx - 16, 90, wx + 16, 90), fill=col(wall, 0), width=2)
    for px in range(40, width, 105):                 # pillars
        if any(abs(px + 11 - wx) < 34 for wx in wins): continue
        d.rectangle((px, 20, px + 22, 240), fill=col(wall, w0 + 1)); d.rectangle((px + 14, 20, px + 22, 240), fill=col(wall, w0))
        d.line((px, 20, px, 240), fill=col(wall, w0 + 2))
        d.rectangle((px - 4, 14, px + 26, 22), fill=col(trim, 3)); d.rectangle((px - 4, 232, px + 26, 240), fill=col(trim, 2))
        if banners:
            bx = px + 34
            d.rectangle((bx, 40, bx + 24, 128), fill=col(banners, 2)); d.polygon([(bx, 128), (bx + 24, 128), (bx + 12, 140)], fill=col(banners, 2))
            d.rectangle((bx + 18, 40, bx + 24, 128), fill=col(banners, 1)); d.line((bx - 2, 40, bx + 26, 40), fill=col(trim, 4))
            d.ellipse((bx + 6, 70, bx + 18, 82), fill=col(trim, 3))          # house emblem
    back.alpha_composite(glow(width, H, width // 2, 170, 170, 95, light, -2, 0.55))   # key light on the back wall behind centre stage
    if throne:                                       # dais and throne at the back, off centre so the cast never stands in front of it
        cx = width // 2 + 170
        d.rectangle((cx - 60, 222, cx + 60, 240), fill=col(trim, 1)); d.line((cx - 60, 222, cx + 60, 222), fill=col(trim, 3))
        d.rectangle((cx - 16, 150, cx + 16, 222), fill=col(wall, w0 + 2)); d.rectangle((cx - 20, 190, cx + 20, 222), fill=col(trim, 2))
        d.polygon([(cx - 16, 150), (cx, 136), (cx + 16, 150)], fill=col(trim, 3))
    act = blank(width, H); da = ImageDraw.Draw(act)
    act.paste(grad(width, H - 240, [(0, floor, 2 if dark else 3), (1, floor, 0)]), (0, 240))
    vx = width // 2
    for k in range(-14, 15):                         # floor tiles in perspective
        da.line((vx + k * 12, 240, vx + k * 60, H), fill=col(floor, 0 if dark else 1))
    for yy in (246, 254, 266, 282): da.line((0, yy, width, yy), fill=col(floor, 0 if dark else 1))
    da.line((0, 240, width, 240), fill=col(trim, 3))
    shafts = blank(width, H)
    for wx in wins:                                  # light shafts falling across to the floor
        shafts.alpha_composite(beam(width, H, wx, 28, wx + 60, 96, light, -1, 0.32, y0=30, y1=290))
        act.alpha_composite(glow(width, H, wx + 60, 270, 60, 14, light, -1, 0.5))
    back.alpha_composite(shafts)
    return Set([(back, 0.85), (act, 1.0)], ground=262, cam0=(width // 2, 150))

def bokeh(material='night_sky', steps=(0, 3), lights=('fire', 'gold'), seed=5, width=520):
    """Out-of-focus backdrop for closeups: a dithered gradient with soft discs of light (the v3 closeup look)."""
    im = grad(width, 300, [(0, material, steps[0]), (1, material, steps[1])]); r = random.Random(seed)
    for _ in range(16):
        im.alpha_composite(glow(width, 300, r.randrange(width), r.randrange(300), (rr := r.randrange(14, 36)), rr, r.choice(lights), -1, 0.5))
    return Set([(im, 0.0)], ground=250, cam0=(width // 2, 150))

def texture(img, box, kind='plaster', density=0.06, seed=1):
    """Surface texture for any set layer (shared core, rule 31): speckle one palette step either side of the surface
    colour, plus stone joints, wood grain or panel seams. Works on any RGBA layer and keeps it in the palette."""
    a = np.array(img); x0, y0, x1, y1 = box; r = np.random.default_rng(seed)
    reg = a[y0:y1, x0:x1]; solid = reg[..., 3] > 0
    def shift(px, f):
        c = np.clip(px[..., :3].astype(np.float32) * f, 0, 255).astype(np.uint8)
        return c
    m = (r.random(solid.shape) < density) & solid
    up = m & (r.random(solid.shape) < 0.5); dn = m & ~up
    reg[up, :3] = shift(reg[up], 1.16); reg[dn, :3] = shift(reg[dn], 0.82)
    h, w = solid.shape
    if kind == 'stone':
        for yy in range(0, h, 10):
            row = (yy // 10) % 2
            line = (r.random(w) < 0.9) & solid[yy]
            reg[yy, line, :3] = shift(reg[yy, line], 0.72)
            for xx in range(row * 11, w, 22):
                ys = slice(yy, min(h, yy + 10)); col_ = solid[ys, xx]
                reg[ys, xx][col_, :3] = shift(reg[ys, xx][col_], 0.72)
    elif kind == 'wood':
        for yy in range(0, h, 6):
            ph = r.random() * 6
            for xx in range(w):
                y = yy + int(1.2 * math.sin(xx / 23 + ph))
                if 0 <= y < h and solid[y, xx] and r.random() < 0.8: reg[y, xx, :3] = shift(reg[y, xx], 0.8)
            for xx in range(int(r.random() * 40), w, 48):          # plank ends
                if yy + 6 <= h: reg[yy:yy + 6, xx][solid[yy:yy + 6, xx], :3] = shift(reg[yy:yy + 6, xx][solid[yy:yy + 6, xx]], 0.7)
    elif kind == 'panel':
        for xx in range(0, w, 40):
            reg[:, xx][solid[:, xx], :3] = shift(reg[:, xx][solid[:, xx]], 0.75)
            if xx + 1 < w: reg[:, xx + 1][solid[:, xx + 1], :3] = shift(reg[:, xx + 1][solid[:, xx + 1]], 1.15)
    a[y0:y1, x0:x1] = reg
    return Image.fromarray(PAL.enforce(a))

KITS = {'bokeh': bokeh, 'desert': desert, 'cave': cave, 'hall': hall, 'street': street, 'diner': diner, 'office': office, 'country_road': country_road, 'backdrop': backdrop}

def build(spec):
    """spec: {'kit': name, ...options} from a show pack. Optional 'light_source': {x, y, mat, ...} adds a motivated
    overhead lamp to any kit (see lamp()); it is separate from a kit's own 'lamp' option (the cave's fire bowl)."""
    spec = dict(spec); kit = spec.pop('kit'); lp = spec.pop('light_source', None)
    st = KITS[kit](**spec)
    if lp: lamp(st, **lp)
    return st


def lamp(st, x, y=34, mat='gold', spread=0.45, strength=0.85, levels=3, pool=True, fixture=True, mix=0.42, dim=0.0):
    """A motivated overhead lamp, after the lid-reveal proof (Codex, Dec 17): a visible fixture, a cone of light that
    steps up through `levels` ordered-dither (Bayer 4x4) bands toward the lamp colour, and a pool on the floor.
    Lit pixels are blended toward the lamp and snapped back into the palette, so the set stays pixel art.
    x, y: lamp position in the set's ground-layer coordinates. dim (0..1) darkens what the lamp doesn't reach, in
    ordered-dither steps toward the deepest shadow, so a bright room reads as lit by this one source. Records st.lamp so templates can cast figure
    shadows away from it and light the figure's near side (templates.put)."""
    from pbs.engine.pix import BAYER4
    gi = max(i for i, (_, p) in enumerate(st.layers) if p <= 1.0)
    targets = [i for i in (gi - 1, gi) if i >= 0 and st.layers[i][1] >= 0.7]
    c = np.array(col(mat, -1), np.float32); g = st.ground
    for i in targets:
        img, par = st.layers[i]; a = np.array(img).astype(np.float32); h, w = a.shape[:2]
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        cone = np.clip((18 + (yy - y) * spread - np.abs(xx - x)) / 34, 0, 1) * np.clip((g + 8 - yy) / max(1, g - y), 0, 0.8) * (yy > y)
        if pool: cone = cone + np.exp(-((xx - x) / (0.6 * max(20, g - y))) ** 2 - ((yy - g - 2) / 10) ** 2) * 0.9
        cone = cone * strength
        th = np.tile(BAYER4, (h // 4 + 1, w // 4 + 1))[:h, :w]
        op = a[..., 3] > 0
        if dim > 0:
            far = np.clip(1 - cone * 1.6, 0, 1) * dim
            sh = np.array(col('deep_shadow', 0), np.float32)
            for k in range(2):
                m = op & (far * 2 > th + k)
                a[m, :3] = a[m, :3] * 0.62 + sh * 0.38
        for k in range(levels):
            m = op & (cone * levels > th + k)
            a[m, :3] = a[m, :3] * (1 - mix) + c * mix
        out = Image.fromarray(PAL.enforce(np.clip(a, 0, 255).astype(np.uint8)))
        st.layers[i] = (out, par)
    if fixture:
        img, par = st.layers[gi]; d = ImageDraw.Draw(img)
        dark, mid = col('metal', 0), col('metal', 2)
        d.line((x, 0, x, y - 6), fill=dark, width=1)
        d.polygon([(x - 9, y - 1), (x + 9, y - 1), (x + 5, y - 7), (x - 5, y - 7)], fill=mid)
        d.line((x - 8, y, x + 8, y), fill=tuple(int(v) for v in c), width=2)
    st.lamp = dict(x=x, y=y, mat=mat)
    return st


def ceremonial_props(wall, banner_x, brazier_x):
    """Decorate an interior with banners and lit braziers at authored positions."""
    from pbs.engine.pix import hexc, glow_disc
    d = ImageDraw.Draw(wall)
    for bx in banner_x:                    # imperial banners
        d.rectangle((bx, 30, bx + 40, 150), fill=hexc('#5a2f7a')); d.rectangle((bx + 30, 30, bx + 40, 150), fill=hexc('#341650'))
        d.polygon([(bx, 150), (bx + 40, 150), (bx + 20, 166)], fill=hexc('#5a2f7a')); d.line((bx - 4, 30, bx + 44, 30), fill=hexc('#d8a640'), width=2)
        d.ellipse((bx + 10, 70, bx + 30, 90), outline=hexc('#d8a640'), width=2); d.line((bx + 20, 74, bx + 20, 86), fill=hexc('#d8a640'))
    for fx in brazier_x:                    # braziers either side of the carpet, with their glow
        wall = glow_disc(wall, fx, 168, 46, hexc('#ff9a3a'), 0.55); d = ImageDraw.Draw(wall)
        d.rectangle((fx - 4, 172, fx + 4, 196), fill=hexc('#2c3654')); d.polygon([(fx - 12, 164), (fx + 12, 164), (fx + 7, 174), (fx - 7, 174)], fill=hexc('#d8a640'))
        d.polygon([(fx - 6, 164), (fx, 148), (fx + 6, 164)], fill=hexc('#ffd27a')); d.polygon([(fx - 3, 164), (fx, 154), (fx + 3, 164)], fill=hexc('#fff2b0'))
    return wall
