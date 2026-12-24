"""Pillar 08: one world, sampled at any time. Nothing here knows about a particular story.

Metres and seconds. x east, y up, z north. Yaw is clockwise from north: 0 faces north, 90 faces east.
A thing's local axes are right, up, forward. All views, checks and later drawings read the same three files:
world.json (places and things), blocking.json (who does what, when), shots.json (cameras).
"""
import copy, hashlib, json, math
from pathlib import Path
import numpy as np
from scipy.interpolate import PchipInterpolator

from runner import Stride, brake

V = lambda *a: np.array(a, float)
STEP = dict(run=(1.55, .30, .54), walk=(.62, .29, .44))      # step length, body travel before and after the planted foot


def axes(yaw):
    a = math.radians(yaw); s, c = math.sin(a), math.cos(a); return V(c, 0, -s), V(0, 1, 0), V(s, 0, c)

def place(at, yaw, p):
    r, u, f = axes(yaw); return V(*at) + r * p[0] + u * p[1] + f * p[2]

def curve(keys, t):
    return float(np.interp(t, [k[0] for k in keys], [k[1] for k in keys]))

def smooth(keys, t):
    for a, b in zip(keys, keys[1:]):
        if a[0] <= t <= b[0]:
            u = (t - a[0]) / max(1e-9, b[0] - a[0]); u = u * u * (3 - 2 * u); return a[1] + (b[1] - a[1]) * u
    return keys[0][1] if t < keys[0][0] else keys[-1][1]

def norm(v): return v / max(1e-9, np.linalg.norm(v))


