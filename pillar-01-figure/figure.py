"""Pillar 01: two original characters on one shared body system.

All lengths are native pixels, y up from the ground, figures face right.
Proportions and foot positions come from REFERENCE-BREAKDOWN.md.
"""
import math
import numpy as np
from PIL import Image, ImageDraw

SS = 8  # supersampling used only to rasterise shapes


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def ramp(light, base, shade, line):
    return dict(l=rgb(light), b=rgb(base), s=rgb(shade), k=rgb(line))


INK = rgb('1d1a26')
# ---- characters ---------------------------------------------------------
MAN = dict(
    name='Man', H=96, head=13.25, thigh=24.4, shin=22.3, ankle=5.4, foot=12.5,
    upper=16.5, fore=14.0, hand=7.5, neck=28.6, sh_drop=4.0, hip_c=49.7, bob=2.2,
    shoulder_w=24.0, hip_w=17.0, step=9, lean=2.0, twist=1.6, sway=0.5,
    skin=ramp('b87950', '99603f', '74432f', '4a2925'), hair=rgb('231c25'), hair_l=rgb('43353c'), beard=rgb('3c2a2c'),
    top=ramp('d98a3f', 'bf6d31', '93492b', '5a2b26'), inner=ramp('f2e6cf', 'e2d2b4', 'bfa88b', '7f6b5c'),
    legs=ramp('5b6b5c', '46564c', '334139', '20292a'), shoe=ramp('8a5a3c', '643d2f', '452a28', '2a1a1f'), band=rgb('bf6d31'))
WOMAN = dict(
    name='Woman', H=90, head=12.85, thigh=22.9, shin=21.05, ankle=5.0, foot=11.5,
    upper=15.0, fore=13.0, hand=6.8, neck=27.0, sh_drop=3.8, hip_c=46.6, bob=2.1,
    shoulder_w=20.5, hip_w=18.5, step=9, lean=1.0, twist=1.2, sway=1.2,
    skin=ramp('d99a6c', 'bd7d56', '945641', '5f3431'), hair=rgb('2a1a20'), hair_l=rgb('5a3230'), beard=rgb('2a1a20'),
    top=ramp('4fa39a', '33827f', '235f64', '173c47'), inner=ramp('f6ead0', 'e8d6b2', 'c4aa88', '85705c'),
    legs=ramp('e8c65e', 'd3a742', 'a77a36', '6b4a2e'), shoe=ramp('f3efe6', 'dcd5ca', 'aaa2a3', '4e4854'), band=rgb('dd5a45'))

# ---- hand-placed head sprites -------------------------------------------
HEADS = {
 ('Man', 'side'): """..hhhhhhhh...
.hhHHHHhhhh..
.hhhHhhhhhh..
.hhhhhhhsss..
.hhhhhhssss..
.bbhhssssss..
.bbsssssmmm..
.bdsdssswks..
..dddsssssss.
..ddbssssss..
...bbbssbbb..
...dbbbbmmb..
....bbbbbb...
......bbb....""",
 ('Man', 'front'): """..hhhhhhhh..
.hhhHHHHhhh.
.hhhhhhhhhh.
.hhsssssshh.
.bssssssssb.
.bmmmssmmmb.
dsswksskwssd
ddssssssssdd
.dsssddsssd.
.bssssssssb.
.bbbbbbbbbb.
..bbmmmmbb..
..bbbbbbbb..
...bbbbbb...""",
 ('Man', 'back'): """..hhhhhhhh..
.hhhHHHHhhh.
.hhhhhhhhhh.
.hhhhhhhhhh.
.hhhhhhhhhh.
.hhhhhhhhhh.
.bbhhhhhhbb.
dbbbbbbbbbbd
dbbbbbbbbbbd
.dbbbbbbbbd.
.dssssssssd.
..dssssssd..
..dddddddd..""",
 ('Man', 'q'): """..hhhhhhhh..
.hhHHHHhhhh.
.hhhhhhhhhh.
.hhhhsssssh.
.bbhsssssss.
.bbssmmmsmm.
.dssswkssks.
.ddsssssssss
..dbssssssd.
..bbsssssss.
..bbbbbbbbb.
...bbbbmmmb.
...dbbbbbb..
.....bbbb...""",
 ('Woman', 'side'): """.hhhh........
hhHHhh.......
hhhhhh.......
.hhhhhhhh....
..hhhHHhhhh..
.hhhhhhhhhhh.
.hhhTTTTTTTT.
.hhhhhhsssss.
.hhhhhsssss..
..hhdsssssmm.
..hhssssswks.
..dddsssssss.
...ddsssssss.
...gdsssssm..
....ddsssss..
......dsss...""",
 ('Woman', 'front'): """....hhhh....
...hhHHhh...
...hhhhhh...
...hhhhhh...
..hhhHHhhh..
.hhhhhhhhhh.
.hTTTTTTTTh.
.hhsssssshh.
.hssssssssh.
.hsmmssmmsh.
.dswksskwsd.
.dssssssssd.
.gsssddsssg.
..ssssssss..
..dssmmssd..
...dssssd...""",
 ('Woman', 'back'): """....hhhh....
...hhHHhh...
...hhhhhh...
...hhhhhh...
..hhhHHhhh..
.hhhhhhhhhh.
.hTTTTTTTTh.
.hhhhhhhhhh.
.hhhhhhhhhh.
.hhhhhhhhhh.
.dhhhhhhhhd.
.dhhhhhhhhd.
.g.hhhhhh.g.
...dsssd....""",
 ('Woman', 'q'): """...hhhh.....
..hhHHhh....
..hhhhhh....
..hhhhhhhh..
.hhhhHHhhhh.
.hhhhhhhhhh.
.hhTTTTTTTT.
.hhhhssssss.
.hhhsssssss.
.hhsssmmsmm.
..hssswkssks
..ddssssssss
..gdssssssd.
...dsssssss.
...ddsssmms.
.....dssss..""",
}


