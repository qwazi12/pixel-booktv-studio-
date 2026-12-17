# Drop-in replacement for the v2 side-view character calls (side_char, walk_pose, idle_pose), backed by the
# v3 paper doll. An episode switches engines by importing these instead of pbs.library.rig's.
import math
from PIL import Image
import numpy as np
from pbs.library.doll import Doll, SPECS, walk_pose as _walk, idle_pose as _idle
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

def side_char(name, pose, s=1.0, blink=False, carry=False, crate_light=0.0):
    k = round(s * V2_HEIGHT / DOLL_HEIGHT, 3)
    cast = scene.state.get('cast', {})
    if cast and name not in cast:
        raise SystemExit(f'character {name!r} has no entry in the episode cast')
    spec = {**SPECS.get(name, {}), **cast.get(name, {})}
    if (name, k) not in _dolls: _dolls[(name, k)] = Doll(name, s=k, spec=spec)
    mood = scene.state.get('mood', 'day')
    key = (name, k, pose.get('_key'), blink, mood)
    if key not in _frames:
        pose = dict(pose); pose['carry'] = pose.get('carry', False) or carry
        img, anchor = _dolls[(name, k)].frame(pose, blink=blink)
        _frames[key] = (Image.fromarray(np.ascontiguousarray(PAL.apply_mood(img, mood))), anchor)
    return _frames[key]
