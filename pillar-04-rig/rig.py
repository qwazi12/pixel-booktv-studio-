"""Step 0.5: the skeleton. Named bones, joint axes, limits, and three checks: limits, reach to the ground, balance.

Space: x forward, y up, z to the character's own right. Side view sees the right side, facing right.
Each joint takes (bend, side, twist) in degrees. bend + is the natural folding direction; side + is away from the body;
for the middle of the body side + is to the character's right. Names end in .R or .L, always the character's own side.
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'pillar-01-figure'))
from figure import MAN, WOMAN

# joint: ((bend min, max), (side min, max), (twist min, max))
LIMITS = {
    'neck': ((-45, 45), (-45, 45), (-70, 70)), 'spine': ((-30, 90), (-30, 30), (-30, 30)),
    'upper_arm': ((-60, 180), (-30, 180), (-80, 70)), 'forearm': ((0, 145), (0, 0), (-80, 80)), 'hand': ((-70, 80), (-30, 20), (0, 0)),
    'thigh': ((-30, 120), (-30, 40), (-40, 50)), 'shin': ((0, 135), (0, 0), (0, 0)), 'foot': ((-50, 20), (-20, 30), (0, 0))}
SPINE = ('spine1', 'spine2', 'spine3')                      # the spine's range is shared equally by three bones
ORDER = ['hips', *SPINE, 'neck', 'head'] + [f'{b}.{s}' for s in 'RL' for b in ('shoulder', 'upper_arm', 'forearm', 'hand', 'thigh', 'shin', 'foot', 'toe')]
PARENT = dict(spine1='hips', spine2='spine1', spine3='spine2', neck='spine3', head='neck')
for _s in 'RL':
    PARENT.update({f'shoulder.{_s}': 'spine3', f'upper_arm.{_s}': f'shoulder.{_s}', f'forearm.{_s}': f'upper_arm.{_s}', f'hand.{_s}': f'forearm.{_s}', f'thigh.{_s}': 'hips', f'shin.{_s}': f'thigh.{_s}', f'foot.{_s}': f'shin.{_s}', f'toe.{_s}': f'foot.{_s}'})
MASS = {'spine1': .14, 'spine2': .14, 'spine3': .16, 'head': .08, 'hips': .10, 'upper_arm': .027, 'forearm': .016, 'hand': .006, 'thigh': .10, 'shin': .046, 'foot': .015}      # share of body weight, rounded


def limit(joint):
    b = joint.split('.')[0]
    if b in SPINE: return tuple((lo / 3, hi / 3) for lo, hi in LIMITS['spine'])
    return LIMITS.get(b)


def clamp(pose):
    """Hold every joint inside its range. Returns the safe pose and what had to be held back."""
    out, held = {}, {}
    for j, a in pose.items():
        a = (tuple(a) + (0, 0, 0))[:3]; L = limit(j); c = tuple(min(hi, max(lo, v)) for v, (lo, hi) in zip(a, L)) if L else a; out[j] = c
        if any(abs(u - v) > 1e-6 for u, v in zip(a, c)): held[j] = (a, c)
    return out, held


def _rot(ax, d):
    c, s = math.cos(math.radians(d)), math.sin(math.radians(d))
    return np.array({'x': [[1, 0, 0], [0, c, -s], [0, s, c]], 'y': [[c, 0, s], [0, 1, 0], [-s, 0, c]], 'z': [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[ax])


def solve(C, pose, root=None, turn=0):
    """Bone start and end points: {name: (start, end)}. pose is clamped first."""
    P, _ = clamp(pose); seg = C['neck'] / 3; B, R = {}, {'hips': _rot('y', turn)}; root = np.array(root if root is not None else (0, C['hip_c'], 0), float)
    tip = {'hips': (0, 3, 0), **{s: (0, seg, 0) for s in SPINE}, 'neck': (0, C['H'] - C['head'] - C['hip_c'] - C['neck'] + 3, 0), 'head': (0, C['head'] - 3, 0),
           'upper_arm': (0, -C['upper'], 0), 'forearm': (0, -C['fore'], 0), 'hand': (0, -C['hand'], 0), 'thigh': (0, -C['thigh'], 0), 'shin': (0, -C['shin'], 0), 'foot': (C['foot'] - 5, -C['ankle'], 0), 'toe': (3, 0, 0)}
    for n in ORDER:
        b, _, s = n.partition('.'); k = {'R': 1, 'L': -1}.get(s, 0); bend, side, tw = P.get(n, (0, 0, 0))
        if n == 'hips': B[n] = (root, root + R[n] @ np.array(tip[n])); continue
        up = b in SPINE or b in ('neck', 'head'); par = PARENT[n]
        z = -bend if up or b == 'shin' else bend; x = side if up else -k * side
        R[n] = R[par] @ _rot('z', z) @ _rot('x', x) @ _rot('y', tw * (k or 1))
        if b == 'thigh': a = root + R['hips'] @ np.array((0, 0, k * C['hip_w'] * .25))
        elif n == 'spine1': a = root
        elif b == 'shoulder': a = B['spine3'][1] + R['spine3'] @ np.array((0, -C['sh_drop'] + .5, k * 1.5))
        else: a = B[par][1]
        B[n] = (a, a + (R[n] @ np.array((0, -.5, k * (C['shoulder_w'] / 2 - 4.5))) if b == 'shoulder' else R[n] @ np.array(tip[b], float)))
    return B


def ground(C, pose, foot='R', turn=0, x=0):
    """Put the chosen foot on the ground at x and let the hips follow."""
    B = solve(C, pose, (0, 0, 0), turn); a = B[f'foot.{foot}'][0]; low = min(B[f'foot.{s}'][0][1] for s in 'RL')
    return solve(C, pose, (x - a[0], C['ankle'] - low, 0), turn)


def balance(C, B):
    """Forward position of the body's weight, and the stretch of ground under the feet that must contain it."""
    m = x = 0
    for n, (a, b) in B.items():
        w = MASS.get(n) or MASS.get(n.split('.')[0]) or 0; m += w; x += w * (a[0] + b[0]) / 2
    G = []
    for s in 'RL':
        a, t = B[f'foot.{s}']
        if t[1] < 1: G += [t[0] + 2.6, t[0] if a[1] > C['ankle'] + 1 else a[0] - 2.4]      # on the ball only, or the whole sole
    return x / m, min(G), max(G)


