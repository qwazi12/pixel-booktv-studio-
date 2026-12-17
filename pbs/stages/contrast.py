# Contrast check (rules 23-25): each character's skin, clothes and hair must differ in value, and every figure
# must stand out from what is behind it. Figures are found by rendering each sampled frame twice, with and without
# the characters, so it works for any shot without knowing where the figures are.
import numpy as np
from PIL import Image
from pbs.engine.contrast import figure_vs_background, ramp_mid, MIN_PART_GAP, MIN_FIGURE_GAP
from pbs.engine import palette as PAL

CHAR_FUNCS = ('side_char', 'front_char', 'front_walk')

def _hiding(shots):
    """Wrap the episode's character functions so they can be switched off."""
    state = {'hide': False}
    for name in CHAR_FUNCS:
        f = getattr(shots, name, None)
        if f is None or getattr(f, '_pbs_wrapped', False): continue
        def wrap(f=f):
            def g(*a, **k):
                img, anchor = f(*a, **k)
                if not state['hide']: return img, anchor
                blank = Image.new('RGBA', img.size, (0, 0, 0, 0)); bb = img.getbbox()
                if bb:   # keep the bounding box (shots use it to place figures) with two invisible pixels
                    blank.putpixel((bb[0], bb[1]), (0, 0, 0, 1)); blank.putpixel((bb[2] - 1, bb[3] - 1), (0, 0, 0, 1))
                return blank, anchor
            g._pbs_wrapped = True; return g
        setattr(shots, name, wrap())
    return state

def part_gaps(ep):
    out = []
    for name, c in ep.cfg.get('cast', {}).items():
        if c.get('engine', 'doll') != 'doll': continue
        cloth = 'top' if 'top' in c else 'robe'
        L = {k: ramp_mid(PAL.MATERIALS[c[k]]) for k in ('skin', 'hair')}; L['clothes'] = ramp_mid(PAL.MATERIALS[c[cloth]])
        for a, b in (('skin', 'clothes'), ('hair', 'clothes'), ('skin', 'hair')):
            g = abs(L[a] - L[b]); out.append((name, f'{a}/{b}', g, g >= MIN_PART_GAP))
    return out

def figure_gaps(ep, samples=(0.3, 0.7)):
    from pbs.stages import compose
    from pbs.library import scene
    if ep.templated():
        state = {}
        class _S(dict):
            def __setitem__(self, k, v): scene.state['hide_chars'] = v
        state = _S()
    else:
        shots = ep.module('shots'); state = _hiding(shots)
    compose.setup(ep); rows = []
    for (a, b, fn, args, mood), s in zip(compose.SHOTS, ep.cfg['shots']):
        gaps = []
        for q in s.get('contrast_at', samples):   # a shot may name when to measure (e.g. after a reveal)
            i = int((a + (b - a) * q) * compose.FPS)
            state['hide'] = False; w = compose.frame(i)
            state['hide'] = True; wo = compose.frame(i)
            state['hide'] = False
            g, n = figure_vs_background(w, wo)
            if g is not None: gaps.append(g)
        rows.append((s['id'], min(gaps) if gaps else None))
    return rows

def report(ep):
    ok = True
    pg = part_gaps(ep)
    for name, pair, g, good in pg:
        ok &= good
        print(f"  {'PASS' if good else 'FAIL'}  {name} {pair}: {g:.0f} L* apart (need {MIN_PART_GAP:.0f})")
    for sid, g in figure_gaps(ep):
        if g is None: print(f'  ----  {sid}: no characters'); continue
        good = g >= MIN_FIGURE_GAP; ok &= good
        print(f"  {'PASS' if good else 'FAIL'}  {sid}: figures {g:.0f} L* from the background (need {MIN_FIGURE_GAP:.0f})")
    return ok
