# Cut-out skeletal rigs drawn as pixel art: side view (walk, idle, gesture, carry) and front view (walk, idle, point, seated).
import math
import numpy as np
from PIL import Image
from pbs.engine.pix import IMap, render_imap, hexc

R = math.radians

def ramp(base, sh=None, hi=None, deep=None):
    b = np.array(hexc(base) if isinstance(base, str) else base, float)
    s = np.array(hexc(sh), float) if sh else np.clip(b * 0.62 + np.array([4, 0, 18]) * 0.6, 0, 255)
    h = np.array(hexc(hi), float) if hi else np.clip(b * 1.18 + np.array([18, 12, 0]), 0, 255)
    out = [tuple(int(v) for v in s), tuple(int(v) for v in b), tuple(int(v) for v in h)]
    if deep: out.append(hexc(deep))
    return tuple(out)

FLAT = lambda c: (hexc(c),) * 3
SKIN = ramp('#e6b48c', '#c98e6a', '#f6d2ae')
SKIN_OLD = ramp('#dfae8e', '#bc8a6c', '#efc8a8')

# material ids
SK, HAIR, ROBE, TRIM, BOOT, GOLD, EYE, CAPE, BEARD, PROP, EYEW, MOUTH, LIGHTM = range(1, 14)

SPECS = {
    'seldon': dict(view='side', skin=SKIN_OLD, hair=ramp('#dcdcd2', '#9a9a92', '#ffffff'), beard=True, bald=True,
                   robe=ramp('#3f6b58', '#24413a', '#6f9c7f'), trim=ramp('#b89a56', '#7a5f2c', '#e6cf8a'),
                   boot=ramp('#3a2c24', '#20160f', '#5a4434'), hem=0.62),
    'settler1': dict(view='side', skin=SKIN, hair=ramp('#4a3020', '#2a1a10', '#6e4a30'), beard=False, bald=False,
                     robe=ramp('#8a5a3a', '#5a3622', '#b07a50'), trim=ramp('#c8b48a', '#8a7a58', '#e8dcb8'),
                     boot=ramp('#2e2a2a', '#1a1616', '#4a4444'), hem=0.0, pants=ramp('#4a4a5a', '#2c2c38', '#6a6a7e')),
    'settler2': dict(view='side', skin=ramp('#b07850', '#7a4c30', '#d09a70'), hair=ramp('#1e1a1a', '#0e0a0a', '#3a3030'), beard=False, bald=False,
                     robe=ramp('#3a6a7a', '#22404c', '#5a92a2'), trim=ramp('#c8b48a', '#8a7a58', '#e8dcb8'),
                     boot=ramp('#2e2a2a', '#1a1616', '#4a4444'), hem=0.0, pants=ramp('#4a4a5a', '#2c2c38', '#6a6a7e')),
}
EMP = dict(robe=ramp('#5a2f7a', '#341650', '#8a55b0', '#24103a'), trim=ramp('#d8a640', '#8a6020', '#ffe08a'),
           cape=ramp('#3c1a5a', '#220c36', '#5e3482'), boot=ramp('#2a2030', '#140e1a', '#443650'), gold=ramp('#e0b048', '#966a24', '#fff0a8'))
FRONT_SPECS = {
    'day': dict(EMP, skin=SKIN, hair=ramp('#2a1c16', '#140c08', '#4a3426'), hairstyle='short', beard='short', s=1.0),
    'dawn': dict(EMP, skin=SKIN, hair=ramp('#2a1c16', '#140c08', '#4a3426'), hairstyle='child', beard=None, s=0.78),
    'dusk': dict(EMP, skin=SKIN_OLD, hair=ramp('#cfcfd6', '#8e8e9a', '#f4f4fa'), hairstyle='grey', beard='full', s=1.0),
    'off1': dict(robe=ramp('#5a6070', '#363a48', '#868ea0'), trim=ramp('#a8a8b4', '#6a6a78', '#d8d8e4'), cape=None,
                 boot=ramp('#2a2030', '#140e1a', '#443650'), gold=ramp('#9aa0b0', '#5a6070', '#d0d6e4'),
                 skin=SKIN_OLD, hair=ramp('#b8b8c0', '#78787e', '#e6e6ee'), hairstyle='bald', beard=None, s=1.0),
    'off2': dict(robe=ramp('#6a4a3a', '#40281e', '#946a52'), trim=ramp('#c8a060', '#86662e', '#f0d090'), cape=None,
                 boot=ramp('#2a2030', '#140e1a', '#443650'), gold=ramp('#c8a060', '#86662e', '#f0d090'),
                 skin=SKIN, hair=ramp('#3a2a22', '#1e140e', '#5a4434'), hairstyle='short', beard='full', s=1.0),
    'off3': dict(robe=ramp('#4a5a4a', '#2c382c', '#708670'), trim=ramp('#a8a8b4', '#6a6a78', '#d8d8e4'), cape=None,
                 boot=ramp('#2a2030', '#140e1a', '#443650'), gold=ramp('#a8a8b4', '#6a6a78', '#d8d8e4'),
                 skin=ramp('#c48a62', '#8a5a3c', '#e0aa80'), hair=ramp('#d0d0d6', '#8e8e9a', '#f4f4fa'), hairstyle='grey', beard=None, s=1.0),
}

