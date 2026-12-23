"""Step 0.7 examples: the whole body from any side, and runs that never repeat. Usage: python3 examples.py OUT_DIR   (needs ffmpeg)"""
import importlib.util, json, subprocess, sys
from multiprocessing import Pool
from gait import *
from sheets import TXT, SUB, RED, font
from PIL import Image, ImageDraw
from pencil import PAPER
import run as OLD
_p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'pillar-02-camera'); sys.path.insert(0, _p)
_s = importlib.util.spec_from_file_location('street', os.path.join(_p, 'examples.py')); ST = importlib.util.module_from_spec(_s); sys.modules['street'] = ST; _s.loader.exec_module(ST)
BG = tuple(int(v) for v in PAPER - 8)
WHO = {'Man': MAN, 'Woman': WOMAN}


def cell(a):
    """One figure in its own cell at double size."""
    w, h, K, x, who, pose_, facing, kw = a; pg = Page(2 * w, 2 * h); C = WHO[who]; y = 2 * h - 34
    pg.at(0, y, 6, tag=99); pg.trace(pg.px([(1, 0), (2 * w / 6 - 1, 0)]), .4, 2)
    if pose_[0] == 'rest': Q = at_rest(C)
    elif pose_[0] == 'old': Q = lift(C, OLD.run_pose(C, pose_[1]))
    else: Q, _ = Run(C, pose_[1], 4, pose_[2]).at(pose_[3]); Q = shifted(Q, -Q['hip'][0])
    pg.at(2 * w * x, y, 2 * K, tag=kw.pop('tag', 1)); person(pg, C, Q, facing, **kw); return pg.image()


def sheet(path, title, rows, w, h, sub=''):
    """rows: (label, [(image, caption)])"""
    n = max(len(r) for _, r in rows); im = Image.new('RGB', (n * (w + 10) + 20, 84 + len(rows) * (h + 62)), BG); d = ImageDraw.Draw(im); d.text((14, 12), title, font=font(27), fill=TXT); d.text((14, 48), sub, font=font(17), fill=SUB)
    for j, (lab, r) in enumerate(rows):
        y = 84 + j * (h + 62); d.text((14, y), lab, font=font(20), fill=TXT)
        for i, (p, c) in enumerate(r): x = 14 + i * (w + 10); im.paste(p.resize((w, h), Image.LANCZOS), (x, y + 28)); d.text((x + 4, y + h + 30), c, font=font(15), fill=SUB)
    im.save(path)


def moments(R, side=None, after=.3):
    """Landing, middle, push-off, flight for consecutive steps."""
    S = [s for s in R.S if s['t'] > after and (side is None or s['side'] == side)]; return S


# ---- video 1: both run side by side, and change on the way ----------------
SEC = 9; PLAN = {'Man': [(0, 'jog'), (2.6, 'jog'), (3.6, 'urgent'), (5.8, 'urgent'), (7.0, 'tired'), (10, 'tired')], 'Woman': [(0, 'jog'), (3.0, 'jog'), (3.9, 'urgent'), (6.2, 'urgent'), (7.6, 'jog'), (10, 'jog')]}
RUNS = {}


def runner(n, style, sec, seed, x0=0):
    k = (n, str(style), sec, seed, x0)
    if k not in RUNS: RUNS[k] = Run(WHO[n], style, sec, seed, x0)
    return RUNS[k]


