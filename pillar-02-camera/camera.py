"""Pillar 02: a pinhole camera for the Pillar 01 characters, plus larger faces for close shots.

World units are the character units (the man is 96 tall). x right, y up from the ground, z away from the camera.
screen x = W/2 + (x - cam.x) * f / (D + z)      screen y = horizon + (cam.h - y) * f / (D + z)
cam.s is the size of the main plane (z = 0) in native pixels per unit, so f = s * D.
"""
import math, os, sys
from dataclasses import dataclass
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'pillar-01-figure'))
import numpy as np
from PIL import Image, ImageDraw
import figure as F
from figure import MAN, WOMAN, rgb, ramp

W, H = 320, 180                                    # provisional native frame, x6 = 1920x1080
Q = 4
RED = ramp('e8604c', 'c93f3a', '96293a', '561c30')
WHITE, INK = rgb('f3ead8'), F.INK


@dataclass
class Cam:
    x: float = 0; h: float = 88; s: float = 1; D: float = 500; hor: float = 80

    def k(self, z=0): return self.s * self.D / (self.D + z)
    def pt(self, x, y, z=0):
        k = self.k(z); return W / 2 + (x - self.x) * k, self.hor + (self.h - y) * k


def smooth(P, n=6):
    """Closed Catmull-Rom curve through hand-placed points."""
    out, m = [], len(P)
    for i in range(m):
        a, b, c, d = P[i - 1], P[i], P[(i + 1) % m], P[(i + 2) % m]
        for j in range(n):
            t = j / n
            out.append(tuple(.5 * (2 * b[q] + (c[q] - a[q]) * t + (2 * a[q] - 5 * b[q] + 4 * c[q] - d[q]) * t * t + (3 * b[q] - a[q] - 3 * c[q] + d[q]) * t ** 3) for q in (0, 1)))
    return out


