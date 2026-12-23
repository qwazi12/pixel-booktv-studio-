"""Step 0.8: the drawing layer. Every mark is a stroke or a filled shape with its own weight, kept in a named pass.

A Plate is a white page. Nothing here knows about people: solids go in, strokes come out, and any pass can be saved alone or as SVG.
Page space is pixels, y down. Form space is x to the page right, y up, z toward us.
"""
import math, os, sys
_h = os.path.dirname(os.path.abspath(__file__))
for _p in ('pillar-01-figure', 'pillar-05-face-and-shoulders', 'pillar-06-body'): sys.path.insert(0, os.path.join(_h, '..', _p))
import numpy as np
import cv2
from PIL import Image
from scipy.ndimage import gaussian_filter1d
from skimage.morphology import skeletonize
from skimage.measure import find_contours

FAR = -90.0
LEAD = 24                                                            # darkest grey a stroke reaches
PASSES = ('rough', 'construct', 'contour', 'detail', 'tone')
_GR = cv2.GaussianBlur(np.random.default_rng(3).random((1024, 1024)).astype(np.float32), (0, 0), .8); _GR = (_GR - _GR.mean()) / _GR.std()


def curve(P, n=10, closed=False):
    """A smooth line through a few points."""
    P = np.asarray(P, float); m = len(P)
    if m < 3 and not closed: return np.linspace(P[0], P[-1], n)
    g = (lambda i: P[i % m]) if closed else (lambda i: P[i] if 0 <= i < m else 2 * P[0] - P[1] if i < 0 else 2 * P[-1] - P[-2])
    t = np.linspace(0, 1, n, endpoint=False)[:, None]; o = []
    for i in range(m if closed else m - 1): a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2); o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    return np.concatenate(o + ([] if closed else [P[-1:]]))


def even(P, step):
    """The same line with evenly spaced points."""
    P = np.asarray(P, float); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    if s[-1] < 1e-6: return P[:1]
    t = np.linspace(0, s[-1], max(2, int(s[-1] / step) + 1)); return np.stack([np.interp(t, s, P[:, i]) for i in range(P.shape[1])], 1)


def settle(X, eps, sharp=40, mix=.55):
    """Give a line the hand's habit: nearly straight runs that change direction at corners, where the pen lifts. Returns the separate runs."""
    X = np.asarray(X, float)
    if len(X) < 6: return [X]
    shut = np.linalg.norm(X[0] - X[-1]) < 3; V = cv2.approxPolyDP(X.astype(np.float32)[:, None], eps, False)[:, 0]; idx = [0]
    for v in V[1:-1]: k = idx[-1] + int(np.argmin(np.linalg.norm(X[idx[-1]:] - v, axis=1))); idx += [k] if k > idx[-1] else []
    idx.append(len(X) - 1); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]); Lx = np.stack([np.interp(s, s[idx], X[idx, k]) for k in (0, 1)], 1); Y = X * (1 - mix) + Lx * mix; cut = [0]
    for a, b, c in zip(idx, idx[1:], idx[2:]):
        u, v = X[b] - X[a], X[c] - X[b]; t = math.degrees(math.acos(np.clip(u @ v / max(1e-6, np.linalg.norm(u) * np.linalg.norm(v)), -1, 1)))
        if t > sharp: cut.append(b)
    cut.append(len(X) - 1); out = []
    for a, b in zip(cut, cut[1:]):
        P = Y[a:b + 1]
        if len(P) > 3: g = min(3.0, len(P) / 8); Q = np.stack([gaussian_filter1d(P[:, k], g, mode='nearest') for k in (0, 1)], 1); Q[0], Q[-1] = P[0], P[-1]; out.append(Q)
    return out