def flat(pose):
    """Set the ankles so both soles stay level."""
    p = dict(pose)
    for s in 'RL': p[f'foot.{s}'] = (p.get(f'shin.{s}', (0,))[0] - p.get(f'thigh.{s}', (0,))[0],)
    return p


def mix(a, b, k):
    g = lambda p, j: np.array((tuple(p.get(j, ())) + (0, 0, 0))[:3], float)
    return {j: tuple(g(a, j) + (g(b, j) - g(a, j)) * k) for j in {*a, *b}}


def joints(C, B):
    """The same pose in the form the pencil side view draws."""
    v = lambda p: (float(p[0]), float(p[1])); deg = lambda a, b: math.degrees(math.atan2(b[0] - a[0], a[1] - b[1]))
    J = dict(hip=v(B['hips'][0]), neck=v(B['spine3'][1]), legs={}, arms={})
    a, b = B['head']; J['head'] = (v(a), math.degrees(math.atan2(b[0] - a[0], b[1] - a[1])))
    for n, s in (('near', 'R'), ('far', 'L')):
        f = B[f'foot.{s}']; e = f[1] - f[0]; fo = math.degrees(math.atan2(e[1], e[0]) + math.atan2(C['ankle'], C['foot'] - 5))
        J['legs'][n] = dict(hip=v(B[f'thigh.{s}'][0]), knee=v(B[f'shin.{s}'][0]), ankle=v(f[0]), ang=fo)
        J['arms'][n] = dict(sh=v(B[f'upper_arm.{s}'][0]), el=v(B[f'forearm.{s}'][0]), wr=v(B[f'hand.{s}'][0]), ang=deg(B[f'forearm.{s}'][0], B[f'hand.{s}'][0]), hand=deg(*B[f'hand.{s}']))
    return J


def read(J):
    """Joint bends of an existing side-view drawing, to test it against the limits."""
    d = lambda a, b: math.degrees(math.atan2(b[0] - a[0], a[1] - b[1])); w = lambda v: (v + 180) % 360 - 180
    lean = math.degrees(math.atan2(J['neck'][0] - J['hip'][0], J['neck'][1] - J['hip'][1])); out = {}
    for n, s in (('near', 'R'), ('far', 'L')):
        L, A = J['legs'][n], J['arms'][n]; t, sh, u, f = d(L['hip'], L['knee']), d(L['knee'], L['ankle']), d(A['sh'], A['el']), d(A['el'], A['wr'])
        out.update({f'thigh.{s}': w(t + lean), f'shin.{s}': w(t - sh), f'foot.{s}': w(L['ang'] - sh), f'upper_arm.{s}': w(u + lean), f'forearm.{s}': w(f - u)})
    return out



def heel_up(C, a):
    """Ankle position relative to a planted ball of the foot when the heel is lifted a degrees."""
    n = C['foot'] - 5; r, t = math.hypot(n, C['ankle']), math.atan2(C['ankle'], -n) - math.radians(a); return r * math.cos(t), r * math.sin(t)


def plant(C, hip, lean, feet, arms):
    """Feet stay where they are (feet = x of the ball of each foot, R and L); the legs are solved from the hips.
    A heel lifts only when the ankle would otherwise bend past its limit or the leg could not reach."""
    from figure import ik
    p = {**{s: (lean / 3,) for s in SPINE}, **arms}
    for f, x in feet.items():
        for a in range(0, 90):
            dx, dy = heel_up(C, a); ank = (x + dx, dy); knee, over = ik(hip, ank, C['thigh'], C['shin'])
            t = math.degrees(math.atan2(knee[0] - hip[0], hip[1] - knee[1])); sh = math.degrees(math.atan2(ank[0] - knee[0], knee[1] - ank[1]))
            if over <= 0 and -a - sh <= LIMITS['foot'][0][1]: break
        p[f'thigh.{f}'], p[f'shin.{f}'], p[f'foot.{f}'] = (t,), (t - sh,), (-a - sh,)
    return p, solve(C, p, (hip[0], hip[1], 0))
