# Renders a 30 s, 320x180 pixel-RPG style explainer ("Foundation: book vs show")
# and pipes frames to ffmpeg, scaled x6 nearest-neighbour to 1920x1080.
# usage: python3 -I render.py <build_dir> <sprite_stacking_scripts_dir> <out.mp4>
import sys, json, math, random, subprocess, wave
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

BUILD = Path(sys.argv[1]); SS = Path(sys.argv[2]); OUT = sys.argv[3]
sys.path.insert(0, str(SS))
from views_to_slices import render_stack_image  # sprite-stacking renderer (MIT, danielwh2)

W, H, FPS, DUR = 320, 180, 30, 30.0
NF = int(FPS * DUR)
FONT = ImageFont.truetype('/usr/share/fonts/opentype/unifont/unifont.otf', 16)
LINES = json.load(open(BUILD.parent / 'scripts' / 'lines.json'))

# ---------- palette (limited, indexed feel) ----------
P = dict(
    night=(10, 12, 28), navy=(22, 28, 58), deep=(34, 44, 88), star=(230, 236, 255), dim=(120, 130, 170),
    gold=(250, 200, 70), gold2=(190, 130, 40), cyan=(90, 220, 255), cyan2=(40, 130, 200),
    red=(230, 70, 70), red2=(140, 30, 40), white=(244, 244, 240), grey=(150, 156, 176),
    sepia=(112, 84, 52), sepia2=(70, 50, 32), parch=(232, 206, 150), blue=(40, 70, 150), blue2=(24, 40, 96),
    purple=(120, 60, 150), purple2=(70, 30, 96), skin=(240, 196, 150), ink=(16, 16, 24), green=(90, 220, 120),
)

# ---------- sprites from ASCII ----------
def sprite(rows, key):
    h = len(rows); w = max(len(r) for r in rows)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); px = im.load()
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch in key: px[x, y] = key[ch] + (255,)
    return im

SCHOLAR = [
    "....oooooo....",
    "...owwwwwwo...",
    "..owwsssswwo..",
    "..owsesessswo.",
    "..owsssssswo..",
    "..owwssssswo..",
    "...owwwwwwo...",
    "....owwwwo....",
    "...oocccco....",
    "..ohccccccRo..",
    ".ohccccccccRo.",
    ".ohcccbbbccRo.",
    ".ohccccccccRo.",
    ".ohccccccccRo.",
    "..ohccccccRo..",
    "..ohccccccRo..",
    "..ohccccccRo..",
    "..ohccccccRo..",
    ".ohccccccccRo.",
    ".ohccccccccRo.",
    ".oooooooooooo.",
]
def scholar():
    return sprite(SCHOLAR, {'o': P['ink'], 'w': P['white'], 's': P['skin'], 'e': P['ink'],
                            'c': (70, 110, 90), 'h': (120, 170, 130), 'R': (40, 66, 56), 'b': P['gold']})

def emperor(hair, beard, robe, robe_hi, robe_sh, tall):
    head = [
        "...y.y.y.y...",
        "...yyyyyyy...",
        "...yyjyjyy...",
        "..oHHHHHHHo..",
        "..oHsssssHo..",
        "..oHsesesHo..",
        "..oHsssssHo..",
        ("..oBBsssBBo.." if beard else "..oHsssssHo.."),
        ("...oBBBBBo..." if beard else "...osssso...."),
        "....ossso....",
    ]
    body = ["..oyrrrrryo..", ".ohrrryrrrRo.", ".ohrrryrrrRo."]
    body += [".ohrrrrrrrRo."] * tall
    body += ["ohrrrrrrrrrRo", "ooooooooooooo"]
    return sprite(head + body, {'o': P['ink'], 'y': P['gold'], 'j': P['red'], 'H': hair, 's': P['skin'], 'e': P['ink'],
                                'B': hair, 'r': robe, 'h': robe_hi, 'R': robe_sh})

BOOK_ICON = sprite([
    "oooooooooooo",
    "opppppoqqqqo",
    "opkkkpoqkkqo",
    "opppppoqqqqo",
    "opkkkpoqkkqo",
    "opppppoqqqqo",
    "oooooooooooo"], {'o': P['sepia2'], 'p': P['parch'], 'q': (214, 186, 130), 'k': P['sepia']})
