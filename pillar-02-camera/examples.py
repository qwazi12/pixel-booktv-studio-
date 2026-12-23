"""Step 0.3 examples. Usage: python3 examples.py OUT_DIR   (needs ffmpeg for the video)"""
import json, subprocess
from camera import *
import run as R
from sheets import BG, TXT, SUB, font

ACC = rgb('d23c2e')


def reach(C, u=42, w=78, far=None):
    J = F.stand(C)
    for n, (a, b) in dict(near=(u, w), far=far or (-4, 8)).items():
        A = J['arms'][n]; a_, b_ = math.radians(a), math.radians(b)
        A['el'] = (A['sh'][0] + C['upper'] * math.sin(a_), A['sh'][1] - C['upper'] * math.cos(a_))
        A['wr'] = (A['el'][0] + C['fore'] * math.sin(b_), A['el'][1] - C['fore'] * math.cos(b_)); A['ang'] = b
    return J


def hand(C, A):
    d = math.radians(A['ang'] + 6)
    return A['wr'][0] + math.sin(d) * C['hand'] * .6, A['wr'][1] - math.cos(d) * C['hand'] * .6


def sheet(path, title, panels, cols=3, texth=92):
    rows = (len(panels) + cols - 1) // cols; w, h = W * 2, H * 2
    im = Image.new('RGB', (cols * (w + 30) + 30, 80 + rows * (h + texth)), BG); d = ImageDraw.Draw(im)
    d.text((30, 24), title, font=font(28), fill=TXT)
    for i, (p, head, *lines) in enumerate(panels):
        x, y = 30 + i % cols * (w + 30), 80 + i // cols * (h + texth)
        im.paste(p if p.size == (w, h) else p.resize((w, h), 0), (x, y))
        d.text((x, y + h + 8), head, font=font(22), fill=TXT)
        for j, t in enumerate(lines): d.text((x, y + h + 37 + j * 24), t, font=font(18), fill=SUB)
    im.save(path)


def arrow(d, a, b, c=ACC):
    d.line([a, b], fill=c, width=5); t = math.atan2(b[1] - a[1], b[0] - a[0])
    d.polygon([b] + [(b[0] - 18 * math.cos(t + s), b[1] - 18 * math.sin(t + s)) for s in (-.5, .5)], fill=c)


# ---- 1 shot sizes ---------------------------------------------------------
def pair(cam, l=0, r=66):
    im = street(cam); person(im, cam, MAN, l); person(im, cam, WOMAN, r, flip=True); return im


def close(C, x=0, s=5.4, hor=84, view='front', flip=False, cx=None, **k):
    cam = Cam(x if cx is None else cx, 88 if C is MAN else 82, s, 400, hor); im = street(cam); person(im, cam, C, x, view, flip=flip, **k); return im


def sizes(path):
    sheet(path, 'Shot sizes: one moment, six distances', [
        (pair(Cam(120, 88, .45, 900, 95)), 'Establishing', 'Where are we? People are tiny.'),
        (pair(Cam(33, 88, 1, 500, 68)), 'Wide', 'Whole body and the ground: action.'),
        (pair(Cam(33, 88, 2, 420, 62)), 'Medium two-shot', 'Hips up: gesture and conversation.'),
        (close(MAN, view='side', s=3.2, hor=62, cx=14), 'Medium close', 'One person, with room in the direction he looks.'),
        (close(MAN, look=.6, brow=.6), 'Close', 'Head and shoulders: the reaction.'),
        (close(MAN, s=13, look=.6, brow=.6), 'Extreme close', 'Only for the most important moment.')])


