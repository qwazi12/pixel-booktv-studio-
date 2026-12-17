# Drop-in replacement for the v2 side-view character calls (side_char, walk_pose, idle_pose), backed by the
# v3 paper doll. An episode switches engines by importing these instead of pbs.library.rig's.
import math
from PIL import Image
import numpy as np
from pbs.library.doll import SPECS
from pbs.library.character import Character, walk_pose as _walk, idle_pose as _idle   # one shared character design
from pbs.library import scene
from pbs.engine import palette as PAL

V2_HEIGHT, DOLL_HEIGHT = 92, 56     # v2 figures at s=1 were about 92 px tall; the doll canvas is 56 at s=1
_dolls, _frames = {}, {}

def walk_pose(phase, carry=False, stride=1.0):
    f = int(phase * 8) % 8                       # 8-frame cycle, stepped (animation on twos)
    p = _walk(f, stride=stride); p['carry'] = carry; p['_key'] = ('walk', f, carry); return p

def idle_pose(t, breath=1.0):
    p = _idle(t, breath); p['breath'] = round(p['breath'] * 2) / 2     # breath in half-pixel steps
    p['_key'] = ('idle', p['breath']); return p

def side_char(name, pose, s=1.0, blink=False, carry=False, crate_light=0.0, light=None):
    """light: (hex colour, 'left'|'right'|'top', strength) = the scene's key light falling on the figure."""
    k = round(s * V2_HEIGHT / DOLL_HEIGHT, 3)
    cast = scene.state.get('cast', {})
    if cast and name not in cast:
        raise SystemExit(f'character {name!r} has no entry in the episode cast')
    spec = {**SPECS.get(name, {}), **cast.get(name, {})}
    if (name, k) not in _dolls: _dolls[(name, k)] = Character(spec, s=k)
    mood = scene.state.get('mood', 'day')
    pose = dict(pose)
    if 'uaf' in pose:   # v2 shot code drives the near arm with uaf/elf (upper arm forward, elbow): map onto the shared rig
        pose['near_arm'] = (pose.pop('uaf'), pose.pop('elf', 16))
    extra = tuple(sorted((kk, tuple(v) if isinstance(v, (list, tuple)) else round(v, 1)) for kk, v in pose.items()
                         if kk in ('near_arm', 'far_arm', 'near_reach', 'far_reach', 'lean')))
    key = (name, k, pose.get('_key'), extra, blink, mood)
    if key not in _frames:
        pose = dict(pose); pose['carry'] = pose.get('carry', False) or carry
        img, anchor = _dolls[(name, k)].frame(pose, blink=blink)
        _frames[key] = (Image.fromarray(np.ascontiguousarray(PAL.apply_mood(img, mood))), anchor)
    img, anchor = _frames[key]
    return (lit(img, light), anchor) if light else (img, anchor)

def lit(img, light):
    """Scene light on a figure: the side facing the light is tinted toward it and its edge picks up a rim."""
    col, side, st = light
    c = np.array([int(col[i:i + 2], 16) for i in (1, 3, 5)], np.float32)
    a = np.array(img).astype(np.float32); m = a[..., 3] > 0
    h, w = m.shape
    if side == 'top': edge = m & ~np.roll(m, 1, axis=0); ramp = np.clip(1 - np.arange(h) / (h * 0.7), 0, 1)[:, None].repeat(w, 1)
    else:
        sh = -1 if side == 'right' else 1
        edge = m & ~np.roll(m, sh, axis=1)
        xs = np.arange(w) / max(1, w - 1); ramp = (xs if side == 'right' else 1 - xs)[None, :].repeat(h, 0)
    tint = (ramp * st)[..., None]
    a[..., :3] = np.where(m[..., None], a[..., :3] * (1 - tint) + c * tint, a[..., :3])
    e2 = edge & (ramp > 0.3)
    a[e2, :3] = a[e2, :3] * 0.3 + c * 0.7
    out = PAL.enforce(np.clip(a, 0, 255).astype(np.uint8))
    return Image.fromarray(out)
