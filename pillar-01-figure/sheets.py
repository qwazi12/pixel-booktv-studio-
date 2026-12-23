"""Pencil sheets, walk and run tests, and the checks. Usage: python3 sheets.py OUT_DIR   (needs ffmpeg)"""
import json, os, subprocess, sys
from multiprocessing import Pool
from PIL import ImageDraw, ImageFont
from pencil import *
from figure import foot_poly
import run as R

TXT, SUB, RED = (58, 58, 64), (120, 118, 120), (190, 60, 48)


def font(n):
    for p in ('/System/Library/Fonts/Supplemental/Arial.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'):
        if os.path.exists(p): return ImageFont.truetype(p, n)
    return ImageFont.load_default()


def ground(pg, y, x0=20, x1=None, dark=.45):
    pg.at(0, y, 6, tag=999); pg.trace(pg.px([(x0 / 6, 0), ((x1 or pg.w - 20) / 6, 0)]), dark, 2)


def turnaround(path):
    K = 5.6; pg = Page(1920, 1300); im_t = []
    for r, C in enumerate((MAN, WOMAN)):
        g = 610 + r * 620
        for i in range(8):
            if i: pg.at(0, g - i * C['head'] * K, 6, fade=.35, tag=900 + i); pg.trace(pg.px([(14, 0), (262, 0)]), .5, 2, passes=1)
        ground(pg, g, 84, 1590)
        for i, v in enumerate(('front', 'q', 'side', 'back')):
            pg.at(270 + i * 370, g, K, tag=i + 10 * r); side(pg, C, stand(C)) if v == 'side' else standing(pg, C, v)
        im_t.append((C, g))
    im = pg.image(); d = ImageDraw.Draw(im)
    for C, g in im_t:
        for i in range(8): d.text((50, g - i * C['head'] * K - 12), str(i), font=font(20), fill=SUB)
        d.text((1640, g - 440), C['name'], font=font(34), fill=TXT)
        for i, t in enumerate((f"{C['H'] / C['head']:.2f} heads tall", f"Shoulders {C['shoulder_w'] / 10:.2f} head widths", f"Hips {C['hip_w'] / 10:.2f} head widths",
                               f"Hip joint at {(C['hip_c'] + C['bob']) / C['H'] * 100:.0f}% of height", f"Arm {(C['upper'] + C['fore'] + C['hand']) / C['head']:.2f} heads", f"Step {4 * C['step'] / C['H']:.2f} x height")):
            d.text((1640, g - 385 + i * 32), t, font=font(20), fill=TXT)
    im.save(path)


def keys(path, fn, names, title, fist, K=4.2, H=1080):
    pg = Page(1920, H); marks = []
    for r, C in enumerate((MAN, WOMAN)):
        g = 470 + r * 520; ground(pg, g)
        for f in range(8):
            J = fn(C, f); cx = 125 + f * 238; m = 'fist' if fist else 'open'
            pg.at(cx, g, K, tag=f + 1 + 10 * r); side(pg, C, J, m, m)
            marks += [((cx + J['legs'][n]['piv'][0] * K, g), n) for n in ('near', 'far') if J['legs'][n]['piv']] + [((cx, g), f"{f + 1} {names[f % 4]}")]
    im = pg.image(); d = ImageDraw.Draw(im); d.text((24, 14), title, font=font(20), fill=SUB)
    for (x, y), n in marks:
        if n in ('near', 'far'): d.polygon([(x, y + 6), (x - 7, y + 19), (x + 7, y + 19)], fill=RED if n == 'near' else (165, 150, 150))
        else: d.text((x - 60, y + 24), n, font=font(20), fill=TXT)
    im.save(path)


def frame(a):
    kind, i = a; pg = Page(); K = 5; g = 890
    ground(pg, g, -40, 1960)
    fn, step, m = (pose, {n['name']: n['step'] for n in (MAN, WOMAN)}, 'open') if kind == 'walk' else (R.run_pose, R.STEP, 'fist')
    cam = 0 if kind == 'walk' else i * R.STEP['Man']
    for x in range(-12, 80):                                       # ground ticks, fixed to the floor
        X = (x * 48 - cam) * K
        if kind == 'run' or 0 <= X < 1920:
            X = (x * 48 - cam % 48) * K if kind == 'run' else X
            if -100 < X < 2020: pg.at(X, g + 14, K, fade=.6, tag=800); pg.line([(0, 0), (-7, -11)], .6)
    for C, x0 in ((WOMAN, 14 if kind == 'walk' else 265), (MAN, 74 if kind == 'walk' else 105)):
        pg.at((x0 + i * step[C['name']] - cam) * K, g, K, tag=i % 8 + 1 + (50 if C is MAN else 0)); side(pg, C, fn(C, i % 8), m, m)
    return pg.image().tobytes()


def video(path, kind, n, fps, hold):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1920x1080', '-r', str(fps), '-i', '-', '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', path], stdin=subprocess.PIPE)
    with Pool(6) as q:
        for b in q.imap(frame, [(kind, i) for i in range(n)]):
            for _ in range(hold): p.stdin.write(b)
    p.stdin.close(); return p.wait()


def walk_checks():
    out = {}
    for C in (MAN, WOMAN):
        slide = over = 0.0
        for f in range(8):
            J, Q = pose(C, f), pose(C, (f + 1) % 8)
            for n in ('near', 'far'):
                a, b = J['legs'][n], Q['legs'][n]; over = max(over, a['over'])
                if a['ph'] < 3: slide = max(slide, abs(a['piv'][0] - b['piv'][0] - C['step']))
                if a['ph'] == 3: slide = max(slide, abs(a['piv'][0] + C['foot'] - b['piv'][0] - C['step']))
        out[C['name']] = dict(foot_slide=round(slide, 3), leg_overreach=round(over, 2), step_over_height=round(4 * C['step'] / C['H'], 3))
    return out


if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True)
    turnaround(o + '/01-turnaround.png')
    keys(o + '/02-walk-keys.png', pose, ('contact', 'down', 'passing', 'reach'), 'Eight walk drawings. Triangles: the point of the foot fixed to the ground (red near foot, grey far foot).', False)
    keys(o + '/04-run-keys.png', R.run_pose, ('contact', 'down', 'push-off', 'flight'), 'Eight run drawings. No triangle means both feet are in the air.', True, 3.9)
    v = video(o + '/03-walk.mp4', 'walk', 32, 30, 4), video(o + '/05-run.mp4', 'run', 56, 24, 2)
    c = dict(walk=walk_checks(), run=R.checks(), video_exit=v); json.dump(c, open(o + '/checks.json', 'w'), indent=1); print(json.dumps(c))
