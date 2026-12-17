# Set kits: reusable, show-agnostic places, drawn only in palette colours (rule 6).
# A kit is a function (options) -> Set. A show pack picks a kit and its options (materials, time of day, props),
# so the same kit serves a crime drama, a period piece or a sitcom.
# Every set has layers back to front with a parallax factor (rule 16: what stands on the ground moves with it).
import random
from dataclasses import dataclass, field
import numpy as np
from PIL import Image, ImageDraw
from pbs.engine.pix import dither_gradient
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

def desert(time='day', seed=17, sand='sand', rock='stone', width=900, rocks=True):
    """Open desert: sky, far rock shelf, three dune ridges in depth."""
    H = 300
    sky = grad(600, H, DESERT_SKIES.get(time, SKIES[time]))
    far = blank(800, H); d = ImageDraw.Draw(far); r = random.Random(seed)
    if rocks:
        x = 0
        while x < 800:
            w = r.randrange(60, 160); hh = r.randrange(14, 40)
            d.polygon([(x, 176), (x + 10, 176 - hh), (x + w - 14, 176 - hh), (x + w, 176)], fill=col(rock, 1))
            d.polygon([(x + w // 2, 176 - hh), (x + w - 14, 176 - hh), (x + w, 176), (x + w // 2 + 6, 176)], fill=col(rock, 2))
            d.line((x + 10, 176 - hh, x + w - 14, 176 - hh), fill=col(rock, 3)); x += w + r.randrange(20, 90)
    back = _dunes(820, H, 196, 20, seed + 1, sand, (1, 2))
    mid = _dunes(860, H, 220, 24, seed + 2, sand, (2, 3))
    act = _dunes(width, H, 246, 5, seed + 3, sand, (3, 4), wl=(400, 700))
    return Set([(sky, 0.04), (far, 0.2), (back, 0.4), (mid, 0.65), (act, 1.0)], ground=250, cam0=(width // 2, 150))

def cave(time='night', seed=19, rock='stone', lamp='fire', width=640):
    """Sietch / cave interior: rough rock walls, lamp niches, packed floor."""
    H = 300
    back = blank(width, H); d = ImageDraw.Draw(back); r = random.Random(seed)
    back.paste(grad(width, 240, [(0, rock, 0), (0.6, rock, 1), (1, rock, 2)]), (0, 0))
    y = 8
    while y < 236:                                   # sandstone strata: wavy bands, two tones
        hgt = r.randrange(10, 26); ph = r.random() * 6; tone = r.choice((1, 2, 3))
        for x in range(width):
            top = y + int(3 * np.sin(x / 40 + ph))
            d.line((x, top, x, top + hgt), fill=col(rock, tone)); d.point((x, top), fill=col(rock, tone + 1))
        y += hgt
    for i in range(14):                              # cracks
        x = r.randrange(width); y0 = r.randrange(10, 200)
        d.line((x, y0, x + r.randrange(-6, 7), y0 + r.randrange(14, 40)), fill=col(rock, 0))
    lights = []
    for lx in range(70, width, 170):
        d.rectangle((lx - 8, 120, lx + 8, 140), fill=col(rock, 0)); d.ellipse((lx - 3, 128, lx + 3, 134), fill=col(lamp, -2))
        lights.append((lx, 131, 46, lamp))
    act = blank(width, H); act.paste(grad(width, H - 240, [(0, rock, 2), (1, rock, 0)]), (0, 240))
    return Set([(back, 0.85), (act, 1.0)], ground=262, cam0=(width // 2, 150), lights=lights)

def hall(time='day', seed=23, wall='stone', trim='gold', floor='stone', banners=None, width=700):
    """Palace or great hall: tall wall, pillars, banners, polished floor."""
    H = 300
    back = blank(width, H); d = ImageDraw.Draw(back)
    back.paste(grad(width, 240, [(0, wall, 1), (1, wall, 3)]), (0, 0))
    for px in range(40, width, 110):
        d.rectangle((px, 20, px + 22, 240), fill=col(wall, 4)); d.line((px, 20, px, 240), fill=col(wall, 5))
        d.rectangle((px - 4, 16, px + 26, 22), fill=col(trim, 3))
        if banners:
            d.rectangle((px + 40, 40, px + 70, 130), fill=col(banners, 2)); d.polygon([(px + 40, 130), (px + 70, 130), (px + 55, 142)], fill=col(banners, 2))
            d.line((px + 40, 40, px + 70, 40), fill=col(trim, 4))
    act = blank(width, H); act.paste(grad(width, H - 240, [(0, floor, 3), (1, floor, 1)]), (0, 240))
    ImageDraw.Draw(act).line((0, 240, width, 240), fill=col(trim, 3))
    return Set([(back, 0.85), (act, 1.0)], ground=262, cam0=(width // 2, 150))

KITS = {'desert': desert, 'cave': cave, 'hall': hall, 'street': street, 'diner': diner, 'office': office, 'country_road': country_road, 'backdrop': backdrop}

def build(spec):
    """spec: {'kit': name, ...options} from a show pack."""
    spec = dict(spec); kit = spec.pop('kit')
    return KITS[kit](**spec)
