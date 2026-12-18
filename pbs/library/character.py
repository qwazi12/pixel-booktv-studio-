# Generic paper-doll characters for any show (side view, facing right; flip for left).
# A character is a spec of palette materials and kinds, not drawing code:
#   skin, hair, hair_style (bald | short | long | ponytail), beard (False | True | 'stubble'),
#   top (material), top_kind (tunic | shirt | jacket | robe), inner (material under a jacket),
#   default outfit is a tunic over trousers; a spec with 'robe' gets a robe only when it says outfit='robe',
#   bottom (material), bottom_kind (robe | trousers | skirt), shoes (material), belt (material or None), build (width).
# The head is drawn once and locked; the body is rebuilt each frame from a skeleton pose (rules 2, 13, 26).
import math
import numpy as np
from PIL import Image
from pbs.engine import pix2
from pbs.engine.pix2 import Canvas, shade
from pbs.engine import palette as PAL
from pbs.engine.motion import gesture_curve, ik2

# ------------------------------------------------------------------ poses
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
    return dict(near=a, far=b, arms=(-a[0] * 0.8 * arm_swing, -b[0] * 0.8 * arm_swing))

def idle_pose(t, breath=1.0):
    return dict(near=(3, 3), far=(-3, 3), arms=(4, -3), breath=breath * math.sin(t * 2 * math.pi / 3.0))

def _anticip(x, a=0.18):
    """Wind-up, eased move, small overshoot, settle (Pixel Overload / animation principles)."""
    x = max(0.0, min(1.0, x))
    if x < 0.2: return -a * math.sin(x / 0.2 * math.pi / 2)
    y = (x - 0.2) / 0.8
    return -a + (1 + a) * (1 - (1 - y) ** 3) + 0.08 * math.sin(y * math.pi) * (1 - y)

GESTURES = {   # near arm (shoulder angle from straight down, elbow bend), at full extent
    'point': (82, 6), 'raise': (128, 8), 'reach': (60, 20), 'fist': (30, 120), 'hand_on_chest': (25, 135),
}

def gesture_pose(kind, k, t=0.0, base=None):
    """k: 0..1 progress into the gesture (anticipation and overshoot built in); 'talk' ignores k."""
    p = dict(base or idle_pose(t))
    if kind == 'talk':
        sw = 30 + 14 * math.sin(t * 2 * math.pi * 1.6); p['near_arm'] = (sw, 70 + 20 * math.sin(t * 2 * math.pi * 3.2))
        return p
    sh, el = GESTURES[kind]; e = gesture_curve(k)            # wind-up, spring into the pose, overshoot, settle
    p['near_arm'] = (4 + (sh - 4) * e, 18 + (el - 18) * max(0.0, min(1.1, e)))
    p['lean'] = p.get('lean', 0) + 3 * max(0.0, min(1.2, e)) * (1 if kind in ('point', 'reach', 'raise') else 0)
    return p

# ------------------------------------------------------------------ ramps
def _darker(r, n=1):
    for _ in range(n): r = [r[0]] + list(r[:-1])
    return r

def _lighter(r): return list(r[1:]) + [r[-1]]

DEFAULTS = dict(hair_style='short', beard=False, top_kind='shirt', inner=None, bottom_kind='trousers',
                shoes='jacket_leather', belt=None, build=1.0, hem='calf')   # robes stop at mid-calf: legs and stride read

