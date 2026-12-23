"""Pillar 01: two original characters on one shared body system. Numbers and joints only; pencil.py draws them.

Units: the man is 96 tall, y up from the ground, figures face right.
Proportions and foot positions come from REFERENCE-BREAKDOWN.md.
"""
import math

# ---- characters ---------------------------------------------------------
MAN = dict(
    name='Man', H=96, head=13.25, thigh=24.4, shin=22.3, ankle=5.4, foot=12.5,
    upper=16.5, fore=14.0, hand=7.5, neck=28.6, sh_drop=4.0, hip_c=49.7, bob=2.2,
    shoulder_w=24.0, hip_w=17.0, step=9, lean=2.0, twist=1.6, sway=0.5)
WOMAN = dict(
    name='Woman', H=90, head=12.85, thigh=22.9, shin=21.05, ankle=5.0, foot=11.5,
    upper=15.0, fore=13.0, hand=6.8, neck=27.0, sh_drop=3.8, hip_c=46.6, bob=2.1,
    shoulder_w=20.5, hip_w=18.5, step=9, lean=1.0, twist=1.2, sway=1.2)

# ---- walk: measured foot path, eight drawings ---------------------------
# (heel or toe x in units of one drawing's travel, foot angle, pivot)
def leg_pose(C, ph):
    s, L, A = C['step'], C['foot'], C['ankle']
    heel0 = 1.45 * s                      # heel ahead of the body centre at contact
    if ph <= 3:                           # planted: slides back exactly one step per drawing
        ang = 18 if ph == 0 else 0
        hx = heel0 - ph * s
        a = math.radians(ang)
        return (hx + 2.4 * math.cos(a) - A * math.sin(a), 2.4 * math.sin(a) + A * math.cos(a)), ang, (hx, 0)
    if ph == 4:                           # toe still planted, heel peeling
        ang, tx = -14, heel0 - 4 * s + L
        a = math.radians(ang)
        hx, hy = tx - L * math.cos(a), -L * math.sin(a)
        return (hx + 2.4 * math.cos(a) - A * math.sin(a), hy + 2.4 * math.sin(a) + A * math.cos(a)), ang, (tx, 0)
    k = C['H'] / 87
    ax, ay, ang = {5: (-19.5, 11.5, -58), 6: (-6.5, 12.0, -48), 7: (8.5, 7.0, 8)}[ph]
    return (ax * k, ay * k), ang, None


ARM = {4: (16, 44), 5: (10, 30), 6: (0, 12), 7: (-9, -4), 0: (-14, -6), 1: (-11, -3), 2: (-2, 9), 3: (9, 30)}
HIP = {0: 0.0, 1: 0.05, 2: 1.0, 3: 0.5}


def ik(h, a, l1, l2):
    dx, dy = a[0] - h[0], a[1] - h[1]
    d = math.hypot(dx, dy)
    over = d - (l1 + l2)
    d = min(d, l1 + l2 - 1e-3)
    al = math.acos((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d))
    t = math.atan2(dy, dx) + al           # knee bends forward
    return (h[0] + l1 * math.cos(t), h[1] + l1 * math.sin(t)), over


def pose(C, f):
    """Joints for drawing f (0..7). Near leg starts as the rear leg."""
    near, far = (f + 4) % 8, f % 8
    hy = C['hip_c'] + C['bob'] * HIP[f % 4]
    hip = (-0.6, hy)
    J = dict(hip=hip, legs={}, arms={})
    le = math.radians(C['lean'])
    J['neck'] = (hip[0] + C['neck'] * math.sin(le), hy + C['neck'] * math.cos(le))
    for n, ph, sgn in (('near', near, 1), ('far', far, -1)):
        ank, ang, piv = leg_pose(C, ph)
        fwd = {0: 1, 1: .6, 2: 0, 3: -.6, 4: -1, 5: -.6, 6: 0, 7: .6}[ph]
        h = (hip[0] + fwd * 0.8, hy)
        knee, over = ik(h, ank, C['thigh'], C['shin'])
        J['legs'][n] = dict(hip=h, knee=knee, ankle=ank, ang=ang, piv=piv, over=over, ph=ph)
        u, w = ARM[ph]
        sh = (J['neck'][0] - 1.0 - fwd * C['twist'], J['neck'][1] - C['sh_drop'])
        el = (sh[0] + C['upper'] * math.sin(math.radians(u)), sh[1] - C['upper'] * math.cos(math.radians(u)))
        wr = (el[0] + C['fore'] * math.sin(math.radians(w)), el[1] - C['fore'] * math.cos(math.radians(w)))
        J['arms'][n] = dict(sh=sh, el=el, wr=wr, ang=w)
    return J


def foot_poly(C, ank, ang):
    a = math.radians(ang); c, s = math.cos(a), math.sin(a); L, A = C['foot'], C['ankle']
    P = [(-2.6, -A), (L - 3.2, -A), (L - 2.4, -A + 1.2), (L - 3.4, -A + 2.8), (3.6, 0.6), (2.6, 2.4), (-2.6, 2.4), (-3.0, -A + 2)]
    return [(ank[0] + x * c - y * s, ank[1] + x * s + y * c) for x, y in P]


def stand(C):
    """Neutral side pose: feet under the hips, arms hanging."""
    J = pose(C, 2)
    hy = C['hip_c'] + C['bob']
    for n, dx in (('near', -1.5), ('far', 1.8)):
        ank = (dx, C['ankle'])
        h = (-0.6, hy)
        k, o = ik(h, ank, C['thigh'], C['shin'])
        J['legs'][n] = dict(hip=h, knee=k, ankle=ank, ang=0, piv=None, over=o, ph=2)
        sh = (J['neck'][0] - 1, J['neck'][1] - C['sh_drop'])
        el = (sh[0] - .8, sh[1] - C['upper']); wr = (el[0] + 2, el[1] - C['fore'])
        J['arms'][n] = dict(sh=sh, el=el, wr=wr, ang=10)
    return J


