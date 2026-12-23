"""Step 0.4 examples in pencil: hands, grips and talking mouths. Usage: python3 examples.py OUT_DIR   (video needs ffmpeg and the macOS voice tool)"""
import json, math, os, subprocess, sys, wave
from multiprocessing import Pool
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', d) for d in ('pillar-01-figure', 'pillar-02-camera')]
import numpy as np
from PIL import Image, ImageDraw
from camera import *
from sheets import TXT, SUB, font
from pencil import MOUTHS, SOUNDS, PAPER, smooth
import hands as HD

BG = tuple(int(v) for v in PAPER - 8)


def page(path, title, cells, cols, w, h, texth=56):
    """cells: (page drawn at double size, name, note)."""
    rows = (len(cells) + cols - 1) // cols; im = Image.new('RGB', (cols * (w + 16) + 16, 74 + rows * (h + texth) + 8), BG); d = ImageDraw.Draw(im)
    d.text((20, 20), title, font=font(26), fill=TXT)
    for i, (p, a, b) in enumerate(cells):
        x, y = 16 + i % cols * (w + 16), 74 + i // cols * (h + texth); im.paste(p.image().resize((w, h), Image.LANCZOS), (x, y))
        d.text((x + 4, y + h + 5), a, font=font(18), fill=TXT); d.text((x + 4, y + h + 28), b, font=font(15), fill=SUB)
    im.save(path)


def cell(w, h, tag=1): pg = Page(2 * w, 2 * h); pg.at(w, h, 1, tag=tag); return pg


def construction(path):
    def step(k, roll, pose, tag):
        w, h = 300, 330; pg = cell(w, h, tag); at, size, ang = (0, -190), 420, 180; M = HD.turn(roll); n = np.array([-1., 0]); up = np.array([0, 1.])
        S = lambda P: [tuple(np.array(at) + (v[0] * n + v[1] * up) * size) for v in np.atleast_2d(P) @ M.T]
        if k == 4: HD.draw(pg, at, size, pose, ang, roll); return pg
        F = [HD.finger(i, f) for i, f in enumerate(pose['f'])]; T = HD.thumb(pose['t']); light = .35 if k > 1 else .8
        edge = [(.09, 0, 0), (-.09, 0, 0), (-.19, .43, 0), (-.06, .54, 0), (.05, .56, 0), (.19, .5, 0)]
        for a, b in zip(edge, edge[1:] + edge[:1]): pg.line(S([a, b]), light, curve=False)
        for x in (.09, -.09): pg.line(S([(x, 0, 0), (x * .95, -.25, 0)]), light, curve=False)
        if k >= 2:
            L = .4 if k > 2 else .8; pg.shape(S([(.09, .03, -.02), (.17, .16, -.03), T[1] + (.03, 0, 0), T[1] + (-.05, .04, 0), (.05, .28, -.04)]), 0, dark=L)
            for q in HD.KN: c = S([q])[0]; pg.shape([(c[0] + 24 * math.cos(t), c[1] + 24 * math.sin(t)) for t in np.arange(0, 6.28, .5)], 0, dark=L)
        if k >= 3:
            for P_, R in [(P_, HD.RAD[i]) for i, P_ in enumerate(F)] + [(T[1:], HD.TRAD[1:])]:
                for a, b, r0, r1 in zip(P_, P_[1:], R, R[1:]):
                    p, q = S([a, b]); v = np.subtract(q, p); v = np.array([-v[1], v[0]]) / max(1, np.hypot(*v)) * size
                    for sgn in (1, -1): pg.line([tuple(p + v * r0 * sgn), tuple(q + v * r1 * sgn)], .7, curve=False)
                    pg.shape([(q[0] + r1 * size * math.cos(t), q[1] + r1 * size * math.sin(t)) for t in np.arange(0, 6.28, .5)], 0, dark=.6)
        return pg
    O, R = HD.POSES['open'], HD.POSES['relaxed']
    names = [('1  Palm', 'A wedge, wider at the knuckles'), ('2  Knuckle arc and thumb', 'Middle knuckle is the highest'), ('3  Joints', 'Three bones per finger, two free in the thumb'), ('4  Drawing', 'Contour, creases, nails, shading')]
    page(path, 'Building a hand: the same four steps for any pose', [(step(k + 1, r, p, k + 1 + 10 * j), *names[k]) for j, (r, p) in enumerate(((0, O), (55, R))) for k in range(4)], 4, 300, 330)


