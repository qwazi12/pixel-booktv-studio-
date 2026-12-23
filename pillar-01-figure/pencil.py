"""Pencil drawing for the Pillar 01 characters: graphite lines and hatching on paper.

Bodies, joints, walk and run come from figure.py and run.py (numbers only). Everything visible is drawn here.
World units: the man is 96 tall, y up. A Page maps them to a 1920 x 1080 sheet at K pixels per unit.
"""
import math, zlib
import numpy as np
import cv2
from PIL import Image
from figure import MAN, WOMAN, pose, stand
import hands as HD

PAPER, LEAD = np.array([249, 246, 239], np.float32), np.array([50, 50, 56], np.float32)
TONE = {'Man': dict(skin=.17, top=.30, legs=.50, shoe=.62, hair=.93, beard=.74), 'Woman': dict(skin=.09, top=.42, legs=.07, shoe=.05, hair=.90, beard=0)}


def _streaks(seed, ang, n=1024, length=61):
    """Hatching: noise smeared in one direction, flattened to an even 0..1 spread."""
    a = np.random.default_rng(seed).random((n, n)).astype(np.float32)
    k = np.zeros((length, length), np.float32); c = length // 2; t = math.radians(ang)
    cv2.line(k, (round(c - c * math.cos(t)), round(c + c * math.sin(t))), (round(c + c * math.cos(t)), round(c - c * math.sin(t))), 1, 1)
    a = np.pad(a, 80, mode='wrap')                                   # tiles without a seam
    b = cv2.GaussianBlur(cv2.filter2D(a, -1, k / k.sum()), (0, 0), .8)[80:-80, 80:-80]
    r = np.empty(n * n, np.float32); r[np.argsort(b, axis=None)] = np.linspace(0, 1, n * n, dtype=np.float32)
    return r.reshape(n, n)


HATCH = {a: _streaks(a + 200, a) for a in (58, 40, 90, -35)}
GRAIN = cv2.GaussianBlur(np.random.default_rng(5).random((2200, 3200)).astype(np.float32), (0, 0), .9)
GRAIN = (GRAIN - GRAIN.mean()) / GRAIN.std()


def smooth(P, n=8, closed=True):
    P = [tuple(p) for p in P]; m = len(P); out = []
    g = (lambda i: P[i % m]) if closed else (lambda i: P[min(max(i, 0), m - 1)])
    for i in range(m if closed else m - 1):
        a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2)
        for j in range(n):
            t = j / n
            out.append(tuple(.5 * (2 * b[q] + (c[q] - a[q]) * t + (2 * a[q] - 5 * b[q] + 4 * c[q] - d[q]) * t * t + (3 * b[q] - a[q] - 3 * c[q] + d[q]) * t ** 3) for q in (0, 1)))
    return out if closed else out + [P[-1]]