def mats_for(spec):
    m = {SK: spec['skin'], HAIR: spec['hair'], ROBE: spec['robe'], TRIM: spec['trim'], BOOT: spec['boot'],
         EYE: FLAT('#140e14'), EYEW: FLAT('#f4f0ec'), MOUTH: FLAT('#7a3a36'), BEARD: spec['hair'],
         PROP: ramp('#9a7a4a', '#5e4626', '#c8a46a'), LIGHTM: FLAT('#fff2b0')}
    if spec.get('gold'): m[GOLD] = spec['gold']
    if spec.get('cape'): m[CAPE] = spec['cape']
    if spec.get('pants'): m[BOOT + 20] = spec['pants']
    return m

# ---------------------------------------------------------------- side view
def walk_pose(phase, carry=False, stride=1.0):
    """phase 0..1 -> joint angles (degrees). 8-frame cycle is produced by quantising phase to 1/8."""
    p = 2 * math.pi * phase
    def leg(ph):
        th = 26 * stride * math.sin(ph)
        kn = 6 + 44 * max(0.0, math.cos(ph)) ** 1.4 * stride
        return th, kn
    thf, knf = leg(p); thb, knb = leg(p + math.pi)
    if carry:
        uaf, elf, uab, elb = 62, 48, 58, 52
    else:
        uaf = -22 * stride * math.sin(p); elf = 14 + 14 * max(0.0, math.sin(p))
        uab = 22 * stride * math.sin(p); elb = 14 + 14 * max(0.0, -math.sin(p))
    return dict(thf=thf, knf=knf, thb=thb, knb=knb, uaf=uaf, elf=elf, uab=uab, elb=elb, lean=4 if not carry else 7, head=0)

def idle_pose(t, breath=1.0):
    return dict(thf=4, knf=4, thb=-4, knb=4, uaf=6, elf=16, uab=-4, elb=12, lean=1, head=0, breath=breath * math.sin(t * 2 * math.pi / 3.0))

