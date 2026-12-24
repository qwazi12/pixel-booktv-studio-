"""Pillar 10: the vortex scene as acted animation, in grey. Construction only: nothing here is finished art.

Metres and seconds. x east (screen right in the side shots), y up, z north. The vortex is to the west, everyone flees east.
Each person is a list of key poses. Between keys the joints are solved, so limbs keep their length and hands and feet hit their marks.
"""
import math, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import cv2, numpy as np
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / 'pillar-08-space')); sys.path.insert(0, str(HERE.parent / 'pillar-09-run'))
from space import V, Scene, axes, bend, norm
import proxy

FPS, END = 24, 21.0
U = V(0, 1, 0)
HIT = 15.75                                        # the beam strikes
CATCH = 12.75                                      # hand closes on wrist
PEOPLE = dict(hero=dict(h=1.80, tone=95, z=-.2, go=2.45, x=3.05, rest=4.2), tail=dict(h=1.76, tone=125, z=1.15, go=2.28, x=3.35, rest=4.15),
              third=dict(h=1.72, tone=150, z=3.8, go=2.56, x=3.6, rest=4.7), fourth=dict(h=1.78, tone=160, z=2.5, go=2.12, x=4.4, rest=5.7))
V0 = 5.3

def ss(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)

# ---- running: the approved run, straight and steady
def _runs():
    a = {}
    for n, p in PEOPLE.items():
        x0 = p['x'] - 2.9 - V0 * p['go']
        a[n] = dict(height=p['h'], tone=p['tone'], enter='moving', path=[[0, [x0, p['z']]], [6, [x0 + V0 * 6, p['z']]]], yaw=[[0, 90]], gait=[[0, 6, 'run']])
    big = [[-60, -30], [60, -30], [60, 30], [-60, 30]]
    return Scene(dict(name='vortex', walk=[dict(poly=big, y=0)], ground=[], objects=[]), dict(duration=6, fps=24, actors=a), dict(shots=[]))
RUN = _runs()

# ---- key poses. All offsets are (forward, right, up) from the spot on the ground under the person.
def P(t, x, yaw, hip, spine, fl, fr, hl, hr, look=(0, 0), z=0, ease='s', tw=0):
    return dict(t=t, v=np.array([x, z, yaw, *hip, *spine, *fl, *fr, *hl, *hr, *look, tw], float), ease=ease)

