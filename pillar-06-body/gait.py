"""Step 0.7: a run that is worked out step by step instead of repeated.

Every footstep has its own length, timing, height and arm swing. Between steps the body follows a thrown path
(gravity decides how high it flies for the time it is in the air); on the ground the planted foot does not move and the legs are solved from it.
Style changes over time, so a run can speed up, tire or panic inside one shot.
"""
from body import *
from scipy.interpolate import CubicSpline, PchipInterpolator
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'pillar-04-rig'))
from rig import LIMITS

G = 9.81 * 96 / 1.8                                                  # the man is 96 units and about 1.8 m
# speed: units a second.  cad: steps a second.  duty: share of a step with a foot down.  drive, fold: how far the thigh lifts and the knee closes.
# lean, look: body and head pitch.  arm: swing.  elbow: bend.  twist: shoulders against hips.  land: toes up (+) or down at touchdown.  vary: how uneven
STYLES = {
    'jog': dict(speed=165, cad=2.75, duty=.66, drive=36, fold=84, lean=6, look=0, arm=27, mid=-10, elbow=88, twist=8, land=7, vary=.8, sway=1.0),
    'urgent': dict(speed=250, cad=3.2, duty=.54, drive=52, fold=104, lean=11, look=2, arm=42, mid=-6, elbow=92, twist=11, land=2, vary=1.0, sway=.8),
    'sprint': dict(speed=335, cad=3.95, duty=.50, drive=68, fold=118, lean=13, look=1, arm=54, mid=-2, elbow=94, twist=12, land=-5, vary=.7, sway=.5),
    'tired': dict(speed=112, cad=2.45, duty=.80, drive=26, fold=62, lean=15, look=-12, arm=16, mid=-2, elbow=72, twist=10, land=5, vary=1.7, sway=2.4),
    'panic': dict(speed=290, cad=3.75, duty=.52, drive=56, fold=98, lean=4, look=6, arm=50, mid=10, elbow=74, twist=17, land=0, vary=2.0, sway=2.0)}
# habits: what makes one person's run theirs
HABIT = {'Man': dict(cad=.97, arm=1.0, elbow=0, twist=1.0, drive=1.0, wide=1.5, cross=1.6, left=.965), 'Woman': dict(cad=1.06, arm=.84, elbow=12, twist=1.25, drive=.95, wide=.4, cross=3.4, left=1.03)}
KEYS = ('speed', 'cad', 'duty', 'drive', 'fold', 'lean', 'look', 'arm', 'mid', 'elbow', 'twist', 'land', 'vary', 'sway')


