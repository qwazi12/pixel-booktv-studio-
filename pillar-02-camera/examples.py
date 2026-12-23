"""Step 0.3 examples in pencil. Usage: python3 examples.py OUT_DIR   (needs ffmpeg for the video)"""
import json, subprocess
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw
from camera import *
import run as R
from sheets import TXT, SUB, RED, font
from pencil import PAPER

Q = 4                                              # sheets are drawn at 1280 x 720 and halved
BG = tuple(int(v) for v in PAPER - 8)


def reach(C, u, w, which='near'):
    J = stand(C); A = J['arms'][which]; a, b = math.radians(u), math.radians(w)
    A['el'] = (A['sh'][0] + C['upper'] * math.sin(a), A['sh'][1] - C['upper'] * math.cos(a))
    A['wr'] = (A['el'][0] + C['fore'] * math.sin(b), A['el'][1] - C['fore'] * math.cos(b)); A['ang'] = w
    return J


def palm(C, wr, ang, far=False):
    """Where a closed hand holds things."""
    return P.HD.where((0, *P.grip()[2]), wr, C['hand'] * 1.06, ang + 5, 152 if far else 28, 0, far)


def holding(s, C, J, mode='held', t=0):
    """The scarf is drawn inside the grip: over the palm, under the fingers."""
    A = J['arms']['near']; return lambda *_: s.scarf(*palm(C, A['wr'], A.get('hand', A['ang'])), mode, t)


def sheet(path, title, panels, cols=3, texth=92):
    rows = (len(panels) + cols - 1) // cols; w, h = 640, 360
    im = Image.new('RGB', (cols * (w + 30) + 30, 80 + rows * (h + texth)), BG); d = ImageDraw.Draw(im)
    d.text((30, 24), title, font=font(28), fill=TXT)
    for i, (p, head, *lines) in enumerate(panels):
        x, y = 30 + i % cols * (w + 30), 80 + i // cols * (h + texth)
        p = p if isinstance(p, Image.Image) else p.image()
        im.paste(p.resize((w, h), Image.LANCZOS), (x, y)); d.rectangle([x, y, x + w, y + h], outline=(120, 118, 120))
        d.text((x, y + h + 8), head, font=font(22), fill=TXT)
        for j, t in enumerate(lines): d.text((x, y + h + 37 + j * 24), t, font=font(18), fill=SUB)
    im.save(path)


def close(C, x=0, s=5.4, hor=84, view='front', flip=False, cx=None, q=Q, n=1, **k):
    f = Shot(Cam(x if cx is None else cx, 88 if C is MAN else 82, s, 400, hor), q); f.person(C, x, view, flip=flip, n=n, **k); return f


def sizes(path):
    def pair(cam): f = Shot(cam, Q); f.person(MAN, 0); f.person(WOMAN, 66, flip=True); return f
    sheet(path, 'Shot sizes: one moment, six distances', [
        (pair(Cam(120, 88, .45, 900, 95)), 'Establishing', 'Where are we? People are tiny.'),
        (pair(Cam(33, 88, 1, 500, 68)), 'Wide', 'Whole body and the ground: action.'),
        (pair(Cam(33, 88, 2, 420, 62)), 'Medium two-shot', 'Hips up: gesture and conversation.'),
        (close(MAN, view='side', s=3.2, hor=62, cx=14), 'Medium close', 'One person, with room in the direction he looks.'),
        (close(MAN, look=.6, brow=.6), 'Close', 'Head and shoulders: the reaction.'),
        (close(MAN, s=13, look=.6, brow=.6), 'Extreme close', 'Only for the most important moment.')])


def height_panel(h, hor, s=1.0, D=300):
    cam = Cam(0, h, s, D, hor); f = Shot(cam, Q); rep = []
    for x, z, C in ((62, 110, WOMAN), (-62, 60, MAN), (0, -20, MAN)):
        f.person(C, x, 'front', z=z); top, feet = cam.pt(x, C['H'], z)[1], cam.pt(x, 0, z)[1]
        rep.append(round((feet - cam.hor) / (feet - top) * C['H'], 6))
    im = f.image(); d = ImageDraw.Draw(im)
    for x in range(0, W * Q, 48): d.line([(x, hor * Q), (x + 24, hor * Q)], fill=RED, width=5)
    return im, rep


