"""One head for each character: any angle, any expression, with speech. Expressions are a handful of controls, so they can be mixed and moved between.

Controls (0 = at rest unless noted):
  inner, outer   brow ends up (+) or down (-)          furrow  brows pulled together
  open           upper lid: 1 rest, 0 shut, 1.5 wide   low     lower lid pushed up       cheek  cheeks lift
  wrinkle        nose wrinkles                         corner  mouth corners up / down   wide   mouth wider / narrower
  drop, lift     lower and upper lip apart             press   lips pressed              pout   lips pushed forward
  lookx, looky   gaze.   A control may be a pair (page left, page right) for lopsided faces.
"""
from functools import lru_cache
from solid import *
from pencil import MOUTHS

REST = dict(inner=0, outer=0, furrow=0, open=1, low=0, cheek=0, wrinkle=0, corner=0, wide=0, drop=0, lift=0, press=0, pout=0, teeth=0, lookx=0, looky=0)
MOODS = {
    'Neutral': {}, 'Content': dict(corner=.55, cheek=.35, low=.2, inner=.1),
    'Joy': dict(corner=1, cheek=1, low=.6, open=.85, wide=.35, drop=.75, lift=.2, teeth=1, inner=-.15, outer=.1),
    'Surprise': dict(inner=1, outer=1, open=1.5, drop=1.15, lift=.35, wide=-.42),
    'Fear': dict(inner=1, outer=.15, furrow=.7, open=1.5, wide=.15, drop=.3, lift=.12, corner=-.35, teeth=.6),
    'Sadness': dict(inner=1, outer=-.5, furrow=.5, open=.72, low=.15, corner=-.9, looky=-.4, wide=-.1),
    'Anger': dict(inner=-1, outer=.35, furrow=1, open=1.12, low=.45, wrinkle=.4, corner=-.5, press=.8),
    'Disgust': dict(inner=-.75, outer=-.1, furrow=.7, open=.68, low=.7, wrinkle=1, corner=-.6, lift=.34, drop=.1, teeth=.5, cheek=.3),
    'Pain': dict(inner=-.5, outer=-.4, furrow=1, open=.16, low=.9, cheek=.8, wrinkle=.8, wide=.4, drop=.4, lift=.28, corner=-.4, teeth=1),
    'Doubt': dict(inner=(-.6, .5), outer=(-.3, 1), furrow=.3, open=(.72, 1.05), low=(.4, 0), corner=(-.25, .1), press=.3, lookx=.4),
    'Smirk': dict(corner=(0, .95), cheek=(0, .6), inner=(-.3, .2), outer=(0, .7), open=.82, low=.25, lookx=.3),
    'Determined': dict(inner=-.7, outer=.1, furrow=.6, open=.86, low=.35, press=.6, corner=-.15),
}
pair = lambda v: v if isinstance(v, (tuple, list)) else (v, v)


def mood(*parts, **more):
    """mood('Joy'), or mood(('Fear', 'eyes'), ('Joy', 'mouth')) to combine halves of two faces."""
    top = ('inner', 'outer', 'furrow', 'open', 'lookx', 'looky'); e = dict(REST)
    for p in parts:
        n, half = p if isinstance(p, tuple) else (p, None)
        for k, v in MOODS[n].items():
            if half is None or (k in top) == (half == 'eyes'): e[k] = v
    e.update(more); return e


def between(a, b, t): return {k: tuple(u + (v - u) * t for u, v in zip(pair(a[k]), pair(b[k]))) for k in REST}


# ---- the solid head -------------------------------------------------------
HINGE = np.array([0, 5.2, -.6], np.float32); C0 = np.array([0, 6.6, -.2], np.float32)


