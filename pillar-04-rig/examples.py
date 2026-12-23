"""Step 0.5 examples in pencil: skeleton, range of motion, posed figures, a full-body pickup. Usage: python3 examples.py OUT_DIR"""
import json, subprocess
from multiprocessing import Pool
from PIL import Image, ImageDraw
from rig import *
import run as R
import pencil as P
from pencil import Page, PAPER, smooth
from figure import pose as walk_pose, stand
from sheets import TXT, SUB, RED, font

BG = tuple(int(v) for v in PAPER - 8)
YAW = dict(side=0, q=50, front=90)
PLUM = {n: 1 for n in ('hips', *SPINE, 'neck', 'head')}


def proj(p, yaw):
    a = math.radians(yaw); return float(p[0] * math.cos(a) - p[2] * math.sin(a)), float(p[1])


def bone(pg, a, b, w, dark=.85, tone=0):
    """A bone: a long diamond, thick near its own joint, with a ball at the joint."""
    a, b = np.array(a), np.array(b); u = b - a; L = np.hypot(*u); r = w * .62
    pg.shape([(a[0] + r * math.cos(t), a[1] + r * math.sin(t)) for t in np.arange(0, 6.28, .7)], 0, dark=dark, width=2)
    if L < w: return
    u = u / L; v = np.array([-u[1], u[0]]); s = a + u * r; m = a + u * (r + min(L * .2, w * 1.4))
    pg.shape([tuple(s), tuple(m + v * w), tuple(b), tuple(m - v * w)], tone, curve=False, dark=dark, width=2)


def skeleton(pg, C, B, yaw=0, dark=.85, only=None):
    a = math.radians(yaw); near = lambda n: sum((B[n][0] + B[n][1]) @ np.array([math.sin(a), 0, math.cos(a)]) for _ in (0,))
    for n in sorted(only or B, key=near):
        b = n.split('.')[0]; w = dict(hips=1.7, neck=1.2, shoulder=1, hand=1, foot=1.1, toe=.7, thigh=2.2, shin=1.9, upper_arm=1.7, forearm=1.4).get(b, 1.6)
        bone(pg, proj(B[n][0], yaw), proj(B[n][1], yaw), w, dark, {'R': .32, 'L': .06}.get(n.partition('.')[2], .16))


def bones_sheet(path):
    w, h = 1800, 1180; pg = Page(w, h); K = 9.6; base = 1080; A = {'upper_arm.R': (0, 38, 0), 'upper_arm.L': (0, 38, 0), 'forearm.R': (8, 0, 0), 'forearm.L': (8, 0, 0), 'thigh.R': (0, 5, 0), 'thigh.L': (0, 5, 0)}
    A = flat(A); X = dict(front=440, q=1130, side=1590); B = ground(MAN, A)
    for v, x in X.items(): pg.at(x, base, K, tag=len(v)); pg.line([(-24, 0), (24, 0)], .4); skeleton(pg, MAN, B, YAW[v])
    im = pg.image(); d = ImageDraw.Draw(im); d.text((30, 22), 'The skeleton: one set of bones, seen from any side', font=font(34), fill=TXT)
    d.text((30, 68), 'Dark bones are the right side, light bones the left: always the character\'s own right and left.', font=font(21), fill=SUB)
    def tag(n, side, dy=0, t=.5):
        a, b = (np.array(proj(q, 90)) for q in B[n]); c = a + (b - a) * t; x, y = X['front'] + c[0] * K, base - c[1] * K; f = font(22); s = n.replace('_', ' '); tw = d.textlength(s, font=f)
        tx = 30 if side < 0 else 860 - tw; d.line([(tx + tw + 8 if side < 0 else tx - 8, y + dy), (x + side * 14, y)], fill=(170, 165, 165), width=2); d.text((tx, y + dy - 14), s, font=f, fill=TXT)
    for n in ('head', 'neck', 'spine3', 'spine2', 'spine1', 'hips', 'thigh.L', 'shin.L', 'foot.L'): tag(n, 1, dict(spine3=-14, spine2=-6, hips=12).get(n, 0))
    for n in ('shoulder.R', 'upper_arm.R', 'forearm.R', 'hand.R', 'thigh.R', 'shin.R', 'foot.R', 'toe.R'): tag(n, -1, {'shoulder.R': -26, 'foot.R': -14, 'toe.R': 16}.get(n, 0))
    for v, x, t in (('front', 440, 'Front'), ('q', 1130, 'Three-quarter'), ('side', 1590, 'Side')): d.text((x - d.textlength(t, font=font(24)) / 2, 1115), t, font=font(24), fill=TXT)
    im.save(path)