def heights(path):
    A = [height_panel(20, 146), height_panel(89, 78), height_panel(185, 6, .8)]
    sheet(path, 'Camera height: the red line is the horizon, always as high as the camera', [
        (A[0][0], 'Low camera (knee height)', 'The line cuts everyone at the knees. They tower over us.'),
        (A[1][0], 'Eye level', 'The line cuts every man at the eyes, near or far. Neutral.'),
        (A[2][0], 'High camera (about twice his height)', 'The line is above everyone. More ground, smaller people.')])
    return [a[1] for a in A]


def staging(path):
    flat = Shot(Cam(110, 88, 1, 500, 68), Q)
    for i, (x, C) in enumerate(((70, WOMAN), (110, MAN), (150, WOMAN))): flat.person(C, x, 'front', n=i + 1)
    deep = Shot(Cam(110, 60, 1.45, 330, 88), Q)
    deep.person(WOMAN, 175, 'q', z=120); deep.person(MAN, 133, z=20); deep.person(WOMAN, 62, z=-120, n=2)
    calm = Shot(Cam(300, 88, .5, 800, 110), Q); calm.person(WOMAN, 300, 'front')
    sheet(path, 'Staging and screen direction', [
        (flat, 'Weak: a row', 'Same size, same height, same distance.'),
        (deep, 'Stronger: near, middle, far', 'Heads step down the frame and lead the eye.'),
        (calm, 'Flat on purpose', 'Small, centred and still: this one says lonely.'),
        (close(MAN, view='side', s=4, hor=74, cx=11), 'Conversation, person A', 'On the left, looking right.'),
        (close(WOMAN, x=66, view='side', s=4, hor=74, cx=55, flip=True), 'Right: person B looks left', 'Cut A to B and they face each other.'),
        (close(WOMAN, x=66, view='side', s=4, hor=74, cx=77), 'Wrong: person B looks right', 'Now both seem to look at a third person.')])


# ---- the scene: i is the drawing number inside the shot -------------------
def shot1(i, q=6):                                  # wide, static: she walks on, the scarf drops. 8 drawings a second
    t = i / 8; f = Shot(Cam(110, 88, .8, 620, 84), q); J = pose(WOMAN, i % 8); wx = 60 + i * WOMAN['step']; let_go = 9
    f.person(MAN, -72 + i * MAN['step'], J=pose(MAN, i % 8), n=i % 8 + 1)
    if i < let_go: f.person(WOMAN, wx, J=J, n=i % 8 + 1, held=holding(f, WOMAN, J)); return f
    fall = min(1, (i - let_go) / 4); f.plane(60 + let_go * WOMAN['step'] + 4, tag=300 + i)
    f.scarf(0, 46 * (1 - fall ** 2), 'ground' if fall > .7 else 'held'); f.person(WOMAN, wx, J=J, n=i % 8 + 1); return f


def shot2(i, q=6):                                  # low detail, static: her feet leave the frame
    f = Shot(Cam(20, 22, 3.6, 300, 72), q); f.person(WOMAN, 14 + i * WOMAN['step'], J=pose(WOMAN, (i + 2) % 8), z=40, n=i % 8 + 1)
    f.shadow(14, -20, 15); f.plane(14, -20, tag=300); f.scarf(0, 0); return f


def shot3(i, q=6):                                  # close on him, slow push in, in steps
    up = i > 6; return close(MAN, x=20, s=4.6 + .11 * i, hor=86, look=1 if up else .3, down=0 if up else 1, brow=1 if up else 0, q=q, n=i % 3 + 1)


def shot4(i, q=6):                                  # sideways follow: he runs, layers slide by depth. 12 drawings a second
    x = 100 + i * R.STEP['Man']; f = Shot(Cam(x + 28, 84, 1.05, 420, 72), q); J = R.run_pose(MAN, i % 8)
    f.person(MAN, x, J=J, n=i % 8 + 1, hands=('fist', 'fist'), held=holding(f, MAN, J, 'trail', i * 1.3))
    for k in range(-1, 12): f.lamp(40 + k * 330, tag=8000 + k * 10)
    return f


def ease(i, a, n=4): v = min(1, max(0, (i - a) / n)); return v * v * (3 - 2 * v)


