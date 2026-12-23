"""Step 0.8: the two heads, sculpted once and drawn from any side. Expressions use the step 0.6 controls, so every old mood still works.

Head space: chin at the origin, x to the page right when the face looks at us, y up, z out of the face. The turning point is PIVOT.
"""
import hashlib, inspect
from functools import lru_cache
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import distance_transform_edt, gaussian_filter
from ink import *
from ink import _h
from solid import ell, cap, join, carve, rot
from face import REST, MOODS, mood, between, pair
from pencil import MOUTHS, MAN, WOMAN

PIVOT = np.array([0, 3.4, -1.4], np.float32); HINGE = np.array([0, 4.4, -.6], np.float32); BUN = np.array([0, 14.3, -3.4], np.float32)
EYE = 5.75; MOUTH = 2.28
S3 = lambda p: np.stack([np.abs(p[..., 0]), p[..., 1], p[..., 2]], -1)


def is_man(C): return C['name'] == 'Man'


def jaw_of(e, mouth=None):
    m = MOUTHS.get(mouth); return min(16, 10 * (m[2] if m else max(pair(e['drop']))))


def lump(p, k):
    """A smooth uneven field, fixed to the form."""
    x, y, z = p[..., 0] * k, p[..., 1] * k, p[..., 2] * k; return (np.sin(x * 1.7 + 1.3 * np.sin(y)) + np.sin(y * 1.9 + 1.1 * np.sin(z + 1)) + np.sin(z * 1.6 + 1.2 * np.sin(x + 2))) / 3


# Authored contours, chin up to crown. Front: half width at each height. Side: how far forward and back it reaches, and where it is widest.
_Y = [0, .12, .45, 1.1, 1.9, 2.7, 3.3, 4.4, 5.8, 7.2, 8.6, 9.8, 10.9, 11.8, 12.4, 12.8, 13.0]
FORM = {True: dict(w=[.70, 1.25, 1.72, 2.28, 2.92, 3.42, 3.62, 3.80, 3.98, 4.12, 4.20, 4.08, 3.66, 2.95, 2.15, 1.20, .15],
                   f=[2.75, 3.15, 3.42, 3.42, 3.10, 3.18, 3.22, 3.12, 2.98, 3.62, 3.85, 3.72, 3.10, 2.15, 1.15, .10, -.85],
                   b=[2.0, 1.4, .85, .05, -.75, -1.25, -1.9, -4.5, -5.5, -5.85, -5.95, -5.7, -5.05, -4.1, -3.2, -2.2, -1.15]),
        False: dict(w=[.35, .68, 1.08, 1.68, 2.36, 2.92, 3.18, 3.50, 3.78, 3.95, 4.05, 3.95, 3.55, 2.88, 2.10, 1.18, .15],
                    f=[2.70, 3.02, 3.22, 3.18, 2.92, 3.02, 3.08, 3.00, 2.88, 3.45, 3.75, 3.68, 3.08, 2.15, 1.15, .10, -.85],
                    b=[2.0, 1.45, .95, .15, -.6, -1.05, -1.7, -4.2, -5.25, -5.65, -5.8, -5.55, -4.95, -4.05, -3.15, -2.2, -1.15])}
_Cz = [2.4, 2.2, 1.7, .9, .1, -.5, -.8, -1.0, -1.0, -1.0, -1.0, -1.0, -1.0, -1.0, -1.0, -1.0, -1.0]
_SP = {m: {k: PchipInterpolator(_Y, v) for k, v in {**FORM[m], 'c': _Cz}.items()} for m in FORM}


def loft(q, man):
    """The head inside its two contours: every level is a rounded box, flatter across the face than across the back."""
    S = _SP[man]; y = np.clip(q[..., 1], 0, 13.0); w, f, b, c = (S[k](y).astype(np.float32) for k in 'wfbc'); z = q[..., 2] - c; dz = np.where(z > 0, f - c, c - b); n = np.where(z > 0, 2.45, 2.1)
    r = ((q[..., 0] / np.maximum(w, .05)) ** n + (np.abs(z) / np.maximum(dz, .05)) ** n) ** (1 / n); over = np.maximum(q[..., 1] - 13.0, -q[..., 1]); return np.maximum((r - 1) * np.minimum(w, dz), over)