def form(p, man, jaw):
    """Skull, face and nose. jaw: degrees the lower jaw has swung open."""
    q = np.stack([np.abs(p[..., 0]), p[..., 1], p[..., 2]], -1)
    a = math.radians(-jaw); d = q - HINGE; J = np.stack([d[..., 0], d[..., 1] * math.cos(a) - d[..., 2] * math.sin(a), d[..., 1] * math.sin(a) + d[..., 2] * math.cos(a)], -1) + HINGE      # jaw space
    w = 1 if man else .93
    f = ell(q, (0, 8.35, -.55), (4.7 * w, 4.75, 4.95)); f = join(f, ell(q, (0, 6.0, 1.0), (4.15 if man else 3.8, 3.6, 3.15)), 1.2)
    b = join(cap(J, (2.95 if man else 2.45, 3.7, -.2), (1.15 if man else .55, 1.05, 2.75), .95, .9), ell(J, (0, 2.8, 1.4), (3.2 if man else 2.75, 2.2, 2.6)), 1.6)
    b = join(b, ell(J, (0, .95, 2.95), (1.5 if man else .95, .95, 1.15)), .7); f = join(f, b, 1.0)
    f = join(f, cap(q, (.5, 7.95, 3.45), (3.0 * w, 8.0, 2.45), .62 if man else .45, .45), .7)          # brow bone
    f = join(f, ell(q, (2.75 * w, 5.35, 2.15), (1.35, 1.0, 1.25)), .8)                                     # cheekbone
    f = carve(f, ell(q, (2.05, 6.75, 5.0), (1.35, .85, 1.35)), .5); f = join(f, ell(q, (2.05, 6.72, 2.65), (1.2, 1.2, 1.2)), .15)      # socket, eyeball
    n = cap(q, (0, 7.3, 3.75), (0, 5.25, 4.85), .42, .62 if man else .5); n = join(n, ell(q, (.62, 4.95, 4.15), (.48, .42, .6)), .35); f = join(f, n, .45)
    f = join(f, ell(q, (0, 3.2, 3.75), (1.35, .45, .6)), .4); f = join(f, ell(J, (0, 2.45, 3.6), (1.15, .4, .6)), .4)
    return np.minimum(f, ell(q, (4.55 * w, 6.35, -.75), (.5, 1.5, .95)))


LINE = {True: (([0, 30, 52, 68, 80, 96, 108, 122, 150, 180], [10.7, 10.9, 10.1, 9.0, 6.9, 7.4, 6.4, 4.4, 3.9, 3.8]), .42), False: (([0, 30, 55, 72, 86, 104, 118, 150, 180], [10.1, 9.8, 8.7, 7.2, 6.8, 6.9, 5.2, 3.4, 3.0]), .5)}
BEARD = ([0, 14, 30, 48, 64, 76, 84, 92], [4.12, 4.02, 3.75, 4.3, 5.4, 6.8, 6.9, 3.0])
ang = lambda p: np.degrees(np.abs(np.arctan2(p[..., 0], p[..., 2] + .4)))
on_ear = lambda p: ((np.abs(p[..., 0]) - 4.6) / .8) ** 2 + ((p[..., 1] - 6.35) / 1.5) ** 2 + ((p[..., 2] + .75) / 1.0) ** 2 < 1.05
hair_at = lambda p, man: p[..., 1] - np.interp(ang(p), *LINE[man][0])
beard_at = lambda p: np.where((ang(p) < 90) & (p[..., 2] > -.2), np.interp(ang(p), *BEARD) - p[..., 1], -9)
band_at = lambda p: .62 - np.abs(p[..., 1] - (10.35 + (3.9 - p[..., 2]) * .24))


@lru_cache(64)
def radii(man, jaw, n=(300, 200)):
    """Distance from the head's centre to its surface in every direction, hair and beard included."""
    u, v = np.meshgrid(np.linspace(-math.pi, math.pi, n[0], np.float32), np.linspace(-math.pi / 2, math.pi / 2, n[1], np.float32))
    D = np.stack([np.sin(u) * np.cos(v), np.sin(v), np.cos(u) * np.cos(v)], -1).astype(np.float32); r = np.full(u.shape, 12., np.float32)
    def F(p):
        f = form(p, man, jaw)
        if man: return f
        return join(f, ell(p, (0, 13.6, -3.1), (2.35, 2.2, 2.3)), .25)
    for _ in range(50): r -= F(C0 + D * r[..., None]) * .8
    P = C0 + D * r[..., None]; free = ~on_ear(P); r = r + LINE[man][1] * np.clip(hair_at(P, man) / .5, 0, 1) * free
    if man: r = r + .28 * np.clip(beard_at(P) / .4, 0, 1) * free
    return cv2.GaussianBlur(r, (3, 3), .6)


