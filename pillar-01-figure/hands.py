"""A jointed hand for the pencil characters. One model: any pose, any angle, any grip.

Units: wrist to middle fingertip = 1. x toward the thumb, y along the fingers, z out of the back of the hand.
A finger bends toward the palm (-z). Angles in degrees: knuckle, middle joint, end joint, then sideways spread.
"""
import math
import numpy as np
import cv2
from scipy.optimize import least_squares

KN = np.array([(.150, .485, 0), (.048, .510, .014), (-.058, .488, .006), (-.150, .440, -.014)])   # knuckles: an arc, middle highest
LEN = [(.225, .135, .100), (.245, .155, .105), (.225, .145, .102), (.175, .105, .092)]
RAD = [(.053, .046, .041, .033), (.054, .047, .042, .034), (.051, .045, .040, .032), (.045, .039, .035, .028)]
CMC = np.array([.095, .085, -.035]); TLEN = (.215, .155, .125); TRAD = (.082, .062, .053, .036)
LIMIT = ((-20, 95), (0, 110), (0, 75))

# thumb: per bone, (angle from the finger line toward the thumb side, angle toward the palm side)
POSES = dict(
    open=dict(f=[(2, 4, 3, 5), (0, 4, 3, 1), (2, 5, 4, -3), (4, 6, 5, -8)], t=[(48, 18), (34, 12), (26, 8)]),
    spread=dict(f=[(-4, 4, 3, 15), (-6, 3, 3, 3), (-4, 4, 3, -10), (-2, 5, 4, -24)], t=[(62, 14), (58, 8), (56, 2)]),
    relaxed=dict(f=[(18, 24, 14, 3), (26, 30, 18, 1), (32, 35, 22, -1), (36, 38, 24, -4)], t=[(38, 36), (22, 30), (12, 28)]),
    fist=dict(f=[(84, 100, 62, 0), (86, 102, 64, 0), (86, 102, 64, 0), (84, 100, 62, 0)], t=[(40, 52), (-6, 62), (-66, 22)]),
    point=dict(f=[(0, 3, 2, 1), (82, 100, 62, 0), (85, 102, 64, 0), (84, 100, 62, 0)], t=[(40, 50), (-4, 58), (-62, 20)]),
    thumb_up=dict(f=[(82, 100, 62, 0), (85, 102, 64, 0), (85, 102, 64, 0), (84, 100, 62, 0)], t=[(62, 14), (74, -4), (80, -10)]),
    offer=dict(f=[(6, 12, 8, 5), (10, 16, 10, 1), (14, 20, 12, -3), (18, 24, 14, -8)], t=[(58, 14), (50, 8), (44, 4)]),
    pinch=dict(f=[(48, 48, 22, 0), (54, 46, 24, 0), (40, 38, 22, -2), (30, 32, 20, -5)], t=[(38, 50), (18, 48), (8, 40)]),
)


def finger(i, a):
    """Joint positions of finger i (0 index .. 3 little)."""
    P = [KN[i]]; c = 0; s = math.radians(a[3])
    for L, b in zip(LEN[i], a[:3]):
        c += math.radians(b)
        P.append(P[-1] + L * np.array([math.sin(s) * math.cos(c), math.cos(s) * math.cos(c), -math.sin(c)]))
    return np.array(P)


def thumb(t):
    P = [CMC]
    for L, (ab, op) in zip(TLEN, t):
        ab, op = math.radians(ab), math.radians(op)
        P.append(P[-1] + L * np.array([math.sin(ab) * math.cos(op), math.cos(ab) * math.cos(op), -math.sin(op)]))
    return np.array(P)


def blend(A, B, k):
    m = lambda a, b: tuple(x + (y - x) * k for x, y in zip(a, b))
    return dict(f=[m(a, b) for a, b in zip(A['f'], B['f'])], t=[m(a, b) for a, b in zip(A['t'], B['t'])])


