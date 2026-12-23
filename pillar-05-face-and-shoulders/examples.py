"""Step 0.6 examples in pencil: head angles, expressions, shoulders and arms. Usage: python3 examples.py OUT_DIR   (video needs ffmpeg)"""
import json, subprocess
from multiprocessing import Pool
from face import *
import hands as HD
from sheets import TXT, SUB, font
from PIL import Image, ImageDraw
from pencil import PAPER

BG = tuple(int(v) for v in PAPER - 8)
MIX = [('Horror', 'Fear eyes, disgust mouth', mood(('Fear', 'eyes'), ('Disgust', 'mouth'), drop=.5)), ('Nervous smile', 'Fear eyes, smiling mouth', mood(('Fear', 'eyes'), ('Joy', 'mouth'), drop=.15, cheek=.3)),
       ('Delight', 'Surprise eyes, joy mouth', mood(('Surprise', 'eyes'), ('Joy', 'mouth'))), ('Betrayed', 'Sad eyes, angry mouth', mood(('Sadness', 'eyes'), ('Anger', 'mouth'), looky=0))]
NOTE = {'Neutral': 'Nothing pulled', 'Content': 'Corners up, cheeks a little', 'Joy': 'Cheeks push the lower lids up', 'Surprise': 'Everything opens, jaw drops', 'Fear': 'Brows up and together, eyes wide', 'Sadness': 'Inner brows up, corners down', 'Anger': 'Inner brows down, lips pressed', 'Disgust': 'Nose wrinkles, upper lip lifts',
        'Pain': 'Eyes squeezed, teeth show', 'Doubt': 'One brow up, one eye narrow', 'Smirk': 'One corner, one cheek', 'Determined': 'Low brows, steady mouth'}


def sheet(path, title, cells, cols, w, h, texth=56):
    rows = (len(cells) + cols - 1) // cols; im = Image.new('RGB', (cols * (w + 16) + 16, 74 + rows * (h + texth) + 8), BG); d = ImageDraw.Draw(im); d.text((20, 20), title, font=font(26), fill=TXT)
    for i, (p, a, b) in enumerate(cells):
        x, y = 16 + i % cols * (w + 16), 74 + i // cols * (h + texth); im.paste(p.resize((w, h), Image.LANCZOS), (x, y)); d.text((x + 4, y + h + 5), a, font=font(18), fill=TXT); d.text((x + 4, y + h + 28), b, font=font(15), fill=SUB)
    im.save(path)


def one(a):
    """A bust in its own cell, drawn at double size."""
    w, h, K, x, y, who, kw = a; pg = Page(2 * w, 2 * h); C = MAN if who == 'Man' else WOMAN; pg.at(2 * w * x, 2 * h * y, K, tag=kw.get('tag', 1)); bust(pg, C, **kw); return pg.image()


def build(a):
    k, yaw, pitch, who = a; w, h = 300, 330; pg = Page(2 * w, 2 * h); C = MAN if who == 'Man' else WOMAN; man = C is MAN; K = 34; pg.at(w * .98, h * 1.62, K, tag=k + 1); M = rot(yaw, pitch); e = mood('Content')
    if k == 4: bust(pg, C, (yaw, pitch, 0), e, body=yaw * .5, low=-7); return pg.image()
    D = Drawing(pg, (-9, -7, 9, 17)); piv = (0, 3.4, -1.4)
    if k == 1:
        D.add('head', lambda p: ell(p, (0, 8.35, -.55), (4.7, 4.75, 4.95)), M, piv); D.cover(); D.edges(dark=.8)
        circle = lambda f: [f(t) for t in np.linspace(0, 2 * math.pi, 60)]; c, R = np.array([0, 8.35, -.55]), np.array([4.7, 4.75, 4.95]) * 1.005
        D.line(np.array(circle(lambda t: c + R * (0, math.sin(t), math.cos(t)))), 'head', .7); D.line(np.array(circle(lambda t: c + R * (math.sin(t) * .94, -.337, math.cos(t) * .94))), 'head', .7)
    else:
        D.add('neck', lambda p: cap(p, (0, -9, -2.4), (0, 3.6, -1), 3, 2.6), rot(yaw * .5)); add_head(D, C, M, e); D.cover()
        if k == 2: ink_head(D, C, e, guides='only', plain=True)
        else: ink_head(D, C, e, guides=True, plain=True)
        D.edges()
    return pg.image()