def solid_head(man, jaw):
    R = radii(man, round(jaw)); h, w = R.shape
    def F(p):
        d = p - C0; l = np.sqrt((d * d).sum(-1)) + 1e-6; u = (np.arctan2(d[:, 0], d[:, 2]) / (2 * math.pi) + .5) * (w - 1); v = (np.arcsin(np.clip(d[:, 1] / l, -1, 1)) / math.pi + .5) * (h - 1); n = len(u); W_ = 4096; k = -n % W_
        g = lambda a: np.pad(a, (0, k)).reshape(-1, W_).astype(np.float32)
        return (l - cv2.remap(R, g(u), g(v), cv2.INTER_LINEAR).ravel()[:n]) * .75
    return F


@lru_cache(64)
def relief(man, jaw, side=False):
    d = view(solid_head(man, jaw), rot(90 if side else 0), (-7, -3, 7, 17), 16); return cv2.GaussianBlur(np.where(d > FAR, d, 0), (0, 0), 1.2)


def lay(P, man, jaw, side=0, out=.04):
    """Put flat points on the face. Front: (x, y). Side: (z, y) with side = -1 or 1."""
    P = np.asarray(P, np.float32); D = relief(man, jaw, bool(side)); h = np.array([D[min(319, max(0, int((17 - y) * 16))), min(223, max(0, int((x + 7) * 16)))] for x, y in P]) + out
    return np.stack([side * h, P[:, 1], P[:, 0]], 1) if side else np.stack([P[:, 0], P[:, 1], h], 1)


def jaw_of(e, mouth=None):
    m = MOUTHS.get(mouth); return min(17, 11 * (m[2] if m else max(pair(e['drop']))))


def add_head(D, C, M, e, mouth=None, pivot=(0, 3.4, -1.4)):
    D.add('head', solid_head(C['name'] == 'Man', round(jaw_of(e, mouth))), M, pivot)