def skull(p, man, jaw=0, cheek=0):
    """Bone and flesh, no hair: the lofted head, then nose, lips, eyes, ears. The lower jaw swings on its hinge."""
    q = S3(p); f = loft(q, man)
    if jaw:
        a = math.radians(-jaw); d = q - HINGE; c, s = math.cos(a), math.sin(a); J = np.stack([d[..., 0], d[..., 1] * c - d[..., 2] * s, d[..., 1] * s + d[..., 2] * c], -1) + HINGE; low = np.maximum(loft(J, man), J[..., 1] - 2.6); f = join(np.maximum(f, 1.9 - q[..., 1]), low, .5)
    f = carve(f, ell(q, (2.0, EYE + .05, 4.15), (1.45, .80, 1.35)), .35); f = join(f, ell(q, (2.0, EYE, 1.92), (1.2, 1.15, 1.15)), .10)
    if cheek: f = join(f, ell(q, (2.35, 4.35, 1.9), (1.0, .8, 1.1 + .12 * cheek)), .6)
    k = 1 if man else .82; n = cap(q, (0, EYE + .75, 2.95 if man else 2.85), (0, 4.05, 4.28 if man else 3.95), .30 * k, .34 * k); n = join(n, ell(q, (0, 3.98, 4.0 if man else 3.7), (.52 * k, .42, .62)), .22); n = join(n, ell(q, (.55 * k, 3.88, 3.45), (.42 * k, .40, .60)), .22); f = join(f, n, .30)
    f = join(f, ell(q, (0, MOUTH + .30, 3.02), (1.15, .36, .50)), .22)
    if not jaw: f = join(f, ell(q, (0, MOUTH - .42, 2.92), (.95, .36, .50)), .22)
    x0 = 4.02 if man else 3.82; e = join(ell(q, (x0 + .22, 5.75, -1.25), (.32, .95, .85)), ell(q, (x0 + .06, 4.65, -.95), (.30, .72, .50)), .35); return join(f, e, .12)


ANG = lambda p: np.degrees(np.abs(np.arctan2(p[..., 0], p[..., 2] + .8)))
EARS = lambda p: ((np.abs(p[..., 0]) - 4.35) / .95) ** 2 + ((p[..., 1] - 5.3) / 1.6) ** 2 + ((p[..., 2] + 1.12) / 1.05) ** 2 < 1
#                    0 is straight ahead, 180 the nape: where the hair starts at each bearing round the head
LINE = {True: ([0, 18, 36, 47, 53, 58, 72, 78, 84, 96, 112, 126, 145, 180], [9.85, 9.9, 9.75, 9.5, 8.7, 7.6, 7.3, 6.6, 6.0, 6.7, 6.3, 4.2, 3.0, 2.7]), False: ([0, 16, 34, 50, 62, 74, 88, 98, 114, 130, 150, 180], [10.35, 10.2, 9.6, 8.5, 7.3, 6.2, 6.2, 6.8, 5.8, 3.9, 2.9, 2.6])}
CHEEK = ([0, 10, 20, 30, 40, 54, 66, 74, 80, 92], [3.28, 3.40, 3.12, 2.55, 2.75, 3.35, 3.9, 4.7, 6.2, 6.6])
hair_at = lambda p, man: p[..., 1] - np.interp(ANG(p), *LINE[man])
beard_at = lambda p: np.where(ANG(p) < 89, np.minimum(np.interp(ANG(p), *CHEEK) - p[..., 1], p[..., 2] + .45 - .10 * (p[..., 1] - 3)), -9)
puff = lambda v, w: np.clip(v / w, 0, 1) ** .6


def dress(f, p, man):
    """Hair and beard laid over a skull given as true distance."""
    free = ~EARS(p); h = hair_at(p, man); up = np.clip((p[..., 1] - 9.4) / 3, 0, 1)
    if man: return f - free * (puff(h, 1.2) * (.40 + .28 * up + .07 * lump(p, 3.0)) + .20 * puff(beard_at(p), .6))
    f = f - free * puff(h, 1.4) * (.42 + .62 * up); b = p - BUN; g = ell(p, BUN, (2.6, 2.15, 2.5)) - .10 * np.sin(3 * np.arctan2(b[..., 0], b[..., 1] + .5) + 1.5 * b[..., 2]); return join(f, g, .15)


G0, GS = np.array([-7.0, -3.5, -9.5], np.float32), .125


def _true(f):
    """Any inside/outside field on the grid turned into real distances."""
    g = np.sqrt(sum(v ** 2 for v in np.gradient(f, GS))); near = f / np.maximum(g, .25); far = np.where(f > 0, distance_transform_edt(f > 0) - .5, -(distance_transform_edt(f <= 0) - .5)).astype(np.float32) * GS; return gaussian_filter(np.where(np.abs(far) < .22, np.clip(near, -.4, .4), far).astype(np.float32), .55)


