"""Build the sheets, the walk loop and the checks. Usage: python3 sheets.py OUT_DIR"""
import json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from figure import *

BG, GRID, TXT, SUB = rgb('ece4d6'), rgb('d8cdbb'), rgb('2a2530'), rgb('77697a')


def font(n):
    for p in ('/System/Library/Fonts/Supplemental/Arial.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'):
        if os.path.exists(p):
            return ImageFont.truetype(p, n)
    return ImageFont.load_default()


def fig(C, kind, w=64):
    cv = Canvas(w, 108, w // 2, 104)
    if isinstance(kind, int):
        draw_side(cv, C, pose(C, kind))
    elif kind == 'side':
        draw_side(cv, C, stand(C))
    else:
        draw_flat(cv, C, kind)
    return cv


def turnaround(path):
    K = 5; W, H = 1920, 1300
    im = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(im)
    for r, C in enumerate((MAN, WOMAN)):
        g = 610 + r * 620
        for i in range(9):
            y = g - i * C['head'] * K
            if i * C['head'] <= C['H'] + 1:
                d.line([(90, y), (W - 330, y)], fill=GRID, width=2); d.text((50, y - 12), str(i), font=font(20), fill=SUB)
        d.line([(90, g), (W - 330, g)], fill=SUB, width=2)
        for i, v in enumerate(('front', 'q', 'side', 'back')):
            s = fig(C, v).image().resize((64 * K, 108 * K), 0)
            im.paste(s, (130 + i * 360, g - 104 * K), s)
        x = W - 300
        d.text((x, g - 500), C['name'], font=font(34), fill=TXT)
        T = [f"{C['H'] / C['head']:.2f} heads tall ({C['H']} px)", f"Shoulders {C['shoulder_w'] / 10:.2f} x head width", f"Hips {C['hip_w'] / 10:.2f} x head width",
             f"Hip joint at {(C['hip_c'] + C['bob']) / C['H'] * 100:.0f}% of height", f"Arm {(C['upper'] + C['fore'] + C['hand']) / C['head']:.2f} heads", f"Step {4 * C['step'] / C['H']:.2f} x height"]
        for i, t in enumerate(T):
            d.text((x, g - 445 + i * 32), t, font=font(20), fill=TXT)
        for i, k in enumerate(('skin', 'top', 'inner', 'legs', 'shoe')):
            for j, q in enumerate('lbsk'):
                d.rectangle([x + j * 40, g - 230 + i * 40, x + j * 40 + 38, g - 230 + i * 40 + 38], fill=C[k][q])
    im.save(path)


def keys(path):
    K = 4; W, H = 1920, 1120
    im = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(im)
    for r, C in enumerate((MAN, WOMAN)):
        g = 480 + r * 530
        d.line([(20, g), (W - 20, g)], fill=SUB, width=2)
        for f in range(8):
            J = pose(C, f); cx = 125 + f * 238
            s = fig(C, f).image().resize((64 * K, 108 * K), 0); im.paste(s, (cx - 32 * K, g - 104 * K), s)
            for n in ('near', 'far'):
                p = J['legs'][n]['piv']
                if p: d.polygon([(cx + p[0] * K, g + 4), (cx + p[0] * K - 7, g + 17), (cx + p[0] * K + 7, g + 17)], fill=rgb('d23c2e') if n == 'near' else rgb('8d6f86'))
            d.text((cx - 60, g + 22), f"{f + 1} {('contact', 'down', 'passing', 'reach')[f % 4]}", font=font(20), fill=TXT)
    d.text((20, 10), 'Eight walk drawings. Triangles: the point of the foot fixed to the ground (red near foot, mauve far foot).', font=font(20), fill=SUB)
    im.save(path)


def walk(path, fps=30, hold=4, cycles=4):
    K = 5; W, H = 1920, 1080
    n = cycles * 8
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-', '-c:v', 'libx264', '-crf', '14', '-pix_fmt', 'yuv420p', path], stdin=subprocess.PIPE)
    for i in range(n):
        nat = Image.new('RGB', (W // K, H // K), BG); d = ImageDraw.Draw(nat)
        d.rectangle([0, 176, W // K, H // K], fill=GRID)
        for x in range(0, W // K, 36): d.line([(x, 177), (x - 14, 215)], fill=rgb('c6b9a5'))
        for C, x0 in ((WOMAN, 14), (MAN, 74)):
            s = fig(C, i % 8).image(); nat.paste(s, (int(x0 + i * C['step'] - 32), 176 - 104), s)
        b = nat.resize((W, H), 0).tobytes()
        for _ in range(hold): p.stdin.write(b)
    p.stdin.close(); p.wait()


def checks():
    out = {}
    for C in (MAN, WOMAN):
        slide = over = 0.0; tops = []; knee = {}
        for f in range(16):
            J, Q = pose(C, f % 8), pose(C, (f + 1) % 8)
            tops.append(J['neck'][1])
            for n in ('near', 'far'):
                a, b = J['legs'][n], Q['legs'][n]; over = max(over, a['over'])
                h, k, q = a['hip'], a['knee'], a['ankle']; knee[a['ph']] = round(math.degrees(math.atan2(k[0] - h[0], h[1] - k[1]) - math.atan2(q[0] - k[0], k[1] - q[1])))
                if a['ph'] < 3:          # same heel stays planted
                    slide = max(slide, abs(a['piv'][0] - (b['piv'][0] + C['step'])))
                if a['ph'] == 3:         # hands over from heel to toe of the same flat foot
                    slide = max(slide, abs(a['piv'][0] + C['foot'] - (b['piv'][0] + C['step'])))
        px = fig(C, 'front').a; rows = np.where(px.any(1))[0]
        out[C['name']] = dict(foot_slide_px=round(slide, 3), leg_overreach_px=round(over, 2), knee_bend_deg_by_phase=[knee[i] for i in range(8)], body_bob_px=round(max(tops) - min(tops), 2), step_over_height=round(4 * C['step'] / C['H'], 3),
                              heads=round(C['H'] / C['head'], 2), drawn_front_px=int(rows[-1] - rows[0] + 1))
    return out


if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True)
    turnaround(o + '/01-turnaround.png'); keys(o + '/02-walk-keys.png'); walk(o + '/03-walk.mp4')
    c = checks(); json.dump(c, open(o + '/checks.json', 'w'), indent=1); print(json.dumps(c))