def sleeve(f, C, wr, ang, far=False, r=2.2):
    """A forearm running off the frame, for hand close-ups."""
    a = math.radians(ang); u = np.array([-math.sin(a), math.cos(a)]); w = np.array(wr); v = np.array([-u[1], u[0]])
    f.part(f.mask(limbs=[([tuple(w + u * 3.4), tuple(w + u * 40)], (r, r * 1.55))]), P.TONE[C['name']]['top'], shade=1.2)
    f.line([tuple(w + u * 4.2 + v * r), tuple(w + u * 3.6), tuple(w + u * 4.2 - v * r)], .6)


def cloth(f, pts, w=2.3):
    """The scarf as a strip along a line."""
    C_ = np.array(P.smooth(pts, closed=False)); d = np.gradient(C_, axis=0); d /= np.maximum(1e-6, np.hypot(*d.T))[:, None]; m = np.stack([-d[:, 1], d[:, 0]], 1)
    k = w * (.8 + .3 * np.linspace(0, 1, len(C_)))[:, None]; f.shape([tuple(p) for p in np.concatenate([C_ + m * k, (C_ - m * k)[::-1]])], .6, curve=False, dark=.95, ang=-35)
    for o in (-.45, .4): f.line([tuple(p) for p in (C_ + m * k * o)[::6]], .7)
    e, u = C_[-1], d[-1]
    for o in (-.7, -.2, .3, .8): f.line([tuple(e + m[-1] * w * o), tuple(e + m[-1] * w * o + u * 1.8)], .85)


def pickup(i, q=6):                                 # detail, low camera: his hand comes down, closes on the scarf, lifts it
    f = Shot(Cam(17, 14, 6.4, 300, 66), q); down, shut, up = ease(i, 0, 5), ease(i, 5, 3), ease(i, 9, 5)
    ang = 14; wr = (15 - 5 * (1 - down) - 2 * up, 8.6 + 24 * (1 - down) + 14 * up); m = i % 3 + 1
    f.shadow(17, -20, 13 * (1 - .6 * up)); f.plane(14, -20, tag=300)
    wr = (wr[0] - 14, wr[1]); g = palm(MAN, wr, ang); pose_ = P.HD.blend(P.HD.POSES['offer'], P.grip()[0], shut)
    if up == 0: f.scarf(2, 0)
    else: cloth(f, [(g[0] + 1, g[1] + 3), g, (g[0] + .5, g[1] - 7), (g[0] + 3 * (1 - up) + 1, max(1.2, g[1] - 14)), (g[0] + 11 * (1 - up) + 1, max(1, g[1] - 21))])
    w = wr; f.plane(14, -20, tag=300 + m)
    P.hand(f, MAN, w, ang, pose_, wrist=.5); sleeve(f, MAN, w, ang); return f


def shot5(i, q=6):                                  # medium two-shot, static: he holds it out, she reaches
    g, h = ease(i, 1), ease(i, 5); f = Shot(Cam(430, 84, 2, 420, 62), q); m = i % 3 + 1
    J = reach(MAN, 8 + 40 * g, 20 + 58 * g); K = reach(WOMAN, 6 + 36 * h, 14 + 50 * h, 'far')
    f.person(WOMAN, 462, J=K, flip=True, smile=.4 * h, brow=.5, n=m); f.person(MAN, 400, J=J, n=m, held=holding(f, MAN, J)); return f


def handover(i, q=6):                               # detail: her hand closes first, then his opens
    f = Shot(Cam(-2, 65, 8, 420, 88), q); come, shut, go, away = ease(i, 0, 4), ease(i, 4, 3), ease(i, 9, 3), ease(i, 11, 4); m = i % 3 + 1
    his = (-9.5 - 9 * away, 70 + 1.5 * away); a = palm(MAN, (-9.5, 70), 80); o = palm(WOMAN, (0, 0), 78, True)
    b = (a[0] + .4 + 3 * away, 58.5 + away); w = (-b[0] - 13 * (1 - come) - o[0], b[1] - 2 * (1 - come) - o[1]); f.plane(0, tag=400 + m)
    top = [(a[0] + .2, a[1] + 4), a] if go == 0 else [(b[0] - 5 * go, b[1] + 14.6 - 14.5 * go), (b[0] - 3 * go, b[1] + 10.5 - 6.5 * go)]
    strip = top + [((top[-1][0] + b[0]) / 2 + .2, (top[-1][1] + b[1]) / 2), b, (b[0] + .7, b[1] - 8), (b[0] - .4, b[1] - 15)]
    if go > .4: strip = top + [b, (b[0] + .7, b[1] - 8), (b[0] - .4, b[1] - 15)]
    def draw_cloth(*_):
        f.plane(0, tag=400); cloth(f, strip); f.plane(0, flip=True, tag=410 + m)
    f.plane(0, flip=True, tag=410 + m); size = WOMAN['hand'] * 1.06
    P.HD.draw(f, w, size, P.HD.blend(P.HD.POSES['offer'], P.grip()[0], shut), 83, 152, 0, True, P.TONE['Woman']['skin'], .85, [(np.array([0, *P.grip()[2]]), draw_cloth)], .5)
    sleeve(f, WOMAN, w, 78, r=1.9); f.plane(0, tag=420 + m)
    P.hand(f, MAN, his, 80, P.HD.blend(P.grip()[0], P.HD.POSES['offer'], go), wrist=.5); sleeve(f, MAN, his, 80); return f


