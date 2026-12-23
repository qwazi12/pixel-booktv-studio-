"""Step 0.7: one whole solid character. The step 0.6 head joined to a body that can be seen from any side.

A pose is given in body space: x forward, y up from the ground, z to the character's own right.
  hip, neck: points.  pel, chest, head: (yaw, pitch, roll) in degrees; yaw + turns to the character's left, pitch + looks up, roll + tips to the left.
  legs[R|L]: hip, knee, ankle, ang (foot pitch, + toes up).   arms[R|L]: sh, el, wr.
facing: 90 looks to page right, 0 at us, -90 page left, 180 away.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'pillar-05-face-and-shoulders'))
from face import *
import hands as HD
import figure as FG

SIDES = {'R': 1, 'L': -1}
LOOSE = HD.blend(HD.POSES['relaxed'], HD.POSES['fist'], .55)
V3 = lambda *a: np.array(a, float)
unit = lambda v: v / max(1e-9, np.linalg.norm(v))
frame = lambda yaw=0, pitch=0, roll=0: rot(yaw) @ rot(0, 0, roll) @ rot(0, pitch)
to_form = lambda v: np.array([-v[2], v[1], v[0]])                    # body space to the space of solid.py, seen from the front


def lift(C, J, head=(0, 0, 0), spread=1.0, swap=False):
    """A side-view pose given depth, so the approved walk can be seen from anywhere. near = right side, or left when swap."""
    k = 1 if C['name'] == 'Man' else .86; n, h = J['neck'], J['hip']; lean = math.degrees(math.atan2(n[0] - h[0], n[1] - h[1])); A = J['arms']; L = J['legs']
    tw = lambda d, w: math.degrees(math.asin(max(-.5, min(.5, d / w)))); fl = -1 if swap else 1; Q = dict(hip=V3(*h, 0), neck=V3(*n, 0), pel=(fl * tw(L['near']['hip'][0] - L['far']['hip'][0], C['hip_w'] * .5), 0, 0), chest=(fl * tw(A['near']['sh'][0] - A['far']['sh'][0], 16.6 * k), -lean, 0), head=head, legs={}, arms={})
    for s, nf in (('L', 'near'), ('R', 'far')) if swap else (('R', 'near'), ('L', 'far')):
        q = SIDES[s]; l, a = L[nf], A[nf]; w = C['hip_w'] * .25
        Q['legs'][s] = dict(hip=V3(*l['hip'], q * w), knee=V3(*l['knee'], q * (w - .1)), ankle=V3(*l['ankle'], q * (w - .5)), ang=l['ang'])
        Q['arms'][s] = dict(sh=V3(a['sh'][0], a['sh'][1] - 1.5, q * 8.3 * k), el=V3(*a['el'], q * (8.3 * k + 2.6 * spread)), wr=V3(*a['wr'], q * (8.3 * k + 3.0 * spread)), hand=a.get('hand'))
    return Q


def at_rest(C, head=(0, 0, 0)):
    Q = lift(C, FG.stand(C), head); Q['chest'] = (0, -C['lean'], 0); Q['pel'] = (0, 0, 0); return Q


def blend_pose(a, b, t):
    if isinstance(a, dict): return {k: blend_pose(a[k], b[k], t) for k in a if k in b}
    if a is None or b is None: return None
    if isinstance(a, tuple): return tuple(u + (v - u) * t for u, v in zip(a, b))
    return a + (b - a) * t


class Figure(Drawing):
    """A Drawing in which every part is only traced where it can be."""
    def __init__(self, pg, box, s, tag=1):
        super().__init__(pg, box, s, tag); h, w = int(round((box[3] - box[1]) * s)), int(round((box[2] - box[0]) * s)); self.Z = np.full((h, w), FAR, np.float32); self.who = np.zeros((h, w), np.int32); self.names = ['']

    def put(self, name, F, pts, r, M=np.eye(3), pivot=(0, 0, 0), place=(0, 0, 0), steps=70):
        """pts: points the part surrounds, r: how far it reaches past them."""
        P = np.atleast_2d(pts); s = self.s; x0, _, _, y1 = self.box; H, W = self.Z.shape
        j0, j1 = max(0, int((P[:, 0].min() - r - x0) * s)), min(W, int((P[:, 0].max() + r - x0) * s) + 1); i0, i1 = max(0, int((y1 - P[:, 1].max() - r) * s)), min(H, int((y1 - P[:, 1].min() + r) * s) + 1)
        M = M.astype(np.float32); pv, pw = np.asarray(pivot, np.float32), np.asarray(place, np.float32); self.names.append(name); self.M[name] = (M, pv, pw)
        if j1 <= j0 or i1 <= i0: return
        X, Y = np.meshgrid(x0 + np.arange(j0, j1) / s, y1 - np.arange(i0, i1) / s); xy = np.stack([X.ravel(), Y.ravel()], 1).astype(np.float32); top, low = P[:, 2].max() + r, P[:, 2].min() - r
        z = np.full(len(xy), top, np.float32); done = np.zeros(len(xy), bool); live = np.arange(len(xy))
        for _ in range(steps):
            d = F((np.column_stack([xy[live], z[live]]) - pw) @ M + pv); z[live] -= d * .88; hit = d < .02; done[live[hit]] = True; live = live[~hit & (z[live] > low)]
            if not len(live): break
        d = np.where(done, z, FAR).reshape(X.shape); a, w = self.Z[i0:i1, j0:j1], self.who[i0:i1, j0:j1]; m = d > a; w[m] = len(self.names) - 1; a[m] = d[m]

    def crop(self, name, m=1.0):
        """The region around one part, with only that part marked, for finer work on it."""
        w = self.who == self.names.index(name); i, j = np.where(w)
        if not len(i): return None
        g = int(m * self.s); i0, i1, j0, j1 = max(0, i.min() - g), i.max() + g, max(0, j.min() - g), j.max() + g; x0, _, _, y1 = self.box
        D = Figure.__new__(Figure); D.pg, D.s, D.tag, D.names, D.M = self.pg, self.s, self.tag, self.names, self.M; D.Z = self.Z[i0:i1, j0:j1].copy(); D.who = np.where(w, self.who, 0)[i0:i1, j0:j1]
        D.box = (x0 + j0 / self.s, y1 - i1 / self.s, x0 + j1 / self.s, y1 - i0 / self.s); return D


def grip_hand(pg, C, wr, d, th, s, pose, size, props=(), tone=0, dark=.88):
    """The jointed hand at any angle. d: finger direction, th: thumb direction, both in page space."""
    d = unit(d); th = unit(th - d * (th @ d)); b = np.cross(d, th) * SIDES[s]; a = math.atan2(d[0], -d[1]) if abs(d[2]) < .995 else 0; n = V3(math.cos(a), math.sin(a), 0) * SIDES[s]
    HD.draw(pg, (wr[0], wr[1]), size, pose, math.degrees(a), math.degrees(math.atan2(-(b @ n), th @ n)), math.degrees(math.asin(np.clip(d[2], -1, 1))), s == 'L', tone, dark, props, .1)


def person(pg, C, Q, facing=90, e=None, mouth=None, hands=None, held=None, tag=1, s=None):
    """Draw the whole character. hands: {R: pose, L: pose}. held: (side, function) for something in the grip."""
    man = C['name'] == 'Man'; k = 1 if man else .86; T = TONE[C['name']]; e = {**REST, **(e or {})}; s = s or float(np.clip(pg.K, 9, 18)); hands = hands or {}; B = rot(facing); S = lambda v: B @ to_form(v)
    pel, che = B @ frame(*Q['pel']), B @ frame(*Q['chest']); hip, nk = S(Q['hip']), S(Q['neck']); up = C['H'] - C['head'] - (C['hip_c'] + C['bob'] + C['neck'])
    O = nk + che @ V3(0, up, 1.0); hp = V3(0, 3.4, -1.4); M = B @ frame(*Q['head']); nod = -math.sin(math.radians(Q['head'][1])); skull = nk + (che @ V3(0, up + 3.4, 0)) * .6 + V3(0, up + 3.4, 0) * .4 + M @ V3(0, -.4 * abs(nod), 1.6 * max(0, nod) + .2)
    LG = {q: {n: S(v) if isinstance(v, np.ndarray) else v for n, v in Q['legs'][q].items()} for q in 'RL'}; AR = {q: {n: S(v) if isinstance(v, np.ndarray) else v for n, v in Q['arms'][q].items()} for q in 'RL'}
    pts = np.array([hip, nk, skull] + [LG[q][n] for q in 'RL' for n in ('hip', 'knee', 'ankle')] + [AR[q][n] for q in 'RL' for n in ('sh', 'el', 'wr')]); lo, hi = pts.min(0), pts.max(0)
    D = Figure(pg, (math.floor(lo[0] - 14), math.floor(lo[1] - 12), math.ceil(hi[0] + 14), math.ceil(hi[1] + 17)), s, tag); near = lambda P, R, o: (P - np.asarray(o, np.float32)) @ R.astype(np.float32)
    # ---- shapes
    hw = C['hip_w'] / 2; belly = (hip + che @ V3(0, 0, 0) + (O - hip) * .38); sh = {q: near(AR[q]['sh'], che, O) for q in 'RL'}
    def trunk(p):
        c = near(p, che, O); f = ell(c, (0, -13.5 * k, -.9), (6.7 * k, 10.0 * k, 5.2 * k))
        for q in 'RL':
            x = -SIDES[q]; f = join(f, cap(c, (x * 1.2, -2.8, -2.2), sh[q] + (-x * .9, 1.5 * k, -.2), 1.9 * k, 1.8 * k), 1.6); f = join(f, cap(c, (x * 1.0, -6.0 * k, 1.8), sh[q] + (-x * .8, .4, .6), 1.5 * k, 1.9 * k), 1.8)
        return f
    hips = lambda p: join(ell(near(p, pel, hip), (0, -.6, -.4), (hw - .5, 6.4 if man else 7.4, 5.6)), ell(p, belly, (6.0 * k, 7.5 if man else 9, 5.0 * k)), 3.0 if man else 4.5)
    if man: cut, fit = (lambda p: -near(p, pel, hip)[:, 1] - 2.6), .75; coat = lambda p: np.maximum(join(trunk(p), join(hips(p), ell(near(p, pel, hip), (0, 0, 0), (hw + .5, 7, 6.0)), 1), 3.2) - fit, cut(p))
    else: cut, fit = (lambda p: -near(p, che, O)[:, 1] - 20.5 * k), .45; coat = lambda p: np.maximum(join(trunk(p), hips(p), 3.0) - fit, cut(p))
    D.put('hips', hips if man else (lambda p: join(hips(p), ell(p, hip + (O - hip) * .5, (6.0 * k, 7, 4.6 * k)), 3.0)), [hip, belly, hip + (O - hip) * .5], 10); D.put('coat', coat, [hip, O, AR['R']['sh'], AR['L']['sh']], 11)
    nr = 2.75 if man else 2.05; D.put('neck', lambda p: cap(p, O + che @ V3(0, -4.2, -1.0), skull + M @ V3(0, .2, .4), nr + .25, nr), [O + che @ V3(0, -4.2, -1.0), skull], 4)
    r = (4.9, 4.1, 3.4) if man else (5.3, 4.2, 3.6)
    for q in 'RL':
        l = LG[q]; h, kn, an = l['hip'], l['knee'], l['ankle']; en = kn + (an - kn) * .90
        D.put('leg' + q, lambda p, h=h, kn=kn, en=en: join(cap(p, h + (kn - h) * .12, kn, r[0], r[1]), cap(p, kn, en, r[1] - .1, r[2]), 1.0), [h, kn, en], 7)
        a = math.radians(l['ang']); fw = to_form(V3(math.cos(a), math.sin(a), 0)); uu = to_form(V3(-math.sin(a), math.cos(a), 0)); fr = B @ frame(l.get('yaw', 0)) @ np.stack([np.cross(uu, fw), uu, fw], 1); A, n = C['ankle'], C['foot']
        def shoe(p, fr=fr, an=an):
            c = near(p, fr, an); f = cap(c, (0, -A + 2.2, -.7), (0, -A + 1.75, n - 4.6), 2.45, 2.05); f = join(f, cap(c, (0, 1.2, -.3), (0, -A + 2.5, n * .42), 2.35, 1.9), 1.2); return np.maximum(f, -(c[:, 1] + A))
        D.put('shoe' + q, shoe, [an + fr @ V3(0, -A, -3), an + fr @ V3(0, 0, 0), an + fr @ V3(0, -A, n - 3)], 3.2)
        v = AR[q]; a0, el, wr = v['sh'], v['el'], v['wr']; u = unit(el - a0)
        def sleeve(p, a0=a0, el=el, wr=wr, u=u):
            f = join(cap(p, a0, el, 3.25 * k, 2.75 * k), cap(p, a0 + (0, .2, 0), a0 + u * 5.5, 3.9 * k, 2.5 * k), 1.0); return join(f, cap(p, el, el + (wr - el) * .97, 2.7 * k, 2.1 * k), .7)
        D.put('arm' + q, sleeve, [a0, el, wr], 5)
    D.put('head', solid_head(man, round(jaw_of(e, mouth))), [skull, skull + M @ V3(0, 7, -1)], 13, M, hp, skull)
    # ---- pencil: things behind the body, then the body, then hands in front
    det = pg.K > 3.5; fine = min(3.4, max(1.3, .62 * math.sqrt(pg.K))); H = []
    for q in 'RL':
        v = Q['arms'][q]; d = unit(v['wr'] - v['el']); th = v['th'] if v.get('th') is not None else V3(-d[1], d[0], 0) if abs(d[2]) < .9 else V3(0, 1, 0); d = S(d); th = S(th)
        if v.get('hand') is not None and held and held[0] == q: a = math.radians(v['hand']); d = S(V3(math.sin(a), -math.cos(a), 0)); th = S(V3(math.cos(a), math.sin(a), 0))
        wr = AR[q]['wr']; c = wr + d * 3; x0, _, _, y1 = D.box; i, j = int(np.clip((y1 - c[1]) * s, 0, D.Z.shape[0] - 1)), int(np.clip((c[0] - x0) * s, 0, D.Z.shape[1] - 1)); front = D.Z[i, j] < c[2] + 1.2
        hold = held and held[0] == q; pose = HD_GRIP()[0] if hold else hands.get(q, LOOSE); pose = HD.POSES[pose] if isinstance(pose, str) else pose
        H.append((front or hold, lambda q=q, wr=wr, d=d, th=th, hold=hold, pose=pose: grip_hand(pg, C, wr, d, th, q, pose, C['hand'] * 1.06, [(np.array([0, *HD_GRIP()[2]]), held[1])] if hold else (), T['skin'])))
    for f, go in H:
        if not f: go()
    D.cover(); own = lambda n: D.who == D.names.index(n); part = lambda m, t, w=fine, ang=58, dk=.55: D.pg.part(D.mask(m), t, dark=dk, width=w, ang=ang) if m.any() else None
    legs = own('hips') | own('legR') | own('legL'); m, p = D.own('coat'); c = near(p, che, O); flap = m & (np.abs(c[..., 0]) < 2.7 + .04 * -c[..., 1]) & (c[..., 2] > 0) & (np.abs(c[..., 0] / np.maximum(.1, c[..., 2])) < 1.4)
    part(legs, T['legs']); part(own('shoeR') | own('shoeL'), T['shoe']); part(own('neck'), T['skin']); part((m & ~flap) | own('armR') | own('armL'), T['top']); part(flap, 0)
    body = D.who.copy(); body[own('head')] = 0; full, D.who = D.who, body; shade(D, flap); D.who = full
    X = D.crop('head')
    if X is not None: ink_head(X, C, e, mouth)
    r_ = max(1, int(round(min(5.0, max(1.8, .95 * math.sqrt(pg.K))) / 2))); D.edges(gap=max(.32, 2.6 * r_ / pg.K))
    if det: folds(D, C, Q, LG, AR, near, pel, che, hip, O, man, k)
    for f, go in H:
        if f: go()
    return D


def HD_GRIP():
    import pencil; return pencil.grip()


def shade(D, keep, light=(-.5, .6, .62), at=.34, t=.40):
    """Shadow side of the body, the white shirt left lighter."""
    w = D.who > 0
    if not w.any(): return
    z = cv2.GaussianBlur(np.where(w, D.Z, D.Z[w].min()), (0, 0), .4 * D.s); g = lambda a, b: cv2.Sobel(z, cv2.CV_32F, a, b, ksize=3) / 8 * D.s
    n = np.stack([-g(1, 0), g(0, 1), np.ones_like(z)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); L = np.array(light) / np.linalg.norm(light); d = n @ L
    D.pg.hatch(D.mask((d < at) & w & ~keep), t, 40); D.pg.hatch(D.mask((d < at - .15) & keep), t * .6, 40)


def folds(D, C, Q, LG, AR, near, pel, che, hip, O, man, k):
    """Creases where cloth gathers: inside elbows, behind knees, cuffs."""
    pg = D.pg; fine = min(3.0, max(1.2, .55 * math.sqrt(pg.K)))
    def seen(v, n): x0, _, _, y1 = D.box; i, j = int((y1 - v[1]) * D.s), int((v[0] - x0) * D.s); return 0 <= i < D.who.shape[0] and 0 <= j < D.who.shape[1] and D.who[i, j] == D.names.index(n)
    def bend(a, j, b, r, n, dk=.55):
        u, w = unit(a - j), unit(b - j); m = u + w; q = np.linalg.norm(m[:2])
        if q < .35 or not seen(j, n): return
        m = m / np.linalg.norm(m)
        for o, l in ((-.9, 1.6), (.8, 1.3)):
            x = j + m * r * .8 + w * o; y = j + m * r * (.8 - l * .62) + w * o * 2.2
            if seen(x * .7 + y * .3, n): pg.line([tuple(x[:2]), tuple((x * .5 + y * .5 + w * .3)[:2]), tuple(y[:2])], dk, fine)
    for q in 'RL':
        l, a = LG[q], AR[q]; bend(l['hip'], l['knee'], l['ankle'], 4.2, 'leg' + q); bend(a['sh'], a['el'], a['wr'], 2.8 * k, 'arm' + q)
        d = unit(a['wr'] - a['el']); n = unit(np.cross(d, V3(0, 0, 1))); c = a['wr'] - d * 1.7
        if abs(d[2]) < .8 and seen(c, 'arm' + q): pg.line([tuple((c + n * 2 * k)[:2]), tuple((c + d * .5)[:2]), tuple((c - n * 2 * k)[:2])], .55, fine)