def poses(path):
    P_ = HD.POSES; two = lambda a, b, k: HD.blend(P_[a], P_[b], k)
    L = [('open', 0, 'Open, back', 'Stop, wave'), ('open', 180, 'Open, palm', 'Nothing to hide'), ('spread', 180, 'Spread', 'Shock, "wait!"'), ('relaxed', 60, 'Relaxed', 'The default: never flat'), ('offer', -120, 'Offering', 'Give, invite, ask'), (two('relaxed', 'open', .5), 70, 'Reaching', 'Fingers lead, thumb opens'),
         ('fist', 180, 'Fist, palm side', 'Anger, effort'), ('fist', 60, 'Fist, thumb side', 'Thumb locks over the fingers'), ('point', 60, 'Pointing', 'One clear direction'), ('point', 180, 'Pointing, palm side', '"One moment"'), ('thumb_up', 75, 'Thumb up', 'Approval'), ('pinch', 60, 'Pinch', 'Small, careful things')]
    C = []
    for i, (p, r, a, b) in enumerate(L):
        pg = cell(230, 260, i + 1); HD.draw(pg, (0, -150), 350, P_[p] if isinstance(p, str) else p, 90 if p == 'thumb_up' else 180, r, wrist=.4) if p != 'thumb_up' else HD.draw(pg, (-150, 0), 350, P_[p], 90, 0, wrist=.35)
        C.append((pg, a, b))
    page(path, 'Twelve hand poses from one jointed hand', C, 6, 230, 260)


def grips(path):
    C = []; checks = {}
    def put(name, note, pose, props, ang, roll, at=(0, 0), size=330, pitch=0, mirror=False):
        pg = cell(300, 300, len(C) + 1); HD.draw(pg, at, size, pose, ang, roll, pitch, mirror, props=props(pg), wrist=.7); C.append((pg, name, note))
    def bar(R, prof, extra=None):
        pose, gaps, c = HD.wrap(R); return pose, gaps, lambda pg: [HD.bar(pg, c, prof, extra=extra and extra(pg))]
    for name, note, R, prof in (('Handle', 'Thin: fingers close far round', .05, [(-.95, .05), (.62, .05), (.62, .13), (.95, .13)]), ('Bottle', 'Medium: fingers half closed', .13, [(-.5, .13), (.42, .13), (.62, .055), (.9, .05), (.9, .065), (.96, .065)]), ('Glass', 'Wide: fingers open, thumb opposite', .18, [(-.45, .15), (.62, .2)])):
        pose, gaps, pr = bar(R, prof); checks[name] = [round(max(0, g), 4) for g in gaps]; put(name, note, pose, pr, 90, 152, (-170, 10), mirror=True)
    # phone: lies in the palm, finger ends come round the far edge, thumb along the near edge
    ph = dict(f=[(16, 62, 58, 4), (18, 60, 56, 1), (18, 62, 58, -2), (22, 66, 58, -5)], t=[(56, 40), (68, 36), (76, 18)])
    put('Phone', 'Rests on the palm; finger ends hold the edge', ph, lambda pg: [HD.slab(pg, (.08, .40, -.125), .52, .25)], 90, 152, (-130, -20), mirror=True)
    # small things sit between the pads of thumb and first finger
    pin = HD.POSES['pinch']; mid = (HD.finger(0, pin['f'][0])[-1] + HD.thumb(pin['t'])[-1]) / 2
    def coin(pg):
        def fn(S, size):
            c = S([mid + (.05, .06, 0)])[0]; ring = lambda r: [(c[0] + r * size * math.cos(t), c[1] + r * size * math.sin(t)) for t in np.arange(0, 6.28, .4)]
            pg.shape(ring(.12), .18); pg.shape(ring(.088), .1, dark=.5)
        return [(mid - (0, 0, .5), fn)]
    def key(pg):
        def fn(S, size):
            c = np.array(S([mid])[0]); u = np.array([-.8, .6]); v = np.array([-.6, -.8]); q = lambda a, b: tuple(c + (u * a + v * b) * size)
            pg.shape([q(-.03, -.03), q(.40, -.03), q(.40, .03), q(.36, .08), q(.33, .03), q(.29, .08), q(.25, .03), q(-.03, .03)], .15, curve=False)
            pg.shape([(c[0] + (-u[0] * .10 + .10 * math.cos(t)) * size, c[1] + (-u[1] * .10 + .10 * math.sin(t)) * size) for t in np.arange(0, 6.28, .5)], .15)
        return [(mid - (0, 0, .5), fn)]
    put('Coin', 'Held at the rim by two fingertips', pin, coin, 180, 60, (60, -170)); put('Key', 'Flat between thumb and first finger', pin, key, 180, 60, (60, -170))
    page(path, 'Grips: the object goes over the palm and under the fingers', C, 3, 300, 300); return checks