def side_char(name, pose, s=1.0, blink=False, carry=False, crate_light=0.0):
    """Returns (RGBA image facing right, foot_anchor_xy). Anchor = point between feet on the ground."""
    sp = SPECS[name]; W, H = int(76 * s) + 8, int(92 * s) + 8
    im = IMap(W, H)
    th_l, sh_l, ft = 12.5 * s, 13 * s, 5 * s
    cx, ground = W / 2, H - 5
    def leg_pts(th, kn):
        a1 = R(th); a2 = R(th - kn)
        kx, ky = math.sin(a1) * th_l, math.cos(a1) * th_l
        ax, ay = kx + math.sin(a2) * sh_l, ky + math.cos(a2) * sh_l
        return (kx, ky), (ax, ay)
    (kf, af), (kb, ab) = leg_pts(pose['thf'], pose['knf']), leg_pts(pose['thb'], pose['knb'])
    py = ground - 2 * s - max(af[1], ab[1])
    px = cx - 2 * s
    br = pose.get('breath', 0.0)
    lean = R(pose['lean'])
    torso_l = 19 * s
    neck = (px + math.sin(lean) * torso_l, py - math.cos(lean) * torso_l - br * 0.6)
    sh = (neck[0] - 0.5 * s, neck[1] + 3 * s)
    hc = (neck[0] + 1.0 * s, neck[1] - 7.2 * s)
    pants = sp.get('pants') is not None
    legm = BOOT + 20 if pants else ROBE
    def draw_leg(k, a, back):
        k = (px + k[0], py + k[1]); a = (px + a[0], py + a[1])
        im.capsule((px, py), k, 5.2 * s, legm if pants else BOOT)
        im.capsule(k, a, 4.4 * s, legm if pants else BOOT)
        im.capsule(a, (a[0] + ft, a[1] + 0.6 * s), 3.4 * s, BOOT)
        return k, a
    def draw_arm(ua, el, back):
        a1 = R(ua); a2 = R(ua + el)
        e = (sh[0] + math.sin(a1) * 10 * s, sh[1] + math.cos(a1) * 10 * s)
        hnd = (e[0] + math.sin(a2) * 9 * s, e[1] + math.cos(a2) * 9 * s)
        im.capsule(sh, e, 4.6 * s, ROBE if not pants else ROBE)
        im.capsule(e, hnd, 4.0 * s, ROBE)
        im.ell(hnd[0], hnd[1], 1.8 * s, 1.8 * s, SK)
        return hnd
    hb = draw_arm(pose['uab'], pose['elb'], True)
    draw_leg(kb, ab, True)
    draw_leg(kf, af, False)
    # torso / robe
    hem = sp['hem']
    sw = 5.0 * s
    if hem > 0:
        hy = py + (th_l + sh_l) * hem
        kfx, kbx = px + kf[0], px + kb[0]
        front_hem = max(kfx, px + af[0] * hem * 1.4) + 3 * s
        back_hem = min(kbx, px + ab[0] * hem * 1.4) - 3 * s
        im.poly([(sh[0] - sw, sh[1] - 1 * s), (sh[0] + sw, sh[1] - 1 * s), (px + 5 * s, py), (front_hem, hy),
                 (back_hem, hy + 1 * s), (px - 5.5 * s, py)], ROBE)
        im.poly([(front_hem - 1.5 * s, hy - 2 * s), (front_hem, hy), (back_hem, hy + 1 * s), (back_hem + 1 * s, hy - 1.2 * s)], TRIM)
    else:
        im.poly([(sh[0] - sw, sh[1] - 1 * s), (sh[0] + sw, sh[1] - 1 * s), (px + 5 * s, py + 2 * s), (px - 5 * s, py + 2 * s)], ROBE)
        im.rect(px - 5 * s, py - 1 * s, px + 5 * s, py + 1 * s, TRIM)
    # neck + head
    im.capsule((neck[0], neck[1] + 1), (hc[0], hc[1] + 3 * s), 3.4 * s, SK)
    hr = 6.6 * s
    im.ell(hc[0], hc[1], hr, hr * 1.05, SK)
    im.poly([(hc[0] + hr - 0.5, hc[1] - 0.5 * s), (hc[0] + hr + 1.6 * s, hc[1] + 1.4 * s), (hc[0] + hr - 0.5, hc[1] + 2.2 * s)], SK)  # nose
    if sp['bald']:
        im.poly([(hc[0] - hr - 0.5, hc[1] - 1 * s), (hc[0] - 1 * s, hc[1] - 0.5 * s), (hc[0] - 1 * s, hc[1] + 4 * s), (hc[0] - hr + 1 * s, hc[1] + 4.5 * s)], HAIR)
    else:
        im.ell(hc[0] - 0.8 * s, hc[1] - 2.6 * s, hr * 1.02, hr * 0.7, HAIR)
        im.rect(hc[0] - hr - 0.5, hc[1] - 2 * s, hc[0] - 1 * s, hc[1] + 3 * s, HAIR)
    if sp['beard']:
        im.poly([(hc[0] - 1 * s, hc[1] + 2 * s), (hc[0] + hr + 0.5, hc[1] + 3 * s), (hc[0] + hr - 1 * s, hc[1] + 9 * s),
                 (hc[0] + 1 * s, hc[1] + 10.5 * s), (hc[0] - 2 * s, hc[1] + 6 * s)], BEARD)
    ex, ey = hc[0] + hr * 0.55, hc[1] - 0.8 * s
    if blink: im.rect(ex - 0.5 * s, ey + 0.5 * s, ex + 0.8 * s, ey + 0.5 * s, EYE)
    else: im.rect(ex - 0.3 * s, ey - 0.6 * s, ex + 0.6 * s, ey + 1.0 * s, EYE)
    if carry:
        cw, chh = 15 * s, 11 * s
        bx = neck[0] + 4 * s; by = sh[1] + 4 * s
        im.rect(bx, by, bx + cw, by + chh, PROP)
        im.rect(bx, by + chh / 2 - 0.5, bx + cw, by + chh / 2 + 0.5, TRIM)
    draw_arm(pose['uaf'], pose['elf'], False)
    rgba = render_imap(im.arr(), mats_for(sp), light=(1, -1), hi_w=1, sh_w=max(1, int(round(1.6 * s))))
    return Image.fromarray(rgba), (int(cx), int(ground))

