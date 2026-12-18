# Palette review sheet: the live master palette next to the candidate, with skin ramps and a character lineup.
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from pbs.engine import palette as PAL
from pbs.engine import palette_candidate as CAND

F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 22)
FS = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 16)
BG = (28, 26, 36)

def swatches(cols, sw=20, per_row=24):
    rows = math.ceil(len(cols) / per_row); im = Image.new('RGB', (per_row * sw, rows * sw), BG); d = ImageDraw.Draw(im)
    for i, c in enumerate(cols):
        x, y = (i % per_row) * sw, (i // per_row) * sw; d.rectangle((x, y, x + sw - 2, y + sw - 2), fill=tuple(c))
    return im

def lineup(skins, master):
    """Same outfit, every skin ramp, drawn with the given master palette."""
    from pbs.library.character import Character, idle_pose
    old_master, old_M = PAL.MASTER, PAL._M
    PAL.MASTER = list(master); PAL._M = np.array(master, np.int32)
    try:
        ims = []
        for i, r in enumerate(skins):
            PAL.MATERIALS[f'_preview_skin_{i}'] = r
            ch = Character(dict(skin=f'_preview_skin_{i}', hair='hair_dark', hair_style='short', top='shirt_white',
                                top_kind='shirt', bottom='denim'), s=1.6)
            ims.append(Image.fromarray(ch.frame(idle_pose(0))[0]))
    finally:
        PAL.MASTER, PAL._M = old_master, old_M
    w = sum(i.width for i in ims); out = Image.new('RGBA', (w, ims[0].height), (60, 66, 80, 255)); x = 0
    for i in ims: out.alpha_composite(i, (x, 0)); x += i.width
    return out.resize((out.width * 3, out.height * 3), Image.NEAREST)

def run(out):
    cur_skins = [PAL.MATERIALS[f'skin_{i}'] for i in range(1, 7)]
    new_skins = list(CAND.SKINS.values())
    parts = [('Live palette: Resurrect 64 + 4 Apollo deep shadows', f'{len(PAL.MASTER)} colours', swatches(PAL.MASTER)),
             ('Candidate: Apollo base + new skin ramps + Fantasy 24, Lospec500, Pixilart browns and metals, SLSO8, Oil 6',
              f'{len(CAND.CANDIDATE)} colours; colours closer than 8 Delta-E to one already in are merged', swatches(CAND.CANDIDATE))]
    by_src = {}
    for c, o in zip(CAND.CANDIDATE, CAND.ORIGIN): by_src.setdefault(o, []).append(c)
    for o, cols in by_src.items(): parts.append((f'  from {o}', f'{len(cols)} colours', swatches(cols, 16, 30)))
    def ramps_img(rs):
        im = Image.new('RGB', (6 * 30, len(rs) * 30), BG); d = ImageDraw.Draw(im)
        for y, r in enumerate(rs):
            for x, c in enumerate(r): d.rectangle((x * 30, y * 30, x * 30 + 28, y * 30 + 28), fill=tuple(c))
        return im
    parts.append(('Skin ramps: live (left) and candidate (right), deep to pale', 'candidate skins have their own red-brown shadows', None))
    sk = Image.new('RGB', (420, 6 * 30), BG); sk.paste(ramps_img(cur_skins), (0, 0)); sk.paste(ramps_img(new_skins), (220, 0))
    parts.append(('', '', sk))
    parts.append(('Lineup with the live skins', '', lineup(cur_skins, PAL.MASTER)))
    parts.append(('Lineup with the candidate skins', '', lineup(new_skins, CAND.CANDIDATE + [c for r in PAL.MATERIALS.values() for c in r])))
    W = max((p[2].width if p[2] else 0) for p in parts) + 40
    Hh = sum((p[2].height if p[2] else 0) + (54 if p[0] else 6) for p in parts) + 30
    S = Image.new('RGB', (max(W, 1100), Hh), BG); d = ImageDraw.Draw(S); y = 16
    for title, sub, im in parts:
        if title: d.text((20, y), title, font=F if not title.startswith('  ') else FS, fill=(235, 230, 220)); d.text((20, y + 26), sub, font=FS, fill=(150, 160, 175)); y += 54
        if im: S.paste(im.convert('RGB'), (20, y)); y += im.height + 6
    S.save(out); print('  palette sheet', out)