def shot6(i, q=6):                                  # close on her, static: she looks left, at him, and smiles
    g = min(1, max(0, (i - 4) / 3)); return close(WOMAN, x=466, s=5, hor=86, cx=460, look=-.8, brow=g * .5, smile=g, q=q, n=i % 3 + 1)


SHOTS = [(shot1, 2.75, 8), (shot2, 1.0, 8), (shot3, 1.75, 8), (pickup, 1.875, 8), (shot4, 2.0, 12), (shot5, 1.5, 8), (handover, 2.125, 8), (shot6, 2.0, 8)]


def board(path):
    I = [f(i, Q).image() for f, i in ((shot1, 12), (shot2, 2), (shot3, 12), (pickup, 8), (shot4, 9), (shot5, 10), (handover, 8), (shot6, 14))]
    D = [ImageDraw.Draw(p) for p in I]
    def arrow(d, a, b, c):
        a, b = [tuple(2 * v for v in p) for p in (a, b)]; d.line([a, b], fill=c, width=9); t = math.atan2(b[1] - a[1], b[0] - a[0])
        d.polygon([b] + [(b[0] - 34 * math.cos(t + s), b[1] - 34 * math.sin(t + s)) for s in (-.5, .5)], fill=c)
    for i, a, b in ((0, (440, 150), (570, 150)), (1, (490, 60), (610, 60)), (4, (420, 60), (590, 60))): arrow(D[i], a, b, RED)
    for a in ((40, 40, 110, 80), (600, 40, 530, 80), (40, 320, 110, 280), (600, 320, 530, 280)): arrow(D[2], a[:2], a[2:], (70, 110, 170))
    N = [('Wide, eye level, static', 'She walks on; her scarf falls behind her.', 'Walk: relaxed'), ('Detail, low camera, static', 'The scarf is left behind.', 'Walk: her feet leave the frame'),
         ('Close, slow push in', 'He looks at the scarf, then after her. He decides.', 'Still'), ('Detail, low camera, static', 'His hand closes on it and lifts it.', 'Hand: grips, then lifts'), ('Wide, camera follows sideways', 'He runs to catch her.', 'Run: urgent'),
         ('Medium two-shot, static', 'He holds it out. She reaches.', 'Still: arms only'), ('Detail, static', 'She has hold of it before he lets go.', 'Hands: grip, release'), ('Close, static', 'She looks left, at him, and smiles.', 'Still')]
    sheet(path, 'Storyboard: The Scarf. Red arrows: characters. Blue arrows: camera.', [(p, f'Shot {i + 1}   {n[0]}   {SHOTS[i][1]:g} s', n[1], n[2]) for i, (p, n) in enumerate(zip(I, N))], texth=108)


def draw(a): return SHOTS[a[0]][0](a[1]).image().tobytes()


def video(path):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1920x1080', '-r', '24', '-i', '-', '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', path], stdin=subprocess.PIPE)
    jobs = [(n, i) for n, (_, sec, r) in enumerate(SHOTS) for i in range(round(sec * r))]
    with Pool(6) as q:
        for (n, _), b in zip(jobs, q.imap(draw, jobs)):
            for _ in range(24 // SHOTS[n][2]): p.stdin.write(b)
    p.stdin.close(); return p.wait()


if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True)
    sizes(o + '/01-shot-sizes.png'); rep = heights(o + '/02-camera-height.png'); staging(o + '/03-staging.png'); board(o + '/04-storyboard.png')
    print(json.dumps(dict(camera_height_recovered_from_each_figure=rep, video_exit=video(o + '/05-the-scarf.mp4'))))