def keys(n):
    p = PEOPLE[n]; g, x, r = p['go'], p['x'], p['rest']; o = dict(hero=0, tail=.0, third=.12, fourth=-.08)[n]; K = []
    # leap: launch facing away, turn in the air, land facing the vortex
    K += [P(g + .23, x - 1.68, 90, (.10, 0, 1.02), (.34, 0, 1), (.62, -.10, .62, 25), (-.55, .10, .32, 55), (.50, -.22, 1.35), (-.35, .34, 1.25)),
          P(g + .42, x - .80, 178, (.0, 0, 1.42), (.12, .1, 1), (.34, -.16, .92, 20), (-.20, .18, .70, 40), (.10, -.62, 1.75), (.12, .62, 1.65), (10, -5)),
          P(g + .60, x, 262, (-.10, 0, .92), (.18, 0, 1), (.42, -.20, 0, -8), (-.20, .22, 0, 10), (.10, -.62, 1.15), (.35, .50, .95), (0, 5)),
          P(g + .80, x + .55, 270, (-.22, 0, .48), (.62, 0, 1), (.42, -.26, 0, 0), (-.42, .28, 0, 12), (-.30, -.62, .95), (.48, .30, .06), (0, 12), ease='out'),
          P(g + 1.65, r, 270, (-.16, 0, .46), (.95, 0, 1), (.46, -.26, 0, 0), (-.46, .28, 0, 14), (.10, -.55, .62), (.56, .28, .05), (0, 14), ease='out')]
    brace = lambda t, x, dy=0, ln=.9, look=(0, 10), hl=(.60, -.24, .05): P(t, x, 270, (-.14, 0, .43 + dy), (ln + .15, 0, 1), (.46, -.26, 0, 0), (-.50, .28, 0, 16), hl, (.62, .24, .05), look)
    K += [brace(4.9 + o, r), brace(6.7 + o, r, -.03, 1.05, (0, 2))]
    if n == 'hero':
        K += [brace(7.6, r, -.04, 1.1, (0, -6)), brace(8.3, r, .02, .8, (0, 22)), brace(9.35, r, .02, .8, (0, 20)),
              brace(9.7, r - .38, -.05, 1.2, (0, 8)), brace(10.1, r - .42, -.08, 1.25, (0, -10)), brace(11.55, r - .42, -.05, 1.1, (0, 6)),
              brace(11.95, r - .42, 0, .95, (62, 4)),                                                   # sees tail go
              P(12.45, r - .42, 285, (-.10, .05, .62), (.70, .25, 1), (.30, -.34, 0, 0), (-.55, .20, 0, 16), (.10, .10, .95), (.42, .62, .70), (30, 4)),
              P(CATCH, r - .42, 292, (.05, .12, .60), (.95, .35, 1), (.42, -.40, 0, 0), (-.62, .10, 0, 18), (.02, -.45, .55), (.70, .72, .86), (14, 4), ease='in'),
              P(13.25, r - .52, 290, (.02, .06, .50), (.80, .30, 1), (.44, -.40, 0, 0), (-.60, .10, 0, 18), (.20, -.48, .30), (.60, .58, .92), (14, 0)),
              P(14.3, r - .52, 288, (-.22, .02, .50), (.35, .20, 1), (.44, -.40, 0, 0), (-.60, .10, 0, 18), (-.05, -.60, .36), (.50, .50, .90), (14, -8)),
              P(HIT - .1, r - .52, 288, (-.24, .02, .50), (.28, .20, 1), (.44, -.40, 0, 0), (-.60, .10, 0, 18), (-.05, -.60, .36), (.50, .50, .88), (10, -12))]
        K += [P(HIT + .30, r - .40, 280, (-.20, 0, .46), (.10, 0, 1), (.40, -.32, 0, 0), (-.55, .20, 0, 18), (.40, .02, 1.12), (.52, .52, .35), (0, 16)),
              P(16.95, r - .30, 272, (-.14, 0, .52), (.55, 0, 1), (.46, -.28, 0, 0), (-.48, .28, 0, 14), (.42, .02, 1.16), (.10, .46, .60), (0, 18)),
              P(17.7, r + .28, 270, (-.14, 0, .50), (.70, 0, 1), (.46, -.28, 0, 0), (-.48, .28, 0, 14), (.46, .02, 1.12), (.30, .40, .42), (0, 22), ease='out'),
              P(18.9, r + .30, 270, (-.14, 0, .54), (.50, 0, 1), (.46, -.28, 0, 0), (-.48, .28, 0, 14), (.42, .0, 1.18), (.30, .38, .50), (0, 16)),
              P(19.6, r + .30, 270, (-.08, 0, .66), (.30, 0, 1), (.46, -.24, 0, 0), (-.40, .26, 0, 20), (.30, -.24, .88), (.34, .30, .72), (0, -4)),
              P(20.4, r + .30, 270, (.02, 0, .84), (.16, 0, 1), (.34, -.20, 0, 0), (-.28, .22, 0, 14), (.10, -.34, .74), (.16, .34, .74), (0, -12))]
    if n == 'tail':
        fly = lambda t, hx, hy, sway=0, e='s': dict(t=t, v=None, fly=(hx, hy, sway), ease=e)
        K += [brace(9.6, r, -.03, 1.05), brace(10.0, r - .30, -.06, 1.25, (0, -4)), brace(10.9, r - .34, -.06, 1.25, (0, -4)),
              P(11.35, r - .62, 270, (.0, 0, .46), (1.5, 0, 1), (.10, -.24, .10, 40), (-.62, .28, .05, 40), (.72, -.22, .05), (.66, .24, .05), (0, 5), ease='in')]
        K += [dict(t=11.75, fly=(2.92, .42, .0), ease='s'), dict(t=12.35, fly=(2.62, .62, .06), ease='s'), dict(t=CATCH, fly=(2.38, .80, 0), ease='s'),
              dict(t=13.25, fly=(2.45, .92, .05), ease='out'), dict(t=HIT - .1, fly=(2.62, .98, 0), ease='s'), dict(t=HIT + .35, fly=(2.60, .55, 0), ease='s'),
              dict(t=16.7, fly=(2.95, .20, 0), ease='in'), dict(t=17.6, fly=(3.45, .20, 0), ease='out'), dict(t=19.2, fly=(3.45, .20, 0), ease='s'), dict(t=20.2, fly=(3.45, .30, 0), ease='s')]
    if n in ('third', 'fourth'):
        d = .18 if n == 'third' else .4
        K += [brace(9.5 + d, r), brace(9.9 + d, r - .28, -.06, 1.2, (0, -5)), brace(12.6 + d, r - .28, -.03, 1.1, (-20 if n == 'third' else 20, 4)), brace(HIT + d * .3, r - .28, -.06, 1.15, (0, -8)),
              P(HIT + .4 + d * .3, r - .2, 270, (-.24, 0, .46), (.25, 0, 1), (.46, -.28, 0, 0), (-.48, .28, 0, 14), (.42, -.06, 1.06), (.40, .16, 1.10), (0, 24)),
              P(17.7 + d * .3, r + .40, 270, (-.24, 0, .42), (.45, 0, 1), (.46, -.28, 0, 0), (-.48, .28, 0, 14), (.44, -.06, .98), (.42, .16, 1.04), (0, 30), ease='out'),
              P(19.3 + d, r + .42, 270, (-.24, 0, .42), (.45, 0, 1), (.46, -.28, 0, 0), (-.48, .28, 0, 14), (.44, -.06, .98), (.42, .16, 1.04), (0, 28)),
              P(20.1 + d, r + .42, 270, (-.20, 0, .52), (.35, 0, 1), (.46, -.28, 0, 0), (-.48, .28, 0, 14), (.30, -.30, .60), (.36, .34, .50), (0, -6))]
    return K