# ---- 2 camera height ------------------------------------------------------
def height_panel(h, hor, s=1.0, D=300):
    cam = Cam(0, h, s, D, hor); im = street(cam); rep = []
    for x, z, C in ((62, 110, WOMAN), (-62, 60, MAN), (0, -20, MAN)):
        person(im, cam, C, x, 'front', z=z)
        head, feet = cam.pt(x, C['H'], z)[1], cam.pt(x, 0, z)[1]
        rep.append(round((feet - cam.hor) / (feet - head) * C['H'], 6))
    big = im.resize((W * 2, H * 2), 0); d = ImageDraw.Draw(big)
    for x in range(0, W * 2, 24): d.line([(x, hor * 2), (x + 12, hor * 2)], fill=ACC, width=3)
    return big, rep


def heights(path):
    A = [height_panel(20, 146), height_panel(89, 78), height_panel(185, 6, .8)]
    sheet(path, 'Camera height: the red line is the horizon, always as high as the camera', [
        (A[0][0], 'Low camera (knee height)', 'The line cuts everyone at the knees. They tower over us.'),
        (A[1][0], 'Eye level', 'The line cuts every man at the eyes, near or far. Neutral.'),
        (A[2][0], 'High camera (about twice his height)', 'The line is above everyone. More ground, smaller people.')])
    return [a[1] for a in A]


# ---- 3 staging and screen direction ---------------------------------------
def staging(path):
    flat = street(c := Cam(110, 88, 1, 500, 68))
    for x, C in ((70, WOMAN), (110, MAN), (150, WOMAN)): person(flat, c, C, x, 'front')
    deep = street(c := Cam(110, 60, 1.45, 330, 88))
    person(deep, c, WOMAN, 175, 'q', z=120); person(deep, c, MAN, 133, z=20); person(deep, c, WOMAN, 62, z=-120)
    calm = street(c := Cam(300, 88, .5, 800, 110)); person(calm, c, WOMAN, 300, 'front')
    a = close(MAN, view='side', s=4, hor=74, cx=11)
    b = close(WOMAN, x=66, view='side', s=4, hor=74, cx=55, flip=True)
    bad = close(WOMAN, x=66, view='side', s=4, hor=74, cx=77)
    sheet(path, 'Staging and screen direction', [
        (flat, 'Weak: a row', 'Same size, same height, same distance.'),
        (deep, 'Stronger: near, middle, far', 'Heads step down the frame and lead the eye.'),
        (calm, 'Flat on purpose', 'Small, centred and still: this one says lonely.'),
        (a, 'Conversation, person A', 'On the left, looking right.'),
        (b, 'Right: person B looks left', 'Cut A to B and they face each other.'),
        (bad, 'Wrong: person B looks right', 'Now both seem to look at a third person.')])


# ---- 4 the scene ----------------------------------------------------------
FPS = 24
def shot1(t):                                       # wide, static: she walks on, the scarf drops
    cam = Cam(110, 88, .8, 620, 84); im = street(cam); i = int(t * 8)
    wx = 60 + i * WOMAN['step']; mx = -72 + i * MAN['step']
    fall = max(0, min(1, (t - 1.1) / .45)); drop = 60 + 9 * WOMAN['step'] + 4
    person(im, cam, MAN, mx, J=F.pose(MAN, i % 8)); J = F.pose(WOMAN, i % 8)
    if t >= 1.1: scarf(im, cam, drop, 48 * (1 - fall ** 2), mode='ground' if fall > .8 else 'held')
    person(im, cam, WOMAN, wx, J=J)
    if t < 1.1: hx, hy = hand(WOMAN, J['arms']['near']); scarf(im, cam, wx + hx, hy, mode='held')
    return im


def shot2(t):                                       # low detail, static: her feet leave the frame
    cam = Cam(20, 22, 3.6, 300, 72); im = street(cam); i = int(t * 8)
    x = 14 + i * WOMAN['step']; person(im, cam, WOMAN, x, J=F.pose(WOMAN, (i + 2) % 8), z=40)
    shadow(im, cam, 14, -20, 15); scarf(im, cam, 14, 0, z=-20); return im


def shot3(t):                                       # close on him, slow push in, in steps
    s = 4.6 + .15 * int(t * 6); up = t > .8
    return close(MAN, x=20, s=s, hor=86, look=1 if up else .3, down=0 if up else 1, brow=1 if up else 0)