class Shot(F.Canvas):
    """Figure canvas that draws straight into the frame at the camera's scale."""
    def __init__(self, C, cam, x, z=0, flip=False, look=0, down=0, brow=0, smile=0):
        super().__init__(W, H, 0, 0)
        self.C, self.k, self.flip = C, cam.k(z), flip
        self.sx, self.sy = cam.pt(x, 0, z)
        if flip: self.sx = W - self.sx
        self.look, self.down, self.brow, self.smile = look, down, brow, smile

    def mask(self, polys=(), circles=()):
        im = Image.new('L', (W * Q, H * Q), 0); d = ImageDraw.Draw(im)
        t = lambda p: ((self.sx + p[0] * self.k) * Q, (self.sy - p[1] * self.k) * Q)
        for p in polys: d.polygon([t(q) for q in p], fill=255)
        for c, r in circles:
            x, y = t(c); r *= self.k * Q; d.ellipse([x - r, y - r, x + r, y + r], fill=255)
        return np.asarray(im.resize((W, H), Image.BOX)) > 127

    def part(self, m, c, shade=2, light=1, far=False, line=True):
        if not m.any(): return
        g = lambda v: max(1, round(v * self.k)) if v else 0
        super().part(m, c, min(g(shade), 14), min(g(light * .8), 6), far, line)

    def flat(self, P, col, curve=True):
        m = self.mask([smooth(P) if curve else P]); self.px[m] = col; self.a |= m

    def sprite(self, rows, x, top, pal):
        view = next(v for (n, v), r in F.HEADS.items() if n == self.C['name'] and r is rows)
        w = len(rows.split('\n')[0]); man = self.C['name'] == 'Man'
        cx = x + w / 2 - (.6 if view == 'side' else 0); chin = top - (0 if man else 3) - self.C['head']
        T = lambda P: [(cx + a, chin + b) for a, b in P]
        (self.side if view == 'side' else self.front)(T, man)

    def front(self, T, man):
        C = self.C; sk = C['skin']; big = self.k > 2.2
        hair = dict(l=C['hair_l'], b=C['hair'], s=C['hair'], k=F.INK)
        if not man:
            self.part(self.mask([smooth(T([(-2.6, 12), (-3, 14.4), (-1.6, 16.2), (1.6, 16.2), (3, 14.4), (2.6, 12)]))]), hair, 0, 0)
            self.part(self.mask([smooth(T([(-5.1, 5), (-5.3, 9), (-3.8, 12.5), (0, 13.2), (3.8, 12.5), (5.3, 9), (5.1, 5), (0, 4)]))]), hair, 0, 0)
        for s in (-1, 1):
            self.part(self.mask([smooth(T([(s * 4.2, 7.6), (s * 5.4, 7.7), (s * 5.3, 5.8), (s * 4.3, 5)]))]), sk, 0, 0)
        w = 4.7 if man else 4.4
        j = 3.0 if man else 2.2
        self.part(self.mask([smooth(T([(-w, 9.6), (-w, 6), (-w * .88, 3), (-j, .7), (0, 0), (j, .7), (w * .88, 3), (w, 6), (w, 9.6), (0, 12)]))]), sk, 1, .5)
        if man:
            self.flat(T([(-4.7, 6.3), (-4.6, 3.2), (-3.1, .5), (0, -.35), (3.1, .5), (4.6, 3.2), (4.7, 6.3), (3.9, 4.4), (2.4, 4.0), (0, 4.25), (-2.4, 4.0), (-3.9, 4.4)]), C['beard'])
            self.flat(T([(-5, 6.6), (-5.1, 10.4), (-3.9, 12.7), (0, 13.3), (3.9, 12.7), (5.1, 10.4), (5, 6.6), (4.3, 9.4), (2.8, 10.5), (-2.8, 10.5), (-4.3, 9.4)]), C['hair'])
            if big: self.flat(T([(-2.8, 12), (0, 12.6), (2.6, 12.1), (0, 11.9)]), C['hair_l'])
        else:
            self.flat(T([(-5, 6), (-5, 10), (-3.6, 12.7), (0, 13.2), (3.6, 12.7), (5, 10), (5, 6), (4.0, 8.6), (2.4, 9.7), (-2.4, 9.7), (-4.0, 8.6)]), C['hair'])
            self.flat(T([(-4.9, 9.4), (-3.4, 10.4), (0, 10.8), (3.4, 10.4), (4.9, 9.4), (4.7, 10.7), (3.2, 11.6), (0, 12), (-3.2, 11.6), (-4.7, 10.7)]), C['band'])
            for s in (-1, 1): self.flat(T([(s * 4.9, 5.1), (s * 5.5, 4.6), (s * 4.9, 4.1), (s * 4.4, 4.6)]), rgb('e8c65e'))
        for s in (-1, 1):
            e = s * 2.15; ey = 6.75; o = .62 - .15 * self.smile
            self.flat(T([(e - 1.15, ey), (e, ey + o), (e + 1.15, ey), (e, ey - o)]), WHITE)
            px, py = e + self.look * .5, ey - self.down * .3
            r = .5
            self.flat(T([(px - r, py), (px, py + r + .05), (px + r, py), (px, py - r)]), INK)
            self.flat(T([(e - 1.3, ey + .15), (e, ey + o + .3), (e + 1.3, ey + .15), (e, ey + o - .05)]), sk['k'])
            if big: self.flat(T([(px + .1, py + .35), (px + .34, py + .35), (px + .34, py + .12), (px + .1, py + .12)]), WHITE, False)
            b = ey + 1.45 + self.brow * .55
            self.flat(T([(e - 1.45, b - (.0 if s > 0 else .3)), (e, b + .55), (e + 1.45, b - (.3 if s > 0 else .0)), (e, b + .0)]), C['hair'])
        self.flat(T([(-.3, 6.1), (.1, 6.1), (-.1, 4.9), (-.85, 4.75)]), sk['s'])
        self.flat(T([(-.95, 4.75), (0, 4.45), (.95, 4.75), (0, 4.65)]), sk['s'])
        my, m = 2.75, self.smile
        lip = sk['k'] if not man else rgb('8a4a40')
        self.flat(T([(-1.55 - .35 * m, my + .5 * m), (0, my + .12 - .25 * m), (1.55 + .35 * m, my + .5 * m), (0, my - .42 - .45 * m)]), lip)
        if big and not man: self.flat(T([(-.7, 2.0 - .3 * m), (0, 2.15 - .3 * m), (.7, 2.0 - .3 * m), (0, 1.8 - .3 * m)]), sk['s'])

    def side(self, T, man):
        C = self.C; sk = C['skin']
        hair = dict(l=C['hair_l'], b=C['hair'], s=C['hair'], k=F.INK)
        if not man:
            self.part(self.mask([smooth(T([(-5.6, 11.4), (-6.2, 13.6), (-4.8, 15.4), (-2.4, 15.2), (-1.4, 13), (-2.6, 11)]))]), hair, 0, 0)
        self.part(self.mask([smooth(T([(3.5, 10.6), (4.15, 9), (4.0, 7.7), (4.5, 6.5), (5.5, 5.2), (4.45, 4.55), (4.75, 3.8), (4.3, 3.1), (4.5, 2.2), (3.9, .5), (2.2, 0), (-.8, 1.7), (-2.6, 4), (-4, 7.5), (-2, 11)]))]), sk, 1, .5)
        if man:
            self.flat(T([(-1.6, 6.6), (-1.6, 3), (-.6, 1.2), (2.2, -.35), (4.2, .3), (4.6, 2.2), (4.2, 3.0), (4.5, 4.35), (3.0, 4.1), (1.2, 3.8), (-.2, 5)]), C['beard'])
            self.flat(T([(4.3, 3.35), (4.6, 2.95), (3.0, 2.95), (3.0, 3.25)]), rgb('8a4a40'))
            self.flat(T([(3.7, 10.2), (3.2, 12.3), (.2, 13.3), (-3.4, 12.5), (-5, 9.6), (-4.6, 6.4), (-3.4, 3.9), (-2.4, 4.6), (-1.7, 7.4), (-.4, 7.6), (.4, 9.8), (2.4, 10.4)]), C['hair'])
        else:
            self.flat(T([(3.8, 10), (3.1, 12.2), (.2, 13.2), (-3.6, 12.6), (-5, 9.6), (-4.4, 6), (-2.6, 4.6), (-1.6, 6.6), (-.4, 8), (1.4, 9.4)]), C['hair'])
            self.flat(T([(4.1, 9.5), (1, 10.4), (-2.4, 11.3), (-4.3, 11.8), (-3.6, 12.6), (-1.2, 12.3), (1.8, 11.4), (3.9, 10.7)]), C['band'])
            self.flat(T([(4.65, 3.35), (4.4, 2.95 + .3 * self.smile), (3.1, 2.95 + .55 * self.smile), (3.3, 3.2 + .4 * self.smile)]), sk['k'])
            self.flat(T([(-1.1, 4.5), (-.5, 4), (-1.1, 3.5), (-1.7, 4)]), rgb('e8c65e'))
        self.part(self.mask([smooth(T([(-1.7, 7.3), (-.6, 7.4), (-.5, 6), (-1.2, 4.7), (-1.9, 5.8)]))]), sk, 0, 0)
        self.flat(T([(2.1, 6.7), (3.0, 7.3), (3.85, 6.9), (3.5, 6.2), (2.8, 6.2)]), WHITE)
        self.flat(T([(3.05, 6.75), (3.4, 7.25), (3.8, 6.75), (3.4, 6.2)]), INK)
        b = 8.2 + .5 * self.brow
        self.flat(T([(1.7, b), (3.0, b + .55), (4.2, b + .1), (3.0, b)]), C['hair'])

    def onto(self, im):
        f = self.image()
        if self.flip: f = f.transpose(Image.FLIP_LEFT_RIGHT)
        im.paste(f, (0, 0), f)