class Plate:
    def __init__(self, w, h, ss=3): self.w, self.h, self.ss, self.ops = w, h, ss, []

    def fill(self, polys, grey, layer='detail'):
        """polys: closed outlines (holes included). grey: 0 paper .. 1 lead."""
        polys = [np.asarray(p, float) for p in polys if len(p) > 2]
        if polys: self.ops.append(('fill', layer, polys, grey))

    def stroke(self, P, w, dark=1.0, layer='contour', taper=(1, 1), body=None, seed=0):
        """One pencil line. taper: how much each end thins. body: extra weight along it (0..1 position in, factor out)."""
        P = even(P, 1.6)
        if len(P) < 3: return
        n = len(P); t = np.linspace(0, 1, n); L = n * 1.6; e = min(.45, max(.12, 9 * w / L)); f = np.ones(n)
        if taper[0]: f *= 1 - taper[0] * (1 - np.clip(t / e, 0, 1) ** .6) * .85
        if taper[1]: f *= 1 - taper[1] * (1 - np.clip((1 - t) / e, 0, 1) ** .6) * .85
        g = np.random.default_rng([seed, n]); f *= 1 + .10 * np.interp(t, np.linspace(0, 1, 7), g.normal(0, 1, 7).clip(-1.5, 1.5))
        if body is not None: f *= body(t) if callable(body) else np.interp(t, np.linspace(0, 1, len(body)), body)
        self.ops.append(('stroke', layer, P, np.maximum(w * f, 1.9), dark))

    def ink(self, layers=None):
        """Paint the passes in order. Returns 0..1 ink."""
        s = self.ss; A = np.zeros((self.h * s, self.w * s), np.uint8); q = []; pt = lambda P: np.round((P * s) * 16).astype(np.int32)
        def flush():
            for d, P, w in sorted(q, key=lambda v: v[0]):
                c = int(255 * min(1, d)); X = pt(P); W = np.maximum(1, np.round(w * s)).astype(int); i = 0
                while i < len(X) - 1:
                    j = i + 1
                    while j < len(X) - 1 and W[j] == W[i]: j += 1
                    cv2.polylines(A, [X[i:j + 1]], False, c, int(W[i]), cv2.LINE_8, 4); i = j
            q.clear()
        for o in self.ops:
            if layers and o[1] not in layers and not (o[0] == 'fill' and o[3] == 0): continue
            if o[0] == 'fill': flush(); cv2.fillPoly(A, [pt(p) for p in o[2]], int(255 * o[3]), cv2.LINE_8, 4)
            elif o[4] < 0: flush(); d = -o[4]; q.append((d, o[2], o[3])); flush()      # a light strand laid over a dark mass
            else: q.append((o[4], o[2], o[3]))
        flush(); a = cv2.resize(A, (self.w, self.h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
        g = np.tile(_GR, (self.h // 1024 + 1, self.w // 1024 + 1))[:self.h, :self.w]
        b = cv2.GaussianBlur(a, (0, 0), .75); return np.clip((b + .11 * g * (b > .04) - .30) / .34, 0, 1)      # a dry pen: the edge of the line is rough, its middle is solid

    def image(self, layers=None): return Image.fromarray(np.repeat((255 - self.ink(layers) * (255 - LEAD)).astype(np.uint8)[..., None], 3, 2))

    def svg(self, path, layers=None):
        """Editable: one group per pass, one path per mark."""
        out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}">']; hexa = lambda d: '#' + f'{int(255 - min(1, abs(d)) * (255 - LEAD)):02x}' * 3; cur = None; r = lambda P: 'M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in P)
        for o in self.ops:
            if layers and o[1] not in layers: continue
            if o[1] != cur: out.append(('</g>' if cur else '') + f'<g class="{o[1]}">'); cur = o[1]
            if o[0] == 'fill': out.append(f'<path fill="{hexa(o[3])}" fill-rule="evenodd" d="{"".join(r(p) + "Z" for p in o[2])}"/>'); continue
            P, w = o[2][::2] if len(o[2]) > 6 else o[2], o[3][::2] if len(o[2]) > 6 else o[3]; d = np.gradient(P, axis=0); n = np.stack([-d[:, 1], d[:, 0]], 1) / np.maximum(1e-6, np.linalg.norm(d, axis=1))[:, None] * w[:, None] / 2; out.append(f'<path fill="{hexa(o[4])}" d="{r(np.concatenate([P + n, (P - n)[::-1]]))}Z"/>')
        open(path, 'w').write('\n'.join(out + (['</g>'] if cur else []) + ['</svg>']))


# ---- solids to lines ------------------------------------------------------
def trace_paths(E, near=2.5):
    """Thin a mask of edge samples to lines, then follow them. Lines that meet and carry on in the same direction become one stroke."""
    S = skeletonize(E); H, W = S.shape; pts = set(zip(*np.nonzero(S)))
    N8 = [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)]
    def nb(p):
        o = [(p[0] + a, p[1] + b) for a, b in N8 if (p[0] + a, p[1] + b) in pts]; s = [q for q in o if q[0] == p[0] or q[1] == p[1]]      # skip a diagonal that a straight step already covers
        return s + [q for q in o if q not in s and not any(abs(q[0] - r[0]) + abs(q[1] - r[1]) == 1 for r in s)]
    deg = {p: nb(p) for p in pts}; node = {p for p, n in deg.items() if len(n) != 2}; seen, out = set(), []
    def walk(a, b):
        P = [a, b]
        while P[-1] not in node:
            n = [q for q in deg[P[-1]] if q != P[-2]]
            if not n or n[0] == P[0]: P += n[:1]; break
            P.append(n[0])
        return P
    for a in node:
        for b in deg[a]:
            if (a, b) in seen: continue
            P = walk(a, b); seen.add((a, b)); seen.add((P[-1], P[-2])); out.append(np.array(P, float))
    used = set(map(tuple, np.concatenate(out).astype(int))) if out else set()
    for p in pts - used:
        if p in used: continue
        P = walk(p, deg[p][0]) if deg[p] else [p]; used |= set(P)
        if len(P) > 4: out.append(np.array(P, float))
    out = [p for p in out if len(p) > 1]; ends = []
    for i, p in enumerate(out):
        m = min(len(p) - 1, 9)
        for e, (q, d) in enumerate(((p[0], p[0] - p[m]), (p[-1], p[-1] - p[-1 - m]))): ends.append((i, e, q, d / max(1e-6, np.linalg.norm(d))))
    if len(ends) > 1:
        Q, D = np.array([e[2] for e in ends]), np.array([e[3] for e in ends]); dist = np.linalg.norm(Q[:, None] - Q[None], axis=-1); al = -(D @ D.T); idx = np.array([e[0] for e in ends]); ok = (dist < near) & (al > .72) & (idx[:, None] != idx[None]); C = sorted([(-al[a, b] + dist[a, b] * .05, a, b) for a, b in zip(*np.nonzero(ok)) if a < b]); mate = {}
        for _, a, b in C:
            if a not in mate and b not in mate: mate[a] = b; mate[b] = a
        done, joined = set(), []
        for start in [i for i in range(len(ends)) if i not in mate] + list(range(len(ends))):
            i = ends[start][0]
            if i in done: continue
            P = []; e = start
            while True:
                i, side = ends[e][0], ends[e][1]
                if i in done: break
                done.add(i); P.append(out[i] if side == 0 else out[i][::-1]); o = 2 * i + (1 - side)
                if o not in mate: break
                e = mate[o]
            joined.append(np.concatenate(P))
        out = joined
    return out


class Scene:
    """Solids seen together on one plate, with K page pixels to a unit and (ox, oy) as the origin on the page."""
    def __init__(self, plate, ox, oy, K, box, s=None, seed=1):
        self.pl, self.ox, self.oy, self.K, self.seed = plate, ox, oy, K, seed; self.s = s = s or float(np.clip(K, 13, 26)); x0, y0, x1, y1 = box
        self.box = box; self.H, self.W = int((y1 - y0) * s) + 1, int((x1 - x0) * s) + 1; self.Z = np.full((self.H, self.W), FAR, np.float32); self.who = np.zeros((self.H, self.W), np.int16); self.names = ['']; self.T = {}
        self.pen = float(np.clip(1.34 * K ** .42, 1.5, 6.0))        # weight of an ordinary contour here

    def put(self, name, F, around, r, M=np.eye(3), pivot=(0, 0, 0), place=(0, 0, 0), steps=80, slack=.86, size=1.0):
        """F: distance to the solid in its own space. around: page-space points it surrounds, r: reach past them."""
        P = np.atleast_2d(np.asarray(around, float)); s = self.s; x0, _, _, y1 = self.box; M = M.astype(np.float32); pv, pw = np.asarray(pivot, np.float32), np.asarray(place, np.float32); self.names.append(name); self.T[name] = (M / size, M * size, pv, pw)
        j0, j1 = max(0, int((P[:, 0].min() - r - x0) * s)), min(self.W, int((P[:, 0].max() + r - x0) * s) + 1); i0, i1 = max(0, int((y1 - P[:, 1].max() - r) * s)), min(self.H, int((y1 - P[:, 1].min() + r) * s) + 1)
        if j1 <= j0 or i1 <= i0: return self
        X, Y = np.meshgrid(x0 + np.arange(j0, j1) / s, y1 - np.arange(i0, i1) / s); xy = np.stack([X.ravel(), Y.ravel()], 1).astype(np.float32); hi, lo = float(P[:, 2].max() + r), float(P[:, 2].min() - r)
        z = np.full(len(xy), hi, np.float32); live = np.arange(len(xy)); done = np.zeros(len(xy), bool)
        for _ in range(steps):
            d = F((np.column_stack([xy[live], z[live]]) - pw) @ (M / size) + pv) * size; z[live] -= d * slack; hit = d < .012; done[live[hit]] = True; live = live[~hit & (z[live] > lo)]
            if not len(live): break
        d = np.where(done, z, FAR).reshape(X.shape); a, w = self.Z[i0:i1, j0:j1], self.who[i0:i1, j0:j1]; m = d > a; w[m] = len(self.names) - 1; a[m] = d[m]; return self

    def own(self, name):
        """Where a solid shows, and the point in its own space under every sample."""
        x0, _, _, y1 = self.box; X, Y = np.meshgrid(x0 + np.arange(self.W) / self.s, y1 - np.arange(self.H) / self.s); M, _, pv, pw = self.T[name]
        return self.who == self.names.index(name), (np.stack([X, Y, self.Z], -1).astype(np.float32) - pw) @ M + pv

    def out(self, P, name):
        """Own space to page-space units."""
        _, M, pv, pw = self.T[name]; return (np.asarray(P, np.float32) - pv) @ M.T + pw

    def px(self, Q): Q = np.asarray(Q, float); return np.stack([self.ox + Q[..., 0] * self.K, self.oy - Q[..., 1] * self.K], -1)

    def grid_px(self, ij): x0, _, _, y1 = self.box; return np.stack([self.ox + (x0 + ij[:, 1] / self.s) * self.K, self.oy - (y1 - ij[:, 0] / self.s) * self.K], 1)

    def seen(self, Q, tol=.4, only=None):
        """Which page-space points are in front."""
        x0, _, _, y1 = self.box; i = np.round((y1 - Q[:, 1]) * self.s).astype(int); j = np.round((Q[:, 0] - x0) * self.s).astype(int); ok = (i >= 0) & (j >= 0) & (i < self.H) & (j < self.W); i, j = i.clip(0, self.H - 1), j.clip(0, self.W - 1); v = ok & (Q[:, 2] > self.Z[i, j] - tol) & (self.who[i, j] > 0)
        return v if only is None else v & (self.who[i, j] == self.names.index(only))

    def outline(self, m, soft=.9, up=1):
        """Closed page outlines of a mask."""
        a = cv2.GaussianBlur(np.pad(m.astype(np.float32), 2), (0, 0), soft); return [self.grid_px(c - 2) for c in find_contours(a, .5) if len(c) > 6]

    def paper(self): self.pl.fill(self.outline(self.who > 0, .6), 0, 'contour')

    def contours(self, lab, soft=(), dark=.95, layer='contour', gap=.3, weight=1.0, light=(-.6, .8), least=.5, eps=.13):
        """The line work of the solids: wherever one surface passes in front of another, and along borders between the labelled areas.
        lab: area number under every sample. soft: pairs of labels whose border is not drawn. Weight follows how deep the overlap is and which side is in shade."""
        Z, s = self.Z, self.s; J = np.zeros(Z.shape, np.float32); S = np.zeros(Z.shape, np.float32)
        for ax in (0, 1):
            d = np.diff(Z, axis=ax); a = np.abs(d); pad = [(0, 0), (0, 0)]; pad[ax] = (1, 1); q = np.pad(a, pad, constant_values=0); lo = q[:-2] if ax == 0 else q[:, :-2]; hi = q[2:] if ax == 0 else q[:, 2:]; e = a - 2.2 * np.minimum(lo, hi); e = np.where(e > gap, np.minimum(a, 12), 0)
            A, B = (lab[:-1], lab[1:]) if ax == 0 else (lab[:, :-1], lab[:, 1:]); b = (A != B) & (e == 0)
            for u, v in soft: b &= ~(((A == u) & (B == v)) | ((A == v) & (B == u)))
            front = d < 0                                            # the nearer sample carries the line
            for t, sl in ((front, (slice(None, -1), slice(None)) if ax == 0 else (slice(None), slice(None, -1))), (~front, (slice(1, None), slice(None)) if ax == 0 else (slice(None), slice(1, None)))):
                J[sl] = np.maximum(J[sl], np.where(t, e, 0)); S[sl] = np.maximum(S[sl], np.where(t, b, 0))
        E = (J > 0) | (S > 0); E = cv2.morphologyEx(E.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8)) > 0; DJ = cv2.dilate(J, np.ones((5, 5)))
        L = np.array(light) / np.linalg.norm(light); lines = []
        for P in trace_paths(E):
            if len(P) < least * s: continue
            ij = P.astype(int); j = gaussian_filter1d(DJ[ij[:, 0], ij[:, 1]], 4, mode='nearest'); shut = np.linalg.norm(P[0] - P[-1]) < 2.5 and len(P) > 20; m = 'wrap' if shut else 'nearest'; g = max(1.2, .085 * s); Q = np.stack([gaussian_filter1d(P[:, k], g, mode=m) for k in (0, 1)], 1)
            if not shut: Q[0], Q[-1] = P[0], P[-1]
            if shut: Q = np.concatenate([Q, Q[:2]]); j = np.concatenate([j, j[:2]])
            X = self.grid_px(Q); t = np.gradient(X, axis=0); n = np.stack([t[:, 1], -t[:, 0]], 1) / np.maximum(1e-6, np.linalg.norm(t, axis=1))[:, None]; c = np.clip(ij.shape[0], 1, None)
            io = np.clip(ij + np.round(np.stack([-n[:len(ij), 1] * -3, n[:len(ij), 0] * 3], 1)).astype(int), 0, [self.H - 1, self.W - 1]); out = np.where(Z[io[:, 0], io[:, 1]] < Z[ij[:, 0], ij[:, 1]] - .2, 1, -1); out = np.concatenate([out, out[:len(X) - len(out)]]) if len(out) < len(X) else out[:len(X)]
            sh = -(n * out[:, None]) @ np.array([L[0], -L[1]]); w = np.clip((.70 + .22 * np.clip(j / 2.5, 0, 1) + .13 * gaussian_filter1d(sh, 6)) * weight, .5, 1.15); k0 = 0; g = np.random.default_rng([self.seed, len(lines), len(X)])
            for R in settle(X, eps * self.K):
                a = np.argmin(np.linalg.norm(X - R[0], axis=1)); b = a + len(R); ww = w[a:b] if b - a > 2 and b <= len(w) else w; n = len(R); k = n
                if n > 9 * self.s and g.random() < .6: k = int(n * g.uniform(.3, .7))      # the pen leaves the paper for a moment on a long line
                for u, v in ((0, k), (k + max(2, int(.28 * self.s)), n)) if k < n else ((0, n),):
                    if v - u > 3: self.pl.stroke(R[u:v], self.pen, dark, layer, (.45, .45), ww[int(u * len(ww) / n):max(2, int(v * len(ww) / n))], self.seed + len(lines))
            lines.append(X)
        return lines

    def on(self, P, name, w=.6, dark=.8, layer='detail', taper=(1, 1), body=None, tol=.4, only=None, keep=None, bend=True):
        """A line lying on a solid. The stretches that are hidden are left out."""
        P = even(curve(P) if bend and 2 < len(P) < 40 else P, .10); Q = self.out(P, name); v = self.seen(Q, tol, only)
        if keep is not None: v &= keep(P)
        X = self.px(Q[:, :2]); n = len(X); i = 0
        while i < n:
            j = i
            while j < n and v[j]: j += 1
            if j - i > 3:
                f = None
                if body is not None: u = np.linspace(i / n, j / n, 24); f = np.interp(u, np.linspace(0, 1, len(body)), body)
                self.pl.stroke(X[i:j], self.pen * w, dark, layer, (taper[0] if i == 0 else .5, taper[1] if j == n else .5), f, self.seed + i + int(abs(P[0]).sum() * 37) % 9973)
            i = max(j, i + 1)

    def lie(self, P, only, w=.6, taper=(1, 1), bend=True, tol=1.1):
        """A line given in page space, drawn where the named solids are the ones in front. only: one name or several."""
        P = even(curve(P) if bend and 2 < len(P) < 40 else P, .10); ids = [self.names.index(n) for n in ([only] if isinstance(only, str) else only) if n in self.names]; x0, _, _, y1 = self.box; i = np.round((y1 - P[:, 1]) * self.s).astype(int).clip(0, self.H - 1); j = np.round((P[:, 0] - x0) * self.s).astype(int).clip(0, self.W - 1); v = np.isin(self.who[i, j], ids) & (np.abs(P[:, 2] - self.Z[i, j]) < tol); X = self.px(P[:, :2]); n = len(X); a = 0
        while a < n:
            b = a
            while b < n and v[b]: b += 1
            if b - a > 4: self.pl.stroke(X[a:b], self.pen * w, 1, 'detail', (taper[0] if a == 0 else .4, taper[1] if b == n else .4), None, self.seed + a)
            a = max(b, a + 1)

    def normals(self, blur=.25):
        w = self.who > 0; z = cv2.GaussianBlur(np.where(w, self.Z, self.Z[w].min() if w.any() else 0), (0, 0), blur * self.s); k = self.s / 8
        n = np.stack([-cv2.Sobel(z, cv2.CV_32F, 1, 0) * k, cv2.Sobel(z, cv2.CV_32F, 0, 1) * k, np.ones_like(z)], -1); return n / np.linalg.norm(n, axis=-1, keepdims=True)

    def hatch(self, m, field, w=.36, dark=.5, layer='tone', least=.7, seed=0, ragged=.35):
        """Shading: a few strokes along the levels of a field that is fixed to the form, so it bends with the surface. Ends are uneven."""
        if not m.any(): return
        f = np.where(m, field, 0).astype(np.float32); g = np.random.default_rng(seed + self.seed)
        i, j = np.where(m); i0, i1, j0, j1 = max(0, i.min() - 2), i.max() + 3, max(0, j.min() - 2), j.max() + 3; mm = m[i0:i1, j0:j1]
        for c in find_contours(np.cos(np.pi * field[i0:i1, j0:j1].astype(float)), 0, mask=mm):
            c = c + (i0, j0); n = len(c)
            if n < least * self.s: continue
            a, b = g.random(2) * ragged; c = c[int(a * n * .5):n - int(b * n * .5)]
            if len(c) > 5: self.pl.stroke(self.grid_px(np.stack([gaussian_filter1d(c[:, k], 2.5, mode='nearest') for k in (0, 1)], 1)), self.pen * w, dark, layer, (.6, 1), None, len(c))