@lru_cache(64)
def solid(man, jaw, cheek=0, plain=False):
    """The same head as true distances on a grid, so it is quick to look at from any side. Kept in build/ between runs."""
    src = ''.join(inspect.getsource(f) for f in (dress, skull, loft, _true)) + repr((FORM, _Cz, _Y, LINE, CHEEK, EYE, MOUTH, BUN.tolist(), GS, man, jaw, cheek, plain)); d = os.path.join(_h, '..', 'build'); os.makedirs(d, exist_ok=True); fn = os.path.join(d, 'head-' + hashlib.md5(src.encode()).hexdigest()[:16] + '.npy')
    if os.path.exists(fn): V = np.load(fn)
    else:
        n = (112, 176, 124); ax = [G0[k] + np.arange(n[k], dtype=np.float32) * GS for k in range(3)]; P = np.stack(np.meshgrid(*ax, indexing='ij'), -1); Q = P.reshape(-1, 3); V = _true(skull(Q, man, jaw, cheek).reshape(n).astype(np.float32))
        if not plain: V = _true(gaussian_filter(dress(V.reshape(-1), Q, man).reshape(n).astype(np.float32), .6))
        t = fn + str(os.getpid()) + '.npy'; np.save(t, V); os.replace(t, fn)
    hi = np.array(V.shape) - 1.001
    def F(p):
        q = (p - G0) / GS; c = np.clip(q, 0, hi); out = np.sqrt((((q - c) * GS) ** 2).sum(-1)); i = c.astype(np.int32); t = c - i; x, y, z = i[..., 0], i[..., 1], i[..., 2]; a, b, w = t[..., 0], t[..., 1], t[..., 2]
        L = lambda u, v, k: u + (v - u) * k; g = lambda dx, dy, dz: V[x + dx, y + dy, z + dz]; return L(L(L(g(0, 0, 0), g(1, 0, 0), a), L(g(0, 1, 0), g(1, 1, 0), a), b), L(L(g(0, 0, 1), g(1, 0, 1), a), L(g(0, 1, 1), g(1, 1, 1), a), b), w) + out
    return F


@lru_cache(96)
def relief(man, jaw, cheek, side=False, plain=False):
    """How far out the face is at every (x, y) seen from the front, or from the side."""
    s = Scene(None, 0, 0, 16, (-7, -4, 7, 18), 16); s.put('h', solid(man, jaw, cheek, plain), [(0, 0, 0), (0, 12, 0)], 8, rot(90) if side else np.eye(3)); return cv2.GaussianBlur(np.where(s.who > 0, s.Z, 0), (0, 0), .8)