KEYS = {n: keys(n) for n in PEOPLE}
MISS = {}

def solve(n, v, t):
    H = PEOPLE[n]['h']; x, z, yaw = v[0], PEOPLE[n]['z'] + v[1], v[2]; r, u, f = axes(yaw); b = V(x, 0, z); at = lambda q: b + f * q[0] + r * q[1] + u * q[2]
    hip = at(v[3:6]); sp = norm(f * v[6] + r * v[7] + u * v[8]); return joints(n, H, hip, sp, r, f, [(at(v[9:12]), f, v[12]), (at(v[13:16]), f, v[16])], [at(v[17:20]), at(v[20:23])], v[23], v[24], t)

def joints(n, H, hip, sp, r, f, feet, hands, ly, lp, t, kpole=None, epole=None):
    """If a limb cannot reach its mark, the body goes to it: hips shift for a foot, the back bends for a hand."""
    for _ in range(24):
        J = limbs(n, H, hip, sp, r, f, feet, hands, ly, lp, t, kpole, epole); g = J['gap']
        if J['miss'] < .004: break
        a = g['handL'] + g['handR']; b = g['ankL'] + g['ankR']; hip = hip + b * .6 + a * .22; sp = norm(sp * H * .3 + a * .7 - b * .15)
    return J

def limbs(n, H, hip, sp, r, f, feet, hands, ly, lp, t, kpole=None, epole=None):
    neck = hip + sp * H * .30; yaw = math.degrees(math.atan2(f[0], f[2])); hr, _, hf = axes(yaw + ly); a = math.radians(-lp); hu = U * math.cos(a) - hf * math.sin(a); hf = hf * math.cos(a) + U * math.sin(a)
    J = dict(hip=hip, neck=neck, head=neck + norm(sp + U * .7) * H * .095, spine=sp, r=r, f=f, hr=hr, hu=hu, hf=hf, yaw=yaw); miss = 0; gap = {}
    for (sd, sg), (foot, ff, pit), hand in zip((('L', -1), ('R', 1)), feet, hands):
        h = hip + r * sg * H * .05; q = math.radians(pit); d = ff * math.cos(q) - U * math.sin(q); n2 = ff * math.sin(q) + U * math.cos(q)
        ball = foot + U * .02; ank = ball - d * .12 + n2 * H * .039
        k, a2 = bend(h, ank, H * .245, H * .246, kpole if kpole is not None else f + U * .25); miss = max(miss, np.linalg.norm(a2 - ank)); mv = a2 - ank; gap['ank' + sd] = -mv
        J['hip' + sd], J['knee' + sd], J['ank' + sd] = h, k, a2; J['toe' + sd] = ball + d * .06 + mv; J['heel' + sd] = a2 - d * .06 - n2 * H * .03; J['ball' + sd] = ball + mv
        sh = neck - sp * H * .02 + r * sg * H * .115; e, h2 = bend(sh, hand, H * .172, H * .185, epole if epole is not None else -f * .6 - U * .3 + r * sg * .8); miss = max(miss, np.linalg.norm(h2 - hand)); gap['hand' + sd] = hand - h2
        J['sh' + sd], J['el' + sd], J['hand' + sd] = sh, e, h2
    J['miss'] = miss; J['gap'] = gap; return J

