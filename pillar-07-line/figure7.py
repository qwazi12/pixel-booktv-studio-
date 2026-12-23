"""Step 0.8: the whole body in line. Same poses and measurements as step 0.7 (nothing about how anyone moves lives here), new forms and new drawing.

Torso and clothes are lofted from authored contours between pelvis and chest; limbs are tapered sleeves with a cut hem; hands are the step 0.4 joints.
"""
from head import *
from body import V3, SIDES, LOOSE, unit, frame, to_form, lift, at_rest, blend_pose
import hands as HD
import figure as FG

HS = .95                                                             # head size against step 0.7
#        height above the hip joint line, up to the chin (30.8 for the man)
BODY = {True: dict(h=[-7, -4, 0, 4, 9, 14, 18, 21, 23.5, 25.5, 27.5, 30], w=[6.8, 8.0, 8.1, 7.4, 7.3, 8.6, 9.3, 8.9, 6.6, 4.4, 3.2, 3.0], f=[3.6, 4.6, 4.8, 4.5, 4.7, 5.6, 5.9, 5.0, 3.6, 2.7, 2.6, 2.6], b=[4.2, 5.3, 5.0, 3.9, 3.9, 5.0, 5.4, 5.2, 4.3, 3.4, 3.0, 3.0]),
        False: dict(h=[-7, -4, 0, 4, 9, 13, 16.5, 19, 21.5, 23.5, 25.5, 28.5], w=[7.4, 8.7, 8.5, 7.0, 5.6, 6.5, 7.3, 7.0, 5.0, 3.2, 2.3, 2.2], f=[3.6, 4.4, 4.5, 4.0, 3.9, 5.2, 5.3, 4.2, 2.8, 2.0, 1.9, 1.9], b=[4.2, 5.4, 5.1, 3.7, 3.2, 4.0, 4.4, 4.3, 3.5, 2.7, 2.3, 2.3])}
COAT = {True: dict(h=[-1.5, 0, 1.6, 2.3, 4.2, 9, 14, 18.5, 21.5, 23.8, 25.8, 27.6], w=[9.3, 9.2, 9.0, 9.9, 10.3, 10.1, 10.0, 9.9, 8.9, 6.6, 4.7, 3.8], f=[6.3, 6.2, 6.0, 7.0, 7.3, 7.0, 7.1, 6.9, 5.7, 4.2, 3.5, 3.4], b=[6.4, 6.3, 6.0, 6.8, 6.9, 6.0, 6.2, 6.4, 5.9, 4.8, 4.0, 3.8]),
        False: dict(h=[8.0, 9.5, 11, 14, 17, 19.5, 21.8, 23.6, 25.4], w=[7.2, 7.5, 7.7, 8.0, 8.3, 7.9, 5.6, 3.9, 3.0], f=[5.6, 5.8, 6.0, 6.2, 6.0, 4.9, 3.4, 2.7, 2.6], b=[4.8, 4.9, 4.9, 5.0, 5.2, 5.0, 4.1, 3.3, 3.0])}
CUT = {True: -.7, False: 8.3}                                       # jacket hem
_LS = {(n, m): {k: PchipInterpolator(t[m]['h'], t[m][k]) for k in 'wfb'} for n, t in (('body', BODY), ('coat', COAT)) for m in t}


class Trunk:
    """Page space to torso space: x across, height above the hips, z forward, with the spine bending between pelvis and chest."""
    def __init__(self, hip, O, pel, che): self.hip, self.ax = hip.astype(np.float32), (O - hip).astype(np.float32); self.L = float(np.linalg.norm(self.ax)); self.ax /= self.L; self.pel, self.che = pel.astype(np.float32), che.astype(np.float32)

    def basis(self, h):
        t = np.clip((h / self.L - .1) / .6, 0, 1)[..., None]; x = self.pel[:, 0] * (1 - t) + self.che[:, 0] * t; z = self.pel[:, 2] * (1 - t) + self.che[:, 2] * t; z = z - self.ax * (z @ self.ax)[..., None]; z /= np.linalg.norm(z, axis=-1, keepdims=True); x = np.cross(np.broadcast_to(self.ax, z.shape), z); return x, z

    def local(self, p): d = p - self.hip; h = d @ self.ax; x, z = self.basis(h); return np.stack([(d * x).sum(-1), h, (d * z).sum(-1)], -1)

    def page(self, q): q = np.atleast_2d(np.asarray(q, np.float32)); x, z = self.basis(q[:, 1]); return self.hip + q[:, :1] * x + q[:, 1:2] * self.ax + q[:, 2:] * z

    def loft(self, q, n, man, grow=0.0):
        S = _LS[n, man]; h = np.clip(q[..., 1], S['w'].x[0], S['w'].x[-1]); w, f, b = (S[k](h).astype(np.float32) + grow for k in 'wfb'); z = q[..., 2]; d = np.where(z > 0, f, b); r = ((np.abs(q[..., 0]) / w) ** 2.35 + (np.abs(z) / d) ** 2.35) ** (1 / 2.35); return (r - 1) * np.minimum(w, d)

    def skin(self, a, h, n, man, out=.05):
        """A point on the garment: a is the angle round the body, 0 in front, + to page right when it faces us."""
        S = _LS[n, man]; w, f, b = (float(S[k](h)) + out for k in 'wfb'); s, c = math.sin(a), math.cos(a); d = f if c > 0 else b; r = ((abs(s) / w) ** 2.35 + (abs(c) / d) ** 2.35) ** (-1 / 2.35); return np.array([s * r, h, c * r])