def shoulder(a):
    """Mannequin: collarbones, and the shoulder cap hatched over the ball of the arm."""
    turn, kw = a; w, h = 300, 250; pg = Page(2 * w, 2 * h); pg.at(w * kw.pop('x', 1), h * 1.08, 9.0, tag=3); D, G, B = bust(pg, MAN, (turn, 0, 0), {}, body=turn, plain=True, low=-32, half=50, high=33, **kw); k, J = G
    for i, (sh, el, d, *_) in enumerate(J):
        s = (-1, 1)[i]; m, p = D.own(f'arm{i}'); t = (p - sh) @ d; out = (p[..., 0] - sh[0]) * s; D.tone(m & (t < 5.2 - np.abs(p[..., 2] - sh[2]) * .9) & (t > -4.5), .42, -35)
        near = np.array([s * 1.0, -6.0 * k, 3.4]); end = sh + (-s * .8, 1.9 * k, 1.0); Q = np.array([near + (end - near) * u + (0, .35 * math.sin(3.14 * u), .7 * math.sin(3.14 * u)) for u in np.linspace(0, 1, 14)]); q = Q @ B.T
        front = [z > -.5 for z in q[:, 2]]; run = [tuple(v[:2]) for v, f in zip(q, front) if f]
        if len(run) > 2 and math.cos(math.radians(turn)) > -.5: pg.line(run, .95, 5, wob=.5)
    for i, (sh, el, d, *f) in enumerate(J):
        if f: q = B @ (el + f[0] * MAN['fore']); u = B @ f[0]; HD.draw(pg, (q[0], q[1]), 7.6, HD.POSES['relaxed'], math.degrees(math.atan2(u[0], -u[1])), 28, 0, i == 0, TONE['Man']['skin'], wrist=.12)
    return pg.image()


def armstep(a):
    k, bend = a; w, h = 300, 330; pg = Page(2 * w, 2 * h); pg.at(w * (.95 if not bend else .7), h * (.30 if not bend else .55), 13.6, tag=k + 5); E = np.array; sh = E([0, 0, 0.]); el = E([-.8, -16, 0.]) if not bend else E([-1.5, -15.5, 0.]); d = E([.16, -1, 0.]) if not bend else E([.97, -.22, 0.]); d = d / np.linalg.norm(d); wr = el + d * 14.5; u = (el - sh) / np.linalg.norm(el - sh); v = E([-u[1], u[0], 0])
    D = Drawing(pg, (-8, -36, 22, 7)); I = np.eye(3)
    ball = lambda p: ell(p, (0, -.2, 0), (4.0, 4.3, 3.6)); up = lambda p: cap(p, sh + u * 3, el - u * 1, 3.1, 2.6); elb = lambda p: ell(p, el, (2.6, 2.6, 2.5)); egg = lambda p: cap(p, el + d * 2.5, el + d * 6.2, 2.85, 2.5); thin = lambda p: cap(p, el + d * 6, wr, 2.3, 1.6)
    if k == 1:
        pg.line([tuple(sh[:2]), tuple(el[:2]), tuple(wr[:2])], .85, curve=False)
        for q in (sh, el, wr): pg.shape([(q[0] + .9 * math.cos(t), q[1] + .9 * math.sin(t)) for t in np.arange(0, 6.28, .5)], 0)
    elif k == 2:
        for i, f in enumerate((thin, egg, up, elb, ball)): D2 = Drawing(pg, (-8, -36, 22, 7), tag=i); D2.add('a', f, I); D2.edges(.6, 3)
    else:
        cl = .3 if k == 4 else 0
        def whole(p):
            f = join(up(p), ball(p), 1.2); f = join(f, elb(p), 1.0); g = join(egg(p), thin(p), 1.6); return join(f, g, .5 if bend else .9) - cl
        D.add('a', whole, I); D.cover(); m, p = D.own('a')
        if k == 4: D.tone(m, TONE['Man']['top']); D.shade()
        D.edges()
        for q in ([sh + v * 3.6 + u * 1, sh + u * 5.6 + v * .5, sh - v * 3.4 + u * 2.6], [el - v * 2.4 - u * 1.4, el + d * 1.6 + v * .2, el + v * 2.2 - u * .6]): pg.line([tuple(x[:2]) for x in q], .5 if k == 3 else .4)
        if k == 4: c = wr - d * 1.2; n = E([-d[1], d[0], 0]); pg.line([tuple((c + n * 1.9)[:2]), tuple((c + d * .5)[:2]), tuple((c - n * 1.9)[:2])], .6)
    HD.draw(pg, tuple(wr[:2]), 8.2, HD.POSES['relaxed'], math.degrees(math.atan2(d[0], -d[1])), 40 if bend else 28, wrist=.1, tone=0 if k < 4 else TONE['Man']['skin'], dark=.6 if k < 3 else .85); return pg.image()