def range_sheet(path):
    """Each joint drawn at rest (dark) and at both ends of its range (light)."""
    base = {}; bent = {'upper_arm.R': (90, 0, 0)}
    L = [('neck', 0, 'side', 'Neck: nod', base, ('neck', 'head')), ('neck', 1, 'front', 'Neck: tilt', base, ('neck', 'head')), ('spine', 0, 'side', 'Spine: bend', base, (*SPINE, 'neck', 'head')), ('spine', 1, 'front', 'Spine: lean', base, (*SPINE, 'neck', 'head')),
         ('upper_arm.R', 0, 'side', 'Shoulder: forward and back', base, ('upper_arm.R', 'forearm.R', 'hand.R')), ('upper_arm.R', 1, 'front', 'Shoulder: out and across', base, ('upper_arm.R', 'forearm.R', 'hand.R')), ('forearm.R', 0, 'side', 'Elbow', bent, ('forearm.R', 'hand.R')), ('hand.R', 0, 'side', 'Wrist', {**bent}, ('hand.R',)),
         ('thigh.R', 0, 'side', 'Hip: forward and back', base, ('thigh.R', 'shin.R', 'foot.R', 'toe.R')), ('thigh.R', 1, 'front', 'Hip: out and across', base, ('thigh.R', 'shin.R', 'foot.R', 'toe.R')), ('shin.R', 0, 'side', 'Knee', base, ('shin.R', 'foot.R', 'toe.R')), ('foot.R', 0, 'side', 'Ankle', base, ('foot.R', 'toe.R'))]
    w, h, cols = 300, 330, 6; im = Image.new('RGB', (cols * (w + 14) + 14, 90 + 2 * (h + 62)), BG); D = ImageDraw.Draw(im)
    D.text((18, 18), 'How far each joint can go. Dark: at rest. Light: the two limits.', font=font(28), fill=TXT)
    for i, (j, ax, view, name, rest, mov) in enumerate(L):
        b = j.split('.')[0]; lo, hi = LIMITS[b][ax]; yaw = YAW[view]; pg = Page(2 * w, 2 * h); C = MAN
        def at(v):
            p = dict(rest)
            for q in (SPINE if j == 'spine' else (j,)): a = list((tuple(p.get(q, ())) + (0, 0, 0))[:3]); a[ax] = v / (3 if j == 'spine' else 1); p[q] = tuple(a)
            return solve(C, p)
        B0 = at(0); piv = proj(B0['spine1' if j == 'spine' else j][0], yaw); allp = [proj(q, yaw) for v in np.linspace(lo, hi, 9) for n in mov for q in at(v)[n]] + [proj(q, yaw) for n in mov for q in B0[n]] + [piv]
        x0, y0 = np.min(allp, 0) - 6; x1, y1 = np.max(allp, 0) + 6; K = min(2 * w / (x1 - x0), 2 * h / (y1 - y0), 12); pg.at(w - (x0 + x1) / 2 * K, h + (y0 + y1) / 2 * K, K, tag=i + 1)
        skeleton(pg, C, B0, yaw, .16)
        for v in (lo, hi):
            if v: skeleton(pg, C, at(v), yaw, .42, mov)
        skeleton(pg, C, B0, yaw, .95, mov)
        end = lambda v: np.array(proj(at(v)[mov[-1] if b != 'foot' else 'toe.R'][1], yaw)); pg.line([tuple(np.array(piv) + (end(v) - piv) * .8) for v in np.linspace(lo, hi, 25)], .6, 3)
        x, y = 14 + i % cols * (w + 14), 80 + i // cols * (h + 62); im.paste(pg.image().resize((w, h), Image.LANCZOS), (x, y)); D.text((x + 4, y + h + 5), name, font=font(18), fill=TXT); D.text((x + 4, y + h + 29), f'{lo}° to {hi}°', font=font(17), fill=RED)
    im.save(path)


