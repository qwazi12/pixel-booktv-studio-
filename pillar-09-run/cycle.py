"""A run cycle in the manner of the approved walk: eight key drawings, two steps, and every moment between them.

One set of joints in depth, so the same run can be drawn from any direction. Key poses follow RUN-STUDY.md.
Phase counts drawings from 0 to 8 for the right leg; the left leg is four drawings behind.
  0 reach and land   1 down   2 passing   3 push off   4 kicked behind   5 folding   6 tucked under   7 knee drives through
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'pillar-06-body'))
from gait import *

LOADED = 28.0                                                       # how far the shin may lean over a planted foot, in degrees
WHO = {
    'Man': dict(v=17.0, reach=18.0, hip=(47.9, 46.4, 47.3, 49.0), lean=(20, 14, 12, 19), arm=1.0, twist=13, pel=8, roll=3.2, sway=.9, wide=1.9, out=12, cross=16, drive=1.0),
    'Woman': dict(v=15.6, reach=16.8, hip=(44.9, 43.6, 44.4, 46.0), lean=(18, 12, 10, 17), arm=.95, twist=15, pel=11, roll=4.6, sway=.7, wide=1.3, out=15, cross=24, drive=.96)}
#        phase: 4 kicked behind, 5 folding, 6 tucked, 7 driving
FREE = dict(thigh=(-44, -13, 46, 62), knee=(70, 98, 124, 92), foot=(-34, -26, -8, 2))
# same side as the leg: arm behind while its own leg is in front
UPPER = (-74, -66, -12, 44, 52, 44, -8, -64)
ELBOW = (66, 62, 86, 82, 76, 80, 96, 84)


def loop(v, per=8):
    """A smooth curve through evenly spaced values that joins up with itself."""
    n = len(v); return CubicSpline(np.arange(n + 1) * per / n, [*v, v[0]], bc_type='periodic')


class Cycle:
    """vary: 0 repeats exactly. Above 0, arms, knees, lean and bounce differ a little from step to step; the feet keep their marks."""
    def __init__(self, C, vary=0.0, seed=1, steps=64):
        self.C, W = C, WHO[C['name']]; self.W = W; self.v = W['v']; self.ball, self.heel = V3(C['foot'] - 5, -C['ankle'], 0), V3(-2.4, -C['ankle'], 0)
        self.hy, self.ln, self.up, self.eb = loop(W['hip'], 4), loop(W['lean'], 4), loop(UPPER), loop(ELBOW); g = np.random.default_rng([seed, len(C['name'])])
        k = np.arange(steps) * 4.0 - 8; n = lambda s: PchipInterpolator(k, 1 + vary * s * np.clip(g.normal(size=steps), -1.6, 1.6)); self.nz = dict(armR=n(.10), armL=n(.10), lean=n(.14), look=n(1.0), drive=n(.07), turn=n(1.0)); self.vary = vary; self.sw = {}

    def y(self, p): return float(self.hy(p % 4))

    def hip(self, p, q):
        g = SIDES[q]; w = self.C['hip_w'] * .25; a = 2 * math.pi * p / 8; yaw, r = math.radians(self.W['pel'] * math.cos(a)), math.radians(self.W['roll'] * math.sin(a + .25))
        return V3(g * w * math.sin(yaw), self.y(p) + g * w * math.sin(r), g * w * math.cos(yaw) - self.sway(p))

    def sway(self, p): return -self.W['sway'] * math.sin(2 * math.pi * p / 8 + .3)

    def bend(self, h, an): return Run.bend(self, h, an)

    def stance(self, p, q, ph):
        """Planted leg. Heel first, then flat, then rolling off the ball. The heel rises when the ankle or the leg runs out."""
        g = SIDES[q]; h = self.hip(p, q); hx = self.W['reach'] - 2.4 - self.v * ph; z = g * self.W['wide']; T = Run.turn
        def leg(a, heel):
            r = math.radians(a); an = V3(hx if heel else hx + (self.ball - self.heel)[0], 0, z) - T(self.heel if heel else self.ball, r); kn, over = self.bend(h, an); return dict(hip=h, knee=kn, ankle=an, ang=a, over=over, flex=a - math.degrees(math.atan2(an[0] - kn[0], kn[1] - an[1])))
        if ph < .45: return leg(12 * (1 - ph / .45), True)
        a = -58 * max(0, (ph - 1.5) / 1.5) ** 1.5; ok = lambda l: l['over'] <= 0 and l['flex'] <= LOADED
        l = leg(a, False)
        if not ok(l):
            lo, hi = a - 60, a
            for _ in range(22): m = (lo + hi) / 2; lo, hi = (m, hi) if ok(leg(m, False)) else (lo, m)
            l = leg(lo, False)
        return l

    def swing(self, p, q, ph):
        n = round((p - ph) / 4)                                      # which step this is, for its own knee height
        if (q, n if self.vary else 0) not in self.sw:
            A = lambda f: np.array(Run.angles(self, self.stance(p - ph + f, q, f % 8 if f < 8 else f - 8))); e = .02; P = [A(3)] + [np.array([FREE['thigh'][i] * (self.W['drive'] * float(self.nz['drive'](p - ph + 6)) if i > 1 else 1), FREE['knee'][i], FREE['foot'][i]]) for i in range(4)] + [A(8)]
            va = np.clip((A(3) - A(3 - e)) / e, [-40, -10, -60], [10, 60, 20]); vb = np.clip((A(8 + e) - A(8)) / e, [-60, -30, -30], [10, 40, 20]); self.sw[q, n if self.vary else 0] = CubicSpline([3, 4, 5, 6, 7, 8], P, bc_type=((1, va), (1, vb)))
        th, kb, ft = self.sw[q, n if self.vary else 0](ph); kb = float(np.clip(kb, 4, 128)); ft = float(np.clip(ft, -48, 19.5)); h = self.hip(p, q); f = lambda d: V3(math.sin(math.radians(d)), -math.cos(math.radians(d)), 0); kn = h + f(th) * self.C['thigh']; an = kn + f(th - kb) * self.C['shin']; z = SIDES[q] * self.W['wide']
        an[2] = z + (h[2] - z) * .3 * math.sin(math.pi * (ph - 3) / 5); kn[2] = (h[2] + an[2]) / 2; return dict(hip=h, knee=kn, ankle=an, ang=th - kb + ft, over=0, flex=ft)

    def at(self, p):
        """Joints at phase p with the hips over the page origin, and which feet are planted. The hips have travelled v * p."""
        C, W = self.C, self.W; L, down, A = {}, {}, {}
        for q in 'RL':
            ph = (p if q == 'R' else p + 4) % 8; on = ph <= 3; L[q] = self.stance(p, q, ph) if on else self.swing(p, q, ph)
            if on: down[q] = ph
        a = 2 * math.pi * p / 8; le = float(self.ln(p % 4)) * float(self.nz['lean'](p)); r = math.radians(le); hip = V3(0, self.y(p), -self.sway(p)); nk = hip + V3(C['neck'] * math.sin(r), C['neck'] * math.cos(r), self.sway(p) * .6)
        tw = W['twist'] * math.cos(a - .12); roll = W['roll'] * math.sin(a + .25); che = frame(-tw, -le, -roll * .5); k = 1 if C['name'] == 'Man' else .86; up = C['H'] - C['head'] - (C['hip_c'] + C['bob'] + C['neck']); body = lambda v: V3(v[2], v[1], -v[0])
        for q in 'RL':
            g = SIDES[q]; ph = (p if q == 'R' else p + 4) % 8; m = float(self.nz['arm' + q](p)) * W['arm']; u, e = float(self.up(ph)) * m, float(self.eb(ph)); u = max(u, -58 - le); sh = nk + body(che @ V3(-g * 8.3 * k, up - 8.0 * k, 0)); f = float(np.clip((u + 20) / 65, 0, 1)); o, i = math.radians(W['out'] + 12 * (1 - f)), math.radians(4 + W['cross'] * f); w = math.radians(u + e)
            el = sh + V3(math.sin(math.radians(u)) * math.cos(o), -math.cos(math.radians(u)) * math.cos(o), g * math.sin(o)) * C['upper']; A[q] = dict(sh=sh, el=el, wr=el + V3(math.sin(w) * math.cos(i), -math.cos(w) * math.cos(i), -g * math.sin(i)) * C['fore'], bend=e, swing=u)
        hd = ((float(self.nz['turn'](p)) - 1) * 4, 2 - .35 * (le - 15) + (float(self.nz['look'](p)) - 1) * 2.5, roll * .2)
        return dict(hip=hip, neck=nk, pel=(W['pel'] * math.cos(a), -le * .5, roll), chest=(-tw, -le, -roll * .5), head=hd, legs=L, arms=A), down


def check(cy, loops=1, n=400):
    """Measured on finished poses. Lengths are in units: the man is 96 tall."""
    C = cy.C; o = dict(slide=0, over=0, under=0, knee=[999, -999], flex_planted=-99, flex_free=-99, point=99, arm_back=99, arm_front=-99, air=0, jump=0); last, pl = {}, None; N = n * loops
    for i in range(N + 1):
        p = 8 * loops * i / N; Q, down = cy.at(p); o['air'] += (not [q for q in down if down[q] < 3]) / (N + 1)
        for q in 'RL':
            l = Q['legs'][q]; S = [s[:2] + np.array([cy.v * p, 0]) for s in sole(C, l)]; t, b, f = Run.angles(cy, l); o['over'] = max(o['over'], l['over']); o['under'] = min(o['under'], S[0][1], S[1][1]); o['knee'] = [min(o['knee'][0], b), max(o['knee'][1], b)]; o['point'] = min(o['point'], f); key = 'flex_planted' if q in down else 'flex_free'; o[key] = max(o[key], f)
            rel = Q['arms'][q]['swing'] - Q['chest'][1] * 1.0; o['arm_back'] = min(o['arm_back'], rel); o['arm_front'] = max(o['arm_front'], rel)
            if q in down and q in last:
                for a, c in zip(S[:2], last[q]):
                    if a[1] < .01 and c[1] < .01: o['slide'] = max(o['slide'], abs(a[0] - c[0]))
            last[q] = S[:2]
            if q not in down: last.pop(q)
        J = np.concatenate([np.concatenate([Q['legs'][q][m] for m in ('knee', 'ankle')] + [Q['arms'][q][m] for m in ('el', 'wr')]) for q in 'RL']); o['jump'] = max(o['jump'], 0 if pl is None else float(np.abs(J - pl).max())); pl = J
    J = lambda p: np.concatenate([cy.at(p)[0]['legs'][q]['ankle'] for q in 'RL'])
    if not cy.vary: o['loop_gap'] = float(np.abs(J(1e-9) - J(8 - 1e-9)).max())
    o['step_over_height'] = 4 * cy.v / C['H']; return {k: [round(float(x), 2) for x in v] if isinstance(v, list) else round(float(v), 3) for k, v in o.items()}


if __name__ == '__main__':
    for C in (MAN, WOMAN): print(C['name'], check(Cycle(C))); print('  uneven', check(Cycle(C, 1, 3), 4))