def body(n, t):
    K = KEYS[n]; g = PEOPLE[n]['go']
    if t < g: return dict(RUN.actors[n].body(t), miss=0)
    if t < g + .23:
        A, B = RUN.actors[n].body(g), pose(n, K, g + .23); w = (t - g) / .23; A2 = RUN.actors[n].body(t); return {k: (A2[k] + (B[k] - A2[k]) * ss(w) if isinstance(B[k], np.ndarray) else B[k]) for k in B}
    return pose(n, K, t)

def pose(n, K, t):
    i = max([k for k, q in enumerate(K) if q['t'] <= t], default=0); a = K[i]; b = K[min(i + 1, len(K) - 1)]
    u = 0 if a is b else min(1, (t - a['t']) / (b['t'] - a['t'])); u = dict(s=ss(u), out=1 - (1 - u) ** 2.4, **{'in': u ** 2})[b['ease']]
    pull = ss((t - 4) / 1) * (1 - ss((t - HIT) / .3)); amp = .006 + .010 * ss((t - 11.5) / 1.5); tr = pull * amp
    j = np.array([math.sin(t * 41 + len(n)), math.sin(t * 57 + 2 * len(n)), math.sin(t * 49)]) * tr
    def one(q):
        if 'fly' in q: return lifted(n, q['fly'], t)
        v = q['v'].copy(); v[3:6] += j; v[6] += 3 * j[0]; return solve(n, v, t)
    if 'fly' in a and 'fly' in b: fa, fb = np.array(a['fly']), np.array(b['fly']); return lifted(n, fa + (fb - fa) * u, t)
    if 'fly' in a or 'fly' in b:
        A, B = one(a), one(b); u = ss(u); J = {k: (A[k] + (B[k] - A[k]) * u if isinstance(A[k], np.ndarray) else B[k]) for k in B}; J['miss'] = 0; return J
    v = a['v'] + (b['v'] - a['v']) * u; v[3:6] += j; v[6] += 3 * j[0]
    if n == 'hero' and b['t'] in (17.7,): v[17:20] += j
    J = solve(n, v, t); return J