class Head:
    """One head in a scene: put() adds the solid, draw() adds the face, hair and beard."""
    def __init__(self, sc, C, M, at, e=None, mouth=None, plain=False, name='head', size=1.0):
        self.sc, self.C, self.M, self.at, self.name, self.plain, self.mouth = sc, C, M, np.asarray(at, float), name, plain, mouth; self.man = is_man(C); e = {**REST, **(e or {})}
        self.jaw = round(jaw_of(e, mouth)); self.ck = round(float(np.clip(max(pair(e['cheek'])), 0, 1)) * 2) / 2; self.e = {k: pair(v) for k, v in e.items()}
        sc.put(name, solid(self.man, self.jaw, self.ck, plain), [self.at, self.at + M @ np.array([0, 4, .5]), self.at + M @ (BUN - PIVOT)], 8.2 if self.man else 7.4, M, PIVOT, self.at, slack=.9, size=size)

    def lay(self, P, out=.03, side=0):
        """Flat face points onto the surface. side: +1 or -1 to use (z, y) on that side of the head."""
        P = np.asarray(P, float); R = relief(self.man, self.jaw, self.ck, bool(side), self.plain); h = R[np.clip((18 - P[:, 1]) * 16, 0, R.shape[0] - 1).astype(int), np.clip((P[:, 0] + 7) * 16, 0, R.shape[1] - 1).astype(int)] + out
        return np.stack([side * h, P[:, 1], P[:, 0]], 1) if side else np.stack([P[:, 0], P[:, 1], h], 1)

    def areas(self):
        """0 none, 1 skin, 2 hair, 3 beard."""
        m, p = self.sc.own(self.name); a = np.where(m, 1, 0).astype(np.int16); self.m, self.p = m, p
        if self.plain: self.a = a; return a
        free = m & ~EARS(p); h = free & (hair_at(p, self.man) > .12)
        if self.man: a[free & (beard_at(p) > .1)] = 3; a[h] = 2
        else: bun = ((p - BUN) / np.array([3.1, 2.55, 2.95], np.float32)); b = (bun * bun).sum(-1) < 1.05; a[h] = 2; a[m & b] = 2
        self.a = a; return a

    # ---- drawing -----------------------------------------------------------
    def patch(self, P, grey, layer='detail', clip=None, soft=.55):
        """A flat shape on the face, cut off where the face turns away."""
        k = 40; t = np.zeros((22 * k, 14 * k), np.uint8); cv2.fillPoly(t, [np.round([((x + 7) * k * 16, (18 - y) * k * 16) for x, y in P]).astype(np.int32)], 255, cv2.LINE_AA, 4); p = self.p
        m = self.m & (p[..., 2] > .8) & (cv2.remap(t, ((p[..., 0] + 7) * k).astype(np.float32), ((18 - p[..., 1]) * k).astype(np.float32), cv2.INTER_LINEAR) > 127)
        if clip is not None: m &= clip
        if m.sum() > 2 and grey is not None: self.sc.pl.fill(self.sc.outline(m, soft), grey, layer)
        return m

    def line(self, P, w=.6, dark=.85, taper=(1, 1), body=None, keep=None, layer='detail', side=0, bend=True):
        P = curve(P) if bend and len(P) > 2 else even(P, .1); self.sc.on(self.lay(even(P, .1), side=side), self.name, w, 1 if layer == 'detail' else dark, layer, taper, body, .32, None, keep, False)

    def draw(self, guides=0, shade=True, features=True):
        sc = self.sc; big = sc.K > 14; K = sc.K; n = sc.normals(.3); self.n = n
        if not self.plain: self.hair(big, n)
        if guides: self.cross(guides)
        if features: self.brows_eyes(big); self.nose(big); self.lips(big)
        self.ears(big)

    def cross(self, k=1):
        w = .42; L = lambda P: self.line(P, w, .5, (0, 0), layer='construct', bend=False); L([(0, y) for y in np.arange(.1, 12.6, .3)]); L([(x, EYE) for x in np.arange(-4.6, 4.7, .3)])
        if k > 1: L([(x, 4.45) for x in np.arange(-1.6, 1.7, .3)]); L([(x, 8.05) for x in np.arange(-3.4, 3.5, .3)]); L([(x, MOUTH) for x in np.arange(-1.7, 1.8, .3)])

    def brows_eyes(self, big):
        man = self.man; sc = self.sc
        for i, s in enumerate((-1, 1)):
            g = {k: v[i] for k, v in self.e.items()}; X = lambda P: [(s * x, y) for x, y in P]; cy = EYE; op = g['open']; ou = .10 if man else .22
            up = (.50 if man else .68) * op; lo = (.40 if man else .50) * (1 - .75 * g['low']) + .10 * max(0, op - 1); a, b = (1.0, 3.0) if man else (.92, 3.06)
            if op < .14: up = -.22 + .2 * g['low']; lo = .30 - .2 * g['low']
            shut = up + lo < .16; U = curve(X([(a, cy - .16), (1.38, cy + up * .62), (1.98, cy + up), (2.6, cy + up * .80 + ou * .2), (b, cy + ou * .55)]), 8); B = curve(X([(a, cy - .16), (1.5, cy - lo * .86), (2.15, cy - lo), (2.72, cy - lo * .62 + ou * .1), (b, cy + ou * .55)]), 8)
            if not shut:
                em = self.patch(list(U) + list(B[::-1]), 0); gx, gy = s * 2.02 + g['lookx'] * .62, cy + .06 + g['looky'] * .36; r = .52 if man else .64; ring = lambda r, x=0, y=0, k=1.18: [(gx + x + r * math.cos(t), gy + y + r * k * math.sin(t)) for t in np.arange(0, 6.28, .25)]
                if big:
                    self.patch(ring(r), 1, clip=em); self.patch(ring(r * .70, .02, -.10), 0, clip=em); self.patch(ring(r * .46, 0, .06), 1, clip=em); self.patch(ring(.17, -.20, .22), 0, clip=em)
                else: self.patch(ring(r * .74), 1, clip=em)
                self.line(B[6:] if man else B[4:], .40, .66, (1, .5), bend=False)
            d = (.055 if man else .10) if big else .05; th = np.linspace(0, 1, len(U)); k = np.interp(th, [0, .25, .7, 1], [.3, .8, 1.25, .9]) * d * (1.6 if shut else 1.9); T = [(x, y + t) for (x, y), t in zip(U, k)]
            if not man and big: T = T[:-1] + X([(b + .34, cy + ou * .55 + .26), (b + .04, cy + ou * .3)]); self.patch(T + [(x, y - .03) for x, y in U[::-1]], .97)
            self.line(U, .85 if man else .9, .97, (.9, .5), [.5, 1, 1.25, 1.2], bend=False)
            if big and not man: [self.line(X([(x, cy + up * q + .1), (x + .16, cy + up * q + .24), (x + .36, cy + up * q + .32)]), .45, .95, (0, 1)) for x, q in ((2.62, .82), (2.88, .52))]
            if big and not shut: self.line(X([(a + .28, cy + up * .62 + .30), (1.98, cy + up + .30 + .12 * max(0, op - 1)), (2.75, cy + up * .72 + .34 + ou * .3), (b + .02, cy + ou + .22)]), .42, .62)
            if big and man: self.line(X([(1.4, cy - lo - .36), (2.05, cy - lo - .50), (2.65, cy - lo - .36)]), .32, .42)
            # brows: a shape, then hairs breaking its edge
            fu, inn, out = g['furrow'], g['inner'], g['outer']; ix = .98 - .30 * fu; yb = EYE + (1.22 if man else 1.45); y0 = yb + .58 * inn - .24 * fu; y1 = yb + .46 + .28 * inn + .34 * out; y2 = yb + .12 + .60 * out; h = .27 if man else .15; e = 3.55 if man else 3.5; pk = 2.45
            top = curve(X([(ix, y0 + h * .8), (1.7, y0 * .5 + y1 * .5 + h * .95), (pk, y1 + h * .70), (e, y2 - .06)]), 8); bot = curve(X([(ix + .10, y0 - h * .85), (1.7, y0 * .5 + y1 * .5 - h * .55), (pk, y1 - h * .42), (e, y2 - .1)]), 8); self.patch(list(top) + list(bot[::-1]), 1)
            if big:
                for q in np.linspace(.02, .92, 9 if man else 6): t, b_ = top[int(q * (len(top) - 1))], bot[int(q * (len(bot) - 1))]; self.line([b_ + (t - b_) * .2, b_ + (t - b_) * .9 + (s * (.10 + .16 * q), .03), b_ + (t - b_) * (1.22 - .2 * q) + (s * (.18 + .3 * q), -.02)], .38, .9, (0, 1))
                if fu > .3: self.line(X([(.38, 7.45), (.30, 7.0), (.44, 6.6)]), .55 * min(1, .4 + fu * .6), .75)
                if fu > .6 and inn < 0: self.line(X([(.62, 6.7), (.40, 6.45), (.42, 6.2)]), .4, .6)
                if g['cheek'] > .3: self.line(X([(1.25, cy - lo - .34), (2.1, cy - lo - .46), (3.0, cy - lo - .20)]), .42, .35 + .3 * g['cheek'])
                if g['cheek'] > .7: [self.line(X([(3.55, cy + .15 + d * .22), (3.98, cy + .16 + d * .55)]), .38, .6) for d in (-1, 0, 1)]
                if inn > .55 and out < .5: self.line(X([(.35, 8.45), (1.1, 8.52), (1.9, 8.25)]), .36, .5)
                f = max(.9 * g['cheek'], .95 * g['wrinkle'], .7 * max(0, -g['corner'])); cx = 1.55 + .35 * g['wide'] + .2 * max(0, g['corner'])
                if f > .3: self.line(X([(1.05, 3.85), (cx + .25, 3.3), (cx + .50, 2.65)] + ([(cx + .45, 2.05)] if g['corner'] < 0 else [])), .5, .35 + .45 * f, keep=self.bare)
                if g['wrinkle'] > .4: [self.line(X([(.22, 5.65 - d), (.62, 5.82 - d), (.95, 5.65 - d)]), .42, .7) for d in (0, .38)]
        if big and min(self.e['inner']) > .5 and max(self.e['outer']) > .5: [self.line([(-2.1, y - .12), (0, y + .08), (2.1, y - .12)], .36, .5) for y in (8.5, 9.0)]

    def bare(self, P): return beard_at(P) < .1 if self.man and not self.plain else np.ones(len(P), bool)

    def nose(self, big):
        """A tick under the tip, a short wing each side, and the bridge only where the face turns enough to need it."""
        w = .10 * max(self.e['wrinkle']); k = 1 if self.man else .82; t = math.degrees(math.atan2(self.M[0, 2], self.M[2, 2]))
        for s in (-1, 1): self.line([(s * x * k, y + w) for x, y in ((.88, 3.98), (.94, 3.72), (.70, 3.60))], .62, 1, (1, .6))
        self.line([(-.42 * k, 3.60 + w), (0, 3.50 + w), (.42 * k, 3.60 + w)], .66, 1, (.8, .8))
        if big and abs(t) < 24: s = 1 if t > -6 else -1; self.line([(s * .34 * k, 5.45), (s * .30 * k, 4.95), (s * .36 * k, 4.55)], .55, 1)

    def lips(self, big):
        e, man = self.e, self.man; my = MOUTH; mean = lambda k: sum(e[k]) / 2; V = MOUTHS.get(self.mouth)
        if V: w, up, dn, pk, tt, tb, tg = V; w = w * .94 * (1 + .15 * mean('wide')); hold = .5
        else: d, l = mean('drop'), mean('lift'); w, up, dn, pk, tt, tb, tg = 1.40 * (1 + .36 * mean('wide') + .16 * max(0, mean('corner'))), l, d * .95, mean('pout'), .42 * mean('teeth'), .2 * max(0, mean('teeth') - .6) if d < .5 else 0, .35 * (d > .6); hold = 1
        if self.mouth == 'MBP': up = dn = 0
        w *= (1 if man else .94) * (1 - .3 * pk * (V is None)); c = lambda x: .60 * e['corner'][int(x > 0)] * hold * (abs(x) / w) ** 1.8
        xs = np.linspace(-w, w, 25); A = lambda x: max(0, 1 - (x / w) ** 2) ** .75; bow = lambda x: .07 * (math.exp(-((abs(x) - .32) / .2) ** 2) - math.exp(-(x / .16) ** 2)); top = [(x, my + c(x) + up * A(x) - .05 * math.exp(-(x / .28) ** 2) * (up < .05)) for x in xs]; bot = [(x, my + c(x) - dn * A(x)) for x in xs]
        pr = max(mean('press'), .7 * (self.mouth == 'MBP')); kt, kb = ((.24, .34) if man else (.33, .42)); kt, kb = (kt + .14 * pk) * (1 - .6 * pr), (kb + .16 * pk) * (1 - .55 * pr)
        ul = [(x, y + kt * A(x) ** 1.1 + bow(x) * 1.3) for x, y in top]; ll = [(x * .96, y - kb * A(x) ** .8) for x, y in bot]
        if man and not self.plain: self.patch([(x * 1.05, y + .05) for x, y in ul] + [(x * 1.02, y - .06) for x, y in ll[::-1]], 0)
        if up + dn > .12:
            m = self.patch(top + bot[::-1], .96)
            if tg: h = -dn + (dn + up) * tg * .8; self.patch(curve([(-w * .6, my - dn - .4), (-w * .42, my + h - .12), (0, my + h), (w * .42, my + h - .12), (w * .6, my - dn - .4)], 6), 0, clip=m)
            if tt: self.patch([(x, y + .3) for x, y in top] + [(x * .95, y - tt) for x, y in top[::-1]], 0, clip=m)
            if tb: self.patch([(x, y - .3) for x, y in bot] + [(x * .9, y + tb) for x, y in bot[::-1]], 0, clip=m)
            self.line(top, .75, .95, (.4, .4), bend=False); self.line(bot, .55, .85, (.4, .4), bend=False)
        else: self.line(top, .78, .95, (.5, .5), [1.25, .75, .9, .75, 1.25], bend=False)
        if big: self.line(ll[7:18], .48, .7, bend=False); self.line(ul[4:12], .34, .55, bend=False); self.line(ul[13:21], .34, .55, bend=False)
        if big:
            for s in (-1, 1):
                y = my + c(s * w); k = e['corner'][int(s > 0)]
                if k > .25: self.line([(s * (w + .02), y + .26), (s * (w + .20), y + .04), (s * (w + .10), y - .20)], .45, .75, keep=self.bare)
                if k < -.25: self.line([(s * (w - .02), y - .06), (s * (w + .16), y - .34)], .5, .75, keep=self.bare)
        if big and (not man or self.plain): self.line([(-.55, my - dn - kb - .34), (0, my - dn - kb - .46), (.55, my - dn - kb - .34)], .38, .5)

    def ears(self, big):
        for s in (-1, 1):
            L = lambda P, w=.5, d=.75: self.line(P, w, d, side=s)
            if big: L([(-.75, 6.1), (-1.15, 6.32), (-1.58, 6.0), (-1.62, 5.4), (-1.3, 4.8)]); L([(-.62, 5.55), (-.92, 5.3), (-1.0, 4.95), (-.72, 4.75)], .5, 1)
            if not self.man and not self.plain:                       # a hoop, hanging straight down whatever the head does
                sc = self.sc; q = sc.out([(s * 4.0, 4.05, -.95)], self.name); v = sc.seen(q + (0, 0, .3), .7)
                if v[0]: c = q[0] + (0, -.62, 0); t = np.linspace(-1.45, 4.7, 40); k = max(.45, abs(self.M[2, 2])) if abs(self.M[0, 2]) < .5 else .95; R = sc.px(np.stack([c[0] + .60 * k * np.cos(t), c[1] + .64 * np.sin(t)], 1)); sc.pl.stroke(R, sc.pen * .7, 1, 'detail', (0, 0))

    def hair(self, big, n):
        """No fill. The mass is its outline, the hairline and a few strands that say which way it grows."""
        sc, man = self.sc, self.man; g = np.random.default_rng(5); rnd = g.random; H = lambda Q, w=.62, tol=.4, keep=None, t=(.5, 1): sc.on(Q, self.name, w, 1, 'detail', t, tol=tol, bend=False, keep=keep)
        if man:
            edge = lambda A, Y, a0, a1, w=.72, keep=None: H([self.at_bearing(math.radians(x), np.interp(abs(x), A, Y)) for x in np.arange(a0, a1 + .1, 1.5)], w, .4, keep)
            edge(*LINE[True], -84, 84); edge(*LINE[True], 98, 180); edge(*LINE[True], -180, -98)
            for c0 in ((-66, -52, -30, 6, 24, 58, 128, -128, 160, -160) if big else ()):      # clusters of short growth along the edge
                for d in range(3 + int(rnd() * 3)): t = c0 + d * 2.6; y = np.interp(abs(t), *LINE[True]); a = math.radians(t); k = .35 + .45 * rnd(); H([self.at_bearing(a, y), self.at_bearing(a + .012, y + k * .5), self.at_bearing(a + .035, y + k)], .55)
            seeds = [(.5, .75, .4), (-.75, .6, .3), (.85, .3, -.4), (-.95, .25, -.25), (.1, .95, -.2), (.3, .5, -.85), (-.5, .3, -.85), (.8, .55, .25), (-.3, .85, .5), (.1, -.1, -1)] if big else []
            for c0 in seeds:                                         # curls in small groups, so the hair reads as one dense mass
                c0 = np.array(c0) / np.linalg.norm(c0); D = c0 + g.normal(0, .13, (5, 3)); D /= np.linalg.norm(D, axis=1)[:, None]
                for c, d in zip(self.shell(D, np.array([0, 8.2, -1.0])), D):
                    if hair_at(c, True) < .6 or EARS(c): continue
                    t = np.linspace(0, 2.4 + 1.6 * rnd(), 10) + rnd() * 6.3; x = np.cross(d, (0, .3, 1)); x /= np.linalg.norm(x); y = np.cross(d, x); H(c + (np.cos(t)[:, None] * x + np.sin(t)[:, None] * y) * (.20 + .12 * rnd()) + d * .05, .55, .5)
            edge(*CHEEK, 30, 79, .68); edge(*CHEEK, -79, -30, .68); edge(*CHEEK, -20, 20, .60)
            for s_ in (-1, 1): H([self.at_bearing(math.radians(s_ * x), y) for x, y in ((21, 3.05), (26, 2.7), (29, 2.2), (28, 1.6))], .60)      # the moustache comes down round the mouth
            if big:
                for t in np.arange(-78, 79, 6.2):
                    top = np.interp(abs(t), *CHEEK)
                    for y0 in np.arange(top - .25, .2, -1.05):
                        if rnd() < (.80 if t > 20 else .55): y = y0 - rnd() * .45; ln = .5 + .5 * rnd(); a0 = math.radians(t + g.normal(0, 1.5)); H([self.at_bearing(a0 * (1 - .10 * k * (abs(t) > 25)), y - ln * k) for k in np.linspace(0, 1, 6)], .55, keep=lambda P: ~self.mouth_at(P))
        else:
            for t in np.arange(-158, 159, 6.0 if big else 14):       # swept back off the face
                y = np.interp(abs(t), *LINE[False]); u = rnd(); E = BUN + np.array([math.sin(math.radians(t)) * 1.8, -1.7, math.cos(math.radians(t)) * 1.7]); c0 = np.array([0, 8.3, -1.0]); P0 = self.at_bearing(math.radians(t), y + .02); a0, a1 = P0 - c0, E - c0
                w = [a0 * (1 - k) + a1 * k + (a0 / np.linalg.norm(a0) + a1 / np.linalg.norm(a1)) * 2.4 * k * (1 - k) for k in np.linspace(0, 1, 30)]; Q = self.shell(np.array([v / np.linalg.norm(v) for v in w]), c0); off = lambda P: (((P - BUN) ** 2 / np.array([8.6, 6.4, 8.2])).sum(1) > 1)
                H(Q[:int(3 + 5 * u)], .66, keep=off)
                if big and u > .45: H(Q[int(8 + 5 * u):int(16 + 8 * u)], .55, keep=off)
                if u < .55: H(Q[int(19 + 4 * u):29], .6, keep=off)
            a = np.radians(np.arange(-180, 181, 4)); w = [(x, np.interp(abs(x), *LINE[False])) for x in np.arange(-86, 87, 3)]; H([self.at_bearing(math.radians(x), y) for x, y in w], .62, keep=lambda P: np.sin(P[:, 0] * 3.1) > -.55)
            for ax, r0, r1, t0, turns in (((.30, .55, .78), .30, 1.35, .4, 1.25), ((.30, .55, .78), .75, 1.55, 3.6, .55), ((-.35, .50, -.8), .30, 1.35, 2.0, 1.25), ((-.35, .5, -.8), .8, 1.5, 5.4, .5), ((.95, .1, -.2), .45, 1.1, 1.0, .7), ((-.95, .1, .2), .45, 1.1, 4.0, .7)):      # the bun is wound: a lock spirals out from where it is tucked in
                a = np.array(ax) / np.linalg.norm(ax); u = np.cross(a, (0, 1, .2)); u /= np.linalg.norm(u); v = np.cross(a, u); k = np.linspace(0, 1, 40); r = r0 + (r1 - r0) * k; t = t0 + turns * 6.283 * k; D = np.cos(r)[:, None] * a + np.sin(r)[:, None] * (np.cos(t)[:, None] * u + np.sin(t)[:, None] * v); H(self.shell(D, BUN), .68, keep=lambda P: ((P - BUN) ** 2).sum(1) < 9)
            if big:
                for s in (-1, 1): H(curve([(s * 3.7, 7.9, 1.4), (s * 4.15, 7.0, 1.5), (s * 4.05, 6.0, 1.45), (s * 4.3, 5.2, 1.2)]), .6, 1.4)

    def mouth_at(self, P): return (np.abs(P[:, 0]) < 1.6) & (np.abs(P[:, 1] - MOUTH + .05) < .60) & (P[:, 2] > 1)

    def _lit(self, q, n, L):
        Q = self.sc.out([q], self.name); x0, _, _, y1 = self.sc.box; i, j = int((y1 - Q[0, 1]) * self.sc.s), int((Q[0, 0] - x0) * self.sc.s)
        if not (0 <= i < self.sc.H and 0 <= j < self.sc.W) or Q[0, 2] < self.sc.Z[i, j] - .5: return None
        return float(np.clip(n[i, j] @ L, 0, 1))

    def shell(self, D, c):
        """The surface in given directions from a centre."""
        F = solid(self.man, self.jaw, self.ck, self.plain); D = np.asarray(D, np.float32); r = np.full(len(D), 9.0 if abs(c[1] - BUN[1]) > 1 else 3.6, np.float32)
        for _ in range(28): r -= F(np.asarray(c, np.float32) + D * r[:, None]) * .8
        return np.asarray(c) + D * r[:, None]

    def at_bearing(self, a, y):
        """The surface at a bearing round the head and a height."""
        k = (self.man, self.jaw, self.ck, self.plain); R = wall(*k); i = int(np.clip((y + 3) * 12, 0, R.shape[0] - 1)); j = int(np.clip((math.degrees(a) + 180) / 2, 0, R.shape[1] - 1)); r = R[i, j] + .04; return np.array([math.sin(a) * r, y, math.cos(a) * r - .8])


@lru_cache(64)
def wall(man, jaw, cheek, plain):
    y = np.arange(-3, 17, 1 / 12); a = np.radians(np.arange(-180, 181, 2)); A, Y = np.meshgrid(a, y); r = np.full(A.shape, 8.5, np.float32); F = solid(man, jaw, cheek, plain); r = r.ravel(); A, Y = A.ravel(), Y.ravel()
    for _ in range(26): r -= F(np.stack([np.sin(A) * r, Y, np.cos(A) * r - .8], 1).astype(np.float32)) * .75
    return np.maximum(r, .1).reshape(len(y), len(a))