class Canvas:
    def __init__(self, w, h, ox, ground):
        self.w, self.h, self.ox, self.g = w, h, ox, ground
        self.px = np.zeros((h, w, 3), np.uint8)
        self.a = np.zeros((h, w), bool)

    def mask(self, polys=(), circles=()):
        im = Image.new('L', (self.w * SS, self.h * SS), 0)
        d = ImageDraw.Draw(im)
        t = lambda p: ((p[0] + self.ox) * SS, (self.g - p[1]) * SS)
        for p in polys:
            d.polygon([t(q) for q in p], fill=255)
        for (c, r) in circles:
            x, y = t(c)
            d.ellipse([x - r * SS, y - r * SS, x + r * SS, y + r * SS], fill=255)
        return np.asarray(im.resize((self.w, self.h), Image.BOX)) > 127

    def limb(self, pts, radii):
        polys, circ = [], list(zip(pts, radii))
        for (p, r), (q, s) in zip(circ, circ[1:]):
            a = math.atan2(q[1] - p[1], q[0] - p[0]) + math.pi / 2
            c, n = math.cos(a), math.sin(a)
            polys.append([(p[0] + c * r, p[1] + n * r), (q[0] + c * s, q[1] + n * s), (q[0] - c * s, q[1] - n * s), (p[0] - c * r, p[1] - n * r)])
        return self.mask(polys, circ)

    def part(self, m, c, shade=2, light=1, far=False, line=True):
        """Paint a part: dark line only where it overlaps something, then flat tones."""
        if line:
            e = np.zeros_like(m)
            e[1:] |= m[:-1]; e[:-1] |= m[1:]; e[:, 1:] |= m[:, :-1]; e[:, :-1] |= m[:, 1:]
            self.px[e & ~m & self.a] = c['k']
        base, dark = (c['s'], c['k']) if far else (c['b'], c['s'])
        self.px[m] = base
        if shade:
            back = np.zeros_like(m); back[:, shade:] = m[:, :-shade]
            self.px[m & ~back] = dark
        if light and not far:
            fr = np.zeros_like(m); fr[:, :-light] = m[:, light:]
            self.px[m & ~fr] = c['l']
        self.a |= m

    def sprite(self, rows, x, top, pal):
        for j, r in enumerate(rows.split('\n')):
            for i, ch in enumerate(r):
                X, Y = int(round(x + self.ox)) + i, int(round(self.g - top)) + j
                if ch != '.' and 0 <= X < self.w and 0 <= Y < self.h:
                    self.px[Y, X] = pal[ch]; self.a[Y, X] = True

    def image(self, bg=None):
        out = np.dstack([self.px, self.a.astype(np.uint8) * 255])
        im = Image.fromarray(out, 'RGBA')
        if bg is None:
            return im
        b = Image.new('RGBA', im.size, bg + (255,)); b.alpha_composite(im)
        return b.convert('RGB')


def pal(C):
    return dict(h=C['hair'], H=C['hair_l'], b=C['beard'], s=C['skin']['b'], d=C['skin']['s'], w=rgb('f3ead8'), k=INK,
                m=C['skin']['k'], T=C['band'], g=rgb('e8c65e'))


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