class Page:
    PAD = 60
    rot = None                                      # (degrees forward, pivot): turns everything drawn, such as a nodding head

    def __init__(self, w=1920, h=1080, seed=0):
        self.w, self.h, self.seed, self.n = w, h, seed, 0
        self.ink = np.zeros((h + 2 * self.PAD, w + 2 * self.PAD), np.float32)
        self.at(0, 0, 1)

    def at(self, x, y, K, flip=False, fade=1.0, tag=0):
        """Put the world origin at page pixel (x, y)."""
        self.x, self.y, self.K, self.f, self.fade, self.tag, self.n = x, y, K, -1 if flip else 1, fade, tag, 0
        return self

    def px(self, P):
        P = np.asarray(P, np.float32).reshape(-1, 2)
        if self.rot:
            a, c = math.radians(self.rot[0]), np.asarray(self.rot[1], np.float32); d = P - c; P = c + np.stack([d[:, 0] * math.cos(a) + d[:, 1] * math.sin(a), d[:, 1] * math.cos(a) - d[:, 0] * math.sin(a)], 1)
        return np.stack([self.x + self.f * P[:, 0] * self.K + self.PAD, self.y - P[:, 1] * self.K + self.PAD], 1)

    def _rng(self):
        self.n += 1
        return np.random.default_rng([self.seed, self.tag, self.n])

    def _wander(self, rng, n, step):
        k = max(2, int(n * step / 70) + 2)
        return np.interp(np.linspace(0, k - 1, n), np.arange(k), rng.normal(0, 1, k)).astype(np.float32)

    def trace(self, P, dark=.8, width=None, closed=False, hide=(), wob=1.0, passes=2):
        """One pencil line through page-pixel points, with drifting pressure and a lighter second pass."""
        P = np.asarray(P, np.float32)
        if closed: P = np.vstack([P, P[:1]])
        seg = np.hypot(*np.diff(P, axis=0).T); L = np.concatenate([[0], np.cumsum(seg)])
        if L[-1] < 2: return
        step = 5; n = max(3, int(L[-1] / step)); s = np.linspace(0, L[-1], n)
        P = np.stack([np.interp(s, L, P[:, 0]), np.interp(s, L, P[:, 1])], 1)
        w = width or min(5.5, max(2.0, 1.15 * math.sqrt(self.K)))
        lo = np.floor(P.min(0) - 12).astype(int).clip(0); hi = np.ceil(P.max(0) + 12).astype(int)
        hi = np.minimum(hi, [self.ink.shape[1], self.ink.shape[0]])
        if (hi - lo).min() <= 0: return
        see = np.ones(n, np.float32)
        for c, r in hide:
            c = self.px([c])[0]; see *= np.clip((np.hypot(*(P - c).T) - r * self.K) / min(10, max(1.5, r * self.K * .5)) + .5, 0, 1)
        for j in range(passes):
            rng = self._rng(); lay = np.zeros((hi[1] - lo[1], hi[0] - lo[0]), np.uint8); amp = wob * (.9 if j == 0 else 1.7)
            R = P + np.stack([self._wander(rng, n, step), self._wander(rng, n, step)], 1) * amp - lo
            pr = np.clip(.86 + .2 * self._wander(rng, n, step), .35, 1) * see * dark * self.fade * (1 if j == 0 else .5)
            th = np.clip(np.round(w * (1 if j == 0 else .6) * (.85 + .22 * self._wander(rng, n, step))), 1, 9).astype(int)
            I = np.round(R * 16).astype(int)
            for i in range(n - 1):
                v = int(255 * pr[i])
                if v > 8: cv2.line(lay, tuple(map(int, I[i])), tuple(map(int, I[i + 1])), v, int(th[i]), cv2.LINE_AA, 4)
            sub = self.ink[lo[1]:hi[1], lo[0]:hi[0]]
            sub[:] = 1 - (1 - sub) * (1 - lay.astype(np.float32) / 255)

    def line(self, P, dark=.7, width=None, curve=True, **k):
        self.trace(self.px(smooth(P, closed=False) if curve and len(P) > 2 else P), dark, width, **k)

    def mask(self, polys=(), limbs=()):
        m = np.zeros(self.ink.shape, np.uint8)
        q = lambda A: np.round(A * 16).astype(np.int32)
        for p in polys: cv2.fillPoly(m, [q(self.px(p))], 255, cv2.LINE_AA, 4)
        for pts, rad in limbs:
            A = self.px(pts); r = np.asarray(rad) * self.K
            for i in range(len(A)):
                cv2.circle(m, tuple(map(int, q(A[i]))), int(r[i] * 16), 255, -1, cv2.LINE_AA, 4)
                if i:
                    d = A[i] - A[i - 1]; l = math.hypot(*d)
                    if l > .01:
                        u = np.array([-d[1], d[0]]) / l
                        cv2.fillConvexPoly(m, q(np.array([A[i - 1] + u * r[i - 1], A[i] + u * r[i], A[i] - u * r[i], A[i - 1] - u * r[i - 1]])), 255, cv2.LINE_AA, 4)
        return m

    def hatch(self, m, tone, ang=58, box=None):
        x, y, w, h = box or cv2.boundingRect(m)
        if w == 0 or tone <= 0: return
        t = HATCH[ang]; ox, oy = int(-self.x) % 1024, int(-self.y) % 1024
        rx, ry = np.random.default_rng([self.seed, self.tag, 9]).integers(0, 1024, 2) if self.seed else (0, 0)
        T = t[np.ix_((np.arange(y, y + h) + oy + ry) % 1024, (np.arange(x, x + w) + ox + rx) % 1024)]
        a = (.9 if tone > .95 else np.clip((tone - T) * 2.6 + .12 * tone, 0, 1) * (.42 + .42 * tone)) * self.fade * (m[y:y + h, x:x + w] / 255)
        s = self.ink[y:y + h, x:x + w]; s[:] = 1 - (1 - s) * (1 - a)

    def part(self, m, tone=0, dark=.85, shade=0, side=-1, hide=(), ang=58, outline=True, width=None):
        """A solid piece: covers what is behind it, then tone, form shadow and outline."""
        x, y, w, h = cv2.boundingRect(m)
        if w == 0: return
        self.ink[y:y + h, x:x + w] *= 1 - m[y:y + h, x:x + w] / 255.
        self.hatch(m, tone, ang, (x, y, w, h))
        if shade:
            d = int(shade * self.K) * (side * self.f)
            sh = np.zeros_like(m)
            if d < 0: sh[:, :d] = m[:, -d:]
            elif d > 0: sh[:, d:] = m[:, :-d]
            self.hatch(np.where(sh > 127, 0, m).astype(np.uint8), min(.8, tone * .6 + .34), 40, (x, y, w, h))
        if outline:
            for c in cv2.findContours((m > 127).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0]:
                c = c[:, 0].astype(np.float32)
                if len(c) < 12: continue
                r = min(4, len(c) // 8); k = np.ones(2 * r + 1) / (2 * r + 1)
                c = np.stack([np.convolve(np.concatenate([c[-r:, i], c[:, i], c[:r, i]]), k, 'valid') for i in (0, 1)], 1)
                self.trace(c, dark, width, True, hide)

    def shape(self, P, tone=0, curve=True, **k):
        self.part(self.mask([smooth(P) if curve else P]), tone, **k)

    def image(self):
        p = self.PAD; a = self.ink[p:p + self.h, p:p + self.w]; g = GRAIN[:self.h, :self.w]
        a = np.clip(a * (1 + .20 * g) - .05 * np.clip(g, 0, 3) * (a > .02), 0, 1)[..., None]
        out = (PAPER + g[..., None] * 1.6) * (1 - a) + LEAD * a
        return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


# ---- mouths: half width, up, down, pucker, top teeth, bottom teeth, tongue ---
MOUTHS = {
    'MBP': None,                                            # lips pressed together
    'AH': (1.50, .38, 1.25, 0, .34, .14, .50), 'EH': (1.72, .32, .78, 0, .30, .10, .34), 'EE': (1.95, .30, .48, 0, .36, .30, 0),
    'OH': (.98, .52, 1.10, .35, .20, 0, .40), 'OO': (.58, .30, .42, .75, 0, 0, 0), 'FV': (1.45, .34, .10, 0, .50, 0, 0),
    'L': (1.42, .38, .78, 0, .22, .12, 1.0), 'TH': (1.50, .32, .50, 0, .26, .12, .62), 'S': (1.55, .32, .38, 0, .36, .40, 0),
    'D': (1.45, .28, .55, 0, .28, .08, .24)}
SOUNDS = {'MBP': 'M  B  P', 'AH': 'A  I', 'EH': 'E  (bed)', 'EE': 'EE', 'OH': 'O', 'OO': 'U  W  Q', 'FV': 'F  V', 'L': 'L', 'TH': 'TH', 'S': 'S  Z  SH  CH  J', 'D': 'C  D  G  K  N  R  T  Y'}


def jaw(mouth):
    m = MOUTHS.get(mouth); return 0 if not m else min(.62, .5 * m[2])


def mouth_front(pg, C, cx, cy, mouth, L, X=lambda x: x):
    """Lips, then the dark opening, then teeth and tongue clipped inside it."""
    man = C['name'] == 'Man'; lip = .16 if man else .24; Q = lambda P: [(cx + X(a), cy + b) for a, b in P]
    fine = min(3.0, max(1.4, .6 * math.sqrt(pg.K)))
    if mouth == 'MBP':
        pg.shape(Q([(-1.4, 0), (-.5, .3), (0, .2), (.5, .3), (1.4, 0), (.6, -.36), (-.6, -.36)]), lip, dark=.4, width=fine)
        pg.line(Q([(-1.5, .02), (-.5, -.03), (0, .03), (.5, -.03), (1.5, .02)]), .95, fine * 1.6, wob=.5); return
    w, up, dn, pk, tt, tb, tg = MOUTHS[mouth]; k = .30 + .22 * pk
    pg.shape(Q([(-w - k * .8, 0), (-w * .5, up + k), (0, up * .85 + k * .75), (w * .5, up + k), (w + k * .8, 0), (w * .6, -dn - k * .9), (0, -dn - k * 1.15), (-w * .6, -dn - k * .9)]), lip, dark=.6, width=fine)
    m = pg.mask([smooth(Q([(-w, 0), (-w * .5, up), (0, up * .82), (w * .5, up), (w, 0), (w * .58, -dn * .82), (0, -dn), (-w * .58, -dn * .82)]))])
    pg.part(m, .97, dark=.9, width=fine)
    clip = lambda P, curve=False: np.minimum(m, pg.mask([smooth(Q(P)) if curve else Q(P)]))
    if tg:
        y = -dn + (dn + up) * tg * (.75 if tg < 1 else .92)
        pg.part(clip([(-w * .62, -dn - .3), (-w * .5, y - .12), (0, y), (w * .5, y - .12), (w * .62, -dn - .3)], True), .22, dark=.6, width=fine * .8)
    if tt: pg.part(clip([(-w, up + .2), (w, up + .2), (w * .9, up - tt), (0, up - tt - .06), (-w * .9, up - tt)]), 0, dark=.6, width=fine * .8)
    if tb: pg.part(clip([(-w, -dn - .2), (w, -dn - .2), (w * .8, -dn + tb), (0, -dn + tb - .05), (-w * .8, -dn + tb)]), 0, dark=.6, width=fine * .8)
    pg.trace(np.concatenate([pg.px(smooth(Q([(-w, 0), (-w * .5, up), (0, up * .82), (w * .5, up), (w, 0)]), closed=False))]), .9, fine * 1.4, wob=.5)


# ---- heads: chin at (cx, chin), hand-placed points ------------------------
def head(pg, C, view, cx, chin, look=0, down=0, brow=0, smile=0, mouth=None, blink=False):
    man = C['name'] == 'Man'; T0 = dict(TONE[C['name']]); big = pg.K > 9; tiny = pg.K < 4
    if pg.K < 7: T0['hair'] = .97                                  # small heads: solid hair, no stripes
    drop = jaw(mouth) * (1.25 if view == 'side' else 1); knee = .5 if view == 'side' else 2.6      # the jaw swings down, the skull stays
    T = lambda P: [(cx + a, chin + b - drop * min(1, max(0, (3.1 - b) / knee))) for a, b in P]
    S = lambda P, tone=0, **k: pg.shape(T(P), tone, **k)
    L = lambda P, d=.8, w=None, **k: pg.line(T(P), d, w, wob=.6, **k)
    fine = min(3.2, max(1.6, .7 * math.sqrt(pg.K)))
    if view == 'side':
        if not man:
            S([(-5.2, 10.6), (-6.3, 13), (-5.0, 15.4), (-2.4, 15.4), (-1.2, 13), (-2.6, 11)], T0['hair'], dark=.5)
        S([(3.4, 10.8), (4.05, 9.2), (3.95, 7.8), (4.4, 6.6), (5.4, 5.25), (5.0, 4.65), (4.3, 4.4), (4.75, 3.75), (4.35, 3.15), (4.6, 2.6), (4.2, 1.9), (4.3, .8), (3.2, 0), (1.6, .3), (-.8, 1.9), (-2.4, 4), (-4, 7.5), (-2, 11)], T0['skin'], shade=0)
        if man:
            S([(-1.5, 6.6), (-1.7, 3.6), (-.8, 1.5), (1.8, -.3), (3.8, -.35), (4.7, 1.0), (4.5, 2.4), (3.4, 2.75), (3.5, 3.35), (4.6, 3.8), (4.1, 4.4), (2.6, 4.0), (1.2, 3.6), (-.2, 4.9)], T0['beard'], dark=.5, ang=90)
            if not drop: L([(4.5, 3.1), (3.5, 3.05), (2.9, 3.2)], .9, fine)
            S([(3.6, 10.2), (3.3, 12.0), (1.4, 13.2), (-1.4, 13.3), (-3.9, 12.1), (-5, 9.4), (-4.6, 6.4), (-3.5, 3.8), (-2.4, 4.4), (-1.8, 7.2), (-.5, 7.6), (.3, 9.6), (2.2, 10.3)], T0['hair'], dark=.5)
        else:
            S([(3.7, 10), (3.1, 12.1), (.4, 13.2), (-3.2, 12.8), (-5, 9.8), (-4.5, 6.2), (-2.8, 4.5), (-1.7, 6.4), (-.5, 8), (1.4, 9.4)], T0['hair'], dark=.5)
            S([(4.0, 9.7), (1, 10.6), (-2.4, 11.5), (-3.9, 12.2), (-3.2, 13), (-1.2, 12.5), (1.8, 11.6), (3.8, 10.9)], 0)
            if not drop: L([(4.6, 3.2 + .1 * smile), (3.9, 3.1), (3.1, 3.15 + .7 * smile)], .85, fine)
            S([(-1.1, 4.3), (-.7, 3.9), (-1.1, 3.5), (-1.5, 3.9)], 0)
        if drop:
            w, up, dn, pk, tt, tb, tg = MOUTHS[mouth]; R = lambda P: [(cx + a, chin + b) for a, b in P]; bk = 3.9 - w * .62 + pk * .3
            lo = 2.75 - drop
            pg.shape(R([(3.9, 4.0), (4.8 + pk * .5, 3.85 + pk * .1), (4.75 + pk * .5, 3.4), (4.0, 3.3)]), T0['skin'] + .08, dark=.7, width=fine)      # lips
            pg.shape(R([(3.8, lo + .05), (4.55 + pk * .45, lo + .1), (4.6 + pk * .4, lo - .35), (4.0, lo - .5)]), T0['skin'] + .08, dark=.7, width=fine)
            m = pg.mask([R([(bk, 3.1 - drop * .3), (4.2, 3.42), (4.6 + pk * .5, 3.42), (4.42 + pk * .45, lo + .08), (3.8, lo + .08)])]); pg.part(m, .97, dark=.85, width=fine)
            if tt: pg.part(np.minimum(m, pg.mask([R([(bk, 3.6), (4.35 + pk * .4, 3.6), (4.3 + pk * .4, 3.42 - tt), (bk + .5, 3.35 - tt * .8)])])), 0, dark=.5, width=fine * .7)
            if tg: pg.part(np.minimum(m, pg.mask([R([(bk, lo - .2), (bk + .3, lo + .3 * tg + .15), (4.0, lo + (3.42 - lo) * tg * .8), (4.2, lo - .2)])])), .22, dark=.5, width=fine * .7)
        S([(-1.8, 7.0), (-.9, 7.6), (-.3, 6.8), (-.6, 5.6), (-1.2, 4.5), (-1.7, 5.4)], T0['skin'])
        if not tiny:
            L([(-1.3, 6.8), (-.8, 6.9), (-.9, 5.8)], .5, fine)
            L([(4.7, 4.75), (4.2, 4.85), (4.1, 5.3)], .6, fine)
        S([(2.2, 6.75), (3.0, 7.35), (3.7, 7.1), (3.5, 6.3), (2.8, 6.25)], 0, outline=False)
        L([(2.0, 6.7), (2.9, 7.4), (3.85, 7.15)], .95, fine * 1.4)
        if not tiny: L([(2.5, 6.25), (3.4, 6.15)], .45, fine * .7)
        S([(3.0, 6.75), (3.3, 7.25), (3.62, 6.75), (3.3, 6.25)], .97, dark=.9, width=fine * .6)
        b = 8.3 + .5 * brow
        for q in (0, .16): L([(1.6, b + q), (2.9, b + .55 + q), (4.0, b + .2 + q)], .9, fine * 1.3)
        return
    if view == 'back':
        for s in (-1, 1): S([(s * 4.4, 7.4), (s * 5.4, 7.6), (s * 5.2, 5.6), (s * 4.3, 5)], T0['skin'])
        if man: S([(-4.6, 9), (-4.3, 4), (-3, 1.8), (3, 1.8), (4.3, 4), (4.6, 9)], T0['skin'])
        else: S([(-2.6, 12), (-3, 14.4), (-1.6, 16.2), (1.6, 16.2), (3, 14.4), (2.6, 12)], T0['hair'], dark=.5)
        lo = 4.2 if man else 2.6
        S([(-4.4, lo + .8), (-5.1, 9.5), (-3.8, 12.6), (0, 13.3), (3.8, 12.6), (5.1, 9.5), (4.4, lo + .8), (2.2, lo), (-2.2, lo)], T0['hair'], dark=.5, ang=90)
        if not man: S([(-5, 9.4), (0, 10.4), (5, 9.4), (4.8, 10.8), (0, 11.8), (-4.8, 10.8)], 0)
        return
    q = 1.0 if view == 'q' else 0                                  # three-quarter: features slide toward the far side
    X = lambda x: x * (1 - .14 * q) + 1.25 * q
    if not man:
        S([(-2.6 - q, 12), (-3 - q, 14.4), (-1.6 - q, 16.2), (1.6 - q, 16.2), (3 - q, 14.4), (2.6 - q, 12)], T0['hair'], dark=.5)
        S([(-5.0, 5), (-5.3, 9), (-3.8, 12.5), (0, 13.2), (3.8, 12.5), (5.1 - .5 * q, 9), (4.6 - .6 * q, 5), (0, 4)], T0['hair'])
    for s in ((-1, 1) if not q else (-1,)):
        o = 1.3 * q
        S([(s * 4.2 + o, 7.3), (s * 5.1 + o, 7.8), (s * 5.4 + o, 6.6), (s * 5.0 + o, 5.2), (s * 4.3 + o, 4.7)], T0['skin'])
    w = 4.7 if man else 4.4; j = 2.7 if man else 1.9
    S([(-w, 9.6), (-w + .05, 6.4), (-w * .87 + .3 * q, 3), (-j + .8 * q, .7), (.7 * q, 0), (j + .5 * q, .6), (w * .87, 2.8), (w - .1 + .1 * q, 5.6), (w - .35 * q, 7.2), (w, 9.6), (0, 12)], T0['skin'], shade=1.2)
    if man:
        S([(-4.65, 6.2), (-4.4, 2.8), (-2.9, .3), (.7 * q, -.45), (2.9 + .4 * q, .3), (4.35, 2.8), (4.6, 6.2), (3.7, 4.2), (X(2.2), 3.85), (X(0), 4.1), (X(-2.2), 3.85), (-3.7, 4.2)], T0['beard'], dark=.5, ang=90)
        if not mouth: S([(X(-1.3), 2.75), (X(0), 3.05), (X(1.3), 2.75), (X(.8), 2.25), (X(-.8), 2.25)], .12, outline=False)
        S([(-4.75, 6.6), (-5.0, 9.6), (-4.1, 11.9), (-2.2, 13.0), (0, 13.3), (2.2, 13.0), (4.1, 11.9), (4.95, 9.6), (4.7, 6.6), (4.3, 9.0), (3.5, 10.2), (1.6, 10.9), (0, 10.7), (-1.6, 10.9), (-3.5, 10.2), (-4.25, 9.0)], T0['hair'], dark=.5, ang=90)
    else:
        S([(-4.9, 5.6), (-5, 10), (-3.6, 12.7), (0, 13.2), (3.6, 12.7), (5, 10), (4.8 - .3 * q, 5.6), (4.1, 8.4), (2.6, 9.8), (.4, 10.2), (-2.4, 9.6), (-4.0, 8.4)], T0['hair'], dark=.5)
        S([(-5.0, 9.5), (-3.4, 10.6), (0, 11.1), (3.4, 10.6), (4.95, 9.5), (4.75, 10.9), (3.2, 11.9), (0, 12.35), (-3.2, 11.9), (-4.8, 10.9)], 0)
        for s in ((-1, 1) if not q else (-1,)): S([(s * 4.9, 4.7), (s * 5.4, 4.2), (s * 4.9, 3.6), (s * 4.4, 4.2)], 0)
    for s in (-1, 1):
        k = .85 if q and s > 0 else 1
        e, ey, o = X(s * 2.1), 6.75, .62 - .14 * smile
        if blink:
            L([(e - 1.3 * k, ey + .05), (e, ey - .3), (e + 1.3 * k, ey + .05)], .95, fine * 1.5)
            for d in (0, .17, .33): L([(e - 1.5 * k, ey + 1.4 + d * .6), (e, ey + 1.85 + d), (e + 1.5 * k, ey + 1.4 + d * .6)], .85, fine * 1.1)
            continue
        S([(e - 1.15 * k, ey), (e, ey + o), (e + 1.15 * k, ey), (e, ey - o)], 0, outline=False)
        gx = e + look * .5 + .25 * q; gy = ey - down * .28
        S([(gx - .52, gy), (gx, gy + .55), (gx + .52, gy), (gx, gy - .55)], .97, dark=.95, width=fine * .6)
        if big: S([(gx + .08, gy + .38), (gx + .34, gy + .38), (gx + .34, gy + .12), (gx + .08, gy + .12)], 0, outline=False)
        L([(e - 1.35 * k, ey - .05), (e - .5, ey + o + .02), (e + .5, ey + o + .02), (e + 1.35 * k, ey - .05)], .95, fine * 1.5)
        if not tiny:
            L([(e - .9 * k, ey - o + .02), (e + .1, ey - o - .12), (e + .9 * k, ey - o + .06)], .5, fine * .7)
            if big: L([(e - 1.1 * k, ey + o + .35), (e, ey + o + .55), (e + 1.1 * k, ey + o + .3)], .45, fine * .7)
        b = ey + 1.55 + brow * .55
        for d in (0, .17, .33): L([(e - 1.5 * k, b - (0 if s > 0 else .35) + d * .6), (e, b + .42 + d), (e + 1.5 * k, b - (.35 if s > 0 else 0) + d * .6)], .85, fine * 1.1)
    n = .5 * q
    if tiny: L([(X(0) + n, 5.6), (X(.3) + n, 4.8)], .6, fine)
    else:
        L([(X(.55) + n, 6.1), (X(.75) + n, 5.2), (X(.95) + n, 4.8), (X(.55) + n, 4.5)], .6, fine)
        L([(X(-.8) + n, 4.95), (X(-.95) + n, 4.65), (X(-.5) + n, 4.45), (X(0) + n, 4.35), (X(.4) + n, 4.5)], .7, fine)
    m = smile; my = 2.62
    if mouth: mouth_front(pg, C, cx, chin + my + .1, mouth, L, X); return
    L([(X(-1.45 - .4 * m), my + .06 + .55 * m), (X(-.6), my - .02 - .08 * m), (X(0), my + .06 - .14 * m), (X(.6), my - .02 - .08 * m), (X(1.45 + .4 * m), my + .06 + .55 * m)], .9, fine * 1.15)
    if not tiny:
        L([(X(-.7), my - .75 - .25 * m), (X(0), my - .9 - .25 * m), (X(.7), my - .75 - .25 * m)], .42, fine * .8)
        if m > .5 and not man:
            for s in (-1, 1): L([(X(s * 2.35), 3.9), (X(s * 2.6), 3.3), (X(s * 2.4), 2.8)], .35, fine * .8)


# ---- limbs ----------------------------------------------------------------
lerp = lambda a, b, t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


GRIP = {}


def grip(R=.045):
    """Closed round a bar of radius R; also the bar's centre in hand space."""
    if R not in GRIP: GRIP[R] = HD.wrap(R)
    return GRIP[R]


def hand(pg, C, wr, ang, mode='open', far=False, props=(), wrist=.1, roll=None):
    """The jointed hand on an arm. Near hand: we see its back. Far hand: its palm. The thumb leads."""
    p = mode if isinstance(mode, dict) else HD.POSES[{'open': 'relaxed'}.get(mode, mode)]
    r = (28 if roll is None else roll)
    HD.draw(pg, wr, C['hand'] * 1.06, p, ang + 5, 180 - r if far else r, 0, far, TONE[C['name']]['skin'] + (.15 if far else 0), .62 if far else .88, props, wrist)


def arm(pg, C, A, far=False, mode='open', held=None, k=1.0, inner=0):
    man = C['name'] == 'Man'; t = TONE[C['name']]; sh, el, wr = A['sh'], A['el'], A['wr']
    if not held: hand(pg, C, wr, A.get('hand', A['ang']), mode, far)
    r = np.array([3.9, 3.7, 3.0, 3.1, 2.5] if man else [3.2, 3.0, 2.5, 2.5, 2.1]) * k
    m = pg.mask(limbs=[([sh, lerp(sh, el, .45), el, lerp(el, wr, .4), wr], r)])
    pg.part(m, t['top'] + (.16 if far else 0), dark=.6 if far else .85, shade=0 if far else 1.3, hide=() if far else [((sh[0] + inner * r[0] * .95, sh[1] + (.6 if inner else 1.0)), r[0] * (.98 if inner else 1.02))])
    if pg.K > 3.5:
        dk = .4 if far else .6
        u = np.array(wr) - np.array(el); u = u / max(1e-6, np.hypot(*u)); v = np.array([-u[1], u[0]])
        c = np.array(wr) - u * 1.6; pg.line([tuple(c + v * r[4]), tuple(c + u * .5), tuple(c - v * r[4])], dk)   # cuff
        s = np.array(sh) - np.array(el); s = s / max(1e-6, np.hypot(*s)); e = np.array(el); b = (s + u); q = np.hypot(*b)
        b = b / q if q > .25 else v                                 # folds gather on the inside of the elbow
        for a_, l in ((-.9, 2.3), (.7, 1.8)): pg.line([tuple(e + b * r[2] * .9 + u * a_), tuple(e + b * (r[2] * .9 - l) + u * (a_ * 1.9))], dk * .9)
    if held: hand(pg, C, wr, A.get('hand', A['ang']), grip()[0], far, [(np.array([0, *grip()[2]]), held)], .12)


def leg(pg, C, L, far=False):
    man = C['name'] == 'Man'; t = TONE[C['name']]; hip, kn, an = L['hip'], L['knee'], L['ankle']
    a = math.radians(L['ang']); c, s = math.cos(a), math.sin(a); n, A = C['foot'], C['ankle']
    G = lambda P: [(an[0] + x * c - y * s, an[1] + x * s + y * c) for x, y in P]
    dk = .6 if far else .85; add = .2 if far else 0
    pg.shape(G([(-2.7, -A + .1), (0, -A), (n * .5, -A + .15), (n - 3.4, -A), (n - 2.5, -A + 1.1), (n - 3.6, -A + 2.8), (5.2, -1.6), (3.3, .6), (2.8, 3), (-2.6, 3), (-3.0, 0), (-3.3, -A + 1.8)]), t['shoe'] + add * .6, dark=dk)
    if pg.K > 3.5:
        pg.line(G([(-3.1, -A + 1.3), (n * .4, -A + 1.3), (n - 2.7, -A + 1.35)]), dk * .7, wob=.5)
        for x in (4.2, 5.4): pg.line(G([(x - .9, -A + 3.2), (x + .5, -A + 4.0 - (x - 4.2) * .4)]), dk * .6, wob=.4)
    e = lerp(kn, an, .93)
    r = [6.0, 5.3, 4.1, 4.0, 3.5] if man else [6.4, 5.7, 4.5, 4.4, 4.1]
    pg.part(pg.mask(limbs=[([hip, lerp(hip, kn, .5), kn, lerp(kn, e, .4), e], r)]), t['legs'] + add, dark=dk, shade=0 if far else 2.0, hide=[(hip, 7.2)])
    if pg.K > 3.5:
        u = np.array(e) - np.array(kn); u = u / np.hypot(*u); v = np.array([u[1], -u[0]])      # v: back of the leg
        if v[0] > 0 and u[1] < 0: v = -v
        K = np.array(kn) + v * r[2] * .9
        for d, l in ((-1.1, 3.2), (.6, 3.8), (2.4, 2.4)): pg.line([tuple(K + u * d), tuple(K - v * l * .6 + u * (d + .5)), tuple(K - v * l + u * (d + 1.4))], dk * .6)
        q = np.array(e) - u * 1.0; pg.line([tuple(q + v * r[4]), tuple(q + u * .7), tuple(q - v * r[4])], dk * .55)


def side(pg, C, J, far_mode='open', near_mode='open', held=None, **face):
    man = C['name'] == 'Man'; t = TONE[C['name']]; h, n = J['hip'], J['neck']; ax = (n[0] - h[0], n[1] - h[1])
    arm(pg, C, J['arms']['far'], True, far_mode); leg(pg, C, J['legs']['far'], True); leg(pg, C, J['legs']['near'])
    k = math.radians(max(0, abs(math.degrees(math.atan2(ax[0], ax[1]))) - 12) * (1 if ax[0] > 0 else -1)); kc, ks = math.cos(k), math.sin(k)      # a deep lean turns the body's width with it
    P = lambda q, x: (h[0] + ax[0] * q + x * kc, h[1] + ax[1] * q - x * ks)
    R = lambda rows: [P(a, -b) for a, b, _ in rows] + [P(a, f) for a, _, f in rows[::-1]]
    nb = 3.0 if man else 2.3
    hd = J.get('head')
    neck = pg.mask(limbs=[([P(.93, .2), hd[0]], (nb + .3, nb))]) if hd else pg.mask([[P(.9, -nb), P(1.18, -nb + .6), P(1.18, nb + .4), P(.94, nb + .2)]])
    if man:
        pg.shape(R([(.74, 1, 6.7), (.92, 1, 5.0), (1.02, 1, 3.2)]), 0)
        pg.part(neck, t['skin'], shade=1.6, hide=[(P(1.2, 0), 2.6)])
        pg.shape(R([(-.09, 6.4, 6.0), (-.06, 6.7, 6.3), (.2, 6.0, 6.2), (.5, 6.3, 6.9), (.72, 7.1, 7.0), (.88, 6.3, 5.4), (1.0, 3.8, 2.9)]), t['top'], shade=2.4)
        if pg.K > 3.5:
            pg.line([P(-.02, -6.5), P(-.03, 0), P(-.02, 6.2)], .6); pg.line([P(.98, 2.6), P(.8, 5.2), P(.5, 5.4), P(0, 4.8)], .6)
        pg.shape([P(.93, -4.4), P(1.09, -3.4), P(1.07, 1.6), P(.97, 3.6), P(.9, 1.2)], t['top'])
    else:
        pg.part(pg.mask(limbs=[([(h[0] - 1.5, h[1] - 1.8), P(.17, -.9), P(.34, -.2)], (6.4, 5.7, 5.0))]), t['legs'], shade=1.8, hide=[((h[0] + .5, h[1] - 6.5), 6.6)])
        pg.line([P(.29, -5.0), P(.27, 0), P(.29, 4.8)], .6)
        pg.shape(R([(.36, 3, 4.6), (.6, 3, 6.2), (.72, 3, 6.4), (.9, 2, 4.2), (1.0, 2, 2)]), 0)
        pg.part(neck, t['skin'], shade=1.2, hide=[(P(1.2, 0), 2.4)])
        pg.shape(R([(.32, 5.2, 4.6), (.34, 5.5, 4.9), (.52, 5.3, 5.4), (.7, 5.9, 5.7), (.86, 5.5, 4.2), (1.0, 3.2, 1.8)]), t['top'], shade=2)
        pg.shape([P(.94, -3.6), P(1.05, -2.8), P(1.03, 1.4), P(.95, 2.8), P(.9, .8)], t['top'])
    top = n[1] + C['H'] - (C['hip_c'] + C['bob'] + C['neck'] * math.cos(math.radians(C['lean'])))
    if hd: pg.rot = (hd[1], hd[0]); head(pg, C, 'side', hd[0][0] + .6, hd[0][1] - 3, **face); pg.rot = None
    else: head(pg, C, 'side', n[0] + .6, top - C['head'], **face)
    arm(pg, C, J['arms']['near'], False, near_mode, held)


def standing(pg, C, view, **face):
    """Front, three-quarter and back views at rest."""
    man = C['name'] == 'Man'; t = TONE[C['name']]; q = view == 'q'; fx = .86 if q else 1; back = view == 'back'
    hy = C['hip_c'] + C['bob']; ny = hy + C['neck']; sw = C['shoulder_w'] / 2 * fx; hw = C['hip_w'] / 2 * fx; c = 1.9 if q else 0
    det = pg.K > 3.5
    def legs(s, far):
        ax = s * (hw * .5 + 1.0); A = C['ankle']
        if q: F = [(ax - 3, .1), (ax + 3, 0), (ax + 7.6, .1), (ax + 8, 1.6), (ax + 5.2, 3.4), (ax + 3, 5), (ax + 2.6, 7.5), (ax - 2.8, 7.5), (ax - 3.2, 3)]
        elif back: F = [(ax - 2.8, .1), (ax + 2.8, .1), (ax + 2.9, 3), (ax + 2.6, 7.5), (ax - 2.6, 7.5), (ax - 2.9, 3)]
        else: F = [(ax - 2.6 + s * .7, .1), (ax + 2.6 + s * .7, .1), (ax + 3.2 + s * .8, 1.6), (ax + 2.7 + s * .3, 4.4), (ax + 2.4, 7.5), (ax - 2.4, 7.5), (ax - 2.7 + s * .3, 4.4), (ax - 3.2 + s * .8, 1.6)]
        pg.shape(F, t['shoe'])
        if det and not q: pg.line([(ax - 3 + s * .7, 1.3), (ax + s * .7, 1.1), (ax + 3 + s * .7, 1.3)], .55, wob=.4)
        r = [hw * .53, 4.7, 4.1, 4.0, 3.6] if man else [hw * .54, 5.0, 4.6, 4.5, 4.2]
        H_, K_, E = (s * hw * .48, hy - 2), (s * (hw * .5 + .5), A + C['shin']), (ax, A + 1.6)
        pg.part(pg.mask(limbs=[([H_, lerp(H_, K_, .5), K_, lerp(K_, E, .45), E], r)]), t['legs'] + (.14 if far else 0), shade=1.8, hide=[(H_, 6)])
        if det:
            pg.line([(ax - 3.2, A + .4), (ax, A - .2), (ax + 3.2, A + .5)], .5)
            for d in (0, 2): pg.line([(K_[0] - s * 3.6, K_[1] - d), (K_[0] - s * 1.2, K_[1] - d - .9)], .45)
    def arms(s, far):
        r0 = 3.8 if man else 3.1; a = math.radians(9 if man else 7); sh = (s * (sw - r0) + (.6 if q else 0), ny - C['sh_drop'] - 1.9)
        el = (sh[0] + s * C['upper'] * math.sin(a), sh[1] - (C['upper'] - 1) * math.cos(a)); wr = (el[0] + s * .6 + (1.4 if q else 0), el[1] - C['fore'])
        A = dict(sh=sh, el=el, wr=wr, ang=2)
        if q or s > 0: arm(pg, C, A, far) if q else mirror(pg, lambda: arm(pg, C, dict(sh=(-sh[0], sh[1]), el=(-el[0], el[1]), wr=(-wr[0], wr[1]), ang=2), inner=1))
        else: arm(pg, C, A, inner=1)
    if q: arms(1, True)
    legs(1, q); legs(-1, False)
    wy = hy + C['neck'] * .32; nk = 3.2 if man else 2.5
    sym = lambda R: [(-x, y) for x, y in R] + [(x, y) for x, y in R[::-1]]
    if man:
        pg.shape(sym([(hw + .6, hy - 2.8), (hw + .8, hy), (sw * .74, wy), (sw * .84, ny - 10), (sw - 1.2, ny - 5.2), (sw - 3.4, ny - 2.6), (6, ny - .6), (3, ny + 1.4)]), t['top'], shade=2.4)
        if not back:
            pg.shape([(c - 3.0, ny + 2), (c + 3.0, ny + 2), (c + 2.7, wy), (c + 2.5, hy - 2.7), (c - 2.5, hy - 2.7), (c - 2.7, wy)], 0, curve=False)
        if det:
            pg.line([(-hw - .6, hy - .4), (-c, hy - .9), (hw + .6, hy - .4)] if back else [(-hw - .6, hy - .5), (c - 2.7, hy - .8)], .55)
            if not back:
                pg.line([(c + 2.7, hy - .8), (hw + .6, hy - .5)], .55)
                for s in (-1, 1): pg.line([(c * .5 + s * 4.6, hy + 8), (c * .5 + s * 6.6, hy + 3.6)], .55)
            else: pg.line([(-sw + 4, ny - 7), (0, ny - 8.2), (sw - 4, ny - 7)], .45)
    else:
        pg.shape(sym([(hw - .4, hy - 4), (hw, hy), (hw - 1, hy + 4), (sw * .62, wy + 1), (sw * .62, wy + 3)]), t['legs'], shade=1.8, hide=[((0, hy - 6), hw * 1.12)])
        pg.line([(-sw * .62, wy - .8), (0, wy - 1.4), (sw * .62, wy - .8)], .6)
        if not back: pg.line([(c, wy - 1.2), (c, hy - 3)], .5)
        pg.shape(sym([(sw * .68, wy + .8), (sw * .70, wy + 3), (sw * .80, ny - 10), (sw - 1.0, ny - 5.0), (sw - 3.2, ny - 2.5), (4.8, ny - .6), (2.4, ny + 1)]), t['top'], shade=2)
        if not back: pg.shape([(c - 2.6, ny + 1.4), (c + 2.6, ny + 1.4), (c + 2.7, wy + 1), (c - 2.7, wy + 1)], 0, curve=False)
    if not back:
        nc = c * .5
        pg.part(pg.mask([smooth([(nc - nk, ny + 6), (nc + nk, ny + 6), (nc + nk + .1, ny + 1), (nc + 2.2 + c * .4, ny - 1.6), (nc + c * .4, ny - 2.9), (nc - 2.2 + c * .4, ny - 1.6), (nc - nk - .1, ny + 1)])]), t['skin'], shade=2.2, hide=[((nc, ny + 6), 3.6)])
        if man:
            for s in (-1, 1): pg.shape([(c * .8 + s * 3.0, ny + 2.8), (c * .8 + s * 5.0, ny + 1.0), (c + s * 5.4, ny - 3.2), (c + s * 3.0, ny - 6), (c + s * 2.6, ny - 2.6)], t['top'])
        else:
            for s in (-1, 1): pg.shape([(c * .8 + s * 2.4, ny + 1.8), (c * .8 + s * 3.6, ny + .8), (c + s * 4.2, ny - 3.6), (c + s * 2.7, ny - 8), (c + s * 2.4, ny - 3)], t['top'])
    else:
        pg.part(pg.mask([[(-nk, ny + 6), (nk, ny + 6), (nk + .2, ny), (-nk - .2, ny)]]), t['skin'], shade=1.4)
        pg.shape([(-nk - 1.2, ny - .6), (-nk - .8, ny + 2.2), (0, ny + 1.6), (nk + .8, ny + 2.2), (nk + 1.2, ny - .6), (0, ny - 1.4)], t['top'])
    arms(-1, False)
    if not q: arms(1, False)
    head(pg, C, view, 1.0 if q else 0, C['H'] - C['head'], **face)


def mirror(pg, fn):
    pg.f *= -1; fn(); pg.f *= -1