# ---- a small street, built from planes at real depths --------------------
SKY = [rgb(c) for c in ('f3cfa6', 'f0bf9a', 'e6ab93')]
WALL_Z, KERB_Z = 150, -130


def street(cam):
    im = Image.new('RGB', (W, H), SKY[0]); d = ImageDraw.Draw(im)
    def box(x0, y0, x1, y1, z, c):
        a, b = cam.pt(x0, y1, z), cam.pt(x1, y0, z)
        p = [round(a[0]), round(a[1]), round(b[0]) - 1, round(b[1]) - 1]
        if p[2] >= p[0] and p[3] >= p[1] and p[2] >= 0 and p[0] < W: d.rectangle(p, fill=c)
    d.rectangle([0, 0, W, cam.hor * .25], fill=SKY[2]); d.rectangle([0, cam.hor * .25, W, cam.hor * .55], fill=SKY[1])
    for i in range(-8, 60):                                        # distant roofs
        x = i * 260; h = 420 + (i * 97 % 5) * 70
        box(x, 0, x + 262, h, 1500, rgb('c79a95' if i % 2 else 'bd8f90'))
        for j in range(3): box(x + 50 + j * 65, h - 90, x + 75 + j * 65, h - 45, 1500, rgb('e9bfa0'))
    z = WALL_Z
    for i in range(-3, 16):                                        # shop row
        x = i * 220; tone = [('8d88a0', '79748e', 'a29cb1'), ('7f93a0', '6c808f', '95a7b1'), ('9b8a98', '867685', 'af9eab')][i % 3]
        base, dk, lt = map(rgb, tone)
        top = 196 + (i * 53 % 3) * 26
        box(x, 0, x + 220, top, z, base); box(x, top - 7, x + 220, top, z, lt); box(x, 0, x + 220, 12, z, dk); box(x + 217, 0, x + 220, top, z, dk)
        if i % 2 == 0:
            box(x + 24, 26, x + 128, 100, z, rgb('4a4560')); box(x + 28, 30, x + 124, 96, z, rgb('f0c987'))
            box(x + 28, 30, x + 124, 46, z, rgb('c98f63')); box(x + 75, 30, x + 78, 96, z, rgb('4a4560'))
            for j in range(4): box(x + 36 + j * 23, 46, x + 48 + j * 23, 58 + j % 2 * 6, z, rgb(('8f5a55', '5d7d78')[j % 2]))
            for j in range(8): box(x + 18 + j * 14.5, 102, x + 32.5 + j * 14.5, 116, z, rgb(('f0e2c8', '3f6f73')[j % 2]))
        else:
            for j in range(2): box(x + 24 + j * 56, 44, x + 62 + j * 56, 98, z, rgb('4a4560')); box(x + 27 + j * 56, 47, x + 59 + j * 56, 95, z, rgb('b7a7b0'))
        box(x + 156, 0, x + 198, 104, z, rgb('43384c')); box(x + 160, 3, x + 194, 100, z, rgb('6d4a4a')); box(x + 186, 48, x + 189, 52, z, rgb('e8c65e'))
    # ground: horizontal bands by depth, joints along z run to the vanishing point
    yw = cam.pt(0, 0, z)[1]
    d.rectangle([0, round(yw), W, 99999], fill=rgb('cdbda8'))
    near = -cam.D * .93
    for gx in range(-20, 80):
        x = gx * 44; d.line([cam.pt(x, 0, z), cam.pt(x, 0, near)], fill=rgb('bbaa97'))
    for gz in (100, 40, -20, -80):
        if gz > near:
            y = round(cam.pt(0, 0, gz)[1]); d.line([(0, y), (W, y)], fill=rgb('bbaa97'))
    if KERB_Z > near:
        y0, y1 = (round(cam.pt(0, 0, q)[1]) for q in (KERB_Z + 14, KERB_Z))
        d.rectangle([0, y1, W, 99999], fill=rgb('7c7480')); d.rectangle([0, y0, W, max(y0, y1 - 1)], fill=rgb('e2d5c1'))
    d.rectangle([0, round(yw), W, round(yw) + max(1, round(2 * cam.k(z)))], fill=rgb('a8978a'))
    return im