def shot4(t):                                       # sideways follow: he runs, layers slide by depth
    i = int(t * 12); x = 100 + i * R.STEP['Man']; cam = Cam(x + 28, 84, 1.05, 420, 72); im = street(cam)
    C = dict(MAN, hand=MAN['hand'] * .72); J = R.run_pose(C, i % 8)
    hx, hy = hand(C, J['arms']['near']); person(im, cam, C, x, J=J); scarf(im, cam, x + hx, hy, mode='trail', t=i * 1.3)
    for k in range(-1, 12): lamp(im, cam, 40 + k * 330)
    return im


def shot5(t):                                       # medium two-shot, static: the handover
    cam = Cam(430, 84, 2, 420, 62); im = street(cam); g = max(0, min(1, (t - .5) / .4)); g = round(g * 4) / 4
    J = reach(MAN, 8 + 40 * g, 20 + 58 * g); h = max(0, min(1, (t - 1.1) / .4)); h = round(h * 4) / 4
    K = reach(WOMAN, 6 + 34 * h, 14 + 62 * h)
    person(im, cam, MAN, 403, J=J); person(im, cam, WOMAN, 461, J=K, flip=True, smile=h)
    hx, hy = hand(MAN, J['arms']['near']); scarf(im, cam, 403 + hx, hy, mode='held'); return im


def shot6(t):                                       # close on her, static: she looks left at him and smiles
    g = min(1, max(0, (t - .5) / .4)); g = round(g * 3) / 3
    return close(WOMAN, x=466, s=5, hor=86, cx=460, look=-.8, brow=g * .5, smile=g)


SHOTS = [(shot1, 2.75), (shot2, 1.0), (shot3, 1.75), (shot4, 2.0), (shot5, 2.25), (shot6, 2.0)]


def board(path):
    P = [im.resize((W * 2, H * 2), 0) for im in (shot1(1.45), shot2(.3), shot3(1.5), shot4(.75), shot5(1.8), shot6(1.8))]
    D = [ImageDraw.Draw(p) for p in P]
    arrow(D[0], (430, 150), (560, 150)); arrow(D[1], (470, 60), (600, 60)); arrow(D[3], (420, 60), (590, 60))
    for a in ((40, 40, 110, 80), (600, 40, 530, 80), (40, 320, 110, 280), (600, 320, 530, 280)): arrow(D[2], a[:2], a[2:], WHITE)
    N = [('Wide, eye level, static', 'She walks on; her scarf falls. He sees it.', 'Walk: relaxed'), ('Detail, low camera, static', 'The scarf is left behind.', 'Walk: her feet leave the frame'),
         ('Close, slow push in', 'He looks at the scarf, then after her. He decides.', 'Still'), ('Wide, camera follows sideways', 'He runs to catch her.', 'Run: urgent'),
         ('Medium two-shot, static', 'He holds it out. She reaches for it.', 'Still: hands only'), ('Close, static', 'She looks left, at him, and smiles.', 'Still')]
    sheet(path, 'Storyboard: The Scarf. Red arrows: characters. White arrows: camera.', [(p, f'Shot {i + 1}   {n[0]}   {SHOTS[i][1]:g} s', n[1], n[2]) for i, (p, n) in enumerate(zip(P, N))], texth=108)


def video(path):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1920x1080', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '14', '-pix_fmt', 'yuv420p', path], stdin=subprocess.PIPE)
    for fn, sec in SHOTS:
        for i in range(round(sec * FPS)): p.stdin.write(fn(i / FPS).resize((1920, 1080), 0).tobytes())
    p.stdin.close(); return p.wait()


if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True)
    sizes(o + '/01-shot-sizes.png'); rep = heights(o + '/02-camera-height.png'); staging(o + '/03-staging.png'); board(o + '/04-storyboard.png')
    print(json.dumps(dict(camera_height_recovered_from_each_figure=rep, video_exit=video(o + '/05-the-scarf.mp4'))))
