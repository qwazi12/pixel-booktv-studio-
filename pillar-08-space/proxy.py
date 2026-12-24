"""Grey views of the world: a small depth-buffered renderer, so what hides what is decided by geometry and not by hand."""
import math
import cv2, numpy as np
from space import V, axes, norm, smooth

QUADS = ((0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0))
LIGHT = norm(V(-.35, .8, -.45))


class View:
    def __init__(self, eye, look, fov, w=960, h=540):
        self.eye, self.w, self.h = eye, w, h; self.f = norm(look - eye); up = V(0, 1, 0) if abs(self.f[1]) < .98 else V(0, 0, 1)
        self.r = norm(np.cross(up, self.f)); self.u = np.cross(self.f, self.r); self.k = h / 2 / math.tan(math.radians(fov / 2))
        self.Z = np.zeros((h, w)); self.face = np.zeros((h, w), int); self.owner = np.zeros((h, w), int); self.tone = np.full((h, w), 255.0); self.n = 0; self.ids = {}; self.dim = 1.0; self.rain = []

    def cam(self, p): d = p - self.eye; return V(np.dot(d, self.r), np.dot(d, self.u), np.dot(d, self.f))
    def pt(self, p):
        c = self.cam(p); return None if c[2] < .05 else (self.w / 2 + c[0] * self.k / c[2], self.h / 2 - c[1] * self.k / c[2], c[2])

    def poly(self, P, owner, tone, edge=True):
        C = [self.cam(p) for p in P]; out = []; near = .06
        for a, b in zip(C, C[1:] + C[:1]):
            if a[2] >= near: out.append(a)
            if (a[2] >= near) != (b[2] >= near): out.append(a + (b - a) * (near - a[2]) / (b[2] - a[2]))
        if len(out) < 3: return
        S = [(self.w / 2 + c[0] * self.k / c[2], self.h / 2 - c[1] * self.k / c[2], 1 / c[2]) for c in out]; self.n += 1
        o = self.ids.setdefault(owner, len(self.ids) + 1); tone = tone * self.dim
        for i in range(1, len(S) - 1): self._tri(S[0], S[i], S[i + 1], o, tone)

    def _tri(self, a, b, c, o, tone):
        x0, x1 = max(0, int(min(a[0], b[0], c[0]))), min(self.w, int(max(a[0], b[0], c[0])) + 2); y0, y1 = max(0, int(min(a[1], b[1], c[1]))), min(self.h, int(max(a[1], b[1], c[1])) + 2)
        D = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if x0 >= x1 or y0 >= y1 or abs(D) < 1e-9: return
        X = np.arange(x0, x1) + .5; Y = (np.arange(y0, y1) + .5)[:, None]
        u = ((X - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (Y - a[1])) / D; v = ((b[0] - a[0]) * (Y - a[1]) - (X - a[0]) * (b[1] - a[1])) / D
        q = a[2] + u * (b[2] - a[2]) + v * (c[2] - a[2]); Z = self.Z[y0:y1, x0:x1]; m = (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6) & (q > Z)
        Z[m] = q[m]; self.face[y0:y1, x0:x1][m] = self.n; self.owner[y0:y1, x0:x1][m] = o; self.tone[y0:y1, x0:x1][m] = tone

    def box(self, C, owner, tone):
        m = sum(C) / 8
        for q in QUADS:
            P = [C[i] for i in q]; n = norm(np.cross(P[1] - P[0], P[2] - P[0]))
            if np.dot(n, P[0] - m) < 0: n = -n
            if np.dot(n, P[0] - self.eye) < 0: self.poly(P, owner, tone * (.80 + .20 * max(0, np.dot(n, LIGHT))))

    def bone(self, a, b, ra, rb, owner, tone, wide=None, flat=1.0):
        d = norm(b - a); s = wide if wide is not None else (V(1, 0, 0) if abs(d[0]) < .9 else V(0, 0, 1)); s = norm(s - d * np.dot(s, d)); q = np.cross(d, s)
        self.box([p + s * r * i + q * r * j * flat for p, r in ((a, ra), (b, rb)) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], owner, tone)

    def image(self):
        g = self.tone.copy(); e = np.zeros(g.shape, bool); f, o = self.face, self.owner
        e[:, 1:] |= f[:, 1:] != f[:, :-1]; e[1:] |= f[1:] != f[:-1]; g[e] = np.minimum(g[e], 120)
        e[:] = False; e[:, 1:] |= o[:, 1:] != o[:, :-1]; e[1:] |= o[1:] != o[:-1]; e = cv2.dilate(e.astype(np.uint8), np.ones((2, 2))) > 0; g[e] = 35
        for x0, y0, x1, y1, q in self.rain:
            x, y = int((x0 + x1) / 2), int((y0 + y1) / 2)
            if 0 <= x < self.w and 0 <= y < self.h and q > self.Z[y, x]: g8 = float(g[y, x]); cv2.line(g, (int(x0), int(y0)), (int(x1), int(y1)), g8 + (45 if g8 < 185 else -45), 1, cv2.LINE_AA)
        return cv2.cvtColor(np.clip(g, 0, 255).astype(np.uint8), cv2.COLOR_GRAY2BGR)


def actor(v, sc, id, t, only=None):
    a = sc.actors[id]
    if not a.on[0] <= t <= a.on[1]: return
    J = a.body(t); H = a.h; tone = a.d.get('tone', 120); r, f = J['r'], J['f']; put = lambda n, *z, **k: v.bone(*z, id + '.' + n, k.pop('tone', tone), **k)
    put('torso', J['hip'] - J['spine'] * H * .02, J['neck'], H * .085, H * .105, wide=r, flat=.62)
    put('head', J['neck'], J['neck'] + J['spine'] * H * .03, H * .03, H * .03); put('head', J['head'] - J['hu'] * H * .058, J['head'] + J['hu'] * H * .07, H * .042, H * .046, wide=J['hr'], flat=1.15)
    hr, hu, hf = J['hr'], J['hu'], J['hf']; n = J['head'] + hf * H * .052; put('head', n - hu * .015, n + hf * .035 - hu * .015, H * .012, H * .006)
    sm = smooth(a.d['smile'], t) if a.d.get('smile') else 0; e = H * .0045                                   # stand-in face: eyes, and a mouth whose corners can rise
    for g in (-1, 1): q = n + hr * g * H * .021 + hu * H * .014; put('face', q - hr * H * .007, q + hr * H * .007, e, e, tone=30); q = n - hu * H * .033; put('face', q, q + hr * g * H * .021 + hu * H * (.014 * sm - .003), e, e, tone=30)
    for s in 'LR':
        shade = tone + (18 if s == 'L' else -12)
        put('legs', J['hip' + s], J['knee' + s], H * .043, H * .032, tone=shade); put('legs', J['knee' + s], J['ank' + s], H * .032, H * .022, tone=shade)
        put('feet', J['heel' + s] + V(0, .02, 0), J['toe' + s], H * .022, H * .018, tone=shade - 25, wide=r); put('feet', J['ank' + s], J['heel' + s] * .7 + J['toe' + s] * .3, H * .021, H * .021, tone=shade - 25)
        put('arms', J['sh' + s], J['el' + s], H * .027, H * .022, tone=shade); put('arms', J['el' + s], J['hand' + s], H * .022, H * .016, tone=shade); put('hands', J['hand' + s] - V(0, .035, 0), J['hand' + s] + V(0, .035, 0), H * .02, H * .02, tone=shade + 30)
    if a.d.get('bag'):
        side = -r * H * .13; low = J['hip'] + side + V(0, .02, 0) - f * .05                              # strap: own right shoulder to own left hip
        if a.sit(t) > 0: low = low + (J['hip'] + side * 1.35 + V(0, .03, 0) - low) * a.sit(t)          # it rests on the bench beside him
        v.bone(low - V(0, .12, 0), low + V(0, .12, 0), .16, .16, id + '.bag', tone - 45, wide=f, flat=.4)
        top = J['shR'] - r * H * .035 + J['spine'] * H * .035; mid = (top + low + V(0, .12, 0)) / 2
        for g in (1, -1): m = mid + f * g * H * .10; v.bone(top + f * g * H * .062, m, .02, .02, id + '.bag', tone - 45, wide=r, flat=.4); v.bone(m, low + V(0, .12, 0), .02, .02, id + '.bag', tone - 45, wide=r, flat=.4)


def prop(v, sc, id, t):
    p = sc.blocking['props'][id]; P, d = sc.prop(id, t); L = p['length']; o = sc.value(p['open'], t); v.bone(P - d * .06, P + d * L, .013, .010, id, 40); v.bone(P - d * .06, P + d * .10, .022, .022, id, 30)
    top = P + d * L; s = norm(np.cross(d, V(.3, .1, 1))); q = np.cross(d, s); R = .045 + (p['radius'] - .045) * o; drop = .62 * (1 - o) + .24 * o; n = 8
    ring = [top - d * drop + (s * math.cos(i * 2 * math.pi / n) + q * math.sin(i * 2 * math.pi / n)) * R for i in range(n)]
    for i in range(n): v.poly([top, ring[i], ring[(i + 1) % n]], id, 85 + 12 * (i % 2))


def rainfall(v, sc, t, amount, n=1500, tile=16.0, tall=7.0, speed=7.5):
    """Streaks at fixed places in the world. An open canopy keeps them off whoever is under it."""
    D = np.random.default_rng(7).random((n, 3))[:int(n * amount)]; e = v.eye + v.f * V(1, 0, 1) * 7; dry = []
    for id, p in sc.blocking.get('props', {}).items():
        if p.get('open') and p['keys'][0]['t'] <= t and sc.value(p['open'], t) > .05: P, d = sc.prop(id, t); dry.append((P + d * p['length'], p['radius'] * sc.value(p['open'], t)))
    for x, y, z in D:
        p = V(e[0] + (x * tile - e[0]) % tile - tile / 2, (y * tall - speed * t) % tall - .1, e[2] + (z * tile - e[2]) % tile - tile / 2)
        if any(p[1] < c[1] and np.linalg.norm((p - c)[[0, 2]]) < r for c, r in dry): continue
        a, b = v.pt(p), v.pt(p + V(.03, .26, 0))
        if a and b and a[2] > 1.2: v.rain.append((a[0], a[1], b[0], b[1], 1 / a[2]))

def render(sc, t, w=960, h=540, shot=None, eye=None, look=None, fov=None, skip=(), only=None):
    own = eye is None
    if own: eye, look, fov = sc.camera(shot or sc.shot(t), t)
    v = View(eye, look, fov, w, h); S = sc.blocking.get('states', {}); v.dim = .42 + .58 * sc.value('light', t) if 'light' in S else 1.0
    if only is None:
        sky = 85 + 135 * sc.value('sky', t) if 'sky' in sc.blocking.get('states', {}) else 235; v.tone[:] = sky
        sun = sc.world.get('sun')
        if sun and sc.value('sun', t) > 0:
            a, el = math.radians(sun['azimuth']), math.radians(-3 + sc.value('sun', t) * sun['height']); c = v.pt(eye + V(math.sin(a) * math.cos(el), math.sin(el), math.cos(a) * math.cos(el)) * 1000)
            if c: 
                m = v.tone.astype(np.float32).copy(); cv2.circle(m, (int(c[0]), int(c[1])), int(h * .05), 255, -1); cv2.circle(m, (int(c[0]), int(c[1])), int(h * .05), 90, 2); v.tone = m.astype(float)
        for g in sc.world['ground']: v.poly([V(x, g['y'], z) for x, z in g['poly']], g['id'], g['tone'])
    for o in sc.world['objects']:
        if o['id'] in skip or (only and o['id'] not in only): continue
        for p in o['parts']: 
            tone = p.get('tone', 170); g = p.get('glow')
            if g: tone = (tone + (255 - tone) * sc.value(g, t)) / (v.dim if sc.value(g, t) > .5 else 1)          # a lit lamp does not darken with the evening
            v.box(sc.part_corners(o, p, t), o['id'] + ('.' + p['name'] if p.get('name') else ''), tone)
    for a in sc.actors:
        if a not in skip and (not only or a in only): actor(v, sc, a, t)
    for p in sc.blocking.get('props', {}):
        if p in skip or (only and p not in only): continue
        if sc.blocking['props'][p]['keys'][0]['t'] <= t: prop(v, sc, p, t)
    if own and only is None and sc.value('rain', t) > 0: rainfall(v, sc, t, sc.value('rain', t))
    return v

def owned(v, name):
    """Pixels belonging to a thing or to one part of it."""
    k = [n for o, n in v.ids.items() if o == name or o.startswith(name + '.')]; return np.isin(v.owner, k) if k else np.zeros(v.owner.shape, bool)
