"""Solid forms drawn in pencil. A form is a distance function; each page pixel finds the surface, then lines and hatching follow it.

Space: x to the page right when facing us, y up, z toward us. Character units, chin at the origin.
"""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'pillar-01-figure'))
import numpy as np
import cv2
from pencil import Page, smooth, MAN, WOMAN, TONE

FAR = -60.0


def rot(yaw=0, pitch=0, roll=0):
    """yaw + turns the face to page right, pitch + looks up, roll + tips the crown to page right."""
    y, p, r = (math.radians(v) for v in (yaw, pitch, roll))
    Y = np.array([[math.cos(y), 0, math.sin(y)], [0, 1, 0], [-math.sin(y), 0, math.cos(y)]])
    X = np.array([[1, 0, 0], [0, math.cos(p), math.sin(p)], [0, -math.sin(p), math.cos(p)]])
    Z = np.array([[math.cos(r), math.sin(r), 0], [-math.sin(r), math.cos(r), 0], [0, 0, 1]])
    return Z @ Y @ X


# ---- distance functions --------------------------------------------------
def ell(p, c, r):
    r = np.asarray(r, np.float32); q = (p - np.asarray(c, np.float32)) / r; k = np.sqrt((q * q).sum(-1)) + 1e-6
    g = np.sqrt(((q / r) ** 2).sum(-1)) + 1e-6
    return k * (k - 1) / g


def cap(p, a, b, ra, rb):
    a, b = np.asarray(a, np.float32), np.asarray(b, np.float32); d = b - a; t = np.clip(((p - a) @ d) / max(1e-6, d @ d), 0, 1)
    return np.sqrt(((p - a - t[..., None] * d) ** 2).sum(-1)) - (ra + (rb - ra) * t)


def join(a, b, k):
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)


def carve(a, b, k): return -join(-a, b, k)


def view(F, M, box, s, pivot=(0, 0, 0), place=None, steps=60, near=16., slack=.85):
    """Look at form F, turned by M about pivot (which may be moved to place). Returns depth (page z) on a grid of s samples per unit over box (x0, y0, x1, y1)."""
    x0, y0, x1, y1 = box; X, Y = np.meshgrid(np.arange(x0, x1, 1 / s, np.float32), np.arange(y1, y0, -1 / s, np.float32)); pv = np.asarray(pivot, np.float32); pw = pv if place is None else np.asarray(place, np.float32); M = M.astype(np.float32)
    P = np.stack([X.ravel(), Y.ravel()], 1); z = np.full(len(P), near, np.float32); live = np.arange(len(P)); done = np.zeros(len(P), bool)
    for _ in range(steps):
        q = np.column_stack([P[live], z[live]]) - pw; d = F(q @ M + pv)
        z[live] -= d * slack; hit = d < .012; done[live[hit]] = True; live = live[~hit & (z[live] > -near * 1.6)]
        if not len(live): break
    return np.where(done, z, FAR).reshape(X.shape)