class Actor:
    def __init__(self, scene, id, d):
        self.scene, self.id, self.d, self.h = scene, id, d, d['height']
        p = d['path']; T = np.array([k[0] for k in p], float); X = np.array([k[1] for k in p], float)
        self.on = d.get('on', [T[0], 1e9]); self.t0 = T[0]
        self.T = np.arange(T[0] - 2, max(T[-1], scene.end) + 2, 1 / 120)
        if len(T) == 1: self.P = np.repeat(X, len(self.T), 0)
        else:
            f = PchipInterpolator(T, X); q = np.clip(self.T, T[0], T[-1]); self.P = f(q)
            if d.get('enter') == 'moving': self.P += np.minimum(0, self.T - T[0])[:, None] * f.derivative()(T[0])
        self.S = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(self.P, axis=0), axis=1))])
        self.steps = {'L': [], 'R': []}; self.stride = None; self._feet()

    def pos(self, t): return np.array([np.interp(t, self.T, self.P[:, i]) for i in (0, 1)])
    def yaw(self, t): return smooth(self.d['yaw'], t)
    def speed(self, t): return float((np.interp(t + .02, self.T, self.S) - np.interp(t - .02, self.T, self.S)) / .04)
    def heading(self, t):
        v = self.pos(t + .03) - self.pos(t - .03); return math.degrees(math.atan2(v[0], v[1]))
    def floor(self, t): x, z = self.pos(t); return self.scene.floor(x, z)
    def base(self, t): x, z = self.pos(t); return V(x, self.floor(t) or 0, z)

    def home(self, t, side):
        r, _, f = axes(self.yaw(t)); return self.base(t) + r * (.10 if side == 'R' else -.10), self.yaw(t)

    def _feet(self):
        """Footprints first: every foot has a landing time, a lifting time and one fixed place on the ground."""
        at = lambda s: float(np.interp(s, self.S, self.T))
        def reach(t, P, lim):                                           # last moment the body is still over a planted foot
            i = np.searchsorted(self.T, t); d = np.linalg.norm(self.P[i:] - np.array([P[0], P[2]]), axis=1); k = np.argmax(d > lim); return self.T[i + k] if d.max(initial=0) > lim else 1e9
        for sd in 'LR': self.steps[sd] = [[-1e9, None, *self.home(self.t0, sd)]]
        for g in self.d.get('gait', []):
            t0, t1, kind = g[:3]; L, a, b = STEP[kind]; run = kind == 'run'
            if run and self.d.get('enter') == 'moving' and t0 <= self.t0: self._run(t0, t1, g[3] if len(g) > 3 else None); continue
            s0, s1 = np.interp([t0, t1], self.T, self.S)
            if self.d.get('enter') == 'moving' and t0 <= self.t0: s0 -= L * 2
            n = max(1, round((s1 - s0) / L) if run else math.ceil((s1 - s0) / L - .1)); L = (s1 - s0) / n; a, b = min(a, L * .48), min(b, L * .75)
            sd = 'R'; free = None
            for k in range(1, n + 1):
                s = s0 + L * k; land, lift = at(s - a) if k < n else at(s - min(a, .1)), at(s + b)
                tm = at(s); P = V(self.pos(tm)[0], 0, self.pos(tm)[1]); y = self.heading(tm) if self.speed(tm) > .15 else self.yaw(tm)
                P[1] = self.scene.floor(P[0], P[2]) or 0
                P += axes(y)[0] * ((.05 if run else .09) * (1 if sd == 'R' else -1))
                q = self.steps[sd]
                rolling = self.d.get('enter') == 'moving' and t0 <= self.t0
                if q[-1][1] is None: q[-1][1] = land - .25 if rolling else max(t0, min(land - (.25 if run else .30), reach(t0, q[-1][2], .40)))
                if k < n: lift = min(lift, reach(tm, P, b + .07))
                o = self.steps['L' if sd == 'R' else 'R'][-1]
                if not run and o[1] is not None and o[1] < land + .02: o[1] = land + .02          # walking: one foot is always down
                q.append([land, lift if k < n else None, P, y]); last, sd = sd, ('L' if sd == 'R' else 'R')
            te = self.steps[last][-1][0] + .06                                  # close up: trailing foot, then the other if it is off its mark
            for side in (sd, last):
                P, y = self.home(te + .34, side); q = self.steps[side][-1]
                if np.linalg.norm(P - q[2]) > .10 or abs(y - q[3]) > 20: q[1] = min(te, q[1] or te); self.steps[side].append([te + .32, None, P, y]); te += .34

    def _run(self, t0, t1, mark):
        """The approved run while the way is straight and steady, then braking steps onto the final mark."""
        R = self.stride = Stride(self, t0 - .5, t1, mark); at = R.t
        def lay(s, sd):
            t = at(s); y = self.heading(t) if self.speed(t) > .15 else self.yaw(t); x, z = self.pos(t); return V(x, self.scene.floor(x, z) or 0, z) + axes(y)[0] * (R.c.W['wide'] * R.k if s < end - 1.2 else .05 + .05 * (s - end + 1.2) / 1.2) * (1 if sd == 'R' else -1), y
        end = float(np.interp(t1, self.T, self.S)); self.steps = {'L': [], 'R': []}
        for k in range(0, R.n + 1): land, lift, s = R.print(k); self.steps[R.side(k)].append([land, lift, *lay(s, R.side(k))])
        s = R.print(R.n)[2]; k = R.n; W = brake(end - s); self.brakes = [round(float(w), 2) for w in W]
        for i, w in enumerate(W):
            k += 1; s += w; sd = R.side(k); final = i == len(W) - 1; land = at(s - (min(.36, w * .42) if not final else .10)); lift = at(s + w * .5)
            P, y = lay(s, sd) if not final else self.home(t1, sd); self.steps[sd].append([land, None if final else lift, P, y])
        for sd in 'LR':                                                 # a foot needs time to swing, and leaves when the leg runs out
            q = self.steps[sd]
            for a, b in zip(q, q[1:]):
                if a[0] >= R.end - 1e-6: a[1] = min(a[1], b[0] - .24)
        o = 'L' if sd == 'R' else 'R'
        last = R.side(k); o = 'L' if last == 'R' else 'R'; P, y = self.home(t1, o); q = self.steps[o][-1]; te = self.steps[last][-1][0] + .06
        q[1] = te; self.steps[o].append([te + .34, None, P, y])

    def foot(self, t, side):
        """Sole centre, yaw, and whether it is planted."""
        q = self.steps[side]
        for i, (land, lift, P, y) in enumerate(q):
            if land <= t and (lift is None or t <= lift): return P, y, True
            if lift is not None and t > lift and i + 1 < len(q) and t < q[i + 1][0]:
                l2, _, P2, y2 = q[i + 1]; u = (t - lift) / max(1e-6, l2 - lift); e = u * u * (3 - 2 * u)
                d = np.linalg.norm(P2 - P); return P + (P2 - P) * e + V(0, min(.34, .05 + d * .11) * math.sin(math.pi * u), 0), y + (y2 - y) * e, False
        return q[-1][2], q[-1][3], True

    def kind(self, t):
        for a, b, k, *_ in self.d.get('gait', []):
            if a <= t <= b: return k
        return 'stand'

    def sit(self, t): s = self.d.get('sit'); return smooth(s['keys'], t) if s else 0.0

    def look(self, t):
        """Head yaw and pitch towards whatever the person is looking at, turned over 0.45 s and kept within what a neck can do."""
        g = self.d.get('gaze') or []; y0 = self.yaw(t); b = self.base(t); s = self.sit(t); eye = b + V(0, self.h * .925, 0)
        if s > 0: q = self.scene.anchor(self.d['sit']['on'], t)[0]; eye = eye + (V(q[0], q[1] + self.h * .45, q[2]) - eye) * s
        def to(n):
            if n in self.scene.actors: o = self.scene.actors[n]; P = o.base(t) + V(0, o.h * (.925 - .2 * o.sit(t)), 0)
            else: P = self.scene.anchor(n, t)[0]
            d = P - eye; y = (math.degrees(math.atan2(d[0], d[2])) - y0 + 180) % 360 - 180; return max(-75, min(75, y)), max(-35, min(25, math.degrees(math.atan2(d[1], math.hypot(d[0], d[2])))))
        i = max([k for k, x in enumerate(g) if x[0] <= t], default=None)
        if i is None: y = p = 0
        else:
            y, p = to(g[i][1]); u = min(1, (t - g[i][0]) / .45)
            if u < 1: a, c = to(g[i - 1][1]) if i else (0, 0); u = u * u * (3 - 2 * u); y, p = a + (y - a) * u, c + (p - c) * u
        return y0 + y, p - smooth(self.d['nod'], t) if self.d.get('nod') else p

    def body(self, t):
        """Joints for the grey figure. Bone lengths are fixed fractions of height; 'short' reports any reach the bones cannot make."""
        H = self.h; r, u, f = axes(self.yaw(t)); b = self.base(t); k = self.kind(t); v = self.speed(t); st = self.sit(t)
        low = dict(run=.035, walk=.02, stand=.006)[k] * min(1, v / 1.0 if k != 'stand' else 1)
        lean = min(.20, v * .035) - .22 * max(0, min(1, (self.speed(t - .15) - self.speed(t + .15)) / 1.6)) + .45 * math.sin(math.pi * st) + (smooth(self.d['lean'], t) if self.d.get('lean') else 0)
        G = self.stride if self.stride and t <= self.stride.end + .45 else None; gp = G.pose(t) if G else None; w = G.weight(t) if G else 0
        br = self.d.get('breath'); puff = smooth(br['amp'], t) * math.sin(2 * math.pi * br['rate'] * t) if br else 0
        hip = b + u * H * (.53 - low); short = {}
        if G: hip = hip + (b + u * gp['hip'][1] + r * gp['hip'][2] - hip) * w; d = gp['neck'] - gp['hip']; lean = lean + (d[0] / d[1] - lean) * w
        if st > 0:
            o = self.d['sit']['on']; seat = self.scene.anchor(o, t)[0]; d = seat + u * .10 - hip; up = u * np.dot(d, u); hip = hip + (d - up) * st ** .8 + up * st ** 1.3          # hips go back before they go down
        spine = norm(u + f * lean); neck = hip + spine * H * .30; ly, lp = self.look(t); hr, _, hf = axes(ly); a = math.radians(lp); hu = u * math.cos(a) - hf * math.sin(a); hf = hf * math.cos(a) + u * math.sin(a); neck = neck + u * puff * .5
        head = neck + norm(norm(u + f * lean * .5) + f * .5 * max(0, -math.sin(a))) * H * .095
        W = [i * .05 for i in range(-5, 6)]; va = sum(self.speed(t + d) for d in W) / 11; ra = sum(self.kind(t + d) == 'run' for d in W) / 11          # arms follow the speed around this moment, so they settle
        J = dict(hip=hip, neck=neck, head=head, spine=spine, yaw=self.yaw(t), r=r, f=f, hr=hr, hu=hu, hf=hf)
        for sd, sg in (('L', -1), ('R', 1)):
            h = hip + r * sg * H * .05
            if G: q = gp[sd]['hip'] - gp['hip']; h = h + (hip + f * q[0] + u * q[1] + r * q[2] - h) * w
            sole, fy, planted = self.foot(t, sd); ff = axes(fy)[2]
            ank = sole + V(0, H * .039, 0) - ff * .05; ball = sole + ff * .07; L1, L2 = H * .245, H * .246
            pitch = 0.0
            while np.linalg.norm(ank - h) > (L1 + L2) * .995 and pitch < 65:       # heel lifts and the foot rolls over the ball
                pitch += 2.5; a = math.radians(pitch); c = V(0, H * .039, 0) - ff * .12
                ank = ball + V(0, 1, 0) * (c[1] * math.cos(a) + .12 * math.sin(a)) - ff * (.12 * math.cos(a) - c[1] * math.sin(a))
            short['foot' + sd] = max(0, np.linalg.norm(ank - h) - (L1 + L2)) if planted else 0
            if not planted: d = ank - h; pull = d * min(1, (L1 + L2) * .99 / np.linalg.norm(d)) - d; ank = ank + pull; ball = ball + pull       # a swinging foot trails within reach
            e = G.hold(t, sd) if G else 0                                    # the running leg, handed over to the braking leg while it swings
            if e > 0: ank = ank + (b + f * gp[sd]['ankle'][0] + u * gp[sd]['ankle'][1] + r * gp[sd]['ankle'][2] - ank) * e; short['foot' + sd] = max(0, np.linalg.norm(ank - h) - (L1 + L2)) if planted else 0
            knee, ank2 = bend(h, ank, L1, L2, f + V(0, .05, 0)); J['hip' + sd], J['knee' + sd], J['ank' + sd] = h, knee, ank2
            J['toe' + sd] = ball + ff * .06 + (V(0, .02, 0)); J['heel' + sd] = ank2 - ff * .06 - V(0, H * .03, 0) * (1 if planted else .6); J['planted' + sd] = planted; J['sole' + sd] = sole; J['ball' + sd] = ball
            if e > 0:
                for n in ('toe', 'heel', 'ball'): q = b + f * gp[sd][n][0] + u * (gp[sd][n][1] + (.02 if n != 'ball' else 0)) + r * gp[sd][n][2]; J[n + sd] = J[n + sd] + (q - J[n + sd]) * e
            sh = neck - spine * H * .02 + r * sg * H * .115 + u * puff; A1, A2 = H * .172, H * .185
            other = self.foot(t, 'R' if sd == 'L' else 'L')[0]; sw = float(np.dot(other - b, f)) / max(.3, H * .3); sw = max(-1, min(1, sw))
            pole = -f * .8 - u * .5 + r * sg * .35
            hand = sh - u * (A1 + A2) * .93 + f * (.05 + .22 * sw * min(1, va)) + r * sg * .05
            if ra > 0: c = max(0, min(1, (va - .5) / 2)); c = c * c * (3 - 2 * c) * ra; hand = hand + (sh + f * (.24 + .24 * sw) - u * (.20 - .12 * sw) + r * sg * -.03 - hand) * c       # arms come down as he slows, never all at once
            if G:                                                       # shoulders turn against the hips, elbows drive back
                dx = (gp['R']['sh'][0] - gp['L']['sh'][0]) / 2 * sg * H * .115 / .155; sh = sh + f * dx * w; c = lambda n: f * gp[sd][n][0] + u * gp[sd][n][1] + r * gp[sd][n][2]; el = sh + c('up') * A1; hand = hand + (el + c('fore') * A2 - hand) * w; pole = pole + (norm(c('up') - norm(hand - sh) * np.dot(c('up'), norm(hand - sh))) - pole) * w
            if st > 0: hand = hand + (hip + f * H * .20 + u * .13 + r * sg * .10 - hand) * st
            m = self.d.get('reach', {}).get(sd)                             # free gestures: a hand sent somewhere from the shoulder
            if m: g = [smooth([[q[0], q[2][i]] for q in m], t) for i in range(3)]; hand = hand + (sh + r * g[0] + u * g[1] + f * g[2] - hand) * smooth([[q[0], q[1]] for q in m], t)
            m = self.d.get('shift', {}).get(sd)                             # small moves on top of the resting place
            if m: g = [smooth([[q[0], q[1][i]] for q in m], t) for i in range(3)]; hand = hand + r * g[0] + u * g[1] + f * g[2]
            wg, target = self.scene.grip(self.id, sd, t)
            if wg > 0:
                hand = hand + (target - hand) * wg
                if wg > .999: short['hand' + sd] = max(0, np.linalg.norm(hand - sh) - (A1 + A2))
            el, hand = bend(sh, hand, A1, A2, pole); J['sh' + sd], J['el' + sd], J['hand' + sd] = sh, el, hand
        J['short'] = short; J['air'] = not J['plantedL'] and not J['plantedR']; return J