def ink_head(D, C, e, mouth=None, guides=False, plain=False):
    pg = D.pg; man = C['name'] == 'Man'; T = TONE[C['name']]; jw = round(jaw_of(e, mouth)); m, p = D.own('head'); fine = min(3.4, max(1.3, .62 * math.sqrt(pg.K))); big = pg.K > 14
    e = {k: pair(v) for k, v in {**REST, **e}.items()}; free = ~on_ear(p); hr = m & free & (hair_at(p, man) > 0); bd = m & free & ~hr & (beard_at(p) > 0) if man else m & False
    if not man: hr |= m & (((p - np.array([0, 13.6, -3.1])) / np.array([2.4, 2.25, 2.35])) ** 2).sum(-1).__lt__(1.1)
    bn = m & False                                                    # no headband: the owner dropped it
    if plain: hr = bd = bn = m & False
    front = p[..., 2] > 1.0; tex = lambda P: _tex(P, p) & m & front
    D.tone(m & ~hr & ~bd, T['skin']); D.shade(at=.27, t=.3)
    hold = lambda a, dk=.5, w=None: D.pg.part(D.mask(a), 0, dark=dk, width=w or fine)
    if hr.any(): D.pg.part(D.mask(hr & ~bn), T['hair'], dark=.5, width=fine, ang=90 if man else 58)
    if bd.any(): D.pg.part(D.mask(bd), T['beard'], dark=.45, width=fine, ang=90)
    if bn.any(): hold(bn, .7)
    bare = lambda P: (beard_at(P) < .05) if man and not plain else np.ones(len(P), bool)
    jl = lambda P: lay(P, man, jw); L = lambda P, d=.7, w=fine, keep=None: D.line(jl(smooth(P, 6, False) if len(P) > 2 else P), 'head', d, w, keep)
    if guides: L([(0, y) for y in np.arange(.6, 12.6, .5)], .5); L([(x, 6.75) for x in np.arange(-4.4, 4.5, .4)], .5)
    if guides == 'only': return
    for i, s in enumerate((-1, 1)):                                    # ---- eyes and brows
        g = {k: v[i] for k, v in e.items()}; X = lambda P: [(s * x, y) for x, y in P]; up = .55 * g['open']; lo = .60 * (1 - .75 * g['low']) + .08 * max(0, g['open'] - 1); a, b = .92, 3.3; cy = 6.72
        if g['open'] < .12: lo = -.04 + .3 * (1 - g['low']); up = -lo + .02
        U = [(a, cy - .12), (1.45, cy + up * .74), (2.1, cy + up), (2.8, cy + up * .72), (b, cy + .04)]; B = [(a, cy - .12), (1.5, cy - lo * .74), (2.15, cy - lo), (2.8, cy - lo * .68), (b, cy + .04)]
        if up + lo > .12:
            eye = tex(smooth(X(U), 6, False) + smooth(X(B), 6, False)[::-1]); em = D.mask(eye); pg.ink *= 1 - em / 255.
            gx, gy = s * 2.1 + g['lookx'] * .72, cy + .03 + g['looky'] * .42; ring = lambda r, x=0, y=0: [(gx + x + r * math.cos(t), gy + y + r * math.sin(t)) for t in np.arange(0, 6.28, .35)]
            iris = D.mask(tex(ring(.56))); pg.part(np.minimum(iris, em), .62, dark=.9, width=fine * .8, ang=90); pg.hatch(np.minimum(D.mask(tex(ring(.27))), em), .97)
            if big: pg.ink *= 1 - np.minimum(D.mask(tex(ring(.13, -.16, .2))), em) / 255.
            if big: pg.hatch(np.minimum(em, D.mask(tex(X([(a, cy + up + .3), (b, cy + up + .3), (b, cy + up * .72 - .2), (2.1, cy + up - .2), (a, cy + up * .5)])))), .22, 40)      # lid's shadow
            L(X(B), .55, fine * .8)
        L(X(U), .97, fine * 1.7)
        if big and not man: [L(X([(x, y), (x + .34, y + .22)]), .85, fine) for x, y in ((2.95, cy + up * .6), (3.2, cy + up * .2))]
        if big: L(X([(1.15, cy + up * .7 + .42), (2.05, cy + up + .40 + .1 * g['inner']), (3.05, cy + up * .7 + .34)]), .45, fine * .8)
        ix = 1.0 - .38 * g['furrow']; y0 = 8.0 + .62 * g['inner'] - .22 * g['furrow']; y1 = 8.42 + .25 * (g['inner'] + g['outer']); y2 = 8.02 + .62 * g['outer']; th = .30 if man else .22
        top = [(ix, y0 + th * .9), (1.75, (y0 + y1) / 2 + th), (2.6, y1 + th * .8), (3.65, y2)]; bot = [(ix + .05, y0 - th * .7), (1.75, (y0 + y1) / 2 - th * .5), (2.6, y1 - th * .3), (3.65, y2)]
        pg.part(D.mask(tex(smooth(X(top), 6, False) + smooth(X(bot), 6, False)[::-1])), .9, dark=.6, width=fine * .8, ang=40)
        if big:                                                       # ---- folds the muscles make
            if g['furrow'] > .35: L(X([(.36, 8.55), (.30, 8.0), (.42, 7.55)]), .6 * g['furrow'])
            if g['cheek'] > .3: L(X([(1.3, 5.72 + .2 * g['cheek']), (2.2, 5.45 + .25 * g['cheek']), (3.1, 5.8 + .2 * g['cheek'])]), .32 * g['cheek'], fine * .8)
            if g['cheek'] > .65: [L(X([(3.6, 6.8 + d * .3), (4.0, 6.85 + d * .75)]), .45, fine * .7) for d in (-1, 0, 1)]
            f = max(g['cheek'], .9 * g['wrinkle'], .75 * max(0, -g['corner'])); cx = 1.5 + .35 * g['wide'] + .25 * max(0, g['corner'])
            if f > .3: L(X([(1.05, 4.95), (cx + .35, 4.05), (cx + .72, 3.1), (cx + .55, 2.5)]), .44 * f, keep=bare)
            if g['wrinkle'] > .5: [L(X([(.25, 6.7 - d), (.75, 6.95 - d)]), .5, fine * .8) for d in (0, .4)]
    hi = min(e['inner']) if min(e['inner']) > .5 else 0
    if hi and big: [L([(-2.0, y - (.25 if max(e['outer']) < .5 else 0)), (0, y + .15), (2.0, y - (.25 if max(e['outer']) < .5 else 0))], .42, fine * .8) for y in (9.35, 9.85)]
    nw = .1 * max(e['wrinkle'])                                        # ---- nose
    L([(-.98, 5.15 + nw), (-1.1, 4.8 + nw), (-.72, 4.56 + nw)], .75); L([(.98, 5.15 + nw), (1.1, 4.8 + nw), (.72, 4.56 + nw)], .75); L([(-.35, 4.5), (0, 4.42), (.35, 4.5)], .6)
    if big: [pg.hatch(D.mask(tex([(s * .30, 4.62), (s * .55, 4.75), (s * .82, 4.66), (s * .6, 4.55)])), .8) for s in (-1, 1)]
    ink_mouth(D, C, e, mouth, tex, L, fine, big, plain)
    for s in (-1, 1):                                                 # ---- ears
        E = lambda P, d=.6: D.line(lay(smooth(P, 6, False), man, jw, s), 'head', d, fine)
        if not plain or True: E([(-.15, 7.1), (-.6, 7.55), (-1.25, 7.2), (-1.3, 6.3), (-.8, 5.4)]); E([(-.35, 6.7), (-.8, 6.6), (-.7, 5.9)], .5)
        if not man and not plain:
            q, see = D.spot([(s * 5.0, 4.45, -.6)], 'head')
            if see[0]: pg.shape([(q[0][0] + .42 * math.cos(t), q[0][1] + .42 * math.sin(t)) for t in np.arange(0, 6.28, .6)], 0, width=fine)