def thumb_to(pose, target, stay=.03):
    """Bend the thumb so its pad reaches a point, staying near the pose it started from."""
    x0 = np.array(pose['t'], float).ravel()
    lo, hi = [0, -10, -40, -10, -90, -15], [75, 70, 80, 85, 85, 90]
    f = lambda x: np.concatenate([(thumb(x.reshape(3, 2))[-1] - target) * 12, (x - x0) / 60 * stay * 12])
    r = least_squares(f, np.clip(x0, np.array(lo) + .1, np.array(hi) - .1), bounds=(lo, hi))
    return dict(pose, t=[tuple(v) for v in r.x.reshape(3, 2)])


for _n, _q in (('fist', (.0, .415, -.315)), ('point', (.0, .42, -.31))): POSES[_n] = thumb_to(POSES[_n], np.array(_q))
POSES['pinch'] = thumb_to(POSES['pinch'], finger(0, POSES['pinch']['f'][0])[-1] + (0, -.035, -.05))


def wrap(R, y=.40, depth=None, spread=0):
    """Close every finger round a bar of radius R lying across the palm. Each joint stops when its bone touches."""
    z = -(.075 + R) if depth is None else depth; c = np.array([y, z]); F, gaps = [], []
    for i in range(4):
        a = [0, 0, 0]
        for j in range(3):
            r = (RAD[i][j] + RAD[i][j + 1]) / 2 * .92
            def gap(v):
                b = list(a); b[j] = v; P = finger(i, (*b, 0))[:, 1:]; p, q = P[j], P[j + 1]
                u = np.clip(np.dot(c - p, q - p) / np.dot(q - p, q - p), 0, 1); return np.hypot(*(p + u * (q - p) - c)) - R - r
            v = LIMIT[j][0] if j == 0 else 0
            while v < LIMIT[j][1] and gap(v + 1) > 0: v += 1
            a[j] = v
        g = gap(a[2]); gaps.append(float(g)); F.append((*a, spread * (1.5 - i)))
    p = dict(f=F, t=[(40, 48), (10, 60), (-30, 50)])
    return thumb_to(p, np.array([.03, y + (R + .05) * .75, z - (R + .045) * .72])), gaps, c


def turn(roll=0, pitch=0):
    """roll: about the finger line (0 back of hand, 90 thumb edge toward us, 180 palm). pitch: tips toward (+) or away."""
    r, p = math.radians(roll), math.radians(pitch)
    Ry = np.array([[math.cos(r), 0, -math.sin(r)], [0, 1, 0], [math.sin(r), 0, math.cos(r)]])
    Rx = np.array([[1, 0, 0], [0, math.cos(p), -math.sin(p)], [0, math.sin(p), math.cos(p)]])
    return Rx @ Ry


def where(q, at, size, ang=0, roll=0, pitch=0, mirror=False):
    """Page position of a point given in hand space."""
    a = math.radians(ang); v = turn(roll, pitch) @ np.array(q, float)
    p = np.array(at) + (v[0] * np.array([math.cos(a), math.sin(a)]) * (-1 if mirror else 1) + v[1] * np.array([math.sin(a), -math.cos(a)])) * size
    return float(p[0]), float(p[1])