# ---------------------------------------------------------------- front view
def _from_palette(mat):
    """A palette material ramp (dark..light) as this rig's (shadow, base, highlight, deep) tuple."""
    from pbs.engine.palette import MATERIALS
    r = MATERIALS[mat]; m = len(r) // 2
    return (tuple(r[m - 1]), tuple(r[m]), tuple(r[min(len(r) - 1, m + 1)]), tuple(r[0]))

def front_spec(name):
    """Front-view look: the built-in spec, with any palette materials the episode cast names on top."""
    from pbs.library import scene
    sp = dict(FRONT_SPECS[name]); over = {} if sp.get('_cast') else scene.state.get('cast', {}).get(name, {})
    for k in ('skin', 'robe', 'trim', 'hair', 'cape', 'gold', 'boot'):
        if k in over: sp[k] = _from_palette(over[k])
    return sp

def register_front(name, cast):
    """Front-view look built from a show pack's cast entry (the same costume the side-view figure wears), so a
    closeup of any cast member is drawn by the same front rig as the v3 emperor closeup."""
    hs = cast.get('hair_style', 'short')
    style = {'bald': 'bald', 'long': 'long', 'ponytail': 'grey', 'hood': 'hood', 'wrap': 'hood'}.get(hs, 'short')
    if cast.get('robe') and cast.get('bald'): style = 'bald'
    top = cast.get('top') or cast.get('robe')
    trim = cast.get('inner') or cast.get('belt') or cast.get('trim') or top
    beard = {True: 'full', 'stubble': 'short'}.get(cast.get('beard'))
    FRONT_SPECS[name] = dict(skin=_from_palette(cast['skin']), hair=_from_palette(top if style == 'hood' else cast['hair']),
                             robe=_from_palette(top), trim=_from_palette(trim),
                             gold=_from_palette(cast.get('belt') or cast.get('trim') or trim),
                             boot=_from_palette(cast.get('shoes') or top), cape=None, hairstyle=style, beard=beard,
                             s=0.8 if cast.get('child') else 1.0, _cast=True)