class Run:
    """style: a name, or [(second, name or dict), ...] to change on the way."""
    def __init__(self, C, style='jog', seconds=3.0, seed=1, x0=0.0, first='R'):
        self.C = C; self.k = C['H'] / 96; self.H = HABIT[C['name']]; self.g = np.random.default_rng([seed, len(C['name'])]); st = [(0, style)] if isinstance(style, str) else style
        self.st = [(t, STYLES[s] if isinstance(s, str) else {**STYLES['jog'], **s}) for t, s in st]; A, n = C['ankle'], C['foot'] - 5; self.leg = C['thigh'] + C['shin']; self.heel, self.ball = V3(-2.4, -A, 0), V3(n, -A, 0)
        t, x, side, S = -1.2, 0.0, first, []; walk = 0
        while t < seconds + 1.4:
            y = self.style(t); v = y['vary']; r = lambda a: a * v * float(np.clip(self.g.normal(), -1.7, 1.7)); walk = .5 * walk + r(.035)      # some of the unevenness carries over to the next step
            own = self.H['left'] if side == 'L' else 2 - self.H['left']; T = own * (1 + walk) / (y['cad'] * self.H['cad']); tc = min(.93 * T, T * y['duty'] * (1 + r(.045)), 38.5 / y['speed'])      # a foot can only trail so far
            S.append(dict(t=t, T=T, tc=tc, side=side, x=x, v=y['speed'] * self.k, y=y, fold=y['fold'] * (1 + r(.07)), drive=y['drive'] * self.H['drive'] * (1 + r(.10)), arm=y['arm'] * self.H['arm'] * (1 + r(.13)), arm2=y['arm'] * self.H['arm'] * (1 + r(.13)), elbow=y['elbow'] + self.H['elbow'] + r(5), elbow2=y['elbow'] + self.H['elbow'] + r(5), lean=y['lean'] + r(1.6), look=y['look'] + r(1.8), hy=r(3), twist=y['twist'] * self.H['twist'] * (1 + r(.14)), land=y['land'] + r(2.5), z=r(.7), off=-(40 + r(3)), ahead=1 + r(.06)))
            t += T; x += y['speed'] * self.k * T; side = 'L' if side == 'R' else 'R'
        self.S = S; ts = np.array([s['t'] for s in S]); self.ts = ts
        self.X = PchipInterpolator(ts, [s['x'] for s in S]); base = float(self.X(0)) - x0
        self.X = PchipInterpolator(ts, [s['x'] - base for s in S])
        for s in S:                                                  # where the foot lands, and how high the hips are then
            tr = float(self.X(s['t'] + s['tc']) - self.X(s['t'])); s['ahead'] = min(12.6 * self.k, tr * .32) * s['ahead']; s['z'] += (1 if s['side'] == 'R' else -1) * 1.9
            a = math.radians(s['land']); piv = self.heel if a > 0 else self.ball; an = V3(s['ahead'], 0, 0) - self.turn(piv, a) + self.turn(V3(0, 0, 0), a); an = V3(s['ahead'], -self.turn(piv, a)[1], 0)
            s['px'] = float(self.X(s['t'])) + s['ahead'] + self.turn(piv, a)[0]                   # world x of the pivot
            s['ph'] = s['px'] if a > 0 else s['px'] - (self.ball - self.heel)[0]; s['pb'] = s['ph'] + (self.ball - self.heel)[0]
            s['y0'] = min(C['hip_c'] + C['bob'] - .4, an[1] + math.sqrt((.982 * self.leg) ** 2 - s['ahead'] ** 2 - 2.6 ** 2))
        for s, q in zip(S, S[1:]):                                   # thrown path between push-off and landing
            s['y1'] = min(s['y0'], q['y0']) + .5; f = s['T'] - s['tc']; s['f'] = f; s['up'] = (q['y0'] - s['y1']) / f + G * f / 2; q['dn'] = s['up'] - G * f
        S[0]['dn'] = -20; S[-1].update(y1=S[-1]['y0'], f=.1, up=20)
        self.first = 1; self._keys()

    def style(self, t):
        T = [a for a, _ in self.st]; return {k: float(np.interp(t, T, [s[k] for _, s in self.st])) for k in KEYS}

    @staticmethod
    def turn(p, a): return V3(p[0] * math.cos(a) - p[1] * math.sin(a), p[0] * math.sin(a) + p[1] * math.cos(a), p[2])

    def _keys(self):
        """Arms, twist, tilt and lean pass through one extreme per step, each with its own size."""
        S = self.S; lag = .02; tk = [s['t'] - lag for s in S]; mid = [s['t'] + s['tc'] / 2 for s in S]; self.arm, self.elb = {}, {}
        for q in 'RL':
            self.arm[q] = PchipInterpolator(tk, [s['y']['mid'] + (-s['arm'] if s['side'] == q else s['arm2'] * .92) for s in S]); self.elb[q] = PchipInterpolator([t + .03 for t in tk], [s['elbow'] - 9 if s['side'] == q else s['elbow2'] + 16 for s in S])
        sg = [1 if s['side'] == 'R' else -1 for s in S]; self.tw = PchipInterpolator(tk, [g * s['twist'] for g, s in zip(sg, S)]); self.tw2 = PchipInterpolator([t + .025 for t in tk], [g * s['twist'] for g, s in zip(sg, S)])
        self.roll = PchipInterpolator(mid, [g * (3.4 + s['y']['sway']) for g, s in zip(sg, S)]); self.side = PchipInterpolator(mid, [g * s['y']['sway'] for g, s in zip(sg, S)])
        a = sorted([(m, s['lean'] + 2.2) for m, s in zip(mid, S)] + [(s['t'] - .01, s['lean'] - .8) for s in S]); self.lean = PchipInterpolator(*zip(*a))
        self.look = PchipInterpolator([m + .05 for m in mid], [s['look'] - 1.2 for s in S]); self.hyaw = CubicSpline(mid[::2], [s['hy'] for s in S[::2]])

    def height(self, t):
        i = max(0, int(np.searchsorted(self.ts, t, 'right')) - 1); s = self.S[i]; u = t - s['t']
        if u <= s['tc']:
            c = s['tc']; w = u / c; return s['y0'] * (2 * w ** 3 - 3 * w * w + 1) + s['dn'] * c * (w ** 3 - 2 * w * w + w) + s['y1'] * (3 * w * w - 2 * w ** 3) + s['up'] * c * (w ** 3 - w * w)
        u -= s['tc']; return s['y1'] + s['up'] * u - G * u * u / 2

    def hip(self, t, q):
        """Hip joint, with the pelvis turned and tilted."""
        g = SIDES[q]; w = self.C['hip_w'] * .25; c = V3(float(self.X(t)), self.height(t), -float(self.side(t))); y, r = math.radians(float(self.tw(t))), math.radians(float(self.roll(t))); return c + V3(g * w * math.sin(y), g * w * math.sin(r), g * w * math.cos(y))

    def stance(self, s, t):
        """The planted leg: heel pivot, flat, then ball pivot. The heel comes up when the ankle or the leg runs out."""
        u = (t - s['t']) / s['tc']; h = self.hip(t, s['side']); land = s['land']
        def leg(a, heel):
            r = math.radians(a); p = V3(s['ph'] if heel else s['pb'], 0, s['z']); an = p - self.turn(self.heel if heel else self.ball, r); kn, over = self.bend(h, an); sh = math.degrees(math.atan2(an[0] - kn[0], kn[1] - an[1])); return dict(hip=h, knee=kn, ankle=an, ang=a, over=over, flex=a - sh)
        if land > 0 and u < .2: return leg(land * (1 - u / .2), True)
        a = land * max(0, 1 - u / .25) if land < 0 else 0; w = max(0, (u - .46) / .54); a = min(a, s['off'] * w ** 1.5)
        while a > -70:
            l = leg(a, False)
            if l['over'] <= 0 and l['flex'] <= LIMITS['foot'][0][1] - .5: break
            a -= .5
        return l

    def bend(self, h, an):
        """Knee between hip and ankle, folding forward."""
        d = an - h; f = V3(1, 0, 0); L = np.linalg.norm(d); l1, l2 = self.C['thigh'], self.C['shin']; over = L - (l1 + l2); L = min(L, l1 + l2 - 1e-3); d = d / np.linalg.norm(d); a = math.acos(np.clip((l1 * l1 + L * L - l2 * l2) / (2 * l1 * L), -1, 1)); n = unit(f - d * (f @ d)); return h + d * l1 * math.cos(a) + n * l1 * math.sin(a), over

    def angles(self, l):
        t = math.degrees(math.atan2(l['knee'][0] - l['hip'][0], l['hip'][1] - l['knee'][1])); s = math.degrees(math.atan2(l['ankle'][0] - l['knee'][0], l['knee'][1] - l['ankle'][1])); return np.array([t, t - s, l['ang'] - s])

    def swing(self, s, q, t):
        """The free leg, from push-off of step s to landing of step q (same foot): fold behind, drive through, open and reach."""
        key = id(s)
        if key not in self.__dict__.setdefault('sw', {}):
            a, b = s['t'] + s['tc'], q['t']; e = .004; A, A0 = self.angles(self.stance(s, a - 1e-6)), self.angles(self.stance(s, a - e)); B, B1 = self.angles(self.stance(q, b)), self.angles(self.stance(q, b + e)); D = b - a; va, vb = (A - A0) / e, (B1 - B) / e
            T = np.array([0, .30, .52, .74, 1.0]); dr, fo = q['drive'], q['fold']; P = np.array([A, [A[0] + .30 * (dr - A[0]) - 3, fo, -20], [A[0] + .72 * (dr - A[0]), fo * .98, -4], [dr, fo * .60, 4], B])
            va = np.clip(va * D, [-60, -60, -120], [60, 160, 60]); vb = np.clip(vb * D, [-90, -60, -60], [20, 60, 60]); self.sw[key] = CubicSpline(T, P, bc_type=((1, va), (1, vb))); z = (s['z'], q['z']); self.sw[key].z = z
        c = self.sw[key]; w = (t - s['t'] - s['tc']) / (q['t'] - s['t'] - s['tc']); th, kb, ft = c(w); kb = float(np.clip(kb, 3, 130)); ft = float(np.clip(ft, -49, 19.5)); h = self.hip(t, s['side']); f = lambda d: V3(math.sin(math.radians(d)), -math.cos(math.radians(d)), 0)
        kn = h + f(th) * self.C['thigh']; an = kn + f(th - kb) * self.C['shin']; ez = c.z[0] + (c.z[1] - c.z[0]) * w; kn[2] = h[2] + (ez - h[2]) * .45; an[2] = ez
        l = dict(hip=h, knee=kn, ankle=an, ang=th - kb + ft, over=0, flex=ft); low = min(p[1] for p in sole(self.C, l)); clear = 1.1 * min(1, w / .12, (1 - w) / .12)
        if low < clear:                                              # a lazy foot still has to pass over the ground
            an = an + V3(0, clear - low, 0); kn, over = self.bend(h, an); l.update(knee=kn, ankle=an, over=over); sh = self.angles(l); l['ang'] -= max(0, sh[2] - 19.5)
        return l

    def at(self, t):
        """The whole body at one moment, at its place in the world. Also which foot is planted, and where."""
        C, S, k = self.C, self.S, self.k; kk = 1 if C['name'] == 'Man' else .86; x, y = float(self.X(t)), self.height(t); L, down = {}, {}
        for q in 'RL':
            P = [s for s in S if s['side'] == q]; i = max(j for j, s in enumerate(P) if s['t'] <= t); s = P[i]
            if t <= s['t'] + s['tc']: L[q] = self.stance(s, t); down[q] = (s['ph'], s['pb'])
            else: L[q] = self.swing(s, P[i + 1], t)
        le, tw = float(self.lean(t)), float(self.tw2(t)); hip = V3(x, y, -float(self.side(t))); r = float(self.roll(t)); a = math.radians(le); nk = hip + V3(C['neck'] * math.sin(a), C['neck'] * math.cos(a), float(self.side(t)) * .5)
        che = frame(-tw * 1.15, -le, -r * .55); up = C['H'] - C['head'] - (C['hip_c'] + C['bob'] + C['neck']); body = lambda v: V3(v[2], v[1], -v[0]); A = {}
        for q in 'RL':
            g = SIDES[q]; sh = nk + body(che @ V3(-g * 8.3 * kk, up - 8.0 * kk, 0)); u, e = float(self.arm[q](t)), float(self.elb[q](t)); fwd = np.clip((u + 20) / 60, 0, 1); out = 9 + self.H['wide'] * 3 + (1 - fwd) * 5; o = math.radians(out)
            d = V3(math.sin(math.radians(u)) * math.cos(o), -math.cos(math.radians(u)) * math.cos(o), g * math.sin(o)); el = sh + d * C['upper']; i = math.radians(4 + fwd * (10 + 5 * self.H['cross'])); w = math.radians(u + e)
            A[q] = dict(sh=sh, el=el, wr=el + V3(math.sin(w) * math.cos(i), -math.cos(w) * math.cos(i), -g * math.sin(i)) * C['fore'], bend=e, swing=u)
        Q = dict(hip=hip, neck=nk, pel=(float(self.tw(t)), -le * .45, r), chest=(-tw * 1.15, -le, -r * .55), head=(float(self.hyaw(t)) * .8, float(self.look(t)), 0), legs=L, arms=A); return Q, down