def side_by_side(i):
    t = i / 24; m, w = runner('Man', PLAN['Man'], SEC, 4, 105), runner('Woman', PLAN['Woman'], SEC, 9, 20); mid = lambda t: (float(m.X(t)) + float(w.X(t))) / 2
    cam = sum(mid(t + d) for d in np.linspace(-.5, .5, 9)) / 9 + 8; K, g = 6.3, 860; pg = Page(); pg.at(0, g, 6, tag=99); pg.trace(pg.px([(-6, 0), (330, 0)]), .45, 2)
    for j in range(int((cam - 200) // 48), int((cam + 200) // 48) + 1): pg.at((j * 48 - cam) * K + 960, g + 16, K, fade=.6, tag=800 + j % 7); pg.line([(0, 0), (-7, -11)], .6)
    for C, R, f in ((MAN, m, 'M'), (WOMAN, w, 'W')):
        Q, _ = R.at(t); x = Q['hip'][0]; e = mood('Neutral')
        hard = (R.style(t)['speed'] - 165) / 85
        e = between(mood('Neutral'), mood('Determined', drop=.35, lift=.1, teeth=.4, press=0), float(np.clip(hard, 0, 1)))
        if f == 'M': e = between(e, mood('Pain', open=.75, drop=.7, wrinkle=.2, teeth=.3), float(np.clip((t - 5.9) / 1.2, 0, 1)) * .75)
        pg.at((x - cam) * K + 960, g + (0 if f == 'W' else -26), K, tag=i // 2 % 3 + (1 if f == 'M' else 11)); person(pg, C, shifted(Q, -x), 90, e)
    return pg.image().tobytes()


# ---- video 2: one shot: she walks, turns toward us, stops, sees us, waves -----
def direction(f): a = math.radians(f); return np.array([math.sin(a), -math.cos(a)])


def spot(C, Q, fc, root, w, q, toe):
    """Ground point under the heel or toe of one foot, in the world. w: walk phase and pivot of each foot."""
    l = Q['legs'][q]; ph, p = w[q]; x = (p[0] if ph < 4 else p[0] - C['foot']) + (C['foot'] if toe else 0); r = math.radians(fc)
    return root + l['ankle'][0] * direction(fc) + l['ankle'][2] * np.array([-math.cos(r), -math.sin(r)]) + (x - l['ankle'][0]) * direction(fc + l['yaw'])


HEAD = [90, 90, 90, 90, 88, 84, 78, 71, 64, 57, 50, 44, 38, 33, 29, 26, 24, 24, 24, 24]


def path():
    """Walk drawings placed so the planted foot never moves while the body turns over it. A foot keeps the direction it landed in."""
    C = WOMAN; P = []; land = {}
    for j in range(16):
        J = FG.pose(C, j % 8); Q = lift(C, J); fc = HEAD[j]; w = {q: (J['legs'][n]['ph'], J['legs'][n]['piv']) for q, n in (('R', 'near'), ('L', 'far'))}
        for q in 'RL':
            ph = w[q][0]
            if ph == 0 or q not in land: land[q] = fc
            Q['legs'][q]['yaw'] = (land[q] if ph <= 4 else land[q] + (HEAD[j + 8 - ph] - land[q]) * (ph - 4) / 4) - fc
        root = np.array([20.0, 60.0])
        if P: Q0, f0, r0, w0 = P[-1]; q = next(q for q in 'RL' if w0[q][0] <= 3); toe = w0[q][0] == 3; root = spot(C, Q0, f0, r0, w0, q, toe) - spot(C, Q, fc, np.zeros(2), w, q, toe)
        P.append((Q, fc, root, w))
    return P


def arm_to(C, sh, el, wr, u, v, t, th=None):
    """Swing an arm toward new directions without changing its length."""
    a, b = unit(el - sh), unit(wr - el); a, b = unit(a + (u - a) * t), unit(b + (v - b) * t); el = sh + a * C['upper']; return dict(sh=sh, el=el, wr=el + b * C['fore'], th=th)


ease = lambda t, a, b: (lambda v: v * v * (3 - 2 * v))(min(1, max(0, (t - a) / (b - a))))


def meet_plan():
    """(kind, number, frames held). The walk keeps its 8 drawings a second; the acting gets 12."""
    return [('walk', j, 3) for j in range(15)] + [('stop', j, 3) for j in range(1, 5)] + [('act', j, 2) for j in range(48)]


WALK = None


def meet(a):
    global WALK
    kind, j = a; C = WOMAN; WALK = WALK or path(); f = ST.Shot(ST.Cam(86, 84, 1.12, 420, 62), 6); e, hands = mood('Content', lookx=.2), {}
    if kind == 'walk':
        Q, fc, root, _ = WALK[j]; hy = -10 * ease(j, 4, 9) - 12 * ease(j, 8, 13); Q['head'] = (hy, -2 * math.sin(j * math.pi / 2), 0); e = mood('Content', lookx=-.2 * ease(j, 4, 9)); n = j % 8 + 1
    else:
        Q0, fc, root, _ = WALK[14]; R = at_rest(C); ball = lambda q: 1; s = j / 4 if kind == 'stop' else 1; s = s * s * (3 - 2 * s); R['legs']['L'], R['legs']['R'] = dict(R['legs']['L']), dict(R['legs']['R'])
        keep = 'R' if FG.pose(C, 14 % 8)['legs']['near']['ph'] <= 4 else 'L'; Q = blend_pose(Q0, R, s); dirn = direction(fc); r = math.radians(fc); right = np.array([-math.cos(r), -math.sin(r)]); at = lambda Q: Q['legs'][keep]['ankle'][0] * dirn + Q['legs'][keep]['ankle'][2] * right; root = root + at(Q0) - at(Q)
        Q['legs'][keep]['ang'] = 0
        for q in 'RL':                                               # solve the legs again so no bone changes length on the way
            l = Q['legs'][q]; l['yaw'] = Q0['legs'][q].get('yaw', 0) * (1 if q == keep else 1 - s); k2, _ = FG.ik(l['hip'][:2], l['ankle'][:2], C['thigh'], C['shin']); l['knee'] = V3(*k2, l['knee'][2])
        Q['head'] = (-22 * (1 if kind == 'stop' else 1), 0, 0); n = j % 3 + 1
    if kind == 'act':
        see, up, down = ease(j, 5, 9), ease(j, 12, 18), ease(j, 38, 44); w = up * (1 - down); brt = math.sin(j * .45) * .25
        Q['head'] = (-22 - 2 * see, -4 * ease(j, 0, 4) * (1 - see) + 3 * see - 2 * w, -7 * w); Q['chest'] = (-10 * see - 2 * w, -C['lean'] + 1.5 * w, 2.5 * w); Q['pel'] = (-3 * see, 0, -2 * w)
        for q in 'RL': Q['arms'][q]['sh'] = Q['arms'][q]['sh'] + V3(0, brt + .9 * see * (1 - ease(j, 10, 16)) + (1.6 * w if q == 'R' else 0), 0)
        sw = math.sin((j - 16) * 2 * math.pi / 8) * ease(j, 15, 18) * (1 - ease(j, 35, 38)); A = Q['arms']['R']; bend_ = math.radians(6 + 20 * sw); Q['arms']['R'] = arm_to(C, A['sh'], A['el'], A['wr'], unit(V3(.35, -.45, .82)), unit(V3(.22, math.cos(bend_), math.sin(bend_))), w, unit(V3(1, .0, 0) * (1 - w) + V3(-.1, .1, -1) * w))
        hands['R'] = HD.blend(LOOSE, HD.POSES['open'], ease(j, 12, 16) * (1 - ease(j, 41, 46)))
        e = between(mood('Content', lookx=-.2), mood('Surprise', drop=.35, wide=-.2, open=1.35, lookx=0), ease(j, 4, 7)); e = between(e, mood('Joy'), ease(j, 9, 13)); e = between(e, mood('Content', corner=.75, cheek=.5), ease(j, 38, 44))
        if j in (3, 9, 27, 41): e['open'] = (0, 0)
    X, Z = root; f.shadow(X, Z, 13); f.plane(X, Z, tag=n * 10); person(f, C, Q, fc, e, hands=hands); return f.image().tobytes()


def meet_checks():
    """How far a planted foot moves on the ground while she walks and turns."""
    P = path(); return round(max(float(np.linalg.norm(spot(WOMAN, *a, q, t) - spot(WOMAN, *b, q, t))) for a, b in zip(P[:14], P[1:15]) for q in 'RL' if a[3][q][0] <= 3 for t in ([True] if a[3][q][0] == 3 else [False])), 4)


# ---- video 3: The Scarf, with the new body -------------------------------
class NewShot(ST.Shot):
    def person(self, C, x, view='side', J=None, z=0, flip=False, n=1, hands=('open', 'open'), held=None, Q=None, facing=None, e=None, look=0, down=0, brow=0, smile=0, **k):
        self.shadow(x, z); self.plane(x, z, tag=n * 100 + (1 if C is MAN else 2)); fc = facing if facing is not None else {'side': 90, 'q': 35, 'front': 0, 'back': 180}[view] * (-1 if flip else 1)
        e = e or mood('Neutral', lookx=look, looky=-down, inner=brow, outer=brow, corner=smile, cheek=.7 * smile); Q = Q or (lift(C, J, swap=flip) if J else at_rest(C))
        grab = None if not held else ('R', lambda S, size: self.scarf(*S([(0, *P_grip()[2])])[0], *held)); person(self, C, Q, fc, e, held=grab)


def P_grip(): return HD_GRIP()


def shot1(i):
    f = NewShot(ST.Cam(110, 88, .8, 620, 84)); J = FG.pose(WOMAN, i % 8); wx = 60 + i * WOMAN['step']; go = 9; f.person(MAN, -72 + i * MAN['step'], J=FG.pose(MAN, i % 8), n=i % 8 + 1)
    if i < go: f.person(WOMAN, wx, J=J, n=i % 8 + 1, held=('held', 0)); return f
    fall = min(1, (i - go) / 4); f.plane(60 + go * WOMAN['step'] + 4, tag=300 + i); f.scarf(0, 46 * (1 - fall ** 2), 'ground' if fall > .7 else 'held'); f.person(WOMAN, wx, J=J, n=i % 8 + 1); return f


def close(C, x, s, hor, Q, facing, e, n, cx=None): f = NewShot(ST.Cam(x if cx is None else cx, 88 if C is MAN else 82, s, 400, hor)); f.person(C, x, Q=Q, facing=facing, e=e, n=n); return f


def shot3(i):                                                        # he sees it, looks after her, decides. 12 drawings a second
    a, b, c = ease(i, 2, 6), ease(i, 9, 14), ease(i, 16, 19); Q = at_rest(MAN, (8 * a + 38 * b, -20 * a + 21 * b + 2 * c, -3 * a + 3 * b)); Q['chest'] = (10 * b, -MAN['lean'] - 3 * a - 2 * c, 0)
    e = between(mood('Neutral'), mood('Surprise', drop=.25, looky=-1, wide=0, open=1.25), a); e = between(e, mood('Fear', drop=.15, lookx=.6, looky=0, open=1.2, furrow=.5), b); e = between(e, mood('Determined', lookx=.5), c)
    if i in (8, 9): e['open'] = (0, 0)
    return close(MAN, 20, 4.6 + .055 * i, 86, Q, 14, e, i % 3 + 1)


CHASE = [(0, dict(STYLES['urgent'], speed=205, lean=15)), (.7, 'urgent'), (1.6, 'sprint'), (4, 'sprint')]


def shot4(i):                                                        # 24 drawings a second, every step its own
    R = runner('Man', CHASE, 2.5, 6, 100); t = i / 24; Q, _ = R.at(t); x = Q['hip'][0]; cam = 128 + 238 * t + 14 * t * t; f = NewShot(ST.Cam(cam, 84, 1.05, 420, 72))
    f.person(MAN, x, Q=shifted(Q, -x), facing=90, e=mood('Determined', drop=.3, lift=.1, press=0, teeth=.4), n=i // 2 % 3 + 1, held=('trail', i * .65))
    for k in range(-1, 12): f.lamp(40 + k * 330, tag=8000 + k * 10)
    return f


def shot5(i):                                                        # he arrives behind her and holds it out; she turns round, sees it, reaches. 12 a second
    g, tn, h = ease(i, 0, 6), ease(i, 5, 13), ease(i, 15, 21); f = NewShot(ST.Cam(430, 84, 2, 420, 62)); m = i % 3 + 1; J = ST.reach(MAN, 8 + 40 * g, 20 + 58 * g)
    K = ST.reach(WOMAN, 6 + 36 * h, 14 + 50 * h, 'far'); Q = lift(WOMAN, K, swap=True); lead = ease(i, 3, 10); fc = 90 - 172 * tn; Q['head'] = (max(-60, -172 * (lead - tn)), -9 * ease(i, 11, 14) * (1 - .6 * h), 0); Q['chest'] = (-24 * math.sin(math.pi * tn) - 5 * h, -WOMAN['lean'] - 2 * h, 0)
    e = between(mood('Neutral'), mood('Surprise', drop=.5, looky=-.5), ease(i, 11, 14)); e = between(e, mood('Joy', drop=.3), ease(i, 17, 21))
    if i in (6, 7): e['open'] = (0, 0)
    f.person(WOMAN, 462, Q=Q, facing=fc, e=e, n=m); f.person(MAN, 400, J=J, n=m, held=('held', 0), e=mood('Content', lookx=.3)); return f


def shot6(i):
    a, b = ease(i, 5, 11), ease(i, 8, 14); Q = at_rest(WOMAN, (-14 - 16 * a, -14 + 16 * a, -5 * b)); Q['chest'] = (-8 * a, -WOMAN['lean'], 0)
    for q in 'RL': Q['arms'][q]['sh'] = Q['arms'][q]['sh'] + V3(0, .9 * b, 0)
    e = between(mood('Content', looky=-.8, corner=.2), mood('Joy', lookx=-.5), b); e['open'] = (0, 0) if i in (5, 6, 19) else e['open']; return close(WOMAN, 466, 5, 86, Q, 0, e, i % 3 + 1, 460)


old = lambda n: (lambda i: getattr(ST, n)(i))
SHOTS = [(shot1, 2.75, 8), (old('shot2'), 1.0, 8), (shot3, 2.0, 12), (old('pickup'), 1.875, 8), (shot4, 2.0, 24), (shot5, 2.25, 12), (old('handover'), 2.125, 8), (shot6, 2.0, 12)]


def scarf(a): ST.Shot = NewShot; return SHOTS[a[0]][0](a[1]).image().tobytes()


def go(j): return globals()[j[0]](j[1])


def film(q, path_, fn, jobs):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1920x1080', '-r', '24', '-i', '-', '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', path_], stdin=subprocess.PIPE)
    for (_, hold), b in zip(jobs, q.imap(fn, [j for j, _ in jobs])):
        for _ in range(hold): p.stdin.write(b)
    p.stdin.close(); return p.wait()


def stills(q, o):
    J = [('cell', (200, 330, 2.75, .5, w, ('rest',), f, dict(tag=i + 1, e=mood('Content')))) for w in WHO for i, f in enumerate((-90, -45, 0, 45, 90, 135, 180))]; I = q.map(go, J)
    sheet(o + '/01-whole-body.png', 'One solid body per character, with the new head', [(w, [(I[r * 7 + i], c) for i, c in enumerate(('Facing left', 'Three-quarter left', 'Front', 'Three-quarter right', 'Facing right', 'Three-quarter back', 'Back'))]) for r, w in enumerate(WHO)], 200, 330, 'The same drawing code for every view: nothing is redrawn by hand for a new angle')
    R = Run(MAN, 'panic', 5, 5); S = moments(R, 'R')[:6]; J = [('cell', (230, 290, 2.35, .5, 'Man', ('old', 2), 90, dict(tag=1))) for _ in S] + [('cell', (230, 290, 2.35, .5, 'Man', ('run', 'panic', 5, s['t'] + s['tc'] * .95), 90, dict(tag=i + 1, e=mood('Fear')))) for i, s in enumerate(S)]; I = q.map(go, J)
    sheet(o + '/02-same-moment-six-strides.png', 'The same moment, the right foot pushing off, in six strides in a row', [('Before: one stride copied', [(I[i], f'Stride {i + 1}') for i in range(6)]), ('Now: a panicked run, every stride worked out on its own', [(I[6 + i], f"Step {s['v'] * s['T'] / MAN['H']:.2f} heights, {s['T']:.2f} s") for i, s in enumerate(S)])], 230, 290, 'Step length is measured in body heights')
    rows, J = [], []
    for n, w, m, note in (('jog', 'Woman', 'Content', 'Jog: easy, upright, arms low'), ('urgent', 'Man', 'Determined', 'Urgent: longer steps, more lean'), ('sprint', 'Man', 'Determined', 'Sprint: knees high, arms driving'), ('tired', 'Man', 'Pain', 'Tired: feet barely leave the ground, head drops'), ('panic', 'Woman', 'Fear', 'Panic: upright, uneven, shoulders twisting')):
        R = Run(WHO[w], n, 4, 3); a, b = moments(R)[:2]; T = [a['t'], a['t'] + a['tc'] * .5, a['t'] + a['tc'], a['t'] + a['tc'] + a['f'] * .5, b['t'], b['t'] + b['tc'] * .5, b['t'] + b['tc'], b['t'] + b['tc'] + b['f'] * .5]; e = mood(m, open=.7) if m == 'Pain' else mood(m)
        J += [('cell', (190, 230, 1.95, .5, w, ('run', n, 3, t), 90, dict(tag=i + 1, e=e))) for i, t in enumerate(T)]; rows.append((note, ['Land', 'Middle', 'Push off', 'In the air'] * 2))
    I = q.map(go, J); sheet(o + '/03-kinds-of-run.png', 'Five kinds of run from one system', [(n, [(I[r * 8 + i], c) for i, c in enumerate(cs)]) for r, (n, cs) in enumerate(rows)], 190, 230, 'A scene can move between them inside one shot')


if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True); only = sys.argv[2:]; v = {}
    with Pool(6) as q:
        if not only or 'stills' in only: stills(q, o)
        if not only or 'run' in only: v['run'] = film(q, o + '/04-running.mp4', side_by_side, [(i, 1) for i in range(SEC * 24)])
        if not only or 'meet' in only: v['meet'] = film(q, o + '/05-walk-turn-wave.mp4', meet, [((k, j), h) for k, j, h in meet_plan()])
        if not only or 'scarf' in only: v['scarf'] = film(q, o + '/06-the-scarf.mp4', scarf, [((n, i), 24 // r) for n, (_, s, r) in enumerate(SHOTS) for i in range(round(s * r))])
    c = dict(video_exit=v, walk_and_turn_foot_slide=meet_checks(), runs={f'{n} {C["name"]}': check(Run(C, n, 4, 3), 4) for n in STYLES for C in (MAN, WOMAN)}, side_by_side={n: check(Run(WHO[n], PLAN[n], SEC, s, x), SEC) for n, s, x in (('Man', 4, 105), ('Woman', 9, 20))}, chase=check(Run(MAN, CHASE, 2.5, 6, 100), 2)); json.dump(c, open(o + '/checks.json', 'w'), indent=1)
    worst = [r for r in (*c['runs'].values(), *c['side_by_side'].values(), c['chase'])]; print(json.dumps(dict(video_exit=v, turn_slide=c['walk_and_turn_foot_slide'], slide=max(r['slide'] for r in worst), ankle=max(r['ankle'] for r in worst), over=max(r['over'] for r in worst), under=min(r['under'] for r in worst), knee=[min(r['knee'][0] for r in worst), max(r['knee'][1] for r in worst)], point=min(r['point'] for r in worst), jump=max(r['jump'] for r in worst))))