# ---- poses, as numbers ------------------------------------------------------
sp = lambda v: {s: (v / 3,) for s in SPINE}
REST = flat({**sp(3), 'thigh.R': (3,), 'shin.R': (5,), 'thigh.L': (-3,), 'shin.L': (4,), 'upper_arm.R': (-5,), 'forearm.R': (14,), 'upper_arm.L': (2,), 'forearm.L': (16,), 'hand.R': (4,), 'hand.L': (4,)})
FEET = dict(R=7.5, L=-24.5)                         # where the balls of the feet stay during the pickup
ARMS0 = {'upper_arm.R': (-4,), 'forearm.R': (16,), 'upper_arm.L': (6,), 'forearm.L': (18,), 'hand.R': (4,), 'hand.L': (4,)}
KNEEL = dict(hip=(-10, 25), lean=80, arms={'upper_arm.R': (78,), 'forearm.R': (2,), 'hand.R': (0,), 'upper_arm.L': (112,), 'forearm.L': (58,), 'neck': (-28,)})
CROUCH = plant(MAN, KNEEL['hip'], KNEEL['lean'], FEET, KNEEL['arms'])[0]


POSES = [('Relaxed', 'Soft knees and elbows, never locked', REST, 'R', ('relaxed', 'relaxed'), None),
         ('Sitting', 'Hip and knee near 90', flat({**sp(6), 'thigh.R': (88,), 'shin.R': (90,), 'thigh.L': (84,), 'shin.L': (82,), 'upper_arm.R': (24,), 'forearm.R': (52,), 'upper_arm.L': (30,), 'forearm.L': (46,)}), 'R', ('relaxed', 'relaxed'), 'seat'),
         ('Low reach', 'Back heel lifts, weight stays between the feet', CROUCH, 'R', ('relaxed', 'relaxed'), None),
         ('Reaching up', 'Shoulder near its limit, spine helps', flat({**sp(-8), 'thigh.R': (4,), 'shin.R': (6,), 'thigh.L': (-6,), 'shin.L': (2,), 'upper_arm.R': (158,), 'forearm.R': (10,), 'upper_arm.L': (-8,), 'forearm.L': (18,), 'neck': (-20,)}), 'R', ('relaxed', 'open'), None),
         ('Pointing', 'Straight line from shoulder to fingertip', flat({**sp(4), 'thigh.R': (8,), 'shin.R': (9,), 'thigh.L': (-12,), 'shin.L': (4,), 'upper_arm.R': (84,), 'forearm.R': (3,), 'upper_arm.L': (-10,), 'forearm.L': (24,)}), 'R', ('relaxed', 'point'), None),
         ('Kick', 'Opposite arm swings forward', {**sp(-6), 'thigh.R': (68,), 'shin.R': (14,), 'foot.R': (-18,), 'thigh.L': (2,), 'shin.L': (6,), 'foot.L': (4,), 'upper_arm.R': (-42,), 'forearm.R': (24,), 'upper_arm.L': (58,), 'forearm.L': (40,)}, 'L', ('open', 'open'), None)]


def figure(pg, C, B, hands=('relaxed', 'relaxed'), held=None, **k): P.side(pg, C, joints(C, B), hands[0], hands[1], held, **k)


