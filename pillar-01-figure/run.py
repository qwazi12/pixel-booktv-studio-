"""Run cycle for the Pillar 01 characters. Usage: python3 run.py OUT_DIR

Eight drawings, two steps: contact, down, push-off, flight, then the same on the other leg.
Same bodies as the walk; only the poses change.
"""
import json, os, subprocess, sys
from figure import *
from sheets import BG, GRID, TXT, SUB, font

STEP = {'Man': 20, 'Woman': 19}                    # travel per drawing, px
HIPS = {0: -2.9, 1: -5.6, 2: -1.9, 3: 0.9}         # hip height against standing
LEAN = {'Man': 10, 'Woman': 8}
ARMS = {0: (-48, 40), 1: (-30, 58), 2: (2, 92), 3: (24, 114), 4: (31, 121), 5: (14, 104), 6: (-18, 70), 7: (-40, 48)}


def run_leg(C, ph):
    s, L, A, k = STEP[C['name']], C['foot'], C['ankle'], C['H'] / 96
    heel = 12.0 * k
    if ph <= 1:                                     # flat and planted, one step back per drawing
        ang = 5 if ph == 0 else 0
        a = math.radians(ang); hx = heel - ph * s
        return (hx + 2.4 * math.cos(a) - A * math.sin(a), 2.4 * math.sin(a) + A * math.cos(a)), ang, (hx, 0)
    if ph == 2:                                     # toe planted, driving off
        ang, tx = -36, heel + L - 2 * s
        a = math.radians(ang); hx, hy = tx - L * math.cos(a), -L * math.sin(a)
        return (hx + 2.4 * math.cos(a) - A * math.sin(a), hy + 2.4 * math.sin(a) + A * math.cos(a)), ang, (tx, 0)
    x, y, ang = {3: (-27, 18, -70), 4: (-22, 28, -92), 5: (-9, 27, -66), 6: (9, 20, -22), 7: (19, 13, 6)}[ph]
    return (x * k, y * k), ang, None


def run_pose(C, f):
    near, far = f % 8, (f + 4) % 8
    hip = (0.0, C['hip_c'] + C['bob'] + HIPS[f % 4] * C['H'] / 96)
    le = math.radians(LEAN[C['name']])
    J = dict(hip=hip, legs={}, arms={}, neck=(hip[0] + C['neck'] * math.sin(le), hip[1] + C['neck'] * math.cos(le)))
    for n, ph in (('near', near), ('far', far)):
        ank, ang, piv = run_leg(C, ph)
        fwd = math.cos(math.radians(ph * 45))        # +1 leg ahead, -1 leg behind
        h = (hip[0] + fwd * 1.0, hip[1])
        knee, over = ik(h, ank, C['thigh'], C['shin'])
        J['legs'][n] = dict(hip=h, knee=knee, ankle=ank, ang=ang, piv=piv, over=over, ph=ph)
        u, w = (math.radians(q) for q in ARMS[ph])
        sh = (J['neck'][0] - 1.2 - fwd * 2.0, J['neck'][1] - C['sh_drop'])
        el = (sh[0] + C['upper'] * math.sin(u), sh[1] - C['upper'] * math.cos(u))
        wr = (el[0] + C['fore'] * .92 * math.sin(w), el[1] - C['fore'] * .92 * math.cos(w))
        J['arms'][n] = dict(sh=sh, el=el, wr=wr, ang=ARMS[ph][1])
    return J