def lamp(im, cam, x, z=-100):
    """Foreground lamp post: nearer than the characters, so it slides faster."""
    d = ImageDraw.Draw(im); c = rgb('2f2a3a')
    for a, b, e, f in ((-2.5, 0, 2.5, 190), (-5, 0, 5, 12), (-9, 190, 9, 194)):
        p, q = cam.pt(x + a, f, z), cam.pt(x + e, b, z)
        if q[0] > p[0]: d.rectangle([round(p[0]), round(p[1]), round(q[0]), round(q[1])], fill=c)


def shadow(im, cam, x, z=0, r=17):
    X, Y = cam.pt(x, 0, z); k = cam.k(z); ry = max(1, r * k * min(.5, cam.h / cam.D))
    ImageDraw.Draw(im).ellipse([X - r * k, Y - ry, X + r * k, Y + ry], fill=rgb('a39184'))


def scarf(im, cam, x, y, z=0, mode='ground', t=0, flip=1):
    """The red scarf: lying on the ground, held out, or trailing from a running hand."""
    P = dict(ground=[(-13, 0), (-10, 3.2), (-4, 2.2), (0, 5), (5, 3), (9, 3.8), (14, .8), (9, -1.6), (2, -1), (-6, -2)],
             held=[(-2, 1.5), (2.5, 1.5), (4, -6), (3, -15), (5, -21), (0, -22), (-1.5, -14), (-3, -6)],
             trail=[(1, 1.5), (-7, 3 + 1.5 * math.sin(t)), (-15, 1 + 2.5 * math.sin(t + 1)), (-25, 3 + 3 * math.sin(t + 2)), (-26, -2 + 3 * math.sin(t + 2)), (-15, -4 + 2.5 * math.sin(t + 1)), (-7, -2.5), (1, -2)])[mode]
    s = Shot(MAN, cam, x, z)
    m = s.mask([smooth([(flip * a, b + y) for a, b in P])]); s.part(m, RED, 1.2, 1)
    s.onto(im)


def person(im, cam, C, x, view='side', J=None, z=0, flip=False, shade=True, **face):
    if shade: shadow(im, cam, x, z)
    s = Shot(C, cam, x, z, flip, **face)
    if view == 'side': F.draw_side(s, C, J or F.stand(C))
    else: F.draw_flat(s, dict(C, sh_drop=C['sh_drop'] + 2) if s.k > 2.2 else C, view)   # softer shoulder slope up close
    s.onto(im)
