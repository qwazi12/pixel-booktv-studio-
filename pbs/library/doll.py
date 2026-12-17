# Paper-doll characters on the v3 engine (rules 2, 5, 11, 13 in docs/RULES.md).
# The head is drawn once and locked (PixelLab: "fixed head" keeps the face the same in every frame).
# The body is rebuilt each frame from a skeleton pose; far-side limbs use a ramp one step darker so the
# near and far arm and leg never merge. Long robes cover the legs; the hem follows the feet.
import math
import numpy as np
from PIL import Image
from pbs.engine import pix2
from pbs.engine.pix2 import Canvas, shade
from pbs.engine import palette as PAL

# Walk key poses from Slynyrd's walk tutorial (thigh angle from vertical, + = forward; knee bend)
WALK_KEYS = [((22, 4), (-18, 14)),    # contact
             ((13, 14), (-22, 34)),   # down
             ((2, 6), (6, 56)),       # passing
             ((-10, 4), (22, 26))]    # up

def walk_pose(f, stride=1.25, arm_swing=1.6):
    """f: frame 0..7 of an 8-frame cycle (frames 4-7 swap the legs)."""
    a, b = WALK_KEYS[f % 4]
    if f % 8 >= 4: a, b = b, a
    a = (a[0] * stride, a[1]); b = (b[0] * stride, b[1])
    return dict(near=a, far=b, arms=(-a[0] * 0.8 * arm_swing, -b[0] * 0.8 * arm_swing), walk=True)

def idle_pose(t, breath=1.0):
    return dict(near=(3, 3), far=(-3, 3), arms=(4, -3), walk=False, breath=breath * math.sin(t * 2 * math.pi / 3.0))

# Default looks; an episode's cast block in episode.json overrides these.
SPECS = {
    'seldon': dict(skin='skin_3', robe='robe_blue', hair='hair_grey', trim='gold', beard=True, bald=True),
    'settler1': dict(skin='skin_2', robe='moss', hair='hair_dark', trim='wood', beard=False, bald=False),
    'settler2': dict(skin='skin_5', robe='robe_red', hair='hair_brown', trim='wood', beard=False, bald=False),
}

def _darker(r, n=1):
    for _ in range(n): r = [r[0]] + list(r[:-1])
    return r

def _lighter(r): return list(r[1:]) + [r[-1]]