def lifted(n, q, t):
    """Pulled off the ground, feet towards the vortex, arms reaching back. Later: dropped flat, then up on the elbows."""
    H = PEOPLE[n]['h']; hx, hy, sway = q; f = V(1, 0, 0); r = axes(90)[0]; z = PEOPLE[n]['z']; air = ss((hy - .2) / .5); late = ss((t - 16.9) / .1)
    if t >= CATCH - .001 and t <= HIT - .1: z -= .30 * ss((t - CATCH) / .3)
    elif HIT - .1 < t: z -= .30
    w = math.sin(t * 9) * air; hip = V(hx, hy + .03 * w, z + .03 * math.sin(t * 7) * air); up = ss((t - 19.2) / 1.0) * .55
    sp = norm(V(1, -.10 * air + up, 0)); feet = [(hip + V(-.84, .10 * air + .14 * math.sin(t * 10 + g) * air - (1 - air) * .14, g * .10), V(-.35, -1, 0) * .0 + V(-1, 0, 0), 20) for g in (1, -1)]
    neck = hip + sp * H * .30; grab = (t > CATCH - .35) and t < HIT + .05
    base = [neck + V(.48, .10 * air - (1 - air) * .10 - up * .28, g * .20) for g in (1, -1)]
    if t < CATCH: base[0] = base[0] + V(.05, .15 * math.sin(t * 19) * air, 0)
    if t > 16.7: base = [V(p[0], .05, p[2]) for p in base]
    if grab:
        w = ss((t - CATCH + .35) / .35) * (1 - ss((t - HIT) / .05)); wrist = body('hero', t)['handR']; base[1] = base[1] + (wrist - base[1]) * w
    return joints(n, H, hip, sp, r, f, feet, base, 0, 14 * air + 25 * up, t, kpole=V(0, -1, 0) + V(.2, 0, 0), epole=V(0, -.4, 0) + V(-.3, 0, 0))

# ---- vortex, dust and beam
C = V(-24, 0, 1.0)
def wall(t):
    R = 7.0 + 5.55 * min(t, 2.4) + 4.8 * ss((t - 2.3) / 1.8); R += .18 * math.sin(t * 2.1); R -= 5.5 * ss((t - HIT) / .5) + 4 * ss((t - 17) / 3); return R
RNG = np.random.default_rng(5).random((520, 6)); PULL = np.random.default_rng(6).random((90, 5))
def weather(v, t, near):
    R = wall(t); live = 1 - .75 * ss((t - 17) / 2.5)
    for a, h, d, s, l, g in RNG[:int(520 * live)]:
        th = (a - .5) * 2.6 + ((t * (.55 + .35 * d) + 1.3) % 2.6 - 1.3); rr = R + (d - .15) * 1.7 * (1 if s > .3 else .4); y = h ** 1.4 * 13; c = lambda o: C + V(math.cos(th + o) * rr, y + .4 * o, math.sin(th + o) * rr)
        if np.dot(c(0) - v.eye, v.f) < 1.0 or np.linalg.norm(c(0) - v.eye) < 3.2: continue
        if s < .22: p = c(0); q = .05 + .16 * l; e = norm(V(math.sin(t * 5 + a * 9), math.cos(t * 4 + a * 7), .4)); v.bone(p, p + e * q * 1.6, q, q * .7, 'stone', 55)
        else: L = (.05 + .16 * l); W = .03 + .10 * g; P0, P1 = c(-L), c(L); m = c(0); v.poly([P0 - U * W * .2, m - U * W, P1 - U * W * .2, P1 + U * W * .2, m + U * W, P0 + U * W * .2], 'wind', 100 + 95 * g)
    pull = ss((t - 2.6) / .6) * (1 - ss((t - HIT) / .2)); blow = ss((t - HIT) / .15) * (1 - ss((t - 18) / 2))
    for a, h, d, s, l in PULL[:int(90 * max(pull, blow))]:
        sgn = 1 if blow > 0 else -1; x = (a * 9 + sgn * t * (5 + 5 * s)) % 9; p = V(x + .5, .08 + h * h * 2.4, -4 + d * 9); q = .012 + .025 * l
        if np.linalg.norm(p - v.eye) > 1.1: v.bone(p, p + V(sgn * (.10 + .22 * s), .02, 0), q, q * .5, 'grit', 70)