TV_ICON = sprite([
    "...o...o....",
    "....o.o.....",
    "oooooooooooo",
    "oddddddddcdo",
    "odccccccdddo",
    "odccccccdcdo",
    "oddddddddddo",
    "oooooooooooo"], {'o': P['ink'], 'd': P['grey'], 'c': P['cyan']})

# ---------- sprite-stacked starship ----------
strip = np.array(Image.open(BUILD / 'ship_slices.png').convert('RGBA'))
n_sl = 16; sw = strip.shape[1] // n_sl
vol = np.stack([strip[:, i * sw:(i + 1) * sw] for i in range(n_sl)])  # (n, h, w, 4)
SHIP = {}
def ship(angle):
    a = int(angle) % 360 // 3 * 3
    if a not in SHIP:
        SHIP[a] = render_stack_image(vol, a, squash=0.7, spacing=1.0, shadow=False, outline=True)
    return SHIP[a]

# ---------- helpers ----------
rng = random.Random(42)
STARS = [(rng.uniform(0, W), rng.uniform(0, H), rng.choice([0.2, 0.5, 1.0]), rng.random()) for _ in range(140)]
def starfield(img, t, speed=8):
    d = ImageDraw.Draw(img)
    for x, y, z, ph in STARS:
        xx = (x - t * speed * z) % W
        tw = 0.5 + 0.5 * math.sin(t * 3 + ph * 10)
        c = P['star'] if z == 1.0 and tw > 0.3 else P['dim']
        d.point((int(xx), int(y)), fill=c)
        if z == 1.0 and tw > 0.9: d.point((int(xx) + 1, int(y)), fill=P['dim']); d.point((int(xx) - 1, int(y)), fill=P['dim'])

def text(img, xy, s, fill, scale=1, shadow=True):
    w = int(FONT.getlength(s)) + 2
    layer = Image.new('RGBA', (w, 18), (0, 0, 0, 0)); d = ImageDraw.Draw(layer); d.fontmode = '1'
    if shadow: d.text((1, 1), s, font=FONT, fill=P['ink'] + (255,))
    d.text((0, 0), s, font=FONT, fill=fill + (255,))
    if scale != 1: layer = layer.resize((layer.width * scale, layer.height * scale), Image.NEAREST)
    img.alpha_composite(layer, (int(xy[0]), int(xy[1])))
    return layer.width

def text_w(s, scale=1): return int(FONT.getlength(s)) * scale

def paste(img, spr, x, y, scale=1):
    if scale != 1: spr = spr.resize((spr.width * scale, spr.height * scale), Image.NEAREST)
    img.alpha_composite(spr, (int(x), int(y)))

def wrap(s, n=36):
    out, cur = [], ''
    for w in s.split():
        if len(cur) + len(w) + (1 if cur else 0) > n: out.append(cur); cur = w
        else: cur = (cur + ' ' + w) if cur else w
    if cur: out.append(cur)
    return out

# voice durations -> typing schedule
VDUR = {}
for l in LINES:
    with wave.open(str(BUILD / f"{l['id']}.wav")) as wv: VDUR[l['id']] = wv.getnframes() / wv.getframerate()

def textbox(img, t, line):
    st = line['start']; dur = VDUR[line['id']]
    rows = wrap(line['text']); pages = [rows[i:i + 2] for i in range(0, len(rows), 2)]
    chars = [sum(len(r) for r in p) for p in pages]; total = sum(chars)
    # page timing proportional to characters
    el = max(0.0, t - st); acc = 0.0; pi = len(pages) - 1; shown = None
    for i, c in enumerate(chars):
        pdur = dur * c / total
        if el < acc + pdur or i == len(pages) - 1:
            pi = i; shown = int(min(c, max(0, (el - acc) / pdur * c))) if pdur > 0 else c; break
        acc += pdur
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = 6, 136, W - 7, H - 5
    d.rectangle((x0, y0, x1, y1), fill=P['navy'], outline=P['white'])
    d.rectangle((x0 + 2, y0 + 2, x1 - 2, y1 - 2), outline=P['cyan2'])
    left = shown
    for r, row in enumerate(pages[pi]):
        seg = row[:max(0, left)]; left -= len(row)
        text(img, (x0 + 8, y0 + 4 + r * 16), seg, P['white'], shadow=False)
    if shown >= chars[pi] and int(t * 4) % 2 == 0:
        d.polygon([(x1 - 12, y1 - 9), (x1 - 6, y1 - 9), (x1 - 9, y1 - 5)], fill=P['gold'])