def draw(C, f, w=88):
    cv = Canvas(w, 108, w // 2, 104)
    draw_side(cv, dict(C, hand=C['hand'] * .72), run_pose(C, f))   # closed fist
    return cv


def keys(path):
    K, W, H = 3, 1920, 900
    im = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(im)
    for r, C in enumerate((MAN, WOMAN)):
        g = 390 + r * 430
        d.line([(20, g), (W - 20, g)], fill=SUB, width=2)
        for f in range(8):
            J = run_pose(C, f); cx = 125 + f * 238
            s = draw(C, f).image().resize((88 * K, 108 * K), 0); im.paste(s, (cx - 44 * K, g - 104 * K), s)
            for n in ('near', 'far'):
                p = J['legs'][n]['piv']
                if p: d.polygon([(cx + p[0] * K, g + 4), (cx + p[0] * K - 7, g + 17), (cx + p[0] * K + 7, g + 17)], fill=rgb('d23c2e') if n == 'near' else rgb('8d6f86'))
            d.text((cx - 60, g + 22), f"{f + 1} {('contact', 'down', 'push-off', 'flight')[f % 4]}", font=font(20), fill=TXT)
    d.text((20, 10), 'Eight run drawings. Triangles: the foot point fixed to the ground. No triangle means both feet are in the air.', font=font(20), fill=SUB)
    im.save(path)


def video(path, fps=24, hold=2, cycles=7):
    K, W, H = 5, 1920, 1080
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-', '-c:v', 'libx264', '-crf', '14', '-pix_fmt', 'yuv420p', path], stdin=subprocess.PIPE)
    for i in range(cycles * 8):
        cam = i * STEP['Man']                       # camera keeps pace with the man
        nat = Image.new('RGB', (W // K, H // K), BG); d = ImageDraw.Draw(nat)
        for x in range(-(cam // 2) % 96 - 96, W // K, 96): d.rectangle([x, 96, x + 5, 176], fill=rgb('dfd5c4'))
        d.rectangle([0, 176, W // K, H // K], fill=GRID)
        for x in range(-cam % 48 - 48, W // K + 48, 48): d.line([(x, 177), (x - 14, 215)], fill=rgb('c0b29b'), width=1)
        for C, x0, o in ((WOMAN, 265, 0), (MAN, 105, 0)):
            s = draw(C, i + o).image(); x = x0 + i * STEP[C['name']] - cam
            nat.paste(s, (x - 44, 72), s)
        b = nat.resize((W, H), 0).tobytes()
        for _ in range(hold): p.stdin.write(b)
    p.stdin.close(); p.wait()


def checks():
    out = {}
    for C in (MAN, WOMAN):
        s, slide, over, low, air, bend = STEP[C['name']], 0, -99, 99, [], {}
        for f in range(8):
            J, Q = run_pose(C, f), run_pose(C, (f + 1) % 8)
            ys = [min(y for _, y in foot_poly(C, J['legs'][n]['ankle'], J['legs'][n]['ang'])) for n in ('near', 'far')]
            low = min(low, *ys)
            if min(ys) > .5: air.append(f + 1)
            for n in ('near', 'far'):
                a, b = J['legs'][n], Q['legs'][n]; over = max(over, a['over'])
                h, k, q = a['hip'], a['knee'], a['ankle']
                bend[a['ph']] = round(math.degrees(math.atan2(k[0] - h[0], h[1] - k[1]) - math.atan2(q[0] - k[0], k[1] - q[1])))
                if a['ph'] == 0: slide = max(slide, abs(a['piv'][0] - b['piv'][0] - s))
                if a['ph'] == 1: slide = max(slide, abs(a['piv'][0] + C['foot'] - b['piv'][0] - s))
        out[C['name']] = dict(foot_slide_px=round(slide, 3), leg_overreach_px=round(max(over, 0), 2), lowest_foot_px=round(low, 2), airborne_drawings=air,
                              step_over_height=round(4 * s / C['H'], 2), bob_over_height=round((max(HIPS.values()) - min(HIPS.values())) / 96, 3), knee_bend_by_phase=[bend[i] for i in range(8)])
    return out


if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True)
    keys(o + '/04-run-keys.png'); video(o + '/05-run.mp4')
    c = checks(); json.dump(c, open(o + '/run-checks.json', 'w'), indent=1); print(json.dumps(c))