class Doll:
    """s scales the figure (1.0 = about 48 px tall). Geometry is scaled before drawing, so the pixels stay
    the same size as every other asset (rule 1: one pixel size)."""
    def __init__(self, name, s=1.0, ss=4, spec=None):
        self.sp = spec or SPECS[name]; self.ss = ss; self.s = s
        self.W = int(math.ceil(40 * s / 4) * 4); self.H = int(math.ceil(56 * s / 4) * 4)
        sp = self.sp; M = PAL.MATERIALS
        # far-side limbs two steps darker and the near sleeve one step lighter, so arms and legs read apart from
        # the body and from each other (rule 26)
        mats = [M[sp['skin']], M[sp['robe']], M[sp['hair']], M[sp['trim']], M['wood'],
                _darker(M[sp['skin']], 2), _darker(M[sp['robe']], 2), _darker(M['wood'], 2), _lighter(M[sp['robe']])]
        self.ramps = {i + 1: r for i, r in enumerate(mats)}
        self.SK, self.RB, self.HR, self.TR, self.FT, self.SKf, self.RBf, self.FTf, self.RBn = range(1, 10)
        self.head = self._head()

    def _head(self):
        """Locked head sprite, facing right (east). Drawn once at 4x and reduced to the pixel grid."""
        k = self.s; sp = self.sp
        c = Canvas(int(math.ceil(16 * k)), int(math.ceil(18 * k)), self.ss)
        P = lambda pts: [(x * k, y * k) for x, y in pts]
        c.ell(8 * k, 9 * k, 5.6 * k, 6.2 * k, self.SK)                                   # skull and face
        c.poly(P([(12.6, 8.4), (15.2, 10.6), (12.6, 11.6)]), self.SK)                   # nose
        if sp['bald']:
            c.poly(P([(2.4, 6.5), (6.0, 6.2), (7.0, 11.5), (4.0, 14)]), self.HR)        # grey fringe at the back and side
        else:
            c.ell(7.4 * k, 5.6 * k, 6.0 * k, 3.6 * k, self.HR); c.rect(2 * k, 6 * k, 6 * k, 12 * k, self.HR)
        if sp['beard']:
            c.poly(P([(5.8, 9.5), (8.0, 11.2), (13.8, 12.2), (13.4, 15.2), (10.8, 17.8), (8.0, 17.6), (5.6, 13.6)]), self.HR)   # full beard, sideburn to chin
        m, p = c.maps()
        img = shade(m, p, c.shape, self.ramps, full=c.full_masks(), dither_min_area=10 ** 9, light=(0.3, -0.75, 0.6))
        img = pix2.cleanup(img)
        ex, ey = int(round(11 * k)), int(round(8 * k)); eh = max(2, int(round(2 * k)))
        img[ey:ey + eh, ex, :3] = PAL.MATERIALS['deep_shadow'][0]; img[ey:ey + eh, ex, 3] = 255     # eye
        img[ey - 1, ex - 1:ex + 2, :3] = PAL.MATERIALS[sp['hair']][1]; img[ey - 1, ex - 1:ex + 2, 3] = 255  # brow
        self.eye = (ex, ey, eh)
        return PAL.enforce(img)

    def frame(self, pose, blink=False):
        """Returns (RGBA image, (anchor_x, anchor_y)): anchor = point on the ground under the hips."""
        k = self.s; ss = self.ss; c = Canvas(self.W, self.H, ss)
        ground = self.H - 3; hipx = 18 * k; L1, L2 = 8.5 * k, 8.0 * k
        def joint(x, y, a1d, bend, l1, l2):
            a1 = math.radians(a1d); a2 = math.radians(a1d - bend)
            kx, ky = x + math.sin(a1) * l1, y + math.cos(a1) * l1
            return (kx, ky), (kx + math.sin(a2) * l2, ky + math.cos(a2) * l2)
        legs = {n: pose[n] for n in ('near', 'far')}
        feet_y = {n: joint(hipx, 0, *legs[n], L1, L2)[1][1] for n in legs}
        hy = ground - 1.2 * k - max(feet_y.values())              # lowest foot touches the ground
        br = pose.get('breath', 0.0) * 0.6 * k
        feet = {n: joint(hipx, hy, *legs[n], L1, L2)[1] for n in ('far', 'near')}
        def foot(fx, fy, mat):
            c.poly([(fx - 1.6 * k, fy - 1.4 * k), (fx + 2.4 * k, fy - 1.4 * k), (fx + 3.6 * k, fy + 0.4 * k),
                    (fx + 3.6 * k, fy + 1.2 * k), (fx - 1.6 * k, fy + 1.2 * k)], mat, shape='flat')
        carry = pose.get('carry', False)
        def arm(sw, mat, hand, w):
            sx, sy = hipx + 1 * k, hy - 15 * k - br
            bend = -50 if carry else -18
            (ex, ey), (hx, hy2) = joint(sx, sy, 62 if carry else sw, bend, 6.5 * k, 5.5 * k)
            c.capsule((sx, sy), (ex, ey), w, mat); c.capsule((ex, ey), (hx, hy2), w * 0.85, mat)
            c.ell(hx + 0.3 * k, hy2 + 0.6 * k, 1.5 * k, 1.5 * k, hand)
            return hx, hy2
        foot(*feet['far'], self.FTf)
        arm(pose['arms'][1], self.RBf, self.SKf, 3.6 * k)
        top = hy - 17 * k - br
        fx_n, fx_f = feet['near'][0], feet['far'][0]
        front = max(max(fx_n, fx_f) + 1.5 * k, hipx + 5.5 * k); back = min(min(fx_n, fx_f) - 0.5 * k, hipx - 5.0 * k)
        hem = ground - 3.2 * k
        c.poly([(hipx - 4.5 * k, top), (hipx + 4.5 * k, top), (hipx + 5.5 * k, hy - 2 * k), (front, hem), (back, hem + 0.6 * k),
                (hipx - 5.5 * k, hy - 2 * k)], self.RB, shape='cyl')
        c.poly([(back + 0.3 * k, hem - 1.4 * k), (front - 0.3 * k, hem - 1.6 * k), (front, hem), (back, hem + 0.6 * k)], self.TR, shape='flat')
        c.rect(hipx - 5 * k, hy - 4 * k - br, hipx + 5 * k, hy - 3 * k - br, self.TR, shape='flat')
        foot(*feet['near'], self.FT)
        if carry:   # crate held in front of the chest, under the near arm
            bx, by = hipx + 4 * k, hy - 13 * k - br
            c.rect(bx, by, bx + 11 * k, by + 8 * k, self.FT, shape='flat')
        arm(pose['arms'][0], self.RBn, self.SK, 4.0 * k)
        m, p = c.maps()
        img = shade(m, p, c.shape, self.ramps, full=c.full_masks(), dither_min_area=10 ** 9, light=(0.3, -0.75, 0.6))
        img = pix2.cleanup(img)
        out = Image.fromarray(img); head = Image.fromarray(self.head)
        hx0, hy0 = int(round(hipx - 7 * k)), int(round(top - 15 * k))
        out.alpha_composite(head, (hx0, hy0))
        a = np.asarray(out).copy()
        if blink:
            ex, ey, eh = self.eye
            a[hy0 + ey:hy0 + ey + eh, hx0 + ex, :3] = PAL.MATERIALS[self.sp['skin']][2]
        return PAL.enforce(a), (int(round(hipx)), ground)