def active_line(t):
    for l in LINES:
        if l['start'] - 0.15 <= t < l['end'] + 0.25: return l
    return None

def sparkles(img, t, cx, cy, seed, n=10, r=30):
    d = ImageDraw.Draw(img); rr = random.Random(seed)
    for i in range(n):
        a = rr.random() * 6.28; sp = rr.uniform(0.4, 1); ph = rr.random()
        k = (t * 1.5 + ph) % 1
        x = cx + math.cos(a) * r * k * sp; y = cy + math.sin(a) * r * k * sp
        c = P['gold'] if i % 2 else P['white']
        if k < 0.85:
            d.point((int(x), int(y)), fill=c)
            if k < 0.4: d.point((int(x) + 1, int(y)), fill=c); d.point((int(x), int(y) + 1), fill=c)

# ---------- scenes ----------
def scene_title(img, t, lt):
    starfield(img, t)
    s = ship(200 + t * 40); paste(img, s, 58 - s.width // 2, 70 - s.height // 2 + int(2 * math.sin(t * 3)))
    # engine flicker
    k = min(1, lt / 0.6)
    title = 'FOUNDATION'; tw = text_w(title, 2)
    if lt > 0.3: text(img, (196 - tw // 2, 34), title[:int(len(title) * min(1, (lt - 0.3) / 0.8))], P['gold'], 2)
    if lt > 1.4:
        paste(img, BOOK_ICON, 128, 76, 2)
        text(img, (160, 76), 'BOOK  vs', P['parch'])
        paste(img, TV_ICON, 232, 74, 2)
        text(img, (262, 76), 'SHOW', P['cyan'])
    if lt > 1.4: sparkles(img, lt, 196, 46, 3, 14, 60)

def planet_city(img, t, cx, cy, r):
    d = ImageDraw.Draw(img)
    d.ellipse((cx - r - 3, cy - r - 3, cx + r + 3, cy + r + 3), outline=P['cyan2'])
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=P['deep'])
    rr = random.Random(7)
    for yy in range(cy - r + 2, cy + r - 1, 4):
        half = int(math.sqrt(max(0, r * r - (yy - cy) ** 2)))
        d.line((cx - half + 1, yy, cx + half - 1, yy), fill=P['blue2'])
        for xx in range(cx - half + 2, cx + half - 2, 3):
            if rr.random() < 0.45:
                on = math.sin(t * 2 + xx * 0.7 + yy) > -0.4
                d.point(((xx + int(t * 6)) % (2 * half - 4) + cx - half + 2, yy + 1), fill=P['gold'] if on else P['gold2'])
    # rim light
    for a in range(110, 250, 4):
        x = cx + int(math.cos(math.radians(a)) * r); y = cy + int(math.sin(math.radians(a)) * r)
        d.point((x, y), fill=P['cyan'])

def hologram(img, t, cx, cy):
    d = ImageDraw.Draw(img)
    syms = ['Σ', '∫', 'π', 'Ψ', '∞', '=', 'Δ', '%']
    for i, s in enumerate(syms):
        a = t * 1.2 + i * 2 * math.pi / len(syms)
        x = cx + math.cos(a) * 30; y = cy + math.sin(a) * 12
        col = P['cyan'] if (int(t * 10) + i) % 5 else P['white']
        text(img, (x - 4, y - 8), s, col, shadow=False)
    # beam
    for yy in range(cy + 10, cy + 34, 2):
        w = (yy - cy - 10) // 3
        d.line((cx - w, yy, cx + w, yy), fill=P['cyan2'])

def hp_bar(img, x, y, w, frac, label, col):
    d = ImageDraw.Draw(img)
    text(img, (x, y - 1), label, P['white'])
    bx = x + text_w(label) + 4
    d.rectangle((bx, y + 3, bx + w, y + 11), fill=P['ink'], outline=P['white'])
    fw = int((w - 2) * frac)
    if fw > 0: d.rectangle((bx + 1, y + 4, bx + fw, y + 10), fill=col)

def scene_seldon(img, t, lt):
    starfield(img, t, speed=2)
    planet_city(img, t, 252, 60, 44)
    d = ImageDraw.Draw(img); d.rectangle((0, 116, W, 135), fill=P['deep']); d.line((0, 116, W, 116), fill=P['cyan2'])
    hologram(img, t, 104, 50)
    sc = scholar(); bob = int(math.sin(t * 4) > 0.6)
    paste(img, sc, 22, 116 - sc.height * 3 + bob, 3)
    if lt > 0.8: text(img, (10, 4), 'HARI SELDON', P['gold'])
    frac = 1.0 if lt < 4.5 else max(0.12, 1.0 - (lt - 4.5) / 2.5)
    col = P['green'] if frac > 0.6 else (P['gold'] if frac > 0.3 else P['red'])
    hp_bar(img, 176, 112 - 4, 90, frac, 'EMPIRE', col)
    if lt > 6.8 and int(t * 6) % 2: text(img, (230, 92), 'FALLING', P['red'])

def scene_timeline(img, t, lt):
    starfield(img, t, speed=14)
    d = ImageDraw.Draw(img)
    s = ship(270); sx = -100 + lt * 60
    paste(img, s, sx, -34)
    # engine trail
    for i in range(10):
        if (i + int(t * 12)) % 3: d.point((int(sx + 20 - i * 3), int(-34 + s.height * 0.55)), fill=P['cyan'])
    text(img, (12, 62), 'DARK AGE', P['white'])
    x0, x1, y = 90, 308, 64
    shrink = 0 if lt < 3.2 else min(1, (lt - 3.2) / 1.6)
    full = x1 - x0; cur = int(full * (1 - shrink * (29 / 30)))
    d.rectangle((x0, y, x1, y + 12), outline=P['dim'])
    d.rectangle((x0 + 1, y + 1, x0 + cur - 1, y + 11), fill=P['purple2'])
    for xx in range(x0 + 2, x0 + cur - 2, 4): d.point((xx, y + 6), fill=P['purple'])
    years = int(round(30000 - shrink * 29000, -2)) if shrink < 1 else 1000
    text(img, (x0, y + 16), f'{years:,} YEARS', P['red'] if shrink < 1 else P['gold'], 2 if shrink >= 1 else 1)
    if lt > 2.4:
        # the Foundation: a vault-library icon
        vx, vy = 30, 98
        d.polygon([(vx, vy + 8), (vx + 18, vy), (vx + 36, vy + 8)], fill=P['gold2'], outline=P['ink'])
        d.rectangle((vx + 2, vy + 8, vx + 34, vy + 30), fill=P['parch'], outline=P['ink'])
        for c in range(4): d.rectangle((vx + 5 + c * 8, vy + 12, vx + 8 + c * 8, vy + 28), fill=P['sepia'])
        text(img, (vx - 10, vy + 32 - 52), '', P['white'])
        text(img, (74, 112), 'THE FOUNDATION', P['gold'])
    if 3.2 < lt < 5.2: sparkles(img, lt, x0 + cur, y + 6, 9, 16, 24)

def scene_split(img, t, lt):
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, 159, 135), fill=P['sepia2'])
    d.rectangle((160, 0, W, 135), fill=P['blue2'])
    for yy in range(0, 135, 6): d.line((0, yy, 159, yy), fill=(78, 56, 36))
    for yy in range(0, 135, 6): d.line((160, yy, W, yy), fill=(30, 50, 112))
    d.line((159, 0, 159, 135), fill=P['white'])
    paste(img, BOOK_ICON, 8, 6); text(img, (24, 3), 'BOOK', P['parch'])
    paste(img, TV_ICON, 168, 5); text(img, (184, 3), 'SHOW', P['cyan'])
    # book side: one emperor, sepia-toned
    e1 = emperor((90, 60, 40), True, (150, 110, 70), (190, 150, 100), (100, 70, 44), 4)
    paste(img, e1, 80 - e1.width * 3 // 2, 128 - e1.height * 3, 3)
    text(img, (80 - text_w('1 EMPEROR') // 2, 22), '1 EMPEROR', P['parch'])
    # show side: clone dynasty appears one by one
    kids = [
        ('DAWN', emperor((70, 50, 40), False, P['purple'], (170, 110, 200), P['purple2'], 1), 0.6),
        ('DAY', emperor((50, 36, 30), True, P['purple'], (170, 110, 200), P['purple2'], 4), 2.2),
        ('DUSK', emperor((200, 200, 210), True, P['purple'], (170, 110, 200), P['purple2'], 4), 3.8),
    ]
    xs = [166, 212, 258]
    for (name, spr, t0), x in zip(kids, xs):
        if lt < t0: continue
        k = lt - t0
        if k < 0.35 and int(k * 20) % 2: continue  # clone flash
        paste(img, spr, x, 128 - spr.height * 3, 3)
        text(img, (x + 19 - text_w(name) // 2, 128 - spr.height * 3 - 16), name, P['white'])
        if k < 0.8: sparkles(img, k, x + 19, 128 - spr.height * 3 // 2, int(t0 * 10), 12, 26)
    if lt > 5.2: text(img, (240 - text_w('CLONES OF ONE') // 2, 22), 'CLONES OF ONE', P['gold'])

def scene_outro(img, t, lt):
    starfield(img, t, speed=6)
    s = ship(lt * 70 + 90); paste(img, s, W // 2 - s.width // 2, 6)
    a = 'SAME PROPHECY.'; b = 'DIFFERENT STORY.'
    if lt > 0.2: text(img, (W // 2 - text_w(a) // 2, 104), a[:int(len(a) * min(1, (lt - 0.2) / 0.7))], P['white'])
    if lt > 1.2:
        s2 = b[:int(len(b) * min(1, (lt - 1.2) / 0.8))]
        text(img, (W // 2 - text_w(b, 2) // 2, 124), s2, P['gold'], 2)

SCENES = [(0.0, 3.85, scene_title, False), (3.85, 11.75, scene_seldon, True), (11.75, 18.75, scene_timeline, True),
          (18.75, 26.85, scene_split, True), (26.85, 30.0, scene_outro, False)]

def frame(i):
    t = i / FPS
    img = Image.new('RGBA', (W, H), P['night'] + (255,))
    for s0, s1, fn, box in SCENES:
        if s0 <= t < s1:
            fn(img, t, t - s0)
            l = active_line(t)
            if box and l: textbox(img, t, l)
            # stepped fade in/out at cuts (indexed-style: 3 steps)
            edge = min(t - s0, s1 - t)
            if edge < 0.2:
                step = int(edge / 0.067)
                ov = Image.new('RGBA', (W, H), (0, 0, 0, [200, 120, 50][min(2, step)]))
                img.alpha_composite(ov)
            break
    return img.convert('RGB')

if __name__ == '__main__':
    if len(sys.argv) > 4:  # contact sheet mode
        ts = [float(x) for x in sys.argv[4].split(',')]
        ims = [frame(int(tt * FPS)) for tt in ts]
        cols = 3; rows = math.ceil(len(ims) / cols)
        sheet = Image.new('RGB', (cols * W * 2, rows * H * 2), (255, 255, 255))
        for k, im in enumerate(ims): sheet.paste(im.resize((W * 2, H * 2), Image.NEAREST), ((k % cols) * W * 2, (k // cols) * H * 2))
        sheet.save(OUT); print('sheet', OUT); sys.exit()
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
           '-i', str(BUILD / 'mix.wav'), '-vf', 'scale=1920:1080:flags=neighbor', '-c:v', 'libx264', '-crf', '16', '-preset', 'medium',
           '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(NF): p.stdin.write(frame(i).tobytes())
    p.stdin.close(); p.wait(); print('done', OUT, p.returncode)