def _tex(P, p):
    """Flat face shape seen on the turned head."""
    k = 40; t = np.zeros((20 * k, 14 * k), np.uint8); cv2.fillPoly(t, [np.round([((x + 7) * k * 16, (17 - y) * k * 16) for x, y in P]).astype(np.int32)], 255, cv2.LINE_AA, 4)
    return cv2.remap(t, ((p[..., 0] + 7) * k).astype(np.float32), ((17 - p[..., 1]) * k).astype(np.float32), cv2.INTER_LINEAR) > 127


def ink_mouth(D, C, e, mouth, tex, L, fine, big, plain=False):
    pg = D.pg; man = C['name'] == 'Man'; lip = .16 if man else .3; my = 2.86; mean = lambda k: sum(e[k]) / 2
    V = MOUTHS.get(mouth)
    if V: w, up, dn, pk, tt, tb, tg = V; w *= 1 + .18 * mean('wide'); hold = .55
    else: w, up, dn, pk, tt, tb, tg = 1.42 * (1 + .4 * mean('wide') + .12 * max(0, mean('corner'))), mean('lift'), mean('drop'), mean('pout'), .46 * mean('teeth'), .2 * max(0, mean('teeth') - .6) if mean('drop') < .5 else 0, .35 * (mean('drop') > .6); hold = 1
    if mouth == 'MBP': up = dn = 0
    w *= 1 - .35 * pk * (V is None); c = lambda x: (.62 if x and x > 0 else .62) * e['corner'][int(x > 0)] * hold * (abs(x) / w) ** 1.7
    xs = np.linspace(-w, w, 13); arch = lambda x: max(0, 1 - (x / w) ** 2) ** .8; bow = lambda x: -.07 * math.exp(-(x / .3) ** 2)
    top = [(x, my + c(x) + up * arch(x) + (bow(x) if up > .05 else 0)) for x in xs]; bot = [(x, my + c(x) - dn * arch(x)) for x in xs]
    pr = max(mean('press'), .8 * (mouth == 'MBP')); kt = (.34 + .16 * pk) * (1 - .55 * pr); kb = (.42 + .2 * pk) * (1 - .5 * pr)
    ul = [(x * 1.04, y + kt * arch(x) ** .8 + bow(x) * 1.6) for x, y in top]; ll = [(x * 1.02, y - kb * arch(x) ** .7) for x, y in bot]
    if man and not plain: pg.ink *= 1 - D.mask(tex(ul + ll[::-1])) / 255.
    pg.part(D.mask(tex(ul + top[::-1])), lip + .06, dark=.3, width=fine * .7); pg.part(D.mask(tex(bot + ll[::-1])), lip * .6, dark=.3, width=fine * .7)
    if up + dn > .12:
        m = D.mask(tex(top + bot[::-1])); pg.part(m, .97, dark=.9, width=fine); clip = lambda P: np.minimum(m, D.mask(tex(P)))
        if tg: h = -dn + (dn + up) * tg * .75; pg.part(clip(smooth([(-w * .62, my - dn - .4), (-w * .45, my + h - .12), (0, my + h), (w * .45, my + h - .12), (w * .62, my - dn - .4)])), .24, dark=.6, width=fine * .8)
        if tt: pg.part(clip([(x, y + .3) for x, y in top] + [(x * .94, y - tt) for x, y in top[::-1]]), 0, dark=.55, width=fine * .7)
        if tb: pg.part(clip([(x, y - .3) for x, y in bot] + [(x * .9, y + tb) for x, y in bot[::-1]]), 0, dark=.55, width=fine * .7)
        L(top, .9, fine * 1.3); L(bot, .6, fine)
    else: L(top, .9, fine * 1.15)
    if pr > .3: [L([(s * (w + .12), my + c(s * w) + .28), (s * (w + .25), my + c(s * w) - .02), (s * (w + .1), my + c(s * w) - .3)], .6 * pr) for s in (-1, 1)]
    if big and not man: L([(-.6, my - dn - kb - .38), (0, my - dn - kb - .5), (.6, my - dn - kb - .38)], .4, fine * .8)