def ground(v):
    v.poly([V(-60, 0, -40), V(60, 0, -40), V(60, 0, 60), V(-60, 0, 60)], 'ground', 205)
    for i in range(-7, 7): v.poly([V(i * 2.4, .004, -9), V(i * 2.4 + .04, .004, -9), V(i * 2.4 + .04, .004, 7), V(i * 2.4, .004, 7)], 'joint', 170)
    for k in range(-3, 3): v.poly([V(-17, .004, k * 2.4), V(16, .004, k * 2.4), V(16, .004, k * 2.4 + .04), V(-17, .004, k * 2.4 + .04)], 'joint', 170)
    for x, z, h in ((11, 9, 5), (16, 9, 5), (21, 9, 5)): v.bone(V(x, 0, z), V(x, h, z), .45, .45, 'pillar', 185)

SHOTS = [('1 run', 0, 3.0, 'The vortex grows. They run, then leap.'), ('2 land', 3.0, 6.9, 'They land facing it, skid back and dig in.'), ('3 grit', 6.9, 11.0, 'He looks up, slips, holds.'),
         ('4 lost', 11.0, 12.6, 'The other fighter loses their grip.'), ('5 catch', 12.6, 13.4, 'He catches the wrist.'), ('6 hold', 13.4, 15.2, 'He leans back. He cannot hold for long.'),
         ('7 beam', 15.2, 16.9, 'A beam from the sky hits the vortex.'), ('8 blast', 16.9, 21.0, 'The blast shoves them back. He lowers his arm and rises.')]
def shot(t): return next((s for s in SHOTS if s[1] <= t < s[2]), SHOTS[-1])
def camera(t):
    s = shot(t)[0]; hx = body('hero', t)['hip']
    if s == '1 run': m = -9.4 + V0 * min(t, 2.3) + 2.6 * ss((t - 2.3) / .9); return V(m - .3, 1.15, -7.4), V(m - 1.0, 1.55, 0), 42
    if s == '2 land': u = ss((t - 3.0) / 1.6); return V(7.9 + .3 * u, .55, -3.3), V(3.6 + .7 * u, .78 - .06 * u, .1), 44 - 4 * ss((t - 4.8) / 2)
    if s == '3 grit': h = sum(body('hero', t + d)['head'] for d in (-.4, -.2, 0, .2, .4)) / 5; return h + V(-1.75, -.16, -1.25), h + V(.10, -.10, .05), 34 - 7 * ss((t - 6.9) / 2.2)
    if s == '4 lost': return V(1.75, .95, -2.7), V(3.25, .62, .75), 50
    if s == '5 catch': w = body('hero', t)['handR']; return w + V(-.75, .62, -1.05), w + V(.02, .0, 0), 40
    if s == '6 hold': u = ss((t - 13.4) / 1.8); return V(3.0, .75, -4.7 + .5 * u), V(3.05, .85, .4), 38
    if s == '7 beam': return V(9.6, 1.0, -3.2), V(-2.5, 3.6, 1.6), 58
    u = ss((t - 18.8) / 1.6); return V(.75, .80 + .1 * u, -2.9), V(4.35, .72 + .22 * u, .25), 42 - 7 * u

def figure(v, n, t):
    J = body(n, t); H = PEOPLE[n]['h']
    class A: pass
    a = A(); a.on = [0, 99]; a.h = H; a.d = dict(tone=PEOPLE[n]['tone']); a.body = lambda _: J; a.sit = lambda _: 0; s = A(); s.actors = {n: a}; proxy.actor(v, s, n, t)
    wind = -1 if t > 2.6 and t < HIT + .1 else 1 if t > HIT else -1; amt = 1 - .8 * ss((t - 18.6) / 2); w = V(wind * amt, .18 * math.sin(t * 13 + H * 9) + .1 - .5 * (1 - amt), .15 * math.sin(t * 11))
    q = J['head'] - J['hf'] * H * .05 + J['hu'] * H * .05                                   # hair and coat tail show the wind
    if n == 'tail': m = q + norm(w) * .20; v.bone(q, m, .035, .03, n + '.hair', 60); v.bone(m, m + norm(w + V(0, .25 * math.sin(t * 13 - 1.2), 0)) * .22, .03, .008, n + '.hair', 60)
    v.bone(J['head'] + J['hu'] * H * .05, J['head'] + J['hu'] * H * .078 + norm(w) * .05, H * .046, H * .03, n + '.hair', 60 if n != 'hero' else 200, wide=J['hr'])
    for g in (-1, 1): h = J['hip'] + J['r'] * g * .09; m = h + norm(w * .9 - U * .7) * .26; v.bone(h, m, .10, .09, n + '.coat', PEOPLE[n]['tone'] - 18, wide=J['r'], flat=.2); v.bone(m, m + norm(w * 1.1 - U * (.45 + .3 * math.sin(t * 12 + g))) * .22, .09, .06, n + '.coat', PEOPLE[n]['tone'] - 18, wide=J['r'], flat=.2)
    return J

