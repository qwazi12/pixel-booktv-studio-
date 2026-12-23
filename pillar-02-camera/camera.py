"""Pillar 02: a pinhole camera for the pencil characters, and a small test street.

World units are the character units (the man is 96 tall). x right, y up from the ground, z away from the camera.
screen x = W/2 + (x - cam.x) * f / (D + z)      screen y = horizon + (cam.h - y) * f / (D + z)
cam.s is the size of the main plane (z = 0) in frame units per world unit, so f = s * D. The frame is 320 x 180 units.
"""
import math, os, sys
from dataclasses import dataclass
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'pillar-01-figure'))
import pencil as P
from pencil import MAN, WOMAN, Page, pose, stand

W, H = 320, 180
WALL_Z, KERB_Z = 150, -130


@dataclass
class Cam:
    x: float = 0; h: float = 88; s: float = 1; D: float = 500; hor: float = 80

    def k(self, z=0): return self.s * self.D / (self.D + z)
    def pt(self, x, y, z=0):
        k = self.k(z); return W / 2 + (x - self.x) * k, self.hor + (self.h - y) * k


class Shot(Page):
    """One frame: a page plus a camera. q = page pixels per frame unit."""
    def __init__(self, cam, q=6):
        super().__init__(W * q, H * q); self.cam, self.q = cam, q; self.street()

    def plane(self, x=0, z=0, flip=False, fade=1.0, tag=0):
        X, Y = self.cam.pt(x, 0, z); return self.at(X * self.q, Y * self.q, self.cam.k(z) * self.q, flip, fade, tag)

    def seg(self, a, b, dark=.6, fade=.6, tag=0, width=None):
        """A ruled-by-hand line between two frame points, clipped to the page."""
        import cv2
        q = self.q; r = (-300, -300, self.w + 600, self.h + 600)
        ok, p, e = cv2.clipLine(r, tuple(int(max(-1e8, min(1e8, v * q))) for v in a), tuple(int(max(-1e8, min(1e8, v * q))) for v in b))
        if ok:
            self.at(0, 0, 1, False, fade, tag); self.trace([(p[0] + self.PAD, p[1] + self.PAD), (e[0] + self.PAD, e[1] + self.PAD)], dark, width or max(2, round(self.q * .42)), wob=.8)

    def box(self, x0, y0, x1, y1, z, tone=0, fade=.6, tag=0, dark=.7, ang=58, over=.8):
        a, b = self.cam.pt(x0, y1, z), self.cam.pt(x1, y0, z)
        if b[0] < -4 or a[0] > W + 4 or b[1] < -4 or a[1] > H + 4: return
        self.plane(0, z, fade=fade, tag=tag)
        self.part(self.mask([[(x0, y0), (x1, y0), (x1, y1), (x0, y1)]]), tone, outline=False, ang=ang)
        o = over
        for i, (p, e) in enumerate((((a[0] - o, a[1]), (b[0] + o, a[1])), ((b[0], a[1] - o), (b[0], b[1] + o)), ((b[0] + o, b[1]), (a[0] - o, b[1])), ((a[0], b[1] + o), (a[0], a[1] - o)))):
            self.seg(p, e, dark, fade, tag * 10 + i + 1)

    def street(self):
        c, z = self.cam, WALL_Z
        for i in range(-8, 60):                                     # distant roofs, faint
            h = 420 + (i * 97 % 5) * 70
            self.box(i * 260, 0, i * 260 + 262, h, 1500, .08, .3, 5000 + i)
            for j in range(3): self.box(i * 260 + 50 + j * 65, h - 90, i * 260 + 75 + j * 65, h - 45, 1500, 0, .25, 6000 + i * 5 + j)
        for i in range(-3, 16):                                     # shop row
            x, t = i * 220, 100 * (i + 10)
            top = 196 + (i * 53 % 3) * 26
            self.box(x, 0, x + 220, top, z, .06, .55, t); self.seg(c.pt(x, top - 7, z), c.pt(x + 220, top - 7, z), .5, .5, t + 1); self.seg(c.pt(x, 12, z), c.pt(x + 220, 12, z), .5, .5, t + 2)
            if i % 2 == 0:
                self.box(x + 24, 26, x + 128, 100, z, 0, .6, t + 3); self.box(x + 28, 30, x + 124, 96, z, 0, .5, t + 4)
                self.seg(c.pt(x + 28, 46, z), c.pt(x + 124, 46, z), .6, .55, t + 5); self.seg(c.pt(x + 76, 30, z), c.pt(x + 76, 96, z), .6, .6, t + 6)
                for j in range(4): self.box(x + 36 + j * 23, 46, x + 48 + j * 23, 58 + j % 2 * 6, z, .22, .5, t + 10 + j)
                for j in range(8): self.box(x + 18 + j * 14.5, 102, x + 32.5 + j * 14.5, 116, z, .38 * (j % 2), .55, t + 20 + j, over=0)
                for j in range(3): self.seg(c.pt(x + 88 + j * 6, 60 + j * 2, z), c.pt(x + 104 + j * 6, 88 + j * 2, z), .35, .5, t + 30 + j)      # glass
            else:
                for j in range(2):
                    self.box(x + 24 + j * 56, 44, x + 62 + j * 56, 98, z, 0, .55, t + 10 + j); self.box(x + 28 + j * 56, 48, x + 58 + j * 56, 94, z, .16, .5, t + 14 + j)
            self.box(x + 156, 0, x + 198, 104, z, 0, .6, t + 40); self.box(x + 160, 0, x + 194, 100, z, .3, .5, t + 41, ang=90)
            self.box(x + 186, 48, x + 189, 52, z, 0, .7, t + 42, over=.2)
        yw = c.pt(0, 0, z)[1]; near = -c.D * .93                    # ground: joints run to the vanishing point
        self.plane(0, z, tag=1); y = int(yw * self.q) + self.PAD
        if y < self.ink.shape[0]: self.ink[max(0, y):] = 0
        for g in range(-20, 80): self.seg(c.pt(g * 44, 0, z), c.pt(g * 44, 0, max(near, KERB_Z + 14)), .5, .32, 7000 + g)
        for g in (100, 40, -20, -80):
            if g > near: v = c.pt(0, 0, g)[1]; self.seg((-9, v), (W + 9, v), .5, .32, 7200 + g)
        self.seg((-9, yw), (W + 9, yw), .8, .7, 7300)
        if KERB_Z > near:
            y0, y1 = c.pt(0, 0, KERB_Z + 14)[1], c.pt(0, 0, KERB_Z)[1]
            if y1 < H + 4:
                self.at(0, 0, 1, fade=.6, tag=7400); self.part(self.mask([[(-50, -y1 * self.q), (self.w + 50, -y1 * self.q), (self.w + 50, -self.h - 50), (-50, -self.h - 50)]]), .22, outline=False, ang=40)
                for j, v in enumerate((y0, y1)): self.seg((-9, v), (W + 9, v), .8, .7, 7410 + j)

    def lamp(self, x, z=-100, tag=8000):
        for j, (a, b, e, f) in enumerate(((-2.5, 0, 2.5, 190), (-5, 0, 5, 12), (-9, 190, 9, 194))): self.box(x + a, b, x + e, f, z, .8, 1, tag + j, .9)

    def shadow(self, x, z=0, r=17):
        """Contact shadow: flat hatching under the feet."""
        c = self.cam; ry = max(1.5, r * min(.5, c.h / c.D)); self.plane(x, z, tag=8100)
        m = self.mask([[(r * math.cos(i * math.pi / 12), ry * math.sin(i * math.pi / 12)) for i in range(24)]]); self.hatch(m, .5, 40)

    def person(self, C, x, view='side', J=None, z=0, flip=False, n=1, hands=('open', 'open'), held=None, **face):
        """n = drawing number, so each new drawing gets its own hand-made wobble."""
        self.shadow(x, z); self.plane(x, z, flip, tag=n * 100 + (1 if C is MAN else 2))
        if view == 'side': P.side(self, C, J or stand(C), hands[0], hands[1], held, **face)
        else: P.standing(self, C, view, **face)

    def scarf(self, x, y, mode='ground', t=0):
        """Drawn relative to the current origin: on the ground, hanging, or trailing."""
        pts = dict(ground=[(-13, 0), (-10, 3.2), (-4, 2.2), (0, 5), (5, 3), (9, 3.8), (14, .8), (9, -1.6), (2, -1), (-6, -2)],
                   held=[(-1.6, 2.6), (1.9, 2.8), (2.6, -5), (4.2, -13), (5.4, -22), (.6, -23), (-1.6, -14), (-2.4, -6)],
                   trail=[(2, 1.5), (-7, 3 + 1.5 * math.sin(t)), (-15, 1 + 2.5 * math.sin(t + 1)), (-25, 3 + 3 * math.sin(t + 2)), (-26, -2 + 3 * math.sin(t + 2)), (-15, -4 + 2.5 * math.sin(t + 1)), (-7, -2.5), (2, -2)])[mode]
        Q = [(x + a, y + b) for a, b in pts]; self.shape(Q, .72, dark=.95, ang=-35)
        if self.K > 3.5:
            if mode == 'held':
                for a in (0, 1.8, 3.4): self.line([(x + a, y - 20.5), (x + a + .3, y - 24.6)], .8)
                self.line([(x + .2, y - 1), (x + .6, y - 9), (x + 2, y - 17)], .8)
            elif mode == 'ground': self.line([(x - 9, y + 1), (x - 2, y + .6), (x + 5, y + 1.6), (x + 11, y + .8)], .8)