def shifted(Q, dx):
    """The same pose moved along the ground, to put it at the page origin."""
    m = lambda v: v + V3(dx, 0, 0) if isinstance(v, np.ndarray) else v
    return {**Q, 'hip': m(Q['hip']), 'neck': m(Q['neck']), 'legs': {q: {n: m(v) for n, v in l.items()} for q, l in Q['legs'].items()}, 'arms': {q: {n: m(v) for n, v in l.items()} for q, l in Q['arms'].items()}}


def sole(C, l):
    a = math.radians(l['ang']); return [l['ankle'][:2] + Run.turn(V3(x, -C['ankle'], 0), a)[:2] for x in (-2.4, C['foot'] - 5, C['foot'] - 2.6)]


def check(R, seconds, fps=48):
    """Measured on the finished poses, not on the plan."""
    C = R.C; T = np.arange(0, seconds, 1 / fps); out = dict(slide=0, over=0, ankle=-99, point=99, knee=(999, -999), under=0, air=0, jump=0); last, pl = {}, None; lead = []
    for t in T:
        Q, down = R.at(t); out['air'] += not down
        for q in 'RL':
            l = Q['legs'][q]; P = sole(C, l); an = R.angles(l); out['ankle'] = max(out['ankle'], an[2]); out['point'] = min(out['point'], an[2]); out['knee'] = (min(out['knee'][0], an[1]), max(out['knee'][1], an[1])); out['over'] = max(out['over'], l['over']); out['under'] = min(out['under'], min(p[1] for p in P[:2]))
            if q in down:
                hd, bd = P[0], P[1]
                if q in last:                                        # whichever point touches the ground must stay put
                    for a, b in zip((hd, bd), last[q]):
                        if a[1] < .02 and b[1] < .02: out['slide'] = max(out['slide'], abs(a[0] - b[0]))
                last[q] = (hd, bd)
            else: last.pop(q, None)
        J = np.concatenate([np.concatenate([Q['legs'][q][n] for n in ('knee', 'ankle')] + [Q['arms'][q][n] for n in ('el', 'wr')]) for q in 'RL']) - np.tile(Q['hip'], 8)
        if pl is not None: out['jump'] = max(out['jump'], float(np.abs(J - pl).max()))
        pl = J
    out['air'] = out['air'] / len(T); s = [q for q in R.S if 0 <= q['t'] < seconds]; out['steps'] = [round(q['v'] * q['T'] / C['H'], 2) for q in s]
    return {k: (round(float(v), 3) if isinstance(v, (int, float, np.floating)) else [round(float(x), 2) for x in v]) for k, v in out.items()}
