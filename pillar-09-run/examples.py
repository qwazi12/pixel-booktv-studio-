"""The run, drawn: keys, eight directions and two videos. Usage: python3 examples.py OUT_DIR [keys] [around] [run] [ring]   (needs ffmpeg)"""
import json, subprocess, sys
from multiprocessing import Pool
from cycle import *
from sheets import TXT, SUB, RED, font
from PIL import Image, ImageDraw
from pencil import PAPER

BG = tuple(int(v) for v in PAPER - 8)
BY = {'Man': MAN, 'Woman': WOMAN}
KEYS = ('1 Reach, land', '2 Down', '3 Passing', '4 Push off', '5 Reach, land', '6 Down', '7 Passing', '8 Push off')
WAYS = ((0, 'Toward us'), (45, 'Three-quarter right'), (90, 'Right'), (135, 'Away, right'), (180, 'Away'), (-135, 'Away, left'), (-90, 'Left'), (-45, 'Three-quarter left'))
LOOP = 14                                                           # frames for two steps at 24 a second: 0.58 s
CY = {}
FIST = HD.blend(HD.POSES['relaxed'], HD.POSES['fist'], .82); FISTS = dict(R=FIST, L=FIST)


def cy(who, vary=0, seed=1):
    k = who, vary, seed
    if k not in CY: CY[k] = Cycle(BY[who], vary, seed)
    return CY[k]


def face(who): return mood('Determined', drop=.25, press=0, teeth=.2) if who == 'Man' else between(mood('Neutral'), mood('Determined', press=0, teeth=0), .3)


def cell(a):
    """One figure in its own cell, drawn at double size. Triangles mark a planted foot."""
    who, p, facing, w, h, K, tag, marks = a; pg = Page(2 * w, 2 * h); g = 2 * h - 44; c = cy(who); Q, down = c.at(p)
    pg.at(0, g, 6, tag=99); pg.trace(pg.px([(1, 0), (2 * w / 6 - 1, 0)]), .4, 2); pg.at(w, g, 2 * K, tag=tag); person(pg, c.C, Q, facing, face(who), hands=FISTS); im = pg.image()
    if marks:
        d = ImageDraw.Draw(im)
        for q in down:
            s = sole(c.C, Q['legs'][q]); x = w + (s[0][0] if s[0][1] < .05 else s[1][0]) * 2 * K * math.sin(math.radians(facing)); d.polygon([(x, g + 8), (x - 9, g + 26), (x + 9, g + 26)], fill=RED if q == 'R' else (165, 150, 150))
    return im.resize((w, h), Image.LANCZOS)


def sheet(path, title, sub, rows, w, h, cols):
    im = Image.new('RGB', (len(cols) * (w + 8) + 28, 104 + len(rows) * (h + 34)), BG); d = ImageDraw.Draw(im); d.text((14, 12), title, font=font(27), fill=TXT); d.text((14, 48), sub, font=font(17), fill=SUB)
    for i, c in enumerate(cols): d.text((18 + i * (w + 8), 78), c, font=font(15), fill=SUB)
    for j, (lab, r) in enumerate(rows):
        y = 126 + j * (h + 34); d.text((18, y - 24), lab, font=font(17), fill=TXT)
        for i, p in enumerate(r): im.paste(p, (14 + i * (w + 8), y))
    im.save(path)


def running(i):
    """Both run through, side view, like the walk test. Every step differs a little; planted feet stay on their marks."""
    pg = Page(); K, g = 7.4, 930; t = i / LOOP * 8; m, w = cy('Man', 1, 3), cy('Woman', 1, 5); cam = 16.4 * t; pg.at(0, g, 6, tag=99); pg.trace(pg.px([(-6, 0), (330, 0)]), .45, 2)
    for j in range(int((cam - 200) // 48), int((cam + 260) // 48) + 2): pg.at((j * 48 - cam) * K + 860, g + 16, K, fade=.6, tag=800 + j % 7); pg.line([(0, 0), (-7, -11)], .6)
    for c, x0, ph in ((m, -58, 0), (w, 66, 2.6)):
        p = t + ph; Q, _ = c.at(p); pg.at((x0 + c.v * t - cam) * K + 860, g, K, tag=i // 2 % 3 + (1 if c is m else 11)); person(pg, c.C, Q, 90, face(c.C['name']), hands=FISTS)
    return pg.image().tobytes()


def ring(i):
    """Eight directions at once, and one figure turning in the middle."""
    pg = Page(); p = i / LOOP * 8; c = cy('Woman'); Q, _ = c.at(p); n = i // 2 % 3
    at = {0: (960, 1010, 3.25), 45: (1400, 960, 3.15), 90: (1620, 660, 2.9), 135: (1400, 390, 2.6), 180: (960, 300, 2.45), -135: (520, 390, 2.6), -90: (300, 660, 2.9), -45: (520, 960, 3.15)}
    spots = [(f, *at[f]) for f, _ in WAYS] + [((i / (LOOP * 8) * 360 + 90) % 360, 960, 655, 3.2)]
    for j, (f, x, y, K) in enumerate(sorted(spots, key=lambda s: s[2])):
        pg.at(x, y, 6, tag=99 + j); pg.trace(pg.px([(-12, 0), (12, 0)]), .35, 2); C_ = cy('Man') if (x, y) == (960, 655) else c; Q_ = C_.at(p)[0]; pg.at(x, y, K, tag=1 + n + 4 * j); person(pg, C_.C, Q_, f if f <= 180 else f - 360, face(C_.C['name']), hands=FISTS)
    return pg.image().tobytes()


def go(j): return globals()[j[0]](j[1])


def film(q, path, fn, n):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1920x1080', '-r', '24', '-i', '-', '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', path], stdin=subprocess.PIPE)
    for b in q.imap(fn, range(n)): p.stdin.write(b)
    p.stdin.close(); return p.wait()


if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True); only = sys.argv[2:]; want = lambda s: not only or s in only; v = {}
    with Pool(6) as q:
        if want('keys'):
            I = q.map(go, [('cell', (n, f, 90, 262, 300, 2.5, f + 1, True)) for n in BY for f in range(8)]); sheet(o + '/01-run-keys.png', 'The run in eight drawings, two steps', 'Triangles: a foot fixed to the ground (red right foot, grey left foot). Between 4 and 5, and 8 and 1, both feet are in the air.', [(n, I[j * 8:j * 8 + 8]) for j, n in enumerate(BY)], 262, 300, KEYS)
        if want('around'):
            for n, num in (('Man', '02'), ('Woman', '03')):
                I = q.map(go, [('cell', (n, f, a, 196, 236, 1.9, f + 1, False)) for a, _ in WAYS for f in range(8)]); sheet(f'{o}/{num}-eight-directions-{n.lower()}.png', f'The same run from eight directions: {n.lower()}', 'One set of joints, turned. No direction is a mirrored copy of another.', [(b, I[j * 8:j * 8 + 8]) for j, (_, b) in enumerate(WAYS)], 196, 236, KEYS)
        if want('run'): v['run'] = film(q, o + '/04-run.mp4', running, LOOP * 10)
        if want('ring'): v['ring'] = film(q, o + '/05-run-eight-directions.mp4', ring, LOOP * 8)
    c = {n: dict(loop=check(Cycle(C)), uneven=check(Cycle(C, 1, s), 6)) for n, C, s in (('Man', MAN, 3), ('Woman', WOMAN, 5))}; c['video_exit'] = v; json.dump(c, open(o + '/checks.json', 'w'), indent=1); print(json.dumps(c))