def side_leg(cv, C, L, far):
    man = C['name'] == 'Man'
    cv.part(cv.mask([foot_poly(C, L['ankle'], L['ang'])]), C['shoe'], shade=3, light=0, far=far)
    r = (5.6, 3.9, 3.1) if man else (6.0, 4.4, 3.4)
    end = (L['ankle'][0] + (L['knee'][0] - L['ankle'][0]) * .08, L['ankle'][1] + (L['knee'][1] - L['ankle'][1]) * .08)
    cv.part(cv.limb([L['hip'], L['knee'], end], r), C['legs'], shade=2, light=0, far=far)


def side_arm(cv, C, A, far):
    man = C['name'] == 'Man'
    d = math.radians(A['ang'] + 6); t = (math.sin(d), -math.cos(d))
    hx = lambda k: (A['wr'][0] + t[0] * k, A['wr'][1] + t[1] * k)
    cv.part(cv.limb([hx(0.5), hx(C['hand'] * .45), hx(C['hand'] - 1.4)], (1.5, 1.9, 1.3)), C['skin'], shade=1, light=0, far=far)
    r = (3.5, 2.9, 2.4) if man else (2.9, 2.4, 2.1)
    cv.part(cv.limb([A['sh'], A['el'], A['wr']], r), C['top'], shade=2 if man else 1, light=1, far=far)


def side_torso(cv, C, J):
    man = C['name'] == 'Man'
    h, n = J['hip'], J['neck']
    ax = (n[0] - h[0], n[1] - h[1])
    def row(t, back, front):
        c = (h[0] + ax[0] * t, h[1] + ax[1] * t)
        return (c[0] - back, c[1]), (c[0] + front, c[1])
    def shape(rows):
        q = [row(*r) for r in rows]
        return cv.mask([[p[0] for p in q] + [p[1] for p in q][::-1]])
    if man:
        cv.part(cv.limb([(h[0] - .3, h[1] - 1), (h[0], h[1] + 5)], (6.0, 5.4)), C['legs'], light=0, line=False)
        cv.part(shape([(.78, 0, 6.6), (.93, 0, 4.6), (1.0, 0, 3.0)]), C['inner'], shade=0)
        cv.part(shape([(-.08, 6.8, 6.2), (.2, 6.1, 6.0), (.5, 6.2, 6.8), (.72, 7.0, 6.9), (.88, 6.2, 5.2), (1.02, 3.6, 2.2)]), C['top'], shade=2)
        cv.part(shape([(.93, 3.8, 1.6), (1.07, 3.4, 2.4)]), C['top'], shade=1)
    else:
        cv.part(cv.limb([(h[0] - 1.2, h[1] - 1.5), (h[0] - .6, h[1] + 5), (h[0], h[1] + 9.5)], (6.6, 5.6, 5.0)), C['legs'], light=0, line=False)
        cv.part(shape([(.36, 4.0, 4.6), (.6, 3, 6.2), (.9, 2, 4.0), (1.0, 2, 2)]), C['inner'], shade=0)
        cv.part(shape([(.31, 5.2, 4.4), (.52, 5.3, 5.2), (.7, 5.8, 5.6), (.86, 5.4, 3.8), (1.0, 3.0, 1.6)]), C['top'], shade=2)


def neck_head(cv, C, base, view, top):
    man = C['name'] == 'Man'
    dx = {'side': 0.6, 'q': 0.4}.get(view, 0)
    r = 2.9 if man else 2.2
    if view in ('front', 'back'):
        r += .4
    cv.part(cv.limb([(base[0], base[1] - 1), (base[0] + dx, base[1] + 5)], (r, r)), C['skin'], shade=2, light=0)
    rows = HEADS[(C['name'], view)]
    w = len(rows.split('\n')[0])
    bun = 0 if man else 3
    cv.sprite(rows, base[0] + dx - w / 2 + (0.6 if view == 'side' else 0), top + bun, pal(C))


def draw_side(cv, C, J):
    side_arm(cv, C, J['arms']['far'], True)
    side_leg(cv, C, J['legs']['far'], True)
    side_leg(cv, C, J['legs']['near'], False)
    side_torso(cv, C, J)
    neck_head(cv, C, J['neck'], 'side', J['neck'][1] + C['H'] - (C['hip_c'] + C['bob'] + C['neck'] * math.cos(math.radians(C['lean']))))
    side_arm(cv, C, J['arms']['near'], False)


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