# ---- acting test: no words, only the head, face and shoulders -------------
KEYS = [(0, mood('Content', lookx=.5), (32, 0, 0), 22, 0), (9, mood('Content', lookx=.5), (30, 1, 2), 22, 0), (13, mood('Neutral', looky=-1, inner=.3), (18, -8, 0), 14, 0), (17, mood('Neutral', looky=-1, inner=.6, furrow=.4), (8, -24, 0), 8, .1), (25, mood('Neutral', looky=-1, inner=.6, furrow=.5), (6, -25, 2), 8, .1),
        (29, mood('Fear', lookx=-1, drop=.1), (-10, -8, 0), 2, .5), (33, mood('Fear', lookx=-.8, drop=.1), (-42, 0, 0), -14, .55), (40, mood('Fear', lookx=-.9, drop=.1), (-45, 1, 0), -15, .55), (43, mood('Sadness', lookx=.9, looky=0, open=1), (-32, -6, 0), -10, .5), (49, mood('Sadness', lookx=.7, looky=0, open=1), (40, 0, 0), 14, .5), (56, mood('Sadness', lookx=.7, looky=-.3), (42, -3, 0), 15, .4),
        (59, mood('Surprise', lookx=-.8), (32, 2, 0), 12, .7), (63, mood('Surprise', lookx=-.2), (-14, 4, 0), -3, .8), (69, mood('Surprise', lookx=-.2), (-16, 3, 0), -4, .65), (73, mood(('Surprise', 'eyes'), ('Content', 'mouth'), looky=-.7, lookx=-.2), (-16, -9, 0), -4, .3), (78, mood(('Surprise', 'eyes'), ('Content', 'mouth'), looky=-.7, open=1.1, lookx=-.2), (-16, -11, 0), -4, .1),
        (83, mood('Joy', lookx=-.2), (-18, 2, -5), -5, .25), (92, mood('Joy', lookx=-.2), (-18, 3, -7), -5, 0), (98, mood('Content', lookx=-.2), (-16, -4, -5), -5, -.1), (108, mood('Content', lookx=-.2), (-16, -2, -5), -5, -.1)]
BLINK = {12, 30, 45, 60, 75, 96}


def act_pose(i):
    for a, b in zip(KEYS, KEYS[1:]):
        if a[0] <= i <= b[0]:
            t = (i - a[0]) / (b[0] - a[0]); t = t * t * (3 - 2 * t); m = lambda u, v: u + (v - u) * t; turn = [m(u, v) for u, v in zip(a[2], b[2])]
            turn[1] -= min(9, abs(b[2][0] - a[2][0]) * .13) * math.sin(math.pi * t)                     # the head dips through a turn: an arc, not a slide
            e = between(a[1], b[1], t)
            if i in BLINK: e['open'] = (0, 0); e['low'] = (.3, .3)
            return e, turn, m(a[3], b[3]), m(a[4], b[4])


def act_frame(i):
    e, turn, body, lift = act_pose(i); pg = Page(1920, 1080); pg.at(960, 730, 34, tag=i % 3 + 1); bust(pg, WOMAN, turn, e, body=body, lift=(lift, lift), tag=i % 3 + 1, low=-12.5, half=24); return pg.image().tobytes()


def go(j): return globals()[j[0]](j[1])