def limb(p, a, b, ra, rb): return cap(p, a, b, ra, rb)


def creased(f, p, j, u, m, bend, r, amp=.30):
    """Cloth gathers on the inside of a bend and pulls smooth on the outside."""
    d = p - j; s = d @ u.astype(np.float32); q = d @ m.astype(np.float32); return f - amp * bend * np.exp(-(s / (r * .85)) ** 2) * np.clip(q / r + .25, 0, 1) * np.cos(s * 5.2 / r + 1.3)


class Person:
    """Forms first, then lines. dressed=False gives the figure under the clothes."""
    def __init__(self, pl, C, Q, ox, oy, K, facing=90, e=None, mouth=None, hands=None, held=None, seed=1, s=None, dressed=True, head=True):
        self.C, self.man, self.K, self.dressed = C, is_man(C), K, dressed; man = self.man; k = self.k = 1 if man else .86; B = self.B = rot(facing); S = lambda v: B @ to_form(v); hands = hands or {}
        pel, che = B @ frame(*Q['pel']), B @ frame(*Q['chest']); hip, nk = S(Q['hip']), S(Q['neck']); up = C['H'] - C['head'] - (C['hip_c'] + C['bob'] + C['neck']); O = nk + che @ V3(0, up, 1.0); self.pel, self.che, self.O, self.hip = pel, che, O, hip
        M = self.M = B @ frame(*Q['head']); nod = -math.sin(math.radians(Q['head'][1])); self.at = nk + (che @ V3(0, up + 3.4, 0)) * .6 + V3(0, up + 3.4, 0) * .4 + M @ V3(0, -.4 * abs(nod) - .35, 1.6 * max(0, nod) + .2)
        cv = lambda d: {n: S(v) if isinstance(v, np.ndarray) else v for n, v in d.items()}; self.LG, self.AR = {q: cv(Q['legs'][q]) for q in 'RL'}, {q: cv(Q['arms'][q]) for q in 'RL'}; LG, AR = self.LG, self.AR
        pts = np.array([hip, nk, self.at] + [LG[q][n] for q in 'RL' for n in ('hip', 'knee', 'ankle')] + [AR[q][n] for q in 'RL' for n in ('sh', 'el', 'wr')]); lo, hi = pts.min(0), pts.max(0)
        sc = self.sc = Scene(pl, ox, oy, K, (math.floor(lo[0] - 14), math.floor(lo[1] - 12), math.ceil(hi[0] + 14), math.ceil(hi[1] + 19)), s, seed); T = self.T = Trunk(hip, O, pel, che)
        self.hem = {}; self.pants(LG); self.torso(AR); self.shoes(LG, B); self.sleeves(AR)
        for q in 'RL': self.hand(q, Q['arms'][q], AR[q], S, hands.get(q, LOOSE), held if held and held[0] == q else None)
        nr = 2.75 if man else 2.0; base = T.page([(0, T.L - 4.5, -1.2)])[0]; self.nb = base; top = self.at + M @ V3(0, .6, .1); sc.put('neck', lambda p: join(cap(p, base, top, nr + .35, nr), cap(p, T.page([(0, T.L - 7, -2.2)])[0], top - (0, 1, 0), nr + .3, nr - .5), .8), [base, top], 4.5)
        self.head = Head(sc, C, M, self.at, e, mouth, size=HS) if head else None

    # ---- forms -------------------------------------------------------------
    def pants(self, LG):
        """Seat and two legs. Each leg is its own solid, so one always passes in front of the other."""
        man, sc, T = self.man, self.sc, self.T; ra, rb, rc = (4.65, 3.65, 3.45) if man else (4.7, 4.1, 5.0); g = .40
        if not self.dressed: ra, rb, rc = (4.4, 3.0, 2.0) if man else (4.3, 2.7, 1.8); g = 0
        top = 5.4 if man else 11.6; seat = lambda c: -join(-T.loft(c, 'body', man, g), c[..., 1] + 5.4 + .10 * c[..., 0] ** 2 * 0, 2.6)
        for q in 'RL':
            l = LG[q]; h, kn, an = l['hip'], l['knee'], l['ankle']; v = unit(an - kn); en = kn + (an - kn) * (1.02 if man else 1.08); u = unit(kn - h); fold = u @ v; bk = unit(v - u) if fold < .9995 else -self.pel[:, 2]; bk = unit(bk - v * (bk @ v)); bend = float(np.clip(math.degrees(math.acos(np.clip(fold, -1, 1))) / 70, 0, 1)); a0 = h + (kn - h) * .08 - (self.pel[:, 0] * np.sign((h - self.hip) @ self.pel[:, 0]) * .1); self.hem[q] = (en, v, rc); l.update(u=u, v=v, bk=bk, bend=bend); V = v.astype(np.float32); side = np.sign((h - self.hip) @ self.pel[:, 0]) or 1
            def F(p, a0=a0, kn=kn, en=en, v=v, V=V, bk=bk, bend=bend, side=side, an=an):
                c = T.local(p); hp = np.maximum(np.maximum(seat(c), c[..., 1] - top), -side * c[..., 0] - .15)
                if self.dressed:
                    s = (p - en) @ V; f = join(cap(p, a0, kn, ra, rb), np.maximum(cap(p, kn, en + v * 3, rb, rc + (rc - rb) * .15), s), .6); f = creased(f, p, kn, v, bk, .25 + bend, rb, .34); f = f - (.20 if man else .06) * np.exp(-((s + 2.2) / 1.7) ** 2) * np.cos(s * 3.0 + side) * np.clip(-s, 0, 1)
                else: f = join(cap(p, a0, kn, ra, rb), join(cap(p, kn, an, rb - .3, rc), cap(p, kn + (an - kn) * .15 + bk * .8, kn + (an - kn) * .45 + bk * .5, 2.3, 2.0), 1.0), .8)
                return join(f, hp, 1.8)
            sc.put('leg' + q, F, [a0, kn, en, T.page([(0, top, 0)])[0]], 10.5, slack=.78)
        sc.put('seat', lambda p: (lambda c: np.maximum(seat(c) - .03, c[..., 1] - top))(T.local(p)), [self.hip, T.page([(0, top, 0)])[0]], 10.5, slack=.8)

    def torso(self, AR):
        man, sc, T, k = self.man, self.sc, self.T, self.k; P = [self.hip, self.O, AR['R']['sh'], AR['L']['sh']]; sh = {q: T.local(AR[q]['sh'][None])[0] for q in 'RL'}; self.shl = sh; top = T.L
        def base(c, g=0):
            f = T.loft(c, 'body', man, g)
            for q in 'RL': x = np.sign(sh[q][0]) or 1; f = join(f, cap(c, (x * 1.4, top - 3.6, -1.9), sh[q] + (-x * 1.2, 1.7 * k, -.4), 1.5 * k, 2.0 * k), 1.6)
            return f
        if not self.dressed:
            def bare(p):
                c = T.local(p); f = base(c)
                for x in (-1, 1): f = join(f, ell(c, (x * 3.9 * k, 17.6 * (1 if man else .93), 3.6), (3.6, 2.7, 2.4) if man else (2.7, 2.6, 2.8)), .9); f = join(f, ell(c, (x * 4.6 * k, 16.5, -3.4), (3.2, 4.4, 2.0)), 1.0)
                return f
            sc.put('torso', bare, P, 11); return
        hole = lambda c: ell(c, (0, top - 3.4, 1.4), (4.5, 3.9, 6.5) if man else (4.1, 5.0, 6.5))
        sc.put('chest', lambda p: (lambda c: np.maximum(np.maximum(base(c, -.1), c[..., 1] - top + 3), 13 - c[..., 1]))(T.local(p)), P, 11)
        sc.put('shirt', lambda p: (lambda c: np.maximum(np.maximum(np.maximum(base(c, .28), -hole(c)), (4.8 if man else 11) - c[..., 1]), c[..., 1] - top + 3))(T.local(p)), P, 11)
        cut = CUT[man]; op = self.op = PchipInterpolator([-3, 2, 10, 18, 23, 28], [2.1, 2.3, 2.5, 2.7, 3.4, 4.2] if man else [2.6, 2.6, 3.0, 3.4, 3.9, 4.6]); Lk = top - 30.8 if man else 0
        def coat(p):
            c = T.local(p); f = T.loft(c, 'coat', man)
            for q in 'RL': x = np.sign(sh[q][0]) or 1; f = join(f, cap(c, (x * 2.3, top - 4.0, -1.9), sh[q] + (-x * .5, 1.55 * k, -.3), 2.0 * k, 2.55 * k), 1.8)
            f = f - (.22 if man else .10) * np.exp(-((c[..., 1] - cut - 3.6) / 1.8) ** 2) * np.cos(np.arctan2(c[..., 0], c[..., 2]) * 9 + 1) ; f = np.maximum(f, cut - c[..., 1]); f = np.maximum(f, np.where(c[..., 2] > .5, op(np.clip(c[..., 1], -3, 28)) - np.abs(c[..., 0]), -9)); return np.maximum(np.maximum(f, -ell(c, (0, top - .6, .5), (3.7 * k, 3.6, 4.2 * k))), c[..., 1] - top + 2.6)
        sc.put('coat', coat, P, 12, slack=.78)
        if man:
            def collar(p):
                c = T.local(p); y = top - c[..., 1]; r = np.hypot(c[..., 0], (c[..., 2] + 1.0) * 1.02); a = np.degrees(np.abs(np.arctan2(c[..., 0], c[..., 2] + 1.0))); rc = 3.75 + np.clip(y - 1.6, 0, 9) * .50; tip = 6.9 + 1.9 * np.exp(-((a - 42) / 15) ** 2) - 1.0 * np.clip((a - 80) / 60, 0, 1)
                f = np.abs(r - rc) * .85 - .32; return np.maximum(np.maximum(f, np.maximum(y - tip, 1.7 + 2.2 * np.clip((70 - a) / 60, 0, 1) - y) * .8), (24 + (y - 3) * 1.2 - a) * .07)
            sc.put('collar', collar, [self.O + self.che @ V3(0, -3, 0)], 11, slack=.7)

    def shoes(self, LG, B):
        C, sc = self.C, self.sc; A, n = C['ankle'], C['foot']; w = 1 if self.man else .84; self.ft = {}
        for q in 'RL':
            l = LG[q]; a = math.radians(l['ang']); fw = to_form(V3(math.cos(a), math.sin(a), 0)); uu = to_form(V3(-math.sin(a), math.cos(a), 0)); fr = B @ frame(l.get('yaw', 0)) @ np.stack([np.cross(uu, fw), uu, fw], 1); an = l['ankle']; self.ft[q] = (fr, an); R = fr.astype(np.float32)
            def F(p, R=R, an=an.astype(np.float32)):
                c = (p - an) @ R; f = cap(c, (0, -A + 2.0, -1.1), (0, -A + 1.75, n - 5.0), 2.25 * w, 1.95 * w); f = join(f, ell(c, (0, -A + 1.35, n - 5.6), (2.5 * w, 1.75, 3.0)), .8); f = join(f, cap(c, (0, 1.0, -.6), (0, -A + 2.7, n * .34), 2.1 * w, 1.7 * w), 1.1); s = np.abs(np.hypot(c[..., 0] / 1.0, 0)); f = np.maximum(f, -(c[:, 1] + A)); return f - .16 * np.clip((-A + 1.0 - c[:, 1]) / .12, 0, 1)
            sc.put('shoe' + q, F, [an, an + fr @ V3(0, -A, -3), an + fr @ V3(0, -A, n - 3)], 3.4)

    def sleeves(self, AR):
        k, sc, man = self.k, self.sc, self.man; self.cuff = {}
        for q in 'RL':
            v = AR[q]; a, el, wr = v['sh'], v['el'], v['wr']; u, w = unit(el - a), unit(wr - el); c = float(np.clip(u @ w, -1, 1)); bend = float(np.clip(math.degrees(math.acos(c)) / 80, 0, 1)); m = unit(w - u) if c < .998 else unit(self.che[:, 2] - u * (self.che[:, 2] @ u)); v.update(u=u, v=w, m=m, bend=bend); ce = wr - w * (.5 if man else 1.6); cs = ce - w * (2.0 if man else 1.5); self.cuff[q] = (cs, ce, w); W, U = w.astype(np.float32), u.astype(np.float32)
            if self.dressed:
                r0, r1, r2, r3 = (3.75, 3.45, 3.15, 2.35) if man else (2.95, 2.65, 2.45, 1.95)
                def F(p, a=a, el=el, cs=cs, ce=ce, W=W, m=m, bend=bend, u=u, w=w):
                    f = join(cap(p, a - u * .2, el, r0, r1), cap(p, el, cs - W * 1.0, r1 - .05, r2), .7); f = creased(f, p, el, w, m, .45 + .8 * bend, r1, .36); s = (p - cs) @ W; f = f - .18 * np.exp(-((s + 1.6) / 1.4) ** 2) * np.cos(s * 3.6); f = np.maximum(f, s); return np.minimum(f, np.maximum(cap(p, cs - W, ce + W * 3, r3, r3), np.maximum((p - ce) @ W, -s - .6)))
                sc.put('arm' + q, F, [a, el, wr], 5.8, slack=.8)
                sc.put('wrist' + q, lambda p, el=el, wr=wr: cap(p, el, wr, 1.9 * k, 1.35 * k), [el, wr], 2.5)
            else:
                def F(p, a=a, el=el, wr=wr, u=u, w=w, m=m, bend=bend):
                    out = unit(np.cross(u, np.cross(self.che[:, 1], u) + 1e-6)); f = cap(p, a, el, 2.6 * k, 2.05 * k); f = join(f, cap(p, a + (0, .4 * k, 0), a + u * 6.0 * k, 3.45 * k, 1.9 * k), 1.0); f = join(f, ell_at(p, a + u * 8.6 * k + m * .75 * k, u, (2.15 + .35 * bend) * k, 4.6 * k), .9); f = join(f, ell_at(p, a + u * 9.6 * k - m * .8 * k, u, 1.9 * k, 5.2 * k), .9); g = cap(p, el, wr, 2.0 * k, 1.35 * k); g = join(g, ell_at(p, el + w * 4.2 * k, w, 2.45 * k, 4.6 * k), .9); return join(f, g, .7)
                sc.put('arm' + q, F, [a, el, wr], 5)

    def hand(self, q, src, v, S, pose, held):
        sc, C = self.sc, self.C; wr = v['wr']; d0 = unit(src['wr'] - src['el']); th = src['th'] if src.get('th') is not None else V3(-d0[1], d0[0], 0) if abs(d0[2]) < .9 else V3(0, 1, 0); d, th = S(d0), S(th)
        if src.get('d') is not None: d = S(src['d'])
        pose = HD.POSES[pose] if isinstance(pose, str) else pose; d = unit(d); th = unit(th - d * (th @ d)); b = np.cross(d, th) * SIDES[q]; z = C['hand'] * 1.10; R = np.stack([th, d, b]); at = lambda P: wr + (np.atleast_2d(P) @ R) * z
        F = [at(HD.finger(i, f)) for i, f in enumerate(pose['f'])]; T = at(HD.thumb(pose['t'])); KN = at(HD.KN); w0 = at([(.07, .02, 0), (-.07, .02, 0)]); v.update(F=F, T=T, hb=b, hd=d, hth=th, hz=z, hat=at); far = [wr, *KN, *T]
        def palm(p):
            f = cap(p, w0[0], KN[0], .062 * z, .058 * z)
            for a, c in ((w0[0], KN[1]), (w0[1], KN[2]), (w0[1], KN[3])): f = join(f, cap(p, a, c, .064 * z, .054 * z), .05 * z)
            f = join(f, cap(p, KN[0], KN[3], .052 * z, .046 * z), .04 * z); return join(f, cap(p, T[0], T[1], .085 * z, HD.TRAD[1] * z), .05 * z)
        sc.put('palm' + q, palm, far, .14 * z)
        for i, P in enumerate(F):
            r = [x * z * .98 for x in HD.RAD[i]]; sc.put(f'f{i}{q}', lambda p, P=P, r=r: join(join(cap(p, P[0], P[1], r[0], r[1]), cap(p, P[1], P[2], r[1], r[2]), .02 * z), cap(p, P[2], P[3], r[2], r[3]), .02 * z), P, .1 * z)
        r = [x * z for x in HD.TRAD]; sc.put('f4' + q, lambda p: join(cap(p, T[1], T[2], r[1] * .95, r[2]), cap(p, T[2], T[3], r[2], r[3]), .02 * z), T[1:], .12 * z)
        if held:
            for n, (G, around, rr) in held[1](at, z).items(): sc.put(n, G, around, rr)

    # ---- lines -------------------------------------------------------------
    def draw(self, guides=0, folds=True, head=True):
        sc = self.sc; lab = sc.who.astype(np.int16) * 10; idx = {n: i * 10 for i, n in enumerate(sc.names)}; soft = []; fine = self.K > 8
        for q in 'RL':
            for i in range(5): soft.append((idx['palm' + q], idx[f'f{i}{q}']))
            if 'wrist' + q in idx: soft.append((idx['palm' + q], idx['wrist' + q]))
            else: soft.append((idx['palm' + q], idx['arm' + q]))
            if not fine: soft += [(idx[f'f{i}{q}'], idx[f'f{j}{q}']) for i in range(5) for j in range(i + 1, 5)]
        soft += [(idx['seat'], idx['legR']), (idx['seat'], idx['legL'])]
        if 'chest' in idx: soft.append((idx['chest'], idx['neck']))
        if 'torso' in idx: soft += [(idx['torso'], idx[n]) for n in ('neck', 'armR', 'armL', 'seat', 'legR', 'legL')]
        if self.head:
            a = self.head.areas(); h = idx['head']; lab = np.where(a > 0, h + a, lab); soft += [(h + 1, h + 2), (h + 1, h + 3), (h + 2, h + 3)] + ([(h + 1, idx['neck'])] if False else [])
        sc.paper(); sc.contours(lab, soft, gap=.36, least=.8 if fine else 1.2, eps=.15)
        if self.head and head: self.head.draw(guides)
        if folds: (self.cloth if self.dressed else self.muscle)()
        self.neck_lines(); self.hands_lines()
        return self

    def ring(self, j, u, m, r, P):
        """Points on a limb: (along, degrees round it from the inside of the bend)."""
        n = np.cross(u, m); return np.array([j + u * s + (m * math.cos(math.radians(a)) + n * math.sin(math.radians(a))) * r for s, a in P])

    def cloth(self):
        """Folds only where cloth is squeezed or pulled: elbow, cuff, armpit, knee, hem, crotch, waistband. No two sides alike."""
        sc, man, T, k = self.sc, self.man, self.T, self.k; big = self.K > 8; LEGS = ['legR', 'legL', 'seat']
        for n_, q in enumerate('RL'):
            g = np.random.default_rng([7, n_, man]); J = lambda P, a=7, d=.25: [(x + g.normal(0, d), y + g.normal(0, a)) for x, y in P]
            v = self.AR[q]; n = 'arm' + q; r1 = 3.45 if man else 2.65; j, w, m, b = v['el'], v['v'], v['m'], v['bend']; f = 1 if n_ else -1
            A = lambda P, w_=.66, t=(.3, 1), c=j, ax=w, mm=m, r=r1, bend=True: sc.lie(self.ring(c, ax, mm, r, J([(x, y * f) for x, y in P])), n, w_, t, bend, 1.6)
            A([(.5, -84), (.1, -40), (-1.0, -8), (-.4, 14)], .72); A([(-2.4, 96), (-1.3, 62), (-1.7, 30)])
            if big: A([(2.3, 88), (1.5, 52), (2.2, 28)], .6); A([(-4.6, -104), (-3.2, -76), (-2.6, -50)], .56)
            if big and b > .3: A([(1.7, -78), (1.2, -36), (2.0, 4)], .62); A([(-.6, 78), (.1, 44), (-.3, 18)], .62)
            cs, ce, _ = self.cuff[q]; rr = 3.1 if man else 2.45; A([(-.5, -100), (-1.8, -62), (-1.3, -30)], .62, c=cs, r=rr); A([(-1.0, 28), (-2.7, 52), (-2.2, 86)], .6, c=cs, r=rr)
            if big: A([(-3.6, -20), (-3.0, 8), (-3.9, 34)], .54, c=cs, r=rr)
            a, u = v['sh'], v['u']; mm = unit(m - u * (m @ u) + 1e-6 * self.che[:, 2]); ra = 3.7 if man else 2.9; A([(5.8, 24), (3.4, 40), (.8, 44)], .6, c=a, ax=u, mm=mm, r=ra); A([(6.6, -58), (4.6, -48), (3.0, -50)], .54, c=a, ax=u, mm=mm, r=ra)
            l = self.LG[q]; kn, v2, bk, b = l['knee'], l['v'], l['bk'], l['bend']; rk = 3.7 if man else 4.15; G = lambda P, w_=.64, t=(.3, 1), c=kn, r=rk, bend=True: sc.lie(self.ring(c, v2, bk, r, J([(x, y * f) for x, y in P], 6)), 'leg' + q, w_, t, bend, 1.7)
            if man or b > .2:
                G([(.6, -96), (-.2, -58), (.6, -22)], .7); G([(-1.6, 104), (-.5, 70), (-1.0, 36)])
                if big: G([(2.4, 100), (1.6, 72), (2.1, 48)], .58); G([(-1.8, 128), (-1.1, 152), (-1.6, 176)], .58); G([(2.2, -124), (1.7, -146), (2.6, -166)], .56)
                if big and b > .3: G([(-2.0, -80), (-1.2, -40), (-1.9, -4)], .6)
            en, ax, rc = self.hem[q]
            if man:
                H = lambda P, w_=.62: G(P, w_, (.3, 1), en, rc, True); H([(-1.0, -100), (-2.6, -66), (-1.9, -28)], .66); H([(-1.6, 150), (-3.0, 118), (-2.4, 84)], .66); H([(-4.6, 98), (-3.9, 128), (-4.9, 158)], .56); H([(-3.8, -128), (-4.7, -160), (-4.0, -186)], .56)
            else:                                                    # wide legs hang in a few long folds
                for a0, s0, s1 in ((172, -19, -4), (112, -9, -.8), (-104, -13, -1.5), (58, -14, -.8), (-40, -9, -.8)): G([(s0, a0 * .97), ((s0 + s1) / 2, a0), (s1, a0 * 1.02)], .56, (1, .4), en, rc)
        # trousers at the hip: creases that fan out of the crotch, pocket, fly
        X = lambda P, n, m, o=.05: np.array([T.page([T.skin(math.radians(a), h, n, m, o)])[0] for a, h in P])
        for s in (1, -1):
            for P in ([(6, -5.2), (24, -4.0), (42, -3.4)], [(8, -6.0), (26, -6.2), (40, -6.6)]): sc.lie(X([(a * s, h) for a, h in P], 'body', man, .5), LEGS, .62, (.3, 1), True, 2.6)
            sc.lie(X([(a * s + 180, h) for a, h in ([(8, -4.6), (26, -5.4), (44, -4.4)])], 'body', man, .5), LEGS, .62, (.3, 1), True, 2.6); sc.lie(X([(48 * s, (-1.0 if man else 7.6)), (62 * s, (-3.4 if man else 3.8)), (82 * s, (-4.6 if man else 1.6))], 'body', man, .5), LEGS, .62, (.4, .6), True, 2.4)
        fly = [(4, h) for h in np.arange(-3.6, 5.2 if man else 10.2, .8)]; sc.lie(X(fly, 'body', man, .5), LEGS, .6, (.3, .3), False, 2.0)
        if not man:
            for h in (10.4,): sc.lie(X([(a, h) for a in range(-180, 181, 6)], 'body', man, .5), LEGS, .66, (0, 0), False, 1.5)
        # jacket: waistband with ribs, blousing above it, centre back seam, yoke
        cut = CUT[man]; hb = cut + (2.4 if man else 1.3); C_ = lambda P, w=.62, t=(.5, .8), b=True: sc.lie(X(P, 'coat', man, .12), 'coat', w, t, b, 1.6)
        C_([(a, hb + .12 * math.sin(a / 9)) for a in range(-180, 181, 5)], .72, (0, 0), False)
        if man and big:
            for a in range(-176, 177, 13): C_([(a, cut + .5), (a + 1.0, hb - .5)], .5, (.5, 1), False)
        for a, h, d in ((30, 1.2, 1), (-34, 1.0, -1), (62, 1.6, 1), (-66, 1.4, -1), (112, 1.0, -1), (-118, 1.2, 1), (150, 1.5, 1), (-152, 1.1, -1)):
            y = hb + (h * .5 if man else .35); C_([(a, y), (a + 7 * d, y + 1.5), (a + 4 * d, y + 2.2), (a + 13 * d, y + (4.6 if man else 3.2))], .62, (.3, 1), False)
        for s in (1, -1):
            top = 15.5 if man else 14.2; C_([(66 * s, top - 1.5), (50 * s, top + .6), (36 * s, top + .3)], .6); big and C_([(68 * s, top - 3.6), (54 * s, top - 3.0), (44 * s, top - 4.2)], .56); C_([((180 - 48) * s, top - 1.0), ((180 - 36) * s, top + 1.6), ((180 - 30) * s, top + 4.0)], .6)
            if man and big: C_([(38 * s, 6.2), (50 * s, 10.2)], .74, (0, 0), False); C_([(42 * s, 5.8), (54 * s, 9.8)], .5, (.3, .3), False)      # slanted hand pocket
        if man: C_([(180, h) for h in np.arange(hb + .3, 21, 1.0)], .55, (.2, .8), False); C_([(a, 19.4 - .9 * abs(math.cos(math.radians(a)))) for a in range(112, 249, 6)], .6, (.3, .3), False)
        # shirt: two soft pulls
        S_ = lambda P: sc.lie(X(P, 'body', man, .35), 'shirt', .55, (.6, 1), True, 1.6); S_([(-10, 14), (2, 12.6), (12, 13.2)]) if big else None; S_([(12, 7.5), (0, 6.2), (-9, 7.0)]) if big and man else None
        # shoes: sole and laces
        A, n = self.C['ankle'], self.C['foot']; w = 1 if man else .84
        for q in 'RL':
            fr, an = self.ft[q]; Y = lambda P: an + np.array(P) @ fr.T
            for s in (1, -1): sc.lie(Y([(s * x * w, -A + 1.05, z) for x, z in ((1.5, -3.1), (2.35, -1.5), (2.35, 1.5), (2.5, 4.5), (2.45, n - 5), (1.5, n - 3.2))]), 'shoe' + q, .6, (.2, .4), True, 1.2)
            if man and big:
                for i in range(3): z = 2.0 + i * 1.05; y = -A + 4.55 - i * .62; sc.lie(Y([(-1.0, y - .1, z), (0, y + .12, z + .15), (1.0, y - .1, z)]), 'shoe' + q, .6, (.3, .3), True, 1.0)
            elif big: sc.lie(Y([(-1.6 * w, -A + 2.6, 2.6), (0, -A + 3.1, 4.2), (1.6 * w, -A + 2.6, 2.6)]), 'shoe' + q, .6, (.3, .3), True, 1.2)

    def neck_lines(self):
        """The strap muscle from behind the ear to the pit of the neck, and the collarbones."""
        if self.K < 9 or not self.head: return
        sc, M, T = self.sc, self.M, self.T; r = 2.75 if self.man else 2.0
        for s in (1, -1):
            a = self.at + M @ V3(s * 2.5, -.6, -.4); b = T.page([(s * .75, T.L - 6.6, 2.7 if self.man else 2.0)])[0]; mid = (a + b) / 2 + self.che @ V3(s * .55, 0, .5); P = curve([a, mid, b], 16)[7:]
            Z = [self.surface(p) for p in P]; P = np.array([(p[0], p[1], z) for p, z in zip(P, Z)]); front = (self.che[:, 2] @ V3(0, 0, 1)) > -.2
            if front: sc.lie(P, ['neck', 'chest', 'torso'], .62, (1, .6), False, 9)
            if front: Q = T.page([(s * 1.0, T.L - 6.9, 2.6), (s * 3.0, T.L - 6.5, 2.6), (s * 5.6, T.L - 6.0, 1.6)]); Q = curve(Q, 10); Q[:, 2] = [self.surface(p) for p in Q]; sc.lie(Q, ['chest', 'torso'], .6, (.4, 1), False, 9)

    def surface(self, p):
        sc = self.sc; x0, _, _, y1 = sc.box; i, j = int(np.clip((y1 - p[1]) * sc.s, 0, sc.H - 1)), int(np.clip((p[0] - x0) * sc.s, 0, sc.W - 1)); return float(sc.Z[i, j])

    def hands_lines(self):
        if self.K < 14: return
        sc = self.sc
        for q in 'RL':
            v = self.AR[q]; b, th, z = v['hb'], v['hth'], v['hz']
            for i, P in enumerate(v['F']):
                R = HD.RAD[i]
                for j in (1, 2):
                    d = unit(P[j + 1] - P[j - 1]); up = np.cross(th, d) * -SIDES[q]; up = unit(b - d * (b @ d)) if abs(up @ b) < .2 else unit(up) * np.sign(up @ b); x = unit(np.cross(up, d)); c = P[j] + up * R[j] * z * .95; sc.lie(np.array([c - x * R[j] * z * .55, c + d * .012 * z, c + x * R[j] * z * .55]), f'f{i}{q}', .5, (.6, .6), True, .5)
                if self.K > 20:                                      # nail
                    d = unit(P[3] - P[2]); up = unit(b - d * (b @ d)); x = np.cross(up, d); r = R[3] * z; c = P[3] + up * r * .75; sc.lie(np.array([c - d * r * 1.3 - x * r * .7, c + d * r * .2 - x * r * .7, c + d * r * .6, c + d * r * .2 + x * r * .7, c - d * r * 1.3 + x * r * .7]), f'f{i}{q}', .48, (.4, .4), True, .5)

    def muscle(self):
        """The body under the clothes: collarbone, chest, shoulder cap, blade, spine, belly."""
        sc, T, man, k = self.sc, self.T, self.man, self.k; X = lambda P, o=.0: np.array([(lambda v: v)(T.page([(x, h, 0)])[0]) for x, h in P])
        def L(P, side=1, w=.62, t=(.5, 1)):
            Q = T.page([(x, h, side * 3) for x, h in P]); Q = curve(Q, 10); Q[:, 2] = [self.surface(p) for p in Q]
            if (T.page([(0, 15, side)])[0] - T.page([(0, 15, 0)])[0])[2] > -.25: sc.lie(Q, ['torso', 'seat', 'legR', 'legL', 'neck'], w, t, False, 9)
        for s in (1, -1):
            L([(s * .5, 15.4), (s * 2.6, 14.6), (s * 5.2, 15.0), (s * 7.2, 17.0), (s * 8.0, 19.4)]); L([(s * .8, 12.6), (s * 2.6, 10.8), (s * 4.6, 7.2)], 1, .55); L([(s * 6.0, 1.6), (s * 4.0, -1.8), (s * 2.0, -4.6)], 1, .6); L([(s * 6.9, 12.4), (s * 6.0, 11.4)], 1, .55); L([(s * 6.8, 10.8), (s * 5.9, 9.8)], 1, .55)
            L([(s * 2.4, 20.6), (s * 2.9, 17.0), (s * 4.6, 13.6), (s * 6.4, 15.6)], -1); L([(s * 2.6, 20.8), (s * 6.4, 21.0)], -1, .55); L([(s * 1.6, 3.0), (s * 3.2, 1.6)], -1, .5)
        L([(0, 20.0), (0, 15.2)], 1, .55); L([(0, 12.6), (0, 5.4)], 1, .55, (1, 1)); L([(-.35, 4.2), (0, 3.8), (.35, 4.2)], 1, .6); L([(0, 23.5), (.1, 14), (0, 2.0)], -1, .6)
        for q in 'RL':
            v = self.AR[q]; a, u, m = v['sh'], v['u'], v['m']; n = 'arm' + q
            for s in (1, -1): R = self.ring(a, u, m, 3 * k, [(3.0, 100 * s), (6.4 * k, 72 * s), (8.4 * k, 90 * s)]); R = curve(R, 8); R[:, 2] = [self.surface(p) for p in R]; sc.lie(R, n, .6, (.6, 1), False, 3)
            if v['bend'] > .3: R = curve(self.ring(v['el'], v['v'], m, 2.1 * k, [(.2, -20), (-.6, 35), (-.2, 80)]), 8); sc.lie(R, n, .6, (.4, 1), False, 2)