def bend(a, c, l1, l2, pole):
    d = c - a; L = np.linalg.norm(d); n = norm(d); L = min(L, (l1 + l2) * .9995); c = a + n * L
    x = (l1 * l1 - l2 * l2 + L * L) / (2 * L) if L > 1e-6 else 0; h = math.sqrt(max(0, l1 * l1 - x * x)); p = pole - n * np.dot(pole, n)
    return a + n * x + norm(p) * h, c


class Scene:
    def __init__(self, world, blocking, shots):
        self.world, self.blocking, self.shots = world, blocking, shots
        self.end = blocking['duration']; self.obj = {o['id']: o for o in world['objects']}
        self.actors = {}
        for i, d in blocking['actors'].items(): self.actors[i] = Actor(self, i, d)

    @classmethod
    def load(cls, folder):
        return cls(*[json.loads((Path(folder) / f'{n}.json').read_text()) for n in ('world', 'blocking', 'shots')])
    def data(self): return copy.deepcopy((self.world, self.blocking, self.shots))
    def digest(self): return hashlib.sha256(json.dumps([self.world, self.blocking, self.shots], sort_keys=True).encode()).hexdigest()[:16]

    def floor(self, x, z):
        for w in self.world['walk']:
            if inside(w['poly'], x, z): return w['y']
        return None

    def value(self, name, t):
        k = self.blocking.get('states', {}).get(name); return smooth(k, t) if k else 0.0

    def offset(self, id, t):
        """Distance travelled along its own path, from a speed profile."""
        m = self.blocking.get('motion', {}).get(id)
        if not m: return V(0, 0, 0)
        K = m['speed']; s = 0
        for a, b in zip(K, K[1:]):
            if t <= a[0]: break
            e = min(t, b[0]); ve = a[1] + (b[1] - a[1]) * (e - a[0]) / (b[0] - a[0]); s += (a[1] + ve) / 2 * (e - a[0])
        if t > K[-1][0]: s += K[-1][1] * (t - K[-1][0])
        return V(*m['dir']) * s
    def speed(self, id, t):
        m = self.blocking.get('motion', {}).get(id); return curve(m['speed'], t) if m else 0.0
    def at(self, id, t): return V(*self.obj[id]['at']) + self.offset(id, t)

    def _moved(self, o, part, p, t):
        m = part.get('move') if part else None
        if not m: return p
        u = self.value(m['key'], t); p = V(*p)
        if 'by' in m: return p + V(*m['by']) * u
        a = math.radians(m['deg'] * u)
        if 'spin' in m: y, z = p[1] - m['spin'][0], p[2] - m['spin'][1]; c, s = math.cos(a), math.sin(a); return V(p[0], m['spin'][0] + y * c - z * s, m['spin'][1] + y * s + z * c)
        x, z = p[0] - m['hinge'][0], p[2] - m['hinge'][1]; c, s = math.cos(a), math.sin(a)
        return V(m['hinge'][0] + x * c + z * s, p[1], m['hinge'][1] - x * s + z * c)

    def part_corners(self, o, part, t):
        x0, y0, z0, x1, y1, z1 = part['box']; at = self.at(o['id'], t)
        return [place(at, o['yaw'], self._moved(o, part, c, t)) for c in ((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1), (x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1))]

    def anchor(self, name, t):
        """Position and outward direction of 'thing.anchor', for objects and held props."""
        id, a = name.split('.')
        if id in self.blocking.get('props', {}):
            P, d = self.prop(id, t); return P + d * self.blocking['props'][id]['anchors'][a], d
        o = self.obj[id]; q = o['anchors'][a]; part = next((p for p in o['parts'] if p.get('name') == q.get('part')), None) if q.get('part') else None
        P = place(self.at(id, t), o['yaw'], self._moved(o, part, q['at'], t)); r, u, f = axes(o['yaw']); n = q.get('normal', [0, 0, 1]); return P, r * n[0] + u * n[1] + f * n[2]

    def prop(self, id, t):
        """Handle position and shaft direction of a carried prop. Keys are given in the frame of the person carrying it."""
        K = self.blocking['props'][id]['keys']
        def w(k):
            a = self.actors[k['frame']]; r, u, f = axes(a.yaw(t)); b = a.base(t); s = a.sit(t)
            if s > 0: q = self.anchor(a.d['sit']['on'], t)[0]; b = b + (V(q[0], b[1], q[2]) - b) * s
            return b + r * k['off'][0] + u * k['off'][1] + f * k['off'][2], norm(r * k['dir'][0] + u * k['dir'][1] + f * k['dir'][2])
        if t <= K[0]['t']: return w(K[0])
        for a, b in zip(K, K[1:]):
            if t <= b['t']:
                u = (t - a['t']) / (b['t'] - a['t']); u = u * u * (3 - 2 * u); (p, d), (q, e) = w(a), w(b); return p + (q - p) * u, norm(d + (e - d) * u)
        return w(K[-1])

    def grips(self, t): return [c for c in self.blocking.get('contacts', []) if c['t'][0] <= t <= c['t'][1]]
    def grip(self, actor, hand, t, ease=.32):
        for c in self.blocking.get('contacts', []):
            if c['actor'] == actor and c['hand'] == hand:
                a, b = c['t']; w = 1 if a <= t <= b else max(0, 1 - (a - t) / ease) if t < a else max(0, 1 - (t - b) / ease)
                if w > 0: return w * w * (3 - 2 * w), self.anchor(c['to'], t)[0]
        return 0, None

    def shot(self, t):
        for s in self.shots['shots']:
            if s['t'][0] <= t < s['t'][1]: return s
        return self.shots['shots'][-1]

    def camera(self, s, t):
        """Eye, target and vertical field of view. A camera may ride with an actor: 'follow' adds that actor's movement."""
        K = s['camera']['keys']; T = [k['t'] for k in K]; f = lambda n: V(*[np.interp(t, T, [k[n][i] for k in K]) for i in range(3)])
        o = V(0, 0, 0); a = s['camera'].get('follow')
        if a: o = self.actors[a].base(t) - self.actors[a].base(K[0]['t'])
        return f('eye') + o, f('look') + o, float(np.interp(t, T, [k['fov'] for k in K]))


def inside(poly, x, z):
    c = False; n = len(poly)
    for i in range(n):
        (x0, z0), (x1, z1) = poly[i], poly[(i + 1) % n]
        if (z0 > z) != (z1 > z) and x < (x1 - x0) * (z - z0) / (z1 - z0) + x0: c = not c
    return c