if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True); J = {}
    J['b'] = [('build', (k, y, p, w)) for y, p, w in ((0, 0, 'Woman'), (38, 12, 'Man')) for k in (1, 2, 3, 4)]
    yaws, tilts = (-90, -60, -30, 0, 30, 60, 90), (40, 20, 0, -20, -40)
    J['a'] = [('one', (190, 190, 17.5, .5, .74, 'Woman' if r % 2 else 'Man', dict(turn=(y, p, 0), body=y * .75, tag=r * 7 + c + 1, low=-6, e=mood('Neutral')))) for r, p in enumerate(tilts) for c, y in enumerate(yaws)]
    CT = [('Inner brows', 'inner', (-1, 1)), ('Outer brows', 'outer', (-1, 1)), ('Upper lids', 'open', (.35, 1.5)), ('Lower lids and cheeks', 'low+cheek', (0, 1)), ('Nose wrinkle and lip lift', 'wrinkle+lift', (0, 1)), ('Mouth corners', 'corner', (-1, 1)), ('Mouth width', 'wide', (-.7, .8)), ('Jaw', 'drop', (0, 1.4))]
    for n, (_, ks, (lo, hi)) in enumerate(CT):
        J.setdefault('c', []).extend(('one', (150, 200, 25, .5, .80, 'Woman', dict(turn=(0, 0, 0), e=mood('Neutral', **{k: v * (.45 if k == 'lift' else 1) for k in ks.split('+')}), tag=n + 1, low=-5))) for v in (lo, hi))
    F = [(n, NOTE[n], mood(n)) for n in MOODS] + MIX; TURN = [(0, 0, 0), (-14, 0, 4), (12, 2, 5), (0, 5, 0), (-12, 3, 0), (14, -14, 3), (0, -7, 0), (14, 5, 0), (-12, -8, 5), (0, 0, 5), (18, 3, 6), (0, -5, 0), (10, 4, 0), (-14, -3, 3), (0, 5, 0), (12, -6, 3)]
    J['e'] = [('one', (290, 290, 31, .5, .80, 'Man' if i % 2 else 'Woman', dict(turn=TURN[i], body=TURN[i][0] * .4, e=e, tag=i + 1, low=-5, lift=(.6, .6) if n in ('Fear', 'Horror', 'Pain') else (-.25, -.25) if n in ('Sadness', 'Betrayed') else (0, 0)))) for i, (n, _, e) in enumerate(F)]
    dn = ((6, 4), (6, 4)); S = [('Front', 'Collarbone, ball, cap', 0, {}), ('Three-quarter', 'The far cap is cut by the chest', 40, {}), ('Side', 'The cap sits over the ball', 90, {}), ('Back', 'The cap wraps round behind', 180, {}), ('Shrug', 'Whole girdle rises, neck shortens', 0, dict(lift=(1, 1))), ('One up, one down', 'Collarbones tilt like a scale', 0, dict(lift=(.9, -.4))), ('Arm to the side', 'Collarbone starts to rise', 0, dict(x=.58, arms=((6, 0), (88, 0)), fore=((6, 4), (88, 0)))), ('Arm overhead', 'Shoulder climbs toward the ear', 0, dict(x=.85, arms=((6, 0), (140, 0)), fore=((6, 4), (168, 0))))]
    J['s'] = [('shoulder', (t, {'fore': dn, **k})) for _, _, t, k in S]; J['m'] = [('armstep', (k, b)) for b in (0, 1) for k in (1, 2, 3, 4)]
    flat = [(k, i, j) for k, v in J.items() for i, j in enumerate(v)]; R = {}
    with Pool(6) as q:
        for (k, i, _), im in zip(flat, q.imap(go, [j for *_, j in flat], chunksize=1)): R[k, i] = im
        ST = [('1  Ball and cross', 'The cross sets where the face looks'), ('2  Jaw and neck', 'The mask of the face hangs from the ball'), ('3  Features', 'Placed on the cross, wrapped round the form'), ('4  Character', 'Hair, tone, clothes')]
        sheet(o + '/01-building-a-head.png', 'Building a head: the cross comes first, the character last', [(R['b', i], *ST[i % 4]) for i in range(8)], 4, 300, 330)
        sheet(o + '/02-head-angles.png', 'One solid head per character, any angle. Top row looks up, bottom row looks down', [(R['a', i], '', '') for i in range(35)], 7, 190, 190, 16)
        C = []
        for n, (t, ks, v) in enumerate(CT): im = Image.new('RGB', (616, 400), BG); im.paste(R['c', 2 * n], (0, 0)); im.paste(R['c', 2 * n + 1], (316, 0)); C.append((im, t, {'low+cheek': 'Rest, then lifted', 'wrinkle+lift': 'Rest, then pulled', 'open': 'Heavy, then wide', 'wide': 'Narrow, then wide', 'drop': 'Closed, then dropped'}.get(ks, 'Down, then up')))
        sheet(o + '/03-face-controls.png', 'The controls behind every expression', C, 4, 308, 200)
        sheet(o + '/04-expressions.png', 'Twelve expressions, and four made by mixing two', [(R['e', i], n, t) for i, (n, t, _) in enumerate(F)], 4, 290, 290)
        sheet(o + '/05-shoulders.png', 'Shoulders: collarbone, ball and cap move together', [(R['s', i], a, b) for i, (a, b, *_) in enumerate(S)], 4, 300, 250)
        AS = [('1  Bones', 'Shoulder, elbow, wrist'), ('2  Shapes', 'Ball, tube, egg, taper'), ('3  Joined', 'Joints overlap in a wedge, never a flat ring'), ('4  Drawing', 'Sleeve, cuff, shading')]
        sheet(o + '/06-arms.png', 'Building an arm: straight and bent', [(R['m', i], *AS[i % 4]) for i in range(8)], 4, 300, 330)
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1920x1080', '-r', '12', '-i', '-', '-r', '24', '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', o + '/07-acting.mp4'], stdin=subprocess.PIPE)
        for b in q.imap(act_frame, range(KEYS[-1][0]), chunksize=2): p.stdin.write(b)
        p.stdin.close(); code = p.wait()
    turns = [act_pose(i)[1] for i in range(KEYS[-1][0])]; step = max(abs(a[0] - b[0]) for a, b in zip(turns, turns[1:]))
    neck = {n: round(max(abs(act_pose(i)[1][0] - act_pose(i)[2]) for i in range(KEYS[-1][0])), 1) for n in ('largest_head_turn_against_chest',)}
    print(json.dumps(dict(video_exit=code, seconds=KEYS[-1][0] / 12, biggest_turn_per_drawing=round(step, 1), **neck, neck_limit=70)))