class Drawing:
    """Several solids seen together. add() them, then ink() puts them on the page."""
    def __init__(self, pg, box, s=None, tag=1):
        self.pg, self.box, self.s = pg, box, s or min(pg.K, 20); self.Z = None; self.M = {}; self.tag = tag

    def add(self, name, F, M, pivot=(0, 0, 0), place=None):
        d = view(F, M, self.box, self.s, pivot, place)
        if self.Z is None: self.Z = np.full(d.shape, FAR, np.float32); self.who = np.zeros(d.shape, np.int32); self.names = ['']
        self.names.append(name); w = d > self.Z; self.who[w] = len(self.names) - 1; self.Z = np.where(w, d, self.Z); self.M[name] = (M.astype(np.float32), np.asarray(pivot, np.float32), np.asarray(pivot if place is None else place, np.float32))
        return self

    def own(self, name):
        """Mask of a solid, and the form-space position under every sample."""
        x0, y0, x1, y1 = self.box; h, w = self.Z.shape; X, Y = np.meshgrid(x0 + np.arange(w) / self.s, y1 - np.arange(h) / self.s)
        M, pv, pw = self.M[name]; return self.who == self.names.index(name), (np.stack([X, Y, self.Z], -1).astype(np.float32) - pw) @ M + pv

    def up(self, A):
        """Grid array to page pixels."""
        pg = self.pg; k = pg.K / self.s; x0, _, _, y1 = self.box; a, b = pg.px([(x0, y1)])[0]
        T = np.array([[k, 0, a], [0, k, b]], np.float32); return cv2.warpAffine(A.astype(np.float32), T, pg.ink.shape[::-1], flags=cv2.INTER_LINEAR, borderValue=float(FAR) if A is self.Z else 0)

    def mask(self, m): return (np.clip((self.up(cv2.GaussianBlur(m.astype(np.float32), (0, 0), .7)) - .5) * 4 + .5, 0, 1) * 255).astype(np.uint8)

    def cover(self): m = self.mask(self.who > 0); self.pg.ink *= 1 - m / 255.; return m

    def tone(self, m, t, ang=58): self.pg.hatch(self.mask(m), t, ang)

    def shade(self, light=(-.55, .55, .62), at=.30, t=.36):
        z = cv2.GaussianBlur(np.where(self.who > 0, self.Z, self.Z[self.who > 0].min()), (0, 0), .35 * self.s)
        gx, gy = cv2.Sobel(z, cv2.CV_32F, 1, 0, ksize=3) / 8 * self.s, -cv2.Sobel(z, cv2.CV_32F, 0, 1, ksize=3) / 8 * self.s
        n = np.stack([-gx, -gy, np.ones_like(z)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); L = np.array(light) / np.linalg.norm(light)
        d = n @ L; self.pg.hatch(self.mask((d < at) & (self.who > 0)), t, 40)

    def edges(self, dark=.85, width=None, gap=.32, extra=None):
        """Lines where one surface passes in front of another: outside contour, nose over cheek, chin over neck."""
        pg = self.pg; w = width or min(5.0, max(1.8, .95 * math.sqrt(pg.K))); D = self.up(np.where(self.who > 0, self.Z, self.Z[self.who > 0].min() - 3))
        out = self.up((self.who > 0)); D = np.where(out > .5, D, D.max() * 0 + self.Z[self.who > 0].min() - 3).astype(np.float32); r = max(1, int(round(w / 2)))
        k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1)); J = cv2.dilate(D, k) - D; E = np.clip((J - gap) / .35, 0, 1)
        if extra is not None: E = np.maximum(E, extra)
        E = cv2.GaussianBlur(E, (0, 0), .8); h, wd = E.shape; Y, X = np.mgrid[0:h, 0:wd].astype(np.float32)
        for j, (amp, a) in enumerate(((1.0, 1.0), (2.2, .42))):
            g = np.random.default_rng([pg.seed, self.tag, j]); f = lambda: cv2.resize(g.normal(0, 1, (h // 60 + 3, wd // 60 + 3)).astype(np.float32), (wd, h), interpolation=cv2.INTER_CUBIC)
            e = cv2.remap(E, X + f() * amp, Y + f() * amp, cv2.INTER_LINEAR); pr = np.clip(.88 + .16 * f(), .4, 1)
            pg.ink = (1 - (1 - pg.ink) * (1 - np.clip(e * pr * dark * a * pg.fade, 0, .97))).astype(np.float32)

    def spot(self, P, name):
        """Page-space (units) of form-space points, and whether each can be seen."""
        M, pv, pw = self.M[name]; Q = (np.asarray(P, np.float32) - pv) @ M.T + pw; x0, _, _, y1 = self.box
        i = np.clip(((y1 - Q[:, 1]) * self.s).round().astype(int), 0, self.Z.shape[0] - 1); j = np.clip(((Q[:, 0] - x0) * self.s).round().astype(int), 0, self.Z.shape[1] - 1)
        return Q[:, :2], Q[:, 2] > self.Z[i, j] - .30

    def line(self, P, name, dark=.8, width=None, keep=None, **k):
        """A pencil line lying on a solid; hidden stretches are left out."""
        n = max(2, int(np.sum(np.linalg.norm(np.diff(P, axis=0), axis=1)) * 6)); P = np.asarray(P, np.float32)
        s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); t = np.linspace(0, s[-1], n); P = np.stack([np.interp(t, s, P[:, i]) for i in range(3)], 1)
        Q, see = self.spot(P, name)
        if keep is not None: see = see & keep(P)
        i = 0
        while i < n:
            j = i
            while j < n and see[j]: j += 1
            if j - i > 1: self.pg.trace(self.pg.px(Q[i:j]), dark, width, wob=k.get('wob', .5))
            i = max(j, i + 1)
