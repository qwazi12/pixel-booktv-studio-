# Shot templates: the reusable shots an episode's shot list is made of. An episode names a template and its
# parameters; the show pack supplies the cast and sets. No episode code needed (episode.json only).
#
#   establish  set, tag/sub, move (push | pull | pan_left | pan_right), focus x
#   walk       set, who, from/to x, carry, move (follow), others [{who, x, flip, pose}]
#   stand      set, figures [{who, x, flip, pose: idle | point | raise | reach | talk | fist, at}], move, tag
#   talk       set, a, b (two figures facing), who_talks: [[t0, t1, 'a'|'b'], ...]
#   closeup    set, who, flip (head and shoulders, big), blink at
#   versus     left {label, set, figures}, right {label, set, figures}, highlight (who on the right is new)
#   title      text, sub, badges [[label, material]], set
#   handle     set, who, x, prop {x, w, h, mat, inside}, at, lift: a hand opens a prop and it stays open
import math, functools
import numpy as np
from PIL import Image, ImageDraw
from pbs.engine.pix import text_img, clamp, lin, ease_io, ease_out, step12, BAYER4
from pbs.engine import palette as PAL
from pbs.library import kits, scene
from pbs.library.character import Character, walk_pose, idle_pose, gesture_pose

W, H = 480, 270

# ------------------------------------------------------------------ shared helpers
def lay(img, p, cam0): return (img, p, img.width / 2 - cam0[0] * p, img.height / 2 - cam0[1] * p)
def canvas(w, h): return Image.new('RGBA', (w, h), (0, 0, 0, 0))
def stepped(x): return math.floor(clamp(x) * 4) / 4          # 4-step fade, pixel-faithful