def frame(i, w=960, h=540, label=True):
    t = i / FPS; e, l, fov = camera(t); q = t - HIT
    if q > 0: k = .10 * math.exp(-q * 3); e = e + V(0, k * math.sin(q * 70), k * math.cos(q * 53))
    if 3.0 < t < 3.5 or 2.8 < t < 3: e = e + V(0, .02 * math.sin(t * 90), 0)
    v = proxy.View(e, l, fov, w, h); v.tone[:] = 150 - 40 * ss((t - 10) / 5) + 70 * ss((t - HIT) / .2) ; ground(v); weather(v, t, 1)
    for n in PEOPLE: figure(v, n, t)
    im = v.image().astype(np.float32)
    if HIT - .28 < t < 18.6:                                                   # the beam: from the sky, down into the heart of the vortex
        g = ss((t - HIT + .28) / .26); a = V(-22, 30, -17); b = V(-7, 0, -3.2); p, z = v.pt(a), v.pt(a + (b - a) * g); k = 1 - ss((t - 17.2) / 1.4)
        if p and z and t < 17.2 + 1.4 and shot(t)[0] == '7 beam':
            d = np.array([z[0] - p[0], z[1] - p[1]]); m = np.array([-d[1], d[0]]) / np.linalg.norm(d); W = 46 * k; o = np.zeros((h, w), np.float32); cv2.fillPoly(o, [np.array([p[:2] - m * W * .8, p[:2] + m * W * .8, z[:2] + m * W * .5, z[:2] - m * W * .5], np.int32)], 1); o = cv2.GaussianBlur(o, (0, 0), 5); im += (255 - im) * o[..., None]
            if q > 0: yy, xx = np.mgrid[0:h, 0:w]; o = np.exp(-(((xx - z[0]) ** 2 + (yy - z[1]) ** 2) / (90 + 260 * min(1, q * 2)) ** 2)); im += (255 - im) * o[..., None].astype(np.float32)
    f = max(0, 1 - abs(q - .06) / .14) * .9 + (max(0, 1 - (t - 16.9) / .5) * .55 if t >= 16.9 else 0); im += (255 - im) * min(1, f); im = np.clip(im, 0, 255).astype(np.uint8)
    if label: s = shot(t); im = im.copy(); cv2.rectangle(im, (0, h - 30), (w, h), (255, 255, 255), -1); cv2.putText(im, f'{s[0]}   {t:05.2f}s   {s[3]}', (12, h - 10), cv2.FONT_HERSHEY_SIMPLEX, .52, (40, 40, 40), 1, cv2.LINE_AA)
    return im

if __name__ == '__main__':
    with ProcessPoolExecutor() as ex:
        if sys.argv[1] == 'look':
            I = [cv2.resize(x, (640, 360), interpolation=cv2.INTER_AREA) for x in ex.map(frame, [round(float(a) * FPS) for a in sys.argv[3].split(',')])]
            while len(I) % 3: I.append(I[0] * 0 + 255)
            cv2.imwrite(sys.argv[2], np.vstack([np.hstack(I[k:k + 3]) for k in range(0, len(I), 3)]))
        else:
            p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '960x540', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', sys.argv[2]], stdin=subprocess.PIPE)
            for im in ex.map(frame, range(round(END * FPS)), chunksize=8): p.stdin.write(im.tobytes())
            p.stdin.close(); p.wait()