# ---- neck, shoulders, arms ------------------------------------------------
def girdle(C, lift=(0, 0), fwd=(0, 0), arms=((6, 0), (6, 0))):
    """Joint positions. lift / fwd: shoulder up and forward (page left, page right). arms: (out, forward) degrees."""
    k = 1 if C['name'] == 'Man' else .86; J = []
    for s, l, f, (o, a) in zip((-1, 1), lift, fwd, arms):
        l = l + max(0, o - 35) / 145 * 1.3                             # collarbone rises once the arm passes about 35 degrees
        sh = np.array([s * (8.3 * k - .5 * max(0, l)), -8.0 * k + 2.9 * l, -1.2 + 2.6 * f]); o, a = math.radians(o), math.radians(a)
        d = np.array([s * math.sin(o), -math.cos(o) * math.cos(a), math.cos(o) * math.sin(a)]); J.append((sh, sh + d * C['upper'], d))
    return k, J


def torso(C, G, skull=(0, 3.6, -1.0), cloth=0):
    k, J = G; man = C['name'] == 'Man'; nr = (2.65 if man else 1.95)
    def F(p):
        f = ell(p, (0, -14.5 * k, -.8), (8.2 * k, 10.5 * k, 4.9 * k)); f = join(f, ell(p, (0, -24 * k, -.6), (7.4 * k, 9, 4.6 * k)), 2)
        for s, (sh, el, _) in zip((-1, 1), J):
            f = join(f, cap(p, (s * 1.2, -2.6, -2.4), sh + (-s * .9, 1.7 * k, -.2), 1.9 * k, 1.75 * k), 1.6)                # neck-to-shoulder muscle
            f = join(f, cap(p, (s * 1.0, -6.0 * k, 2.2), sh + (-s * .8, .6, .8), 1.4 * k, 1.8 * k), 1.8)                # collarbone and upper chest
        return join(f, cap(p, (0, -6.5, -1.9), skull, nr + .45, nr), 1.0) - cloth
    return F