def pose_sheet(path):
    w, h, cols = 420, 400, 3; im = Image.new('RGB', (cols * (w + 16) + 16, 84 + 2 * (h + 66)), BG); D = ImageDraw.Draw(im); rep = {}
    D.text((18, 18), 'From numbers to drawing: every pose checked for joint limits and balance', font=font(28), fill=TXT)
    for i, (name, note, p, foot, hands, extra) in enumerate(POSES):
        C = WOMAN if i % 2 else MAN; pg = Page(2 * w, 2 * h); B = pickup_pose(16)[0][1] if p is CROUCH else ground(C, p, foot); K = 6.4; held = clamp(p)[1]; m, a, b = balance(C, B); rep[name] = dict(limits='ok' if not held else held, weight_over_feet=bool(a <= m <= b) if extra != 'seat' else 'on the seat')
        pg.at(w * (.32 if name == 'Kick' else .52), 2 * h - 50, K, tag=i + 1); pg.line([(-24, 0), (30, 0)], .4); skeleton(pg, C, B)
        pg.at(w * (1.2 if name == 'Kick' else 1.42), 2 * h - 50, K, tag=i + 20); pg.line([(-28, 0), (36, 0)], .4)
        if extra == 'seat': y = B['hips'][0][1] - 7.5; x = B['hips'][0][0]; [pg.shape([(x - 9 + u, 0), (x - 6 + u, 0), (x - 6 + u, y), (x - 9 + u, y)], .2, curve=False) for u in (0, 18)]; pg.shape([(x - 11, y), (x + 14, y), (x + 14, y + 2.5), (x - 11, y + 2.5)], .3, curve=False)
        figure(pg, C, B, hands)
        if extra != 'seat': pg.line([(m, 0), (m, 11)], .95, 5); pg.shape([(m - 1.5, 3), (m, 0), (m + 1.5, 3)], .9, curve=False)
        x, y = 16 + i % cols * (w + 16), 74 + i // cols * (h + 66); im.paste(pg.image().resize((w, h), Image.LANCZOS), (x, y)); D.text((x + 4, y + h + 6), name, font=font(20), fill=TXT); D.text((x + 4, y + h + 32), note, font=font(16), fill=SUB)
    im.save(path); return rep


# ---- full-body pickup: twelve drawings a second -----------------------------
UP = dict(hip=(-7, 48), lean=4, arms=ARMS0)
LOOK = dict(hip=(-7, 47.6), lean=10, arms={**ARMS0, 'neck': (32,)})
HOLD = dict(hip=(-6, 48), lean=4, arms={**ARMS0, 'upper_arm.R': (36,), 'forearm.R': (64,), 'neck': (22,)})
KEYS = [(0, UP, 0), (5, LOOK, 0), (16, KNEEL, 0), (21, KNEEL, 1), (33, HOLD, 1), (46, HOLD, 1)]


def pickup_pose(i):
    for (a, p, g), (b, q, k) in zip(KEYS, KEYS[1:]):
        if a <= i <= b:
            t = (i - a) / (b - a); t = t * t * (3 - 2 * t); m = lambda u, v: u + (v - u) * t
            return plant(MAN, tuple(m(u, v) for u, v in zip(p['hip'], q['hip'])), m(p['lean'], q['lean']), FEET, mix(p['arms'], q['arms'], t)), g + (k - g) * t