def ell_at(p, c, u, r, l):
    d = p - np.asarray(c, np.float32); u = np.asarray(u, np.float32); t = d @ u; q = np.sqrt(np.maximum(0, (d * d).sum(-1) - t * t) + 1e-9); k = np.sqrt((q / r) ** 2 + (t / l) ** 2) + 1e-6; g = np.sqrt((q / r ** 2) ** 2 + (t / l ** 2) ** 2) + 1e-6; return k * (k - 1) / g


def stand(C, wide=1.0, out=12, spread=None):
    """Standing easy: feet apart and turned out a little, arms close, same bones as before."""
    Q = lift(C, FG.stand(C), spread=spread or (.55 if is_man(C) else 1.35)); Q['chest'] = (0, -C['lean'], 0); Q['pel'] = (0, 0, 0)
    for q in 'RL':
        l = Q['legs'][q]; z = SIDES[q]; x = -.6 if q == 'R' else .4; l['ankle'] = V3(x, C['ankle'], z * (C['hip_w'] * .25 + 1.7 * wide)); l['yaw'] = -z * out; l['ang'] = 0; h, a = l['hip'], l['ankle']; L = np.linalg.norm(a - h); t = C['thigh'] + C['shin']
        d = unit(a - h); L = min(L, t - .01); c = (C['thigh'] ** 2 + L * L - C['shin'] ** 2) / (2 * C['thigh'] * L); f = unit(V3(1, 0, z * .15) - d * (V3(1, 0, z * .15) @ d)); l['knee'] = h + d * C['thigh'] * c + f * C['thigh'] * math.sqrt(max(0, 1 - c * c))
    return Q


def person(pl, C, Q, ox, oy, K, facing=90, **kw):
    d = {k: kw.pop(k) for k in ('guides', 'folds') if k in kw}; return Person(pl, C, Q, ox, oy, K, facing, **kw).draw(**d)