def upper_arm(C, G, i, cloth=0):
    k, J = G; sh, el, d = J[i]
    def F(p):
        f = cap(p, sh, el, 2.9 * k, 2.35 * k); f = join(f, cap(p, sh + (0, .3, 0), sh + d * 6.2 * k + (np.sign(sh[0]) * .5, 0, 0), 3.75 * k, 1.9 * k), 1.0)      # cap of the shoulder
        return f - cloth
    return F


def forearm(C, G, i, d, cloth=0):
    k, J = G; el = J[i][1]
    def F(p):
        f = cap(p, el, el + d * C['fore'], 2.35 * k, 1.5 * k); return join(f, cap(p, el + d * 1.5, el + d * 5.5, 2.45 * k, 2.35 * k), .8) - cloth
    return F


def bust(pg, C, turn=(0, 0, 0), e=None, mouth=None, body=0, lift=(0, 0), fwd=(0, 0), arms=((6, 0), (6, 0)), tag=1, low=-17, plain=False, s=None, fore=None, half=19, high=18):
    """Head and shoulders at any angle. turn: head (yaw, pitch, roll); body: chest yaw."""
    man = C['name'] == 'Man'; e = {**REST, **(e or {})}; D = Drawing(pg, (-half, low, half, high), s, tag); G = girdle(C, lift, fwd, arms); B = rot(body); hp = np.array([0, 3.4, -1.4]); M = rot(*turn); nod = -math.sin(math.radians(turn[1])); at = B @ hp + rot(turn[0]) @ np.array([0, -.5 * abs(nod), 3.4 * nod if nod > 0 else 1.0 * nod]); T = TONE[C['name']]; c = 0 if plain else .35
    sk = tuple(B.T @ (at + M @ np.array([0, .3, .3])))
    D.add('torso', torso(C, G, sk, c), B)
    for i in (0, 1): D.add(f'arm{i}', upper_arm(C, G, i, c), B)
    if fore:                                                          # forearms: direction (out, forward) in degrees
        for i, (o, a) in enumerate(fore):
            sg = (-1, 1)[i]; o, a = math.radians(o), math.radians(a); d = np.array([sg * math.sin(o), -math.cos(o) * math.cos(a), math.cos(o) * math.sin(a)]); D.add(f'fore{i}', forearm(C, G, i, d, c), B); G[1][i] += (d,)
    head = solid_head(man, round(jaw_of(e, mouth))); D.add('head', head, M, hp, at)
    m = D.cover(); tm, p = D.own('torso'); neck = (np.hypot(p[..., 0], (p[..., 2] + 1.7) * .92) < (4.3 if man else 3.7)) & (p[..., 1] > -9) if not plain else tm
    wear = tm & ~neck if not plain else tm & False; open_ = wear & (np.abs(p[..., 0]) < 2.6 + .05 * -p[..., 1]) & (p[..., 2] > 0)
    D.tone(tm & ~wear, T['skin']); D.tone(wear & ~open_, T['top'])
    for i in (0, 1):
        for n in ('arm', 'fore') if fore else ('arm',): D.tone(D.own(f'{n}{i}')[0], T['skin'] if plain else T['top'])
    ln = min(3.4, max(1.3, .62 * math.sqrt(pg.K)))
    if not plain: rim = lambda a, w: np.clip(1.15 - np.abs(cv2.GaussianBlur(D.up(a), (0, 0), w * 1.6) - .5) * 4.2, 0, 1) * (cv2.erode(D.mask(tm), np.ones((7, 7))) > 127); pg.ink = np.maximum(pg.ink, np.maximum(rim(neck & tm, ln), rim(open_, ln)) * .68).astype(np.float32)
    ink_head(D, C, e, mouth, plain=plain); D.edges(); return D, G, B