def fade_img(img, a):
    if a >= 1: return img
    if a <= 0: return None
    arr = np.array(img); h, w = arr.shape[:2]
    th = np.tile(BAYER4, (h // 4 + 1, w // 4 + 1))[:h, :w]; arr[th > a, 3] = 0
    return Image.fromarray(arr)

def tag(label, sub=None):
    fg, dim, bg, edge = PAL.MATERIALS['shirt_white'][2], PAL.MATERIALS['metal'][3], PAL.MATERIALS['night_sky'][1], PAL.MATERIALS['gold'][3]
    t1 = text_img(label, fg); w = t1.width + 10
    t2 = text_img(sub, dim) if sub else None
    if t2: w = max(w, t2.width + 10)
    h = 20 + (16 if t2 else 0)
    im = Image.new('RGBA', (w, h), tuple(bg) + (235,)); d = ImageDraw.Draw(im); d.rectangle((0, 0, 1, h - 1), fill=tuple(edge))
    im.alpha_composite(t1, (6, 2))
    if t2: im.alpha_composite(t2, (6, 17))
    return im

def badge(label, mat):
    t = text_img(label, (255, 255, 255), shadow=None); im = Image.new('RGBA', (t.width + 12, 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, 19), radius=4, fill=tuple(PAL.MATERIALS[mat][2]) + (255,), outline=(255, 255, 255, 255))
    im.alpha_composite(t, (6, 1)); return im

@functools.lru_cache(maxsize=64)
def _set(key):
    import json
    return kits.build(json.loads(key))

def get_set(show, name):
    import json
    spec = show['sets'][name]; scene.state['rim'] = spec.get('rim')
    scene.state['light'] = spec.get('key_light')
    kit = {k: v for k, v in spec.items() if k not in ('rim', 'key_light')}
    st = _set(json.dumps(kit, sort_keys=True))
    scene.state['lamp'] = getattr(st, 'lamp', None)
    return st

_chars = {}
FIG = 2.0   # figure scale shared by every template: about 100 px tall in the 480x270 frame, the v3 Foundation size

def figure(show, who, pose, s=FIG, blink=False):
    """A cast member's frame. Honours the episode mood and the check stage's 'hide characters' switch."""
    spec = show['cast'][who]
    import json
    key = (PAL.ACTIVE, who, s, json.dumps(spec, sort_keys=True))
    if key not in _chars: _chars[key] = Character(spec, s=s)
    img, anchor = _chars[key].frame(pose, blink=blink)
    img = PAL.apply_mood(img, scene.state.get('mood', 'day'))
    rim = scene.state.get('rim')
    if rim:   # rim light: the lit edge of the silhouette picks up the set's key light (v3 used this in dark rooms)
        img = np.array(img); m = img[..., 3] > 0
        edge = m & ~np.roll(m, -1, axis=1); edge[int(img.shape[0] * 0.8):] = False
        img[edge, :3] = PAL.MATERIALS[rim][-1]
    im = Image.fromarray(np.ascontiguousarray(img))
    if scene.state.get('hide_chars'):
        blankim = Image.new('RGBA', im.size, (0, 0, 0, 0)); bb = im.getbbox()
        if bb: blankim.putpixel((bb[0], bb[1]), (0, 0, 0, 1)); blankim.putpixel((bb[2] - 1, bb[3] - 1), (0, 0, 0, 1))
        im = blankim
    return im, anchor

def put(cv, img_anchor, x, ground_y, flip=False):
    img, (ax, ay) = img_anchor
    if flip: img = img.transpose(Image.FLIP_LEFT_RIGHT); ax = img.width - ax
    lamp = scene.state.get('lamp'); hidden = scene.state.get('hide_chars')
    light = scene.state.get('light')
    if lamp and not light:   # a set lamp lights the figure's side that faces it
        light = ('#%02x%02x%02x' % tuple(int(v) for v in kits.col(lamp['mat'], -1)),
                 'right' if lamp['x'] > x + 6 else 'left' if lamp['x'] < x - 6 else 'top', 0.22)
    if light and not hidden:
        from pbs.library.doll_compat import lit
        img = lit(img, light)
    if lamp and not hidden: cast_shadow(cv, x, ground_y, lamp, img.getbbox())
    cv.alpha_composite(img, (int(round(x - ax)), int(round(ground_y - ay))))

def cast_shadow(cv, x, ground_y, lamp, bbox=None):
    """A figure's shadow on the floor, thrown away from the set's lamp: a dithered dark wedge (pixel-faithful)."""
    dx = x - lamp['x']; reach = max(10.0, min(56.0, abs(dx) * 0.45 + 12)); d = 1 if dx >= 0 else -1
    w, h = cv.size; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    u = (xx - x) * d; half = 6 + u * 0.12
    cov = np.clip(1 - np.abs(yy - ground_y - 1) / 2.6, 0, 1) * np.clip(1 - u / reach, 0, 1) * (u > -7) * (np.abs(yy - ground_y - 1) < half)
    m = cov * 0.75 > np.tile(BAYER4, (h // 4 + 1, w // 4 + 1))[:h, :w]
    a = np.array(cv); free = m & (a[..., 3] == 0)
    a[free, :3] = kits.col('deep_shadow', 0); a[free, 3] = 255
    cv.paste(Image.fromarray(a))

def pose_for(f, t):
    """A figure's pose at time t: idle, walk, or a gesture that starts at f['at'] and takes 0.5 s."""
    kind = f.get('pose', 'idle'); tt = step12(t)
    if kind == 'idle': return idle_pose(tt)
    if kind == 'walk': return walk_pose(int(tt * 12 / 1.5) % 8)
    if kind == 'talk': return gesture_pose('talk', 1.0, tt)
    return gesture_pose(kind, (tt - f.get('at', 0.3)) / 0.5, tt)

def camera(set_, move, t, dur, focus=None, zoom=1.0):
    cx, cy = focus if focus else set_.cam0
    k = ease_io(lin(t, 0, dur))
    if move == 'push': return (cx, cy, zoom * (1.0 + 0.12 * k))
    if move == 'pull': return (cx, cy, zoom * (1.12 - 0.12 * k))
    if move == 'pan_left': return (cx + 40 - 80 * k, cy, zoom * 1.05)
    if move == 'pan_right': return (cx - 40 + 80 * k, cy, zoom * 1.05)
    return (cx, cy, zoom)

def _ground_index(set_):
    """Index of the layer the cast stands on (parallax 1.0); layers after it are foreground (parallax over 1)."""
    return max(i for i, (_, p) in enumerate(set_.layers) if p <= 1.0)

def layers(set_, act=None):
    out = [lay(img, p, set_.cam0) for img, p in set_.layers]
    if act is not None: out.insert(_ground_index(set_) + 1, lay(act, 1.0, set_.cam0))   # cast in front of the ground, behind foreground
    return out

def action_layer(set_):
    img, _ = set_.layers[_ground_index(set_)]; return canvas(img.width, img.height)

def ui_tag(p, t):
    if not p.get('tag'): return []
    a = stepped(lin(t, 0.1, 0.4)); im = fade_img(tag(p['tag'], p.get('sub')), a)
    return [(im, 10, 10)] if im else []

GRADE = {'day': dict(gain=(1.0, 1.0, 1.0), lift=(0, 0, 0), bloom=0.35), 'dusk': dict(gain=(1.04, 0.96, 0.98), lift=(6, 0, 4), bloom=0.5),
         'night': dict(gain=(0.95, 0.97, 1.05), lift=(0, 0, 8), bloom=0.7), 'dawn': dict(gain=(1.03, 0.98, 0.96), lift=(4, 2, 0), bloom=0.45)}

def finish(shot, set_spec, **kw):
    scene.state['rim'] = None
    scene.state['light'] = None
    scene.state['lamp'] = None
    g = GRADE.get(set_spec.get('time', 'day'), GRADE['day'])
    return dict(shot, **{k: v for k, v in g.items() if k not in shot}, **kw)

# ------------------------------------------------------------------ templates
def worm(t, w, mat_body, mat_mouth, rise=1.0):
    """A sandworm breaking the surface: segmented arc rising with t (0..1), mouth open at the top."""
    im = canvas(w, 300); d = ImageDraw.Draw(im); k = ease_out(clamp(rise))
    body, mouth = PAL.MATERIALS[mat_body], PAL.MATERIALS[mat_mouth]
    n = 26; top = 250 - 170 * k
    for i in range(n):
        u = i / (n - 1); x = w * 0.5 + 60 * math.sin(u * 2.2 - 0.4); y = 250 - (250 - top) * math.sin(u * math.pi / 2)
        r = 26 - 8 * u
        d.ellipse((x - r, y - r, x + r, y + r), fill=tuple(body[2]))
        d.arc((x - r, y - r, x + r, y + r), 190, 300, fill=tuple(body[4]))            # lit rim
        d.arc((x - r, y - r, x + r, y + r), 20, 140, fill=tuple(body[0]))             # shadow rim
        if i % 2: d.arc((x - r + 2, y - r + 2, x + r - 2, y + r - 2), 200, 330, fill=tuple(body[3]))   # ring plates
    hx, hy = w * 0.5 + 60 * math.sin(2.2 - 0.4), top
    d.ellipse((hx - 18, hy - 16, hx + 18, hy + 16), fill=tuple(mouth[1])); d.ellipse((hx - 11, hy - 9, hx + 11, hy + 9), fill=tuple(mouth[0]))
    for a in range(0, 360, 30):
        tx, ty = hx + 13 * math.cos(math.radians(a)), hy + 11 * math.sin(math.radians(a)); d.point((tx, ty), fill=tuple(PAL.MATERIALS['shirt_white'][-1]))
    if 0 < k < 1:                                    # sand pouring off as it rises
        rr = __import__('random').Random(int(t * 12))
        for _ in range(60):
            px = w * 0.5 + rr.uniform(-60, 90); py = rr.uniform(top, 250)
            d.point((px, py), fill=tuple(PAL.MATERIALS['sand_dune' if 'sand_dune' in PAL.MATERIALS else 'sand'][4]))
    return im

def establish(t, dur, p, show):
    st = get_set(show, p['set'])
    lay_ = layers(st)
    if p.get('worm'):
        wp = p['worm']; rise = lin(t, wp.get('at', 0.4), wp.get('at', 0.4) + wp.get('rise', 1.2))
        img = worm(t, 400, wp.get('body', 'stone'), wp.get('mouth', 'robe_red'), rise)
        par = wp.get('parallax', 0.6); wl = (img, par, img.width / 2 - st.cam0[0] * par + wp.get('x', 0), img.height / 2 - st.cam0[1] * par)
        lay_.insert(_ground_index(st), wl)
    cam = camera(st, p.get('move', 'push'), t, dur, p.get('focus'), p.get('zoom', 1.0))
    if p.get('worm') and p['worm'].get('shake', True):
        k = lin(t, p['worm'].get('at', 0.4), p['worm'].get('at', 0.4) + 0.5)
        if 0 < k < 1: cam = (cam[0] + 2 * math.sin(t * 60), cam[1] + 1.5 * math.sin(t * 47), cam[2])   # 1-2 px rumble
    return finish(dict(layers=lay_, cam=cam, ui=ui_tag(p, t)), show['sets'][p['set']])

def walk(t, dur, p, show):
    st = get_set(show, p['set']); act = action_layer(st)
    x0, x1 = p['from'], p['to']; flip = x1 < x0
    u = ease_out(lin(t, 0, dur * p.get('walk_part', 1.0)))
    x = x0 + (x1 - x0) * u
    walking = u < 1
    pose = walk_pose(int(step12(t) * 12 / 1.5) % 8) if walking else idle_pose(step12(t))
    if p.get('carry'): pose['carry'] = True
    for o in p.get('others', []): put(act, figure(show, o['who'], pose_for(o, t)), o['x'], st.ground, o.get('flip', False))
    put(act, figure(show, p['who'], pose), x, st.ground, flip)
    cx, cy = st.cam0
    cam = (cx + (x - cx) * 0.75, cy, p.get('zoom', 1.1)) if p.get('move', 'follow') == 'follow' else camera(st, p['move'], t, dur)
    return finish(dict(layers=layers(st, act), cam=cam, ui=ui_tag(p, t)), show['sets'][p['set']])

def stand(t, dur, p, show):
    st = get_set(show, p['set']); act = action_layer(st)
    for f in p['figures']:
        put(act, figure(show, f['who'], pose_for(f, t), s=FIG * f.get('scale', 1.0), blink=0 < (t - f.get('blink', 1.3)) < 0.08), f['x'], st.ground, f.get('flip', False))
    focus = p.get('focus'); focus = (focus, st.cam0[1]) if isinstance(focus, (int, float)) else focus
    return finish(dict(layers=layers(st, act), cam=camera(st, p.get('move', 'push'), t, dur, focus, p.get('zoom', 1.0)), ui=ui_tag(p, t)), show['sets'][p['set']])

def talk(t, dur, p, show):
    figs = [dict(who=p['a'], x=p.get('ax', st_x(p, -40)), flip=False), dict(who=p['b'], x=p.get('bx', st_x(p, 40)), flip=True)]
    for f, side in zip(figs, 'ab'):
        speaking = any(a <= t < b and s == side for a, b, s in p.get('who_talks', [[0, dur, 'a']]))
        f['pose'] = 'talk' if speaking else 'idle'
    return stand(t, dur, dict(p, figures=figs), show)

def st_x(p, dx): return p.get('center', 320) + dx

def closeup(t, dur, p, show):
    """Head-and-shoulders closeup, front view (the v3 emperor closeup): the cast member drawn by the front rig in the
    same costume, eyes on the upper third, shoulders running off the frame, a rim light on the lit side."""
    from pbs.library import rig
    st = get_set(show, p['set'])
    who = p['who']; key = f'_front_{who}'
    rig.register_front(key, show['cast'][who])
    tt = step12(t)
    im, _ = rig.front_char(key, scale=p.get('scale', 4.0), breath=math.sin(tt * 2) * 1.0, blink=0 < (t - p.get('blink', 1.0)) < 0.08)
    im = PAL.apply_mood(np.asarray(im), scene.state.get('mood', 'day'))
    a = np.array(im); m = a[..., 3] > 0
    if p.get('rim', True):                                   # rim light down the lit edge of the silhouette
        edge = m & ~np.roll(m, -2, axis=1); top_part = np.arange(a.shape[0])[:, None] < a.shape[0] * 0.6
        a[edge & top_part, :3] = PAL.MATERIALS[p.get('rim_mat', 'shirt_white')][-1]
    if scene.state.get('hide_chars'): a[..., 3] = 0
    img = Image.fromarray(PAL.enforce(a))
    if scene.state.get('light'):
        from pbs.library.doll_compat import lit
        img = lit(img, scene.state['light'])
    bb = img.getbbox() or (0, 0, img.width, img.height)
    k = ease_io(lin(t, 0, dur))
    x = p.get('x', st.cam0[0]); cy = st.cam0[1]
    top = 60
    bust = img.crop((bb[0], bb[1], bb[2], min(bb[3], bb[1] + 300 - top)))
    act = action_layer(st).copy()
    act.alpha_composite(bust, (int(round(x - bust.width / 2)), int(top)))
    zoom = p.get('zoom', 1.7) + 0.06 * k                       # framed on the head and shoulders, slow push in
    return finish(dict(layers=layers(st, act), cam=(x, top + 64 - 4 * k, zoom), ui=ui_tag(p, t)), show['sets'][p['set']])

def _panel(side, t, show, w):
    st = get_set(show, side['set']); act = action_layer(st)
    for f in side['figures']:
        fig = figure(show, f['who'], pose_for(f, t), s=FIG * f.get('scale', 1.0))
        put(act, fig, f['x'], st.ground, f.get('flip', False))
    gi = _ground_index(st); frame = canvas(st.layers[gi][0].width, 300)
    def paste(img):
        if img.width >= frame.width: frame.alpha_composite(img.crop((0, 0, frame.width, 300)))
        else: frame.alpha_composite(img, (0, 0))
    for img, _ in st.layers[:gi + 1]: paste(img)
    frame.alpha_composite(act)
    for img, _ in st.layers[gi + 1:]: paste(img)
    cx = side.get('focus', st.cam0[0]); y0 = min(st.ground - 200, 300 - 270)
    return frame.crop((int(cx - w / 2), y0, int(cx + w / 2), y0 + 270))

def versus(t, dur, p, show):
    half = W // 2
    left, right = _panel(p['left'], t, show, half - 2), _panel(p['right'], t, show, half - 2)
    out = canvas(W, H); out.alpha_composite(left, (0, 0)); out.alpha_composite(right, (half + 2, 0))
    d = ImageDraw.Draw(out); d.rectangle((half - 2, 0, half + 1, H), fill=tuple(PAL.MATERIALS['gold'][3]) + (255,))
    ui = []
    a = stepped(lin(t, 0.1, 0.4))
    if a > 0:
        ui.append((fade_img(badge(p['left']['label'], p['left'].get('badge', 'car_cream')), a), 10, 10))
        ui.append((fade_img(badge(p['right']['label'], p['right'].get('badge', 'robe_blue')), a), half + 12, 10))
    hl = p.get('highlight')
    if hl and t > hl.get('at', 1.0):
        k = stepped(lin(t, hl['at'], hl['at'] + 0.3)); lab = fade_img(tag(hl['label'], hl.get('sub')), k)
        if lab: ui.append((lab, half + 12 + hl.get('dx', 0), 214))
    bg = (out, 1.0, out.width / 2 - 240, out.height / 2 - 135)
    return dict(layers=[bg], cam=(240, 135, 1.0), ui=ui, gain=(1, 1, 1), lift=(0, 0, 0), bloom=0.35)

def title(t, dur, p, show):
    st = get_set(show, p.get('set', 'title'))
    ui = []
    a = stepped(lin(t, 0.15, 0.6)); tx = text_img(p['text'], tuple(PAL.MATERIALS['shirt_white'][3]), scale=2)
    if a > 0: ui.append((fade_img(tx, a), (W - tx.width) // 2, 92))
    if p.get('sub'):
        s2 = text_img(p['sub'], tuple(PAL.MATERIALS['metal'][3])); a2 = stepped(lin(t, 0.5, 0.9))
        if a2 > 0: ui.append((fade_img(s2, a2), (W - s2.width) // 2, 138))
    bx = None
    for i, (label, mat) in enumerate(p.get('badges', [])):
        b = badge(label, mat); a3 = stepped(lin(t, 0.9 + 0.2 * i, 1.2 + 0.2 * i))
        if bx is None: bx = (W - sum(badge(l, m).width + 10 for l, m in p['badges'])) // 2
        if a3 > 0: ui.append((fade_img(b, a3), bx, 170))
        bx += b.width + 10
    fo = clamp((t - (dur - 0.6)) / 0.6) if p.get('fade_out') else 0
    return finish(dict(layers=layers(st), cam=camera(st, p.get('move', 'pull'), t, dur), ui=ui, fade_out=fo), show['sets'][p.get('set', 'title')])

# ------------------------------------------------------------------ hands on props
HIP_UP = 17.7   # idle hip height above the ground line, in figure units (character.py: legs + foot)

def reach_to(pose, fig_x, ground_y, point, s=FIG, flip=False, which='near'):
    """Put a figure's hand on a world point (a lid edge, a handle) with the rig's two-bone IK (from Codex's lid reveal).
    The point is in set coordinates; the rig takes it in its own units from the hip, facing right."""
    wx, wy = point; d = -1 if flip else 1
    pose = dict(pose); pose[f'{which}_reach'] = (d * (wx - fig_x) / s, (wy - (ground_y - HIP_UP * s)) / s)
    return pose

def _crate(w, h, mat, band):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    c = lambda m, k: tuple(kits.col(m, k))
    d.rectangle((0, 0, w - 1, h - 1), fill=c(mat, 1))
    for y in range(2, h - 2, 8): d.rectangle((2, y, w - 3, y + 6), fill=c(mat, 2)); d.line((2, y, w - 3, y), fill=c(mat, 3))
    for x in (5, w - 10): d.rectangle((x, 0, x + 4, h - 1), fill=c(band, 1)); d.rectangle((x + 1, 2, x + 3, 3), fill=c(band, 3))
    d.rectangle((0, h - 2, w - 1, h - 1), fill=c(mat, 0))
    return im

def _lid(w, open_k, mat, band, inside, glow_mat):
    """The lid seen edge-on when shut, turning to show its inside face as it opens (open_k 0..1)."""
    face = int(round(open_k * (w * 0.42))); h = 4 + face
    im = Image.new('RGBA', (w + 4, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    c = lambda m, k: tuple(kits.col(m, k))
    d.rectangle((0, h - 4, w + 3, h - 1), fill=c(mat, 1)); d.line((0, h - 4, w + 3, h - 4), fill=c(mat, 3))
    if face > 3:
        d.rectangle((2, 0, w + 1, h - 4), fill=c(mat, 0)); d.rectangle((4, 2, w - 1, h - 6), fill=c(glow_mat, 0))
        if inside == 'plan':
            cx, cy, r = (w + 4) // 2, (h - 4) // 2, max(2, (h - 10) // 2)
            d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=c(glow_mat, -1))
            d.ellipse((cx - r // 2, cy - r // 2, cx + r // 2, cy + r // 2), outline=c(glow_mat, -2))
            d.line((8, cy, cx - r - 3, cy), fill=c(glow_mat, -2)); d.line((cx + r + 3, cy, w - 4, cy), fill=c(glow_mat, -2))
        elif inside:
            t = text_img(inside, tuple(kits.col(glow_mat, -1)), shadow=None)
            if t.height < h - 6: im.alpha_composite(t, (max(2, (w + 4 - t.width) // 2), max(2, (h - 4 - t.height) // 2)))
    return im

def handle(t, dur, p, show):
    """A figure opens a prop and the open state lasts: reaches for the lid, lifts and turns it so its inside shows,
    lets go. The hand stays on the lid edge the whole lift (reach_to). params: set, who, x, flip, prop {x, w, h, mat,
    band, inside ('plan' | text), glow}, at (when the hand arrives), lift (seconds), others [stand figures], move, tag."""
    st = get_set(show, p['set']); act = action_layer(st); g = st.ground
    pr = dict(dict(w=60, h=44, mat='wood', band='metal', inside='plan', glow='screen'), **p.get('prop', {}))
    px = pr.get('x', p['x'] + (-40 if p.get('flip') else 40)); w, h = pr['w'], pr['h']
    at, lift = p.get('at', 0.9), p.get('lift', 1.1); tt = step12(t)
    k_up = ease_io(lin(tt, at, at + lift * 0.55)); k_open = ease_io(lin(tt, at + lift * 0.35, at + lift))
    near = px - w // 2 + 6 if px > p['x'] else px + w // 2 - 6       # lid edge on the figure's side
    for f in p.get('others', []):
        put(act, figure(show, f['who'], pose_for(f, t), s=FIG * f.get('scale', 1.0)), f['x'], g, f.get('flip', False))
    lid = _lid(w, k_open, pr['mat'], pr['band'], pr['inside'], pr['glow'])
    lid_y = g - h - int(round(k_up * h * 0.55)) - lid.height + 4
    act.alpha_composite(_crate(w, h, pr['mat'], pr['band']), (int(px - w // 2), g - h))
    if lid_y + lid.height < g - h:                       # the lid rides up on two stays from the crate's rim
        d = ImageDraw.Draw(act); sc = tuple(kits.col(pr['band'], 2))
        for sx in (px - w // 2 + 3, px + w // 2 - 4): d.line((sx, g - h, sx, lid_y + lid.height - 2), fill=sc, width=2)
    act.alpha_composite(lid, (int(px - w // 2 - 2), int(lid_y)))
    hold_from, hold_to = at - 0.45, at + lift + 0.35
    pose = idle_pose(tt)
    if hold_from <= tt <= hold_to + 0.4:
        target = (near, lid_y + lid.height - 2)
        if tt < at: target = (p['x'] + (near - p['x']) * ease_io(lin(tt, hold_from, at)), g - h * 0.6 + (target[1] - g + h * 0.6) * ease_io(lin(tt, hold_from, at)))
        if tt > hold_to: target = (near + (p['x'] - near) * ease_io(lin(tt, hold_to, hold_to + 0.4)), target[1] + 30 * ease_io(lin(tt, hold_to, hold_to + 0.4)))
        pose = reach_to(pose, p['x'], g, target, FIG, p.get('flip', False))
        pose['lean'] = 6 * k_up * (1 - lin(tt, hold_to, hold_to + 0.4))
    put(act, figure(show, p['who'], pose, blink=0 < (t - p.get('blink', 2.6)) < 0.08), p['x'], g, p.get('flip', False))
    focus = p.get('focus', (p['x'] + px) / 2); focus = (focus, st.cam0[1]) if isinstance(focus, (int, float)) else focus
    return finish(dict(layers=layers(st, act), cam=camera(st, p.get('move', 'push'), t, dur, focus, p.get('zoom', 1.0)), ui=ui_tag(p, t)), show['sets'][p['set']])

TEMPLATES = {'establish': establish, 'walk': walk, 'stand': stand, 'talk': talk, 'closeup': closeup, 'versus': versus, 'title': title, 'handle': handle}

def make(shot, show):
    fn = TEMPLATES[shot['template']]; params = shot.get('params', {})
    def run(t, dur): return fn(t, dur, params, show)
    return run