def draw(pg, at, size, pose, ang=0, roll=0, pitch=0, mirror=False, tone=.1, dark=.85, props=(), wrist=.32, bones=False):
    """at: wrist, size: hand length (world units), ang: finger direction from straight down, turning toward +x."""
    M = turn(roll, pitch); a = math.radians(ang)
    t, n = np.array([math.sin(a), -math.cos(a)]), np.array([math.cos(a), math.sin(a)]) * (-1 if mirror else 1)
    V = lambda P: np.atleast_2d(P) @ M.T
    S = lambda P: [tuple(np.array(at) + (v[0] * n + v[1] * t) * size) for v in V(P)]
    Z = lambda P: float(V(P)[:, 2].mean())
    big = size * pg.K > 95; mid = size * pg.K > 42
    lw = max(1.4, min(4.2, .30 * math.sqrt(size * pg.K))); fine = lw * .62
    hull = lambda P, R: [tuple(p) for p in cv2.convexHull(np.array([(x + r * size * math.cos(k * .3927), y + r * size * math.sin(k * .3927)) for (x, y), r in zip(S(P), R) for k in range(16)], np.float32))[:, 0]]
    line = lambda P, d=.5, w=fine: pg.line(S(P), dark * d, w, wob=.5)
    face = V(np.array([0, 0, 1]))[0][2]                              # + the back faces us, - the palm does
    T = thumb(pose['t']); F = [finger(i, f) for i, f in enumerate(pose['f'])]; jobs = []

    def palm():
        body = [hull([(.085, .02, 0), (-.085, .02, 0), *KN], [.062, .062, .058, .06, .056, .05]),
                hull([CMC, T[1], (.13, .40, -.02)], [.078, TRAD[1], .045])]
        pg.part(pg.mask(body), tone, dark=dark, shade=.05 * size if mid else 0, width=lw, hide=[(S([(0, .01, 0)])[0], .115 * size)])
        if not mid: return
        if face > .25:
            for k, f in zip(KN, pose['f']):
                line([k * (1, .97, 1) + (-.03, -.012, .05), k + (0, .022, .055), k * (1, .97, 1) + (.03, -.012, .05)], .5)
                if big: line([k * (.9, .82, 1) + (0, 0, .055), k * (.6, .5, 1) + (0, 0, .055)], .22)
        elif face < -.25:
            line([(.150, .36, -.06), (.05, .33, -.065), (.015, .20, -.07), (.035, .07, -.07)], .6)     # round the thumb pad
            line([(-.175, .335, -.055), (-.05, .37, -.06), (.06, .43, -.06)], .5)
            if big: line([(-.16, .27, -.055), (-.02, .31, -.06), (.13, .38, -.06)], .42)
    jobs.append((Z([(0, .1, 0), *KN]) - (0 if face > 0 else .02), palm))
    if wrist:
        def fore():
            pg.part(pg.mask([hull([(.07, .05, 0), (-.07, .05, 0), (.085, -wrist, 0), (-.085, -wrist, 0)], [.06] * 4)]), tone, dark=dark, width=lw,
                    shade=.05 * size if mid else 0, hide=[(S([(0, .03, 0)])[0], .165 * size), (S([(0, -wrist - .05, 0)])[0], .165 * size)])
        jobs.append((-9, fore))

    def chain(P, js, R, i):
        """Bones js of one finger drawn as a single shape; a finger folded over itself is split into several."""
        def go():
            q = S(P[js[0]:js[-1] + 2]); r = np.array(R[js[0]:js[-1] + 2]) * size; hide = []; v = np.subtract(q[1], q[0]); L2 = np.hypot(*v)
            if js[0] > 0:
                o = S(P[js[0] - 1:js[0]])[0]
                if math.dist(o, q[0]) > r[0] and L2 > r[0] and np.dot(np.subtract(q[0], o), v) > -.5 * L2 * math.dist(o, q[0]): hide = [(tuple(np.array(q[0]) - v / L2 * r[0] * .6), r[0] * .8)]
            elif i == 4 or (np.dot(v, t) > .3 * L2 and L2 > r[0]): hide = [(tuple(np.array(q[0]) - v / max(L2, 1e-9) * r[0] * .25), r[0] * 1.2)]
            pg.part(pg.mask(limbs=[(q, r)]), tone, dark=dark, shade=.028 * size if mid else 0, width=lw, hide=hide)
            if not mid: return
            for j in js:
                d = P[j + 1] - P[j]; d = d / np.linalg.norm(d)
                x = np.array([1., 0, 0]) if i < 4 else np.cross([0, 0, 1.], d) * -1 + np.array([.35, 0, -.5]); x = x - d * np.dot(x, d); x /= np.linalg.norm(x)
                up = np.cross(x, d); up = up / np.linalg.norm(up); vis = V(up)[0][2]       # out of the back of this bone
                if j == 2 and vis > .2:                             # nail
                    e, w = P[3], R[3] * .72; b = e + up * R[3] * .85
                    N = [b - d * .062 - x * w, b - d * .02 - x * w * 1.05, b + d * .012 - x * w * .6, b + d * .02, b + d * .012 + x * w * .6, b - d * .02 + x * w * 1.05, b - d * .062 + x * w, b - d * .074]
                    pg.shape(S(N), 0, dark=dark * .6, width=fine)
                if j > 0 and abs(vis) > .3:                         # joint creases
                    side = up if vis > 0 else -up; b = P[j] + side * R[j] * .8
                    for o in ((-.013, .013) if big and vis > 0 else (0,)): line([b + d * o - x * R[j] * .6, b + d * (o + (.007 if vis > 0 else -.007)), b + d * o + x * R[j] * .6], .5)
        return go
    def split(P, js, R):
        out = [[js[0]]]; q = S(P)
        for j in js[1:]:
            u, v = np.subtract(q[j], q[j - 1]), np.subtract(q[j + 1], q[j]); lu, lv = np.hypot(*u), np.hypot(*v)
            if min(lu, lv) > R[j] * size * .9 and np.dot(u, v) > .1 * lu * lv: out[-1].append(j)
            else: out.append([j])
        return out
    for i, P in enumerate(F):
        for js in ([[0], [1], [2]] if props else split(P, [0, 1, 2], RAD[i])): jobs.append((Z(P[js[0]:js[-1] + 2]) + .004 * js[0], chain(P, js, RAD[i], i)))
    for js in split(T, [1, 2], TRAD): jobs.append((Z(T[js[0]:js[-1] + 2]) + .03, chain(T, js, TRAD, 4)))
    if face < 0 or T[1][2] < -.12: jobs.append((Z(T[:2]) + (.012 if face < 0 else 0), lambda: line([T[1] + (-.05, .02, -.03), T[1] * .55 + CMC * .45 + (-.075, .0, -.05)], .5) if mid and face < -.25 else None))
    for c, fn in props: jobs.append((Z(c), lambda fn=fn: fn(S, size)))
    for _, fn in sorted(jobs, key=lambda q: q[0]): fn()
    if bones:
        for P in F + [T]:
            pg.trace(pg.px(S(P)), .9, 2)
            for q in S(P): pg.shape([(q[0] + .02 * size * math.cos(k), q[1] + .02 * size * math.sin(k)) for k in np.arange(0, 6.28, .8)], 0, dark=.9, width=2)