def draw_flat(cv, C, view):
    """Front, back and three-quarter standing views."""
    man = C['name'] == 'Man'
    q = view == 'q'
    fx = .84 if q else 1.0
    hy = C['hip_c'] + C['bob']; ny = hy + C['neck']
    sw = C['shoulder_w'] / 2 * fx; hw = C['hip_w'] / 2 * fx
    off = 1.0 if q else 0
    r_sh = 3.4 if man else 2.8
    def arm(s, far):
        sh = (s * (sw - r_sh) , ny - C['sh_drop'])
        a = math.radians(9 if man else 7)
        el = (sh[0] + s * C['upper'] * math.sin(a), sh[1] - C['upper'] * math.cos(a))
        b = math.radians(4)
        wr = (el[0] + s * C['fore'] * math.sin(b) + (1.2 if q else 0), el[1] - C['fore'] * math.cos(b))
        cv.part(cv.limb([wr, (wr[0] + s * .3, wr[1] - C['hand'] * .5), (wr[0], wr[1] - C['hand'] + 1.4)], (1.5, 2.0, 1.3)), C['skin'], shade=1, light=0, far=far)
        cv.part(cv.limb([sh, el, wr], (r_sh, 2.8, 2.4) if man else (r_sh, 2.4, 2.1)), C['top'], shade=1, light=1 if not far else 0, far=far)
    def leg(s, far):
        x = s * hw * .5; ax = s * (hw * .5 + .8)
        if view == 'back':
            f = [(ax - 2.7, 0), (ax + 2.7, 0), (ax + 2.5, 5), (ax - 2.5, 5)]
        elif q:
            f = [(ax - 3, 0), (ax + 7, 0), (ax + 7, 2), (ax + 3, 5), (ax - 2.8, 6)]
        else:
            f = [(ax - 2.8 + s * .8, 0), (ax + 2.8 + s * .8, 0), (ax + 2.9 + s * .5, 2.6), (ax + 2.2, 6), (ax - 2.2, 6), (ax - 2.9 + s * .5, 2.6)]
        cv.part(cv.mask([f]), C['shoe'], shade=2, light=0, far=far)
        r = (hw * .5 + .3, 3.8, 3.2) if man else (hw * .5 + .4, 4.2, 3.6)
        cv.part(cv.limb([(x, hy - 2), (s * (hw * .5 + .4), C['ankle'] + C['shin']), (ax, C['ankle'] + 1.5)], r), C['legs'], shade=2, light=0, far=far)
    def shape(rows, cx=0):
        return cv.mask([[(cx - w, y) for y, w in rows] + [(cx + w, y) for y, w in rows[::-1]]])
    if q:
        arm(1, True)
    leg(1, q); leg(-1, False)
    wy = hy + C['neck'] * .32
    if man:
        cv.part(shape([(hy - 3, hw), (hy + 4, hw - .4)]), C['legs'], light=0, line=False)
        rows = [(hy - 2.4, hw + .7), (wy, sw * .72), (ny - 9, sw * .84), (ny - 3.2, sw * .86), (ny + .2, 4.2)]
        cv.part(shape(rows), C['top'], shade=2)
        if view != 'back':
            c = 2.2 if q else 0
            cv.part(cv.mask([[(c - 3.0, ny + 1), (c + 3.0, ny + 1), (c + 2.1, hy - 2.6), (c - 2.1, hy - 2.6)]]), C['inner'], shade=0, light=0)
            cv.part(cv.mask([[(c - 4.6, ny + 1.6), (c - 1.8, ny + .8), (c - 2.6, ny - 5.5), (c - 5, ny - 3)]]), C['top'], shade=0, light=1)
            cv.part(cv.mask([[(c + 4.6, ny + 1.6), (c + 1.8, ny + .8), (c + 2.6, ny - 5.5), (c + 5, ny - 3)]]), C['top'], shade=0, light=1)
    else:
        cv.part(shape([(hy - 3, hw), (hy + 1.5, hw), (wy, sw * .60), (wy + 3, sw * .60)]), C['legs'], light=0, line=False)
        rows = [(wy + .6, sw * .66), (ny - 9, sw * .80), (ny - 3.4, sw * .84), (ny + .2, 3.2)]
        cv.part(shape(rows), C['top'], shade=2)
        if view != 'back':
            c = 1.8 if q else 0
            cv.part(cv.mask([[(c - 2.8, ny + .6), (c + 2.8, ny + .6), (c + 2.4, wy + .6), (c - 2.4, wy + .6)]]), C['inner'], shade=0, light=0)
    if not q:
        arm(1, False)
    arm(-1, False)
    neck_head(cv, C, (off, ny), view, C['H'])