class Character:
    """s scales the figure (1.0 = about 48 px tall). Geometry is scaled before drawing, so pixels stay the size of
    every other asset (rule 1)."""
    def __init__(self, spec, s=1.0, ss=4):
        sp = {**DEFAULTS, **spec}
        if 'robe' in sp and 'top' not in sp:                 # v3 robe spec
            if spec.get('outfit') == 'robe':     # a show asked for a robe
                sp.update(top=sp['robe'], top_kind='robe', bottom=sp.get('legs', sp['robe']), bottom_kind='robe', belt=sp.get('trim'))
            else:                                # default outfit: hip-length tunic over trousers (pants), belted
                sp.update(top=sp['robe'], top_kind='tunic', bottom=sp.get('legs', 'suit_charcoal'), bottom_kind='trousers',
                          belt=sp.get('trim'))
            sp['hair_style'] = 'bald' if sp.get('bald') else spec.get('hair_style', 'cap')
            if 'shoes' not in spec: sp['shoes'] = 'wood'
        self.sp = sp; self.ss = ss; self.s = s
        self.W = int(math.ceil(44 * s / 4) * 4); self.H = int(math.ceil(56 * s / 4) * 4)
        M = PAL.MATERIALS
        bt = _darker(M[sp['bottom']], 1) if sp['bottom'] == sp['top'] else M[sp['bottom']]   # legs under a robe: a step darker
        names = {'SK': M[sp['skin']], 'HR': M[sp['hair']], 'TP': M[sp['top']], 'BT': bt, 'SH': M[sp['shoes']],
                 'IN': M[sp['inner'] or sp['top']], 'BL': M[sp['belt'] or sp['top']],
                 'SKf': _darker(M[sp['skin']], 2), 'TPf': _darker(M[sp['top']], 2),
                 'BTf': _darker(M[sp['bottom']], 3 if sp['bottom'] == sp['top'] else 2),
                 'SHf': _darker(M[sp['shoes']], 2), 'TPn': _lighter(M[sp['top']]), 'CR': M['wood']}
        self.ramps = {}; self.id = {}
        for i, (k, r) in enumerate(names.items()):
            self.id[k] = i + 1; self.ramps[i + 1] = r
        self.head = self._head()

    # ---------------------------------------------------------------- head (locked)
    def _head(self):
        k = self.s; sp = self.sp; I = self.id
        c = Canvas(int(math.ceil(16 * k)), int(math.ceil(18 * k)), self.ss)
        P = lambda pts: [(x * k, y * k) for x, y in pts]
        hs = sp['hair_style']
        if hs == 'long':     # hair behind the head, falling to the shoulders
            c.poly(P([(2.0, 5.0), (9.0, 3.0), (10.0, 10.0), (8.5, 17.5), (2.5, 17.5), (1.5, 10.0)]), I['HR'])
        if hs == 'ponytail':
            c.poly(P([(1.0, 7.0), (4.0, 6.0), (3.6, 14.5), (1.2, 14.0)]), I['HR'])
        c.ell(8 * k, 9 * k, 5.6 * k, 6.2 * k, I['SK'])                                  # skull and face
        c.poly(P([(12.8, 8.6), (14.6, 10.6), (12.8, 11.4)]), I['SK'])                  # nose (smaller than v3: reads as a nose, not a beak)
        if hs == 'bald':
            c.poly(P([(2.4, 6.5), (6.0, 6.2), (7.0, 11.5), (4.0, 14)]), I['HR'])
        elif hs == 'cap':    # close-cropped cap of hair (the v3 Foundation look)
            c.ell(7.4 * k, 5.6 * k, 6.0 * k, 3.6 * k, I['HR']); c.rect(2 * k, 6 * k, 6 * k, 12 * k, I['HR'])
        elif hs in ('short', 'long', 'ponytail'):
            c.poly(P([(2.2, 9.5), (2.6, 5.0), (6.0, 2.6), (10.5, 2.6), (13.4, 5.0), (13.6, 6.8), (9.0, 6.0), (6.6, 7.2),
                      (6.2, 11.0), (3.6, 12.0)]), I['HR'])
        elif hs == 'hood':   # desert hood in the top material, face left open
            c.poly(P([(1.6, 13.5), (1.8, 5.0), (5.5, 1.6), (11.0, 1.8), (14.4, 5.2), (13.8, 7.6), (9.5, 5.8), (7.0, 7.0),
                      (6.8, 14.5), (9.0, 17.8), (3.0, 17.8)]), I['TP'])
        elif hs == 'wrap':   # head wrap in the top material over the hair
            c.poly(P([(2.0, 9.0), (2.4, 4.4), (6.0, 2.0), (10.8, 2.2), (13.6, 5.0), (13.4, 7.0), (8.6, 5.8), (6.0, 7.6), (5.4, 11.0)]), I['TP'])
        if sp['beard'] is True:
            c.poly(P([(5.8, 9.5), (8.0, 11.2), (13.8, 12.2), (13.4, 15.2), (10.8, 17.8), (8.0, 17.6), (5.6, 13.6)]), I['HR'])
        m, p = c.maps()
        img = shade(m, p, c.shape, self.ramps, full=c.full_masks(), dither_min_area=10 ** 9, light=(0.3, -0.75, 0.6))
        img = pix2.cleanup(img)
        if sp['beard'] == 'stubble':   # every other pixel along the jaw, one step darker than the skin
            r = PAL.MATERIALS[sp['skin']]
            for x in range(int(9 * k), int(14 * k)):
                y = int(13.5 * k) + (x % 2)
                if img[y, x, 3]: img[y, x, :3] = r[max(0, len(r) // 2 - 1)]
        ex, ey = int(round(11 * k)), int(round(8 * k)); eh = max(2, int(round(2 * k)))
        if k < 1.6:  # small figures: a one-pixel eye and brow
            img[ey:ey + eh, ex, :3] = PAL.MATERIALS['deep_shadow'][0]; img[ey:ey + eh, ex, 3] = 255     # eye
            img[ey - 1, ex - 1:ex + 2, :3] = PAL.MATERIALS[sp['hair']][1]; img[ey - 1, ex - 1:ex + 2, 3] = 255  # brow
            self.eye = (ex, ey, eh, 1)
        elif k < 3:  # figure scale (about 100 px tall): eye white and iris, brow, mouth, ear
            ex = int(round(10.6 * k)); eh = max(2, int(round(1.2 * k)))
            img[ey:ey + eh, ex - 1, :3] = PAL.MATERIALS['shirt_white'][-2]; img[ey:ey + eh, ex - 1, 3] = 255
            img[ey:ey + eh, ex, :3] = PAL.MATERIALS['deep_shadow'][0]; img[ey:ey + eh, ex, 3] = 255
            img[ey - 2, ex - 2:ex + 2, :3] = PAL.MATERIALS[sp['hair']][1]; img[ey - 2, ex - 2:ex + 2, 3] = 255  # brow
            if sp['beard'] is not True:
                my = int(round(13.2 * k)); img[my, int(round(11.6 * k)):int(round(13.2 * k)), :3] = PAL.MATERIALS[sp['skin']][0]
            if sp['hair_style'] not in ('hood', 'long', 'wrap'):
                ux, uy = int(round(7.0 * k)), int(round(9.6 * k))                                   # ear
                img[uy:uy + max(2, int(k)), ux:ux + 2, :3] = PAL.MATERIALS[sp['skin']][1]
            self.eye = (ex - 1, ey, eh, 2)
        else:       # closeup scale: the same face with an eye white, an iris, a lid line, a brow and a mouth
            ew, eh = max(2, int(round(1.3 * k))), max(2, int(round(1.1 * k))); ex = int(round(10.4 * k))
            iw = max(1, ew // 2)
            img[ey:ey + eh, ex:ex + ew, :3] = PAL.MATERIALS['shirt_white'][-2]; img[ey:ey + eh, ex:ex + ew, 3] = 255
            img[ey:ey + eh, ex + ew - iw:ex + ew, :3] = PAL.MATERIALS['deep_shadow'][0]
            img[ey - 1, ex - 1:ex + ew + 1, :3] = PAL.MATERIALS[sp['skin']][0]                      # lid line
            bt = max(1, int(round(0.45 * k)))
            img[ey - 1 - bt - 1:ey - 1 - 1, ex - 1:ex + ew + 2, :3] = PAL.MATERIALS[sp['hair']][1]
            img[ey - 1 - bt - 1:ey - 1 - 1, ex - 1:ex + ew + 2, 3] = 255                            # brow
            my = int(round(13.0 * k)); mx0, mx1 = int(round(11.4 * k)), int(round(13.6 * k))
            if sp['beard'] is not True:
                img[my, mx0:mx1, :3] = PAL.MATERIALS[sp['skin']][0]                                 # mouth
            self.eye = (ex, ey, eh, ew)
        return PAL.enforce(img)

    # ---------------------------------------------------------------- body (per frame)
    def frame(self, pose, blink=False):
        """Returns (RGBA image facing right, (anchor_x, anchor_y)): anchor = ground point under the hips."""
        k = self.s; sp = self.sp; I = self.id; c = Canvas(self.W, self.H, self.ss)
        bw = sp['build']
        ground = self.H - 3; hipx = 20 * k; L1, L2 = 8.5 * k, 8.0 * k
        def joint(x, y, a1d, bend, l1, l2):
            a1 = math.radians(a1d); a2 = math.radians(a1d - bend)
            kx, ky = x + math.sin(a1) * l1, y + math.cos(a1) * l1
            return (kx, ky), (kx + math.sin(a2) * l2, ky + math.cos(a2) * l2)
        legs = {n: pose[n] for n in ('near', 'far')}
        hy = ground - 1.2 * k - max(joint(hipx, 0, *legs[n], L1, L2)[1][1] for n in legs)   # lowest foot on the ground
        br = pose.get('breath', 0.0) * 0.6 * k
        knees, feet = {}, {}
        for n in ('far', 'near'): knees[n], feet[n] = joint(hipx, hy, *legs[n], L1, L2)
        carry = pose.get('carry', False)
        trousers = sp['bottom_kind'] in ('trousers', 'skirt')
        def foot(fx, fy, mat):
            c.poly([(fx - 1.6 * k, fy - 1.4 * k), (fx + 2.4 * k, fy - 1.4 * k), (fx + 3.6 * k, fy + 0.4 * k),
                    (fx + 3.6 * k, fy + 1.2 * k), (fx - 1.6 * k, fy + 1.2 * k)], mat, shape='flat')
        def leg(n, mat):
            kx, ky = knees[n]; fx, fy = feet[n]
            c.capsule((hipx, hy), (kx, ky), 4.6 * k * bw, mat); c.capsule((kx, ky), (fx, fy - 0.8 * k), 4.0 * k * bw, mat)
        lean = math.radians(pose.get('lean', 0.0)); lx = math.sin(lean) * 16 * k   # torso lean shifts shoulders and head
        def arm(which, mat, hand, w):
            sx, sy = hipx + 1 * k + lx, hy - 15 * k - br
            if carry: sh, el = 62, 50
            elif f'{which}_reach' in pose:                      # two-bone IK to a target (body units from the hip)
                tx, ty = pose[f'{which}_reach']; a1, a2, _ = ik2((sx, sy), (hipx + tx * k, hy + ty * k), 6.5 * k, 5.5 * k, bend=-1)
                sh, el = a1, a2 - a1   # joint() takes the lower bone as sh + el
            elif f'{which}_arm' in pose: sh, el = pose[f'{which}_arm']
            else: sh, el = pose['arms'][0 if which == 'near' else 1], 18
            (ex, ey), (hx, hy2) = joint(sx, sy, sh, -el, 6.5 * k, 5.5 * k)
            c.capsule((sx, sy), (ex, ey), w, mat); c.capsule((ex, ey), (hx, hy2), w * 0.85, mat)
            c.ell(hx + 0.3 * k, hy2 + 0.6 * k, 1.5 * k, 1.5 * k, hand)
        # far side first, two steps darker
        if trousers: leg('far', I['BTf'])
        foot(*feet['far'], I['SHf'])
        arm('far', I['TPf'], I['SKf'], 3.6 * k * bw)
        top = hy - 17 * k - br
        if sp['bottom_kind'] == 'robe' and sp['hem'] != 'floor':
            # calf-length robe over trousers: both legs and the stride show under a hem that splits at the front
            if not trousers: leg('far', I['BTf'])
            leg('near', I['BT'])
            kn, kf = knees['near'], knees['far']
            hem = hy + (L1 + L2 * 0.45)
            fr = max(kn[0], kf[0]) + 2.6 * k; bk = min(kn[0], kf[0]) - 2.2 * k
            fr = max(fr, hipx + 5.0 * k); bk = min(bk, hipx - 5.0 * k)
            split = (kn[0] + kf[0]) / 2 + 1.0 * k
            c.poly([(hipx - 4.5 * k * bw + lx, top), (hipx + 4.5 * k * bw + lx, top), (hipx + 5.5 * k * bw, hy - 2 * k), (fr, hem - 0.4 * k),
                    (split + 1.2 * k, hem - 0.4 * k), (split, hem - 3.0 * k), (split - 1.2 * k, hem), (bk, hem + 0.6 * k),
                    (hipx - 5.5 * k * bw, hy - 2 * k)], I['TP'], shape='cyl')
            c.poly([(bk + 0.3 * k, hem - 0.8 * k), (split - 1.2 * k, hem - 0.6 * k), (split - 1.2 * k, hem), (bk, hem + 0.6 * k)], I['BL'], shape='flat')
            c.poly([(split + 1.2 * k, hem - 1.2 * k), (fr - 0.3 * k, hem - 1.2 * k), (fr, hem - 0.4 * k), (split + 1.2 * k, hem - 0.4 * k)], I['BL'], shape='flat')
        elif sp['bottom_kind'] == 'robe':
            fx_n, fx_f = feet['near'][0], feet['far'][0]
            front = max(max(fx_n, fx_f) + 1.5 * k, hipx + 5.5 * k); back = min(min(fx_n, fx_f) - 0.5 * k, hipx - 5.0 * k)
            hem = ground - 3.2 * k
            c.poly([(hipx - 4.5 * k * bw + lx, top), (hipx + 4.5 * k * bw + lx, top), (hipx + 5.5 * k * bw, hy - 2 * k), (front, hem),
                    (back, hem + 0.6 * k), (hipx - 5.5 * k * bw, hy - 2 * k)], I['TP'], shape='cyl')
            c.poly([(back + 0.3 * k, hem - 1.4 * k), (front - 0.3 * k, hem - 1.6 * k), (front, hem), (back, hem + 0.6 * k)], I['BL'], shape='flat')
        else:
            leg('near', I['BT'])
            if sp['bottom_kind'] == 'skirt':
                c.poly([(hipx - 5 * k, hy - 2 * k), (hipx + 5 * k, hy - 2 * k), (hipx + 7 * k, hy + 7 * k), (hipx - 7 * k, hy + 7 * k)], I['BT'], shape='cyl')
            tail = {'jacket': 3.0 * k, 'tunic': 5.0 * k}.get(sp['top_kind'], 0.5 * k)
            c.poly([(hipx - 4.5 * k * bw + lx, top), (hipx + 4.5 * k * bw + lx, top), (hipx + 5.2 * k * bw, hy + tail),
                    (hipx - 5.2 * k * bw, hy + tail)], I['TP'], shape='cyl')
            if sp['top_kind'] == 'jacket' and sp['inner']:   # shirt showing at the open front
                c.poly([(hipx + 2.6 * k * bw, top + 0.5 * k), (hipx + 4.6 * k * bw, top + 0.5 * k), (hipx + 5.0 * k * bw, hy - 1 * k),
                        (hipx + 3.4 * k * bw, hy - 1 * k)], I['IN'], shape='flat')
        if sp['belt']: c.rect(hipx - 5 * k * bw, hy - 4 * k - br, hipx + 5 * k * bw, hy - 3 * k - br, I['BL'], shape='flat')
        foot(*feet['near'], I['SH'])
        if carry:
            bx, by = hipx + 4 * k, hy - 13 * k - br
            c.rect(bx, by, bx + 11 * k, by + 8 * k, I['CR'], shape='flat')
        arm('near', I['TPn'], I['SK'], 4.0 * k * bw)
        m, p = c.maps()
        img = shade(m, p, c.shape, self.ramps, full=c.full_masks(), dither_min_area=10 ** 9, light=(0.3, -0.75, 0.6))
        img = pix2.cleanup(img)
        out = Image.fromarray(img); head = Image.fromarray(self.head)
        hx0, hy0 = int(round(hipx - 7 * k + lx)), int(round(top - 15 * k))
        out.alpha_composite(head, (hx0, hy0))
        a = np.asarray(out).copy()
        if blink:
            ex, ey, eh, ew = self.eye
            a[hy0 + ey:hy0 + ey + eh, hx0 + ex:hx0 + ex + ew, :3] = PAL.MATERIALS[sp['skin']][2]
        return PAL.enforce(a), (int(round(hipx)), ground)