def pickup_frame(i, q=1):
    C = MAN; pg = Page(int(1920 * q), int(1080 * q)); (p, B), g = pickup_pose(i); K = 8.6 * q; base = 980 * q; m = i % 3
    hold = P.HD.blend(P.HD.POSES['relaxed'], P.grip()[0], g); J = joints(C, B); A = J['arms']['near']; c = P.HD.where((0, *P.grip()[2]), A['wr'], C['hand'] * 1.06, A['hand'] + 5, 28)
    def scarf(*_):
        n = 11; pts = [(c[0] - .3, c[1] + 2.2)] + [(c[0] + max(0, d - c[1] + 1) * .9, max(1.0, c[1] - d)) for d in np.linspace(0, 23, n)]
        S = np.array(smooth(pts, closed=False)); d = np.gradient(S, axis=0); d /= np.maximum(1e-6, np.hypot(*d.T))[:, None]; v = np.stack([-d[:, 1], d[:, 0]], 1) * 1.7
        pg.shape([tuple(t) for t in np.concatenate([S + v, (S - v)[::-1]])], .65, curve=False, ang=-35)
    pg.at(560 * q, base, K, tag=500 + m); pg.line([(-38, 0), (38, 0)], .4); skeleton(pg, C, B)
    pg.at(1330 * q, base, K, tag=520 + m); pg.line([(-40, 0), (46, 0)], .4); pg.hatch(pg.mask([[(-9, -2), (16, -2), (13, .4), (-6, .4)]]), .3, 40)
    J['arms']['near']['ang'] = A['hand']; near = g >= 1
    if near: P.side(pg, C, J, 'relaxed', 'relaxed', scarf, down=1 if i < 34 else .4)
    else:
        gx = REACH[0]; pg.shape([(gx - 9, 0), (gx - 6, 3.2), (gx - 1, REACH[1] + 1), (gx + 3, 4.6), (gx + 8, 2.4), (gx + 14, .4), (gx + 6, -1.2), (gx - 3, -1)], .65, ang=-35); P.side(pg, C, J, 'relaxed', hold, down=1)
    return pg


def _reach(): B = pickup_pose(16)[0][1]; A = joints(MAN, B)['arms']['near']; return P.HD.where((0, *P.grip()[2]), A['wr'], MAN['hand'] * 1.06, A['hand'] + 5, 28)
REACH = _reach()


def job(i): return pickup_frame(i).image().tobytes()


def pickup(path):
    n = 47; out = dict(hand_height_at_scarf=round(REACH[1], 2), foot_slide=0, weight_outside_feet=[], held_by_limits=[])
    x0 = None
    for i in range(n):
        (p, B), _ = pickup_pose(i); m, a, b = balance(MAN, B); x = B['foot.R'][1][0] + B['foot.L'][1][0]; x0 = x if x0 is None else x0; out['foot_slide'] = round(max(out['foot_slide'], abs(x - x0)), 3)
        if not a <= m <= b: out['weight_outside_feet'].append(i)
        if clamp(p)[1]: out['held_by_limits'].append((i, {k: [round(t) for t in v[0]] for k, v in clamp(p)[1].items()}))
    f = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1920x1080', '-r', '24', '-i', '-', '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', path], stdin=subprocess.PIPE)
    with Pool(6) as q:
        for b in q.imap(job, range(n)): f.stdin.write(b); f.stdin.write(b)
    f.stdin.close(); out['exit'] = f.wait(); return out


def motion_check():
    out = {}
    for C in (MAN, WOMAN):
        for name, fn in (('walk', walk_pose), ('run', R.run_pose)):
            bad = {}
            for i in range(8):
                for j, v in read(fn(C, i)).items():
                    lo, hi = LIMITS[j.split('.')[0]][0]
                    if not lo - .5 <= v <= hi + .5: bad.setdefault(j.split('.')[0], []).append((i + 1, round(v)))
            out[f'{C["name"]} {name}'] = bad or 'inside limits'
    return out


if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True)
    bones_sheet(o + '/01-skeleton.png'); range_sheet(o + '/02-range-of-motion.png'); r = pose_sheet(o + '/03-poses.png')
    bad, held = clamp({'shin.R': (-40,)}); print(json.dumps(dict(poses=r, backward_knee_asked_minus_40_drawn_at=bad['shin.R'][0], approved_motion=motion_check(), pickup=pickup(o + '/04-pickup.mp4')), indent=1, default=str))