# ---- things to hold, in hand space --------------------------------------
def bar(pg, c, prof, tone=0, dark=.8, extra=None):
    """A round object lying across the palm. prof: (x along the bar, radius) pairs."""
    def fn(S, size):
        A = [S([(x, *c)])[0] for x, _ in prof]; d = np.subtract(A[-1], A[0]); d = d / max(1e-9, np.hypot(*d)); m = np.array([-d[1], d[0]])
        pg.shape([tuple(np.array(a) + m * r * size) for a, (_, r) in zip(A, prof)] + [tuple(np.array(a) - m * r * size) for a, (_, r) in list(zip(A, prof))[::-1]], tone, curve=False, dark=dark, shade=.05 * size)
        if extra: extra(A, m, size)
    return (np.array([0, *c]), fn)


def slab(pg, c, w, h, tilt=0, tone=0, dark=.8, inset=.02, extra=None):
    """A flat object: c centre, half sizes w (across the palm, x) and h (along the fingers, y)."""
    c = np.array(c); a = math.radians(tilt); u, v = np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0])
    def fn(S, size):
        q = lambda k: S([c + u * x * (w - k) + v * y * (h - k) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        pg.shape(q(0), tone, curve=False, dark=dark)
        if inset: P = q(inset); pg.line(P + P[:1], dark * .6, curve=False, wob=.5)
        if extra: extra(S, size)
    return (c, fn)