def front_char(name, t=0.0, step=0.0, lift=0.0, arm_l=8, arm_r=8, el_l=10, el_r=10, swing=0.0, blink=False,
               cape_dx=0.0, breath=0.0, eyes_closed=False, seated=False, point=None, crop_to=None, scale=None, mouth_open=0.0):
    """step: -1..1 which leg is lifting (sign) ; lift 0..1 amount. arm angles: degrees outward from vertical.
    point: None or degrees for right arm raised to point (0 = straight up, 90 = sideways). Returns (img, anchor)."""
    sp = front_spec(name); s = scale if scale is not None else sp['s']
    W, H = int(64 * s) + 10, int(96 * s) + 10
    im = IMap(W, H)
    cx, ground = W / 2 + step * lift * 1.2 * s, H - 5
    leg_l = 26 * s
    hip_y = ground - leg_l - 2 * s - breath * 0.4
    bob = abs(step) * lift * 1.5 * s
    hip_y -= bob
    sh_y = hip_y - 20 * s
    sh_w = 9.5 * s
    head_c = (cx, sh_y - 9.5 * s)
    # cape behind
    if sp.get('cape'):
        im.poly([(cx - sh_w - 1 * s, sh_y - 1 * s), (cx + sh_w + 1 * s, sh_y - 1 * s),
                 (cx + 15 * s + cape_dx, ground - 1 * s), (cx - 15 * s + cape_dx * 0.6, ground - 1 * s)], CAPE)
    # legs
    for side in (-1, 1):
        l = lift if (step * side) > 0 else 0.0
        fx = cx + side * 4 * s
        fy = ground - 2 * s - l * 6 * s
        im.capsule((cx + side * 3.5 * s, hip_y), (fx, fy), 5.0 * s, BOOT)
        im.ell(fx, fy + 1 * s, 2.8 * s, 1.8 * s, BOOT)
    # robe
    hem_y = ground - 4 * s if not seated else hip_y + 8 * s
    lift_side = 1 if step > 0 else -1
    hl = lift * 4 * s
    im.poly([(cx - sh_w, sh_y), (cx + sh_w, sh_y), (cx + 8.5 * s, hip_y), (cx + 11 * s, hem_y - (hl if lift_side > 0 else 0)),
             (cx - 11 * s, hem_y - (hl if lift_side < 0 else 0)), (cx - 8.5 * s, hip_y)], ROBE)
    im.poly([(cx - 1.5 * s, sh_y + 1), (cx + 1.5 * s, sh_y + 1), (cx + 2 * s, hem_y), (cx - 2 * s, hem_y)], TRIM)
    im.rect(cx - 8.5 * s, hip_y - 1.5 * s, cx + 8.5 * s, hip_y + 0.5 * s, GOLD if sp.get('gold') else TRIM)
    # shoulders / collar
    im.ell(cx - sh_w + 1 * s, sh_y + 1 * s, 4 * s, 3 * s, GOLD)
    im.ell(cx + sh_w - 1 * s, sh_y + 1 * s, 4 * s, 3 * s, GOLD)
    im.poly([(cx - 5 * s, sh_y - 1 * s), (cx + 5 * s, sh_y - 1 * s), (cx + 3 * s, sh_y + 4 * s), (cx - 3 * s, sh_y + 4 * s)], GOLD)
    # arms
    def arm(side, ang, el, sw):
        shp = (cx + side * (sh_w - 1 * s), sh_y + 2 * s)
        a = R(ang)
        ul = 10 * s * (1 - 0.18 * abs(sw))
        e = (shp[0] + side * math.sin(a) * ul, shp[1] + math.cos(a) * ul)
        a2 = R(ang - el * 0.4)
        fl = 9 * s * (1 - 0.3 * abs(sw))
        hnd = (e[0] + side * math.sin(a2) * fl, e[1] + math.cos(a2) * fl - sw * 2 * s)
        im.capsule(shp, e, 4.8 * s, ROBE); im.capsule(e, hnd, 4.2 * s, ROBE)
        im.ell(hnd[0], hnd[1], 2.0 * s, 2.0 * s, SK)
    if point is None:
        arm(-1, arm_l, el_l, swing); arm(1, arm_r, el_r, -swing)
    else:
        arm(-1, arm_l, el_l, 0)
        shp = (cx + (sh_w - 1 * s), sh_y + 2 * s); a = R(point)
        e = (shp[0] + math.sin(a) * 10 * s, shp[1] - math.cos(a) * 10 * s)
        hnd = (e[0] + math.sin(a) * 9 * s, e[1] - math.cos(a) * 9 * s)
        im.capsule(shp, e, 4.8 * s, ROBE); im.capsule(e, hnd, 4.2 * s, ROBE); im.ell(hnd[0], hnd[1], 2.0 * s, 2.0 * s, SK)
        im.capsule(hnd, (hnd[0] + math.sin(a) * 3 * s, hnd[1] - math.cos(a) * 3 * s), 1.6 * s, SK)
    # neck/head
    hx, hy = head_c
    im.rect(hx - 2.2 * s, sh_y - 4 * s, hx + 2.2 * s, sh_y, SK)
    im.ell(hx, hy, 6.2 * s, 7.2 * s, SK)
    im.ell(hx - 6.2 * s, hy + 0.5 * s, 1.2 * s, 1.8 * s, SK); im.ell(hx + 6.2 * s, hy + 0.5 * s, 1.2 * s, 1.8 * s, SK)
    st = sp['hairstyle']
    if st == 'short':
        im.poly([(hx - 6.6 * s, hy - 1 * s), (hx - 6 * s, hy - 6 * s), (hx - 2 * s, hy - 8.4 * s), (hx + 3 * s, hy - 8.4 * s),
                 (hx + 6.6 * s, hy - 5 * s), (hx + 6.6 * s, hy - 1 * s), (hx + 4 * s, hy - 4.6 * s), (hx - 4 * s, hy - 4.2 * s)], HAIR)
    elif st == 'child':
        im.poly([(hx - 6.8 * s, hy + 1 * s), (hx - 6.4 * s, hy - 6 * s), (hx, hy - 9 * s), (hx + 6.4 * s, hy - 6 * s),
                 (hx + 6.8 * s, hy + 1 * s), (hx + 4 * s, hy - 3.4 * s), (hx - 3 * s, hy - 3 * s)], HAIR)
    elif st == 'grey':
        im.poly([(hx - 6.6 * s, hy + 1 * s), (hx - 6.2 * s, hy - 5 * s), (hx - 3 * s, hy - 7.8 * s), (hx + 3 * s, hy - 7.8 * s),
                 (hx + 6.2 * s, hy - 5 * s), (hx + 6.6 * s, hy + 1 * s), (hx + 4.5 * s, hy - 5.4 * s), (hx - 4.5 * s, hy - 5.4 * s)], HAIR)
    elif st == 'bald':
        im.rect(hx - 6.6 * s, hy - 2 * s, hx - 5 * s, hy + 2 * s, HAIR); im.rect(hx + 5 * s, hy - 2 * s, hx + 6.6 * s, hy + 2 * s, HAIR)
    elif st == 'long':   # long hair falling behind the shoulders, parted over the forehead
        im.poly([(hx - 7.2 * s, sh_y + 6 * s), (hx - 7.0 * s, hy - 4 * s), (hx - 3 * s, hy - 8.6 * s), (hx + 3 * s, hy - 8.6 * s),
                 (hx + 7.0 * s, hy - 4 * s), (hx + 7.2 * s, sh_y + 6 * s), (hx + 5.6 * s, sh_y + 6 * s), (hx + 5.8 * s, hy - 3 * s),
                 (hx + 1 * s, hy - 5.6 * s), (hx - 4.6 * s, hy - 4 * s), (hx - 5.8 * s, hy - 1 * s), (hx - 5.6 * s, sh_y + 6 * s)], HAIR)
    elif st == 'hood':   # hood in the costume's own cloth framing the face, down onto the shoulders
        im.poly([(hx - 8.4 * s, sh_y + 2 * s), (hx - 8.2 * s, hy - 4 * s), (hx - 4 * s, hy - 9.6 * s), (hx + 4 * s, hy - 9.6 * s),
                 (hx + 8.2 * s, hy - 4 * s), (hx + 8.4 * s, sh_y + 2 * s), (hx + 5.4 * s, sh_y), (hx + 5.6 * s, hy - 4.6 * s),
                 (hx, hy - 6.6 * s), (hx - 5.6 * s, hy - 4.6 * s), (hx - 5.4 * s, sh_y)], HAIR)
    if sp.get('cape'):  # circlet = imperial office
        im.rect(hx - 5.6 * s, hy - 4.6 * s, hx + 5.6 * s, hy - 3.6 * s, GOLD)
        im.px(hx, hy - 5 * s, GOLD)
    bd = sp.get('beard')
    if bd:
        dep = 1.5 if bd == 'short' else 5.0
        im.poly([(hx - 6.0 * s, hy + 0.5 * s), (hx + 6.0 * s, hy + 0.5 * s), (hx + 4.6 * s, hy + 5.5 * s + dep * s),
                 (hx, hy + 7.6 * s + dep * s), (hx - 4.6 * s, hy + 5.5 * s + dep * s)], BEARD)
        # face skin over the beard leaves a jaw-line beard; mouth area stays skin
        im.ell(hx, hy - 0.6 * s, 4.8 * s, 5.0 * s, SK)
        if bd == 'short': im.rect(hx - 2.2 * s, hy + 3.0 * s, hx + 2.2 * s, hy + 4.6 * s, SK)
    # face
    ey = hy - 0.6 * s
    for side in (-1, 1):
        ex = hx + side * 2.6 * s
        if blink or eyes_closed: im.rect(ex - 1 * s, ey + 0.4 * s, ex + 1 * s, ey + 0.4 * s, EYE)
        else:
            im.rect(ex - 1 * s, ey - 0.8 * s, ex + 1 * s, ey + 0.9 * s, EYEW); im.rect(ex - 0.4 * s, ey - 0.8 * s, ex + 0.5 * s, ey + 0.9 * s, EYE)
        im.rect(ex - 1.4 * s, ey - 2.4 * s, ex + 1.2 * s, ey - 2.0 * s, HAIR)
    im.rect(hx - 1.4 * s, hy + 3.6 * s - mouth_open * s, hx + 1.4 * s, hy + 4.0 * s, MOUTH)
    arr = im.arr()
    if crop_to is not None:
        arr[int(crop_to * H):, :] = 0
    rgba = render_imap(arr, mats_for(sp), light=(-1, -1), hi_w=1, sh_w=max(1, int(round(1.8 * s))))
    return Image.fromarray(rgba), (int(cx), int(ground))

def front_walk(name, phase, **kw):
    p = 2 * math.pi * phase
    step = math.sin(p); lift = max(0.0, abs(math.sin(p))) ** 1.5
    return front_char(name, step=step, lift=lift, swing=math.sin(p) * 0.9, arm_l=10, arm_r=10, el_l=20, el_r=20, **kw)