def mouths(path):
    C = []
    for i, m in enumerate([None] + list(MOUTHS)):
        w, h = 320, 230; pg = Page(2 * w, 2 * h); who = WOMAN if i % 2 else MAN
        pg.at(w * .52, h * 1.72, 27, tag=i + 1); P.head(pg, who, 'front', 0, 0, mouth=m); pg.at(w * 1.48, h * 1.72, 27, tag=i + 40); P.head(pg, who, 'side', 0, 0, mouth=m)
        C.append((pg, SOUNDS[m] if m else 'Rest', {None: 'Between phrases', 'MBP': 'Lips must close', 'AH': 'Widest, jaw drops most', 'EE': 'Corners pull wide', 'OH': 'Round', 'OO': 'Small, pushed forward', 'FV': 'Teeth on lower lip', 'L': 'Tongue up behind teeth', 'TH': 'Tongue between teeth', 'S': 'Teeth nearly together', 'EH': 'Half open', 'D': 'The quick in-between'}[m]))
    page(path, 'Twelve mouths. The jaw moves with them; the skull stays still', C, 4, 320, 230)


# ---- talking test ----------------------------------------------------------
LINES = [('Man', 'Daniel', 'Excuse me! You dropped your scarf.', [[('EH', 1), ('S', 1), ('D', .6), ('OO', 1), ('S', 1), ('MBP', 1), ('EE', 2)], [('OO', 1.2), ('D', .8), ('AH', 1.6), ('MBP', 1), ('D', .5), ('OH', 1), ('S', 1), ('D', .5), ('AH', 1.8), ('FV', 1.3)]]),
         ('Woman', 'Karen', 'Oh! Thank you!', [[('OH', 2), ('OO', 1)], [('TH', 1), ('EH', 1.6), ('D', .8), ('EE', .5), ('OO', 2)]])]
RATE = 22050; FPS = 24


def speech(out):
    """Speak each line, find its phrases by loudness, and spread the mouth shapes over them."""
    A = []; track = []; t0 = .5
    for who, voice, text, phrases in LINES:
        f = f'{out}/_{who}.wav'; subprocess.run(['say', '-v', voice, '-r', '165', '-o', f, '--data-format=LEI16@22050', text], check=True)
        with wave.open(f) as w: a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float)
        os.remove(f); n = RATE // 100; e = np.sqrt((a[:len(a) // n * n].reshape(-1, n) ** 2).mean(1)); on = np.flatnonzero(e > e.max() * .03)
        cuts = [(b - a_, a_, b) for a_, b in zip(on, on[1:])]; cut = max(cuts); spans = [(on[0], cut[1]), (cut[2], on[-1])]
        for (s, e_), ph in zip(spans, phrases):
            W_ = np.cumsum([0] + [w for _, w in ph]) / sum(w for _, w in ph)
            for (m, _), u, v in zip(ph, W_, W_[1:]): track.append((t0 + (s + u * (e_ - s)) / 100, t0 + (s + v * (e_ - s)) / 100, who, m))
        A += [np.zeros(int(round(t0 * RATE)) - sum(map(len, A))), a]; t0 += len(a) / RATE + .35
    total = t0 + .7; A = np.concatenate(A); A = np.concatenate([A, np.zeros(max(0, int(total * RATE) - len(A)))])
    with wave.open(out + '/_talk.wav', 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE); w.writeframes(A.astype(np.int16).tobytes())
    return track, total


def talk_frame(a):
    i, who, m, blink, n, listen = a; C = MAN if who == 'Man' else WOMAN; f = Shot(Cam(0, 88 if C is MAN else 82, 7.2, 400, 88), 6)
    kw = dict(mouth=m, blink=blink, n=n, look=.5 if C is MAN else -.5, brow=.5 if m else .2)
    if listen: kw['smile'] = .6
    f.person(C, 0, 'front', **kw); return f.image().tobytes()


def talking(out):
    track, total = speech(out); jobs = []; cut = [t for t in track if t[2] == 'Woman'][0][0] - .2
    for i in range(int(total * FPS)):
        j = i // 2 * 2; t = j / FPS + 1 / 24                          # new drawing every second frame; mouth shown a touch early
        who = 'Man' if i / FPS < cut else 'Woman'; m = next((k[3] for k in track if k[0] <= t < k[1] and k[2] == who), None)
        jobs.append((j, who, m, j in (10, 74, 104), j // 4 % 3 + 1, who == 'Woman' and t > track[-1][1]))
    U = sorted(set(jobs)); p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1920x1080', '-r', str(FPS), '-i', '-', '-i', out + '/_talk.wav', '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', '-c:a', 'aac', out + '/05-talking.mp4'], stdin=subprocess.PIPE)
    with Pool(6) as q:
        D = dict(zip(U, q.map(talk_frame, U)))
        for j in jobs: p.stdin.write(D[j])
    p.stdin.close(); code = p.wait(); os.remove(out + '/_talk.wav')
    shown = {(k[2], k[3]) for k in track} - {(j[1], j[2]) for j in jobs}
    return dict(exit=code, seconds=round(total, 2), mouths_planned=len(track), mouths_never_shown=sorted(map(str, shown)))


if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True)
    construction(o + '/01-hand-construction.png'); poses(o + '/02-hand-poses.png'); g = grips(o + '/03-grips.png'); mouths(o + '/04-mouths.png')
    print(json.dumps(dict(finger_gap_to_object=g, talking=talking(o))))
