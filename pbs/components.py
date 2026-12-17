# Component tests for the v3 engine. Each component is built alone, checked by an automatic QA pass,
# and laid out on a sheet next to the v2 method so the difference is visible.
import sys, math, colorsys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from pbs.engine import pix2
from pbs.engine.pix2 import Canvas, shade, ramp, rotsprite, naive_rot

OUT = 'out/components'
F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 22)
FS = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 17)
BG = (28, 26, 36)

# ---------------------------------------------------------------- QA pass (the "zoom in and clean up" step, automated)
def qa(rgba):
    a = np.asarray(rgba).astype(np.int32)
    solid = a[..., 3] > 0
    key = (a[..., 0] << 16) | (a[..., 1] << 8) | a[..., 2]
    key = np.where(solid, key, -1)
    H, W = key.shape
    P = np.pad(key, 1, constant_values=-2)
    nb = [P[:-2, 1:-1], P[2:, 1:-1], P[1:-1, :-2], P[1:-1, 2:]]
    orphans = int((solid & np.all([n != key for n in nb], 0)).sum())
    colours = len(np.unique(key[solid]))
    # outline gaps: transparent pixel with solid pixels on two opposite sides (a hole in the silhouette)
    S = np.pad(solid, 1)
    gaps = int((~solid & ((S[:-2, 1:-1] & S[2:, 1:-1]) | (S[1:-1, :-2] & S[1:-1, 2:]))).sum())
    # doubled corners: 2x2 block of one outline colour (Lospec: lines should be one pixel wide)
    dark = solid & (a[..., :3].sum(-1) < 120)
    dbl = int((dark[:-1, :-1] & dark[1:, :-1] & dark[:-1, 1:] & dark[1:, 1:]).sum())
    return dict(orphans=orphans, colours=colours, gaps=gaps, doubled=dbl, off_palette=PAL.off_palette(rgba))

def qa_text(q): return f"stray px {q['orphans']} · colours {q['colours']} · holes {q['gaps']} · thick lines {q['doubled']} · off-palette {q['off_palette']}"

def big(img, s):
    img = img if isinstance(img, Image.Image) else Image.fromarray(img)
    return img.resize((img.width * s, img.height * s), Image.NEAREST)

def on_bg(rgba, bg=(54, 58, 74)):
    im = Image.new('RGBA', rgba.size, bg + (255,)); im.alpha_composite(rgba); return im

def sheet(panels, title, path, cols=None):
    """panels: list of (image, caption lines)."""
    cols = cols or len(panels)
    rows = math.ceil(len(panels) / cols)
    tw = max(FS.getlength(l) for p in panels for l in (p[1] if isinstance(p[1], list) else [p[1]]))
    cw = int(max(max(p[0].width for p in panels), tw)) + 40; ch = max(p[0].height for p in panels) + 110
    S = Image.new('RGB', (cw * cols, ch * rows + 60), BG); d = ImageDraw.Draw(S)
    d.text((20, 16), title, font=F, fill=(235, 230, 220))
    for i, (im, cap) in enumerate(panels):
        x, y = (i % cols) * cw + 20, (i // cols) * ch + 60
        S.paste(im.convert('RGB'), (x, y))
        for j, line in enumerate(cap if isinstance(cap, list) else [cap]):
            d.text((x, y + im.height + 8 + j * 22), line, font=FS, fill=(205, 200, 190) if j == 0 else (150, 160, 175))
    S.save(path); return S

# ================================================================ C1 palette
MATS = {  # material base colours: one master set every asset draws from
    'skin': '#c8875a', 'robe_blue': '#3c5aa0', 'gold': '#d2a032', 'stone': '#8c8478', 'wood': '#8a5a32',
    'leaf': '#4f8a3c', 'metal': '#7890a0', 'hair_grey': '#a8a4a0', 'red': '#b4323c',
}
def straight_ramp(base, n=6):  # the v2 way: same hue, only brightness scaled
    r, g, b = pix2.hexc(base)
    return [tuple(int(c * (0.28 + 0.9 * i / (n - 1))) if True else 0 for c in (r, g, b)) for i in range(n)]

def swatches(cols, sw=18, per_row=16):
    rows = math.ceil(len(cols) / per_row)
    im = Image.new('RGB', (per_row * sw, rows * sw), BG); d = ImageDraw.Draw(im)
    for i, c in enumerate(cols):
        x, y = (i % per_row) * sw, (i // per_row) * sw; d.rectangle((x, y, x + sw - 2, y + sw - 2), fill=tuple(c))
    return im

def c1():
    old = [c for r in OLD_RAMPS.values() for c in r]
    po = PAL.stats(old); pn = PAL.stats(PAL.MASTER)
    panels = [(big(swatches(old, 16, 6 * 2), 1).resize((12 * 22, math.ceil(len(old) / 12) * 22), Image.NEAREST),
               [f'Before: {len(old)} colours made by our code', f"{po['hue_families']} hue families, 1 skin ramp, darkest luma {po['darkest']}"]),
              (swatches(PAL.MASTER, 22, 16), [f'After: Resurrect 64 + 4 Apollo deep shadows = {len(PAL.MASTER)} colours',
               f"{pn['hue_families']} hue families, 6 skin ramps, darkest luma {pn['darkest']}"])]
    for name, pal in PAL.COMPARED.items():
        st = PAL.stats(pal)
        panels.append((swatches(pal, 22, 16), [f'Compared: {name}',
                       f"{st['colours']} colours · darkest luma {st['darkest']} · {st['darks']} darks · {st['skin_like']} skin-like"]))
    sheet(panels, 'C1 · Palette: before, after, and the palettes compared', f'{OUT}/C1_palette.png', cols=2)
    # material ramps
    names = list(PAL.MATERIALS); sw = 22
    im = Image.new('RGB', (190 + 7 * sw, len(names) * (sw + 4) + 10), BG); d = ImageDraw.Draw(im)
    for k, n in enumerate(names):
        y = 5 + k * (sw + 4); d.text((4, y + 2), n, font=FS, fill=(200, 200, 200))
        for i, c in enumerate(PAL.MATERIALS[n]): d.rectangle((190 + i * sw, y, 190 + i * sw + sw - 2, y + sw - 2), fill=c)
    return sheet([(im, [f'{len(names)} materials, each a ramp of palette colours (dark to light)',
                        'six skin tones, cloth, hair, metal, stone, wood, foliage, holo, fire, night'])],
                 'C1b · Material ramps', f'{OUT}/C1b_materials.png')

RAMPS = {i + 1: ramp(b) for i, b in enumerate(MATS.values())}
MID = {name: i + 1 for i, name in enumerate(MATS)}
from pbs.engine import palette as PAL
OLD_RAMPS = RAMPS                       # the 54-colour generated ramps (kept for the comparison sheet)
OLD_TO_NEW = {'skin': 'skin_4', 'robe_blue': 'robe_blue', 'gold': 'gold', 'stone': 'stone', 'wood': 'wood', 'leaf': 'leaf',
              'metal': 'metal', 'hair_grey': 'hair_grey', 'red': 'robe_red'}
MID = {name: i + 1 for i, name in enumerate(PAL.MATERIALS)}
for old, new in OLD_TO_NEW.items(): MID[old] = MID[new]
RAMPS = {i + 1: r for i, r in enumerate(PAL.MATERIALS.values())}
RAMPS_FLAT = {MID[o]: straight_ramp(MATS[o]) for o in OLD_TO_NEW}   # the v2 way, for the baseline panel

# ================================================================ C2 head (3/4 view, scholar with grey beard)
def head_canvas(ss=4):
    c = Canvas(40, 44, ss)
    sk, hr, rb = MID['skin'], MID['hair_grey'], MID['robe_blue']
    c.poly([(8, 40), (32, 40), (30, 33), (10, 33)], rb, shape='cyl')          # collar / shoulders
    c.capsule((20, 28), (20, 34), 9, sk, shape='cyl')                          # neck
    c.ell(29.5, 21, 2.6, 3.6, sk)                                              # ear (behind, drawn first)
    c.ell(19, 18, 11, 12.5, sk)                                                # skull / face
    c.poly([(10, 22), (12, 31), (17, 36), (23, 35), (27, 29), (26, 23), (20, 25), (14, 24)], hr)   # beard
    c.poly([(8, 13), (10, 7), (16, 4.5), (24, 5), (29, 9), (31, 15), (28, 12), (22, 10), (16, 11), (11, 14)], hr)  # hair
    c.poly([(9, 18), (6.5, 21.5), (9, 23)], sk)                                # nose (3/4 view, points left)
    return c

def eyes(img, dark=(46, 34, 47), clean=False, snap=True):
    a = pix2.cleanup(img) if clean else img.copy()
    for (x, y) in ((12, 17), (19, 17)):                                        # eyes: 1x2 dark + brow
        a[y:y + 2, x, :3] = dark; a[y:y + 2, x, 3] = 255
        a[y - 2, x - 1:x + 2, :3] = (127, 112, 138); a[y - 2, x - 1:x + 2, 3] = 255
    a[27, 13:17, :3] = (122, 48, 69)                                           # mouth line inside beard
    return PAL.enforce(a) if snap else a

def flat_v2(mat, part):
    """Baseline like v2: flat fill per material, one darker band on the lower-right edge, black outline."""
    H, W = mat.shape; out = np.zeros((H, W, 4), np.uint8)
    for m in np.unique(mat):
        if m == 0: continue
        rp = RAMPS_FLAT[int(m)]; mm = mat == m
        out[mm, :3] = rp[3]; out[mm, 3] = 255
        er = mm & ~np.roll(mm, -2, 1) | mm & ~np.roll(mm, -2, 0)
        out[er, :3] = rp[1]
    solid = mat > 0; P = np.pad(solid, 1)
    ring = ~solid & (P[:-2, 1:-1] | P[2:, 1:-1] | P[1:-1, :-2] | P[1:-1, 2:])
    out[ring, :3] = (10, 10, 14); out[ring, 3] = 255
    return out

def c2():
    c1x = head_canvas(ss=1); m1, p1 = c1x.maps()
    base = eyes(flat_v2(m1, p1), snap=False)
    c4 = head_canvas(ss=4); m4, p4 = c4.maps()
    full = c4.full_masks()
    raw = shade(m4, p4, c4.shape, RAMPS, outline=None, interior_lines=False, spec=False, dither_min_area=10 ** 9, full=full)
    new = eyes(shade(m4, p4, c4.shape, RAMPS, dither_min_area=10 ** 9, full=full), clean=True)
    panels = []
    for im, cap in ((base, 'v2 method: flat fill, edge band, black line'),
                    (eyes(raw), 'Step 1: form light only'),
                    (new, 'Step 2: + coloured outline, inner lines, clean-up')):
        q = qa(im); rgba = Image.fromarray(im)
        panels.append((big(on_bg(rgba), 8), [cap, qa_text(q)]))
    return sheet(panels, 'C2 · Head, built in steps (shown 8x, real size 40x44)', f'{OUT}/C2_head.png')

# ================================================================ C3 hand turning (authored once, rotated by code)
HAND = """
....oooo....
...oSSSSo...
..oSsSsSso..
..oSsSsSso..
.oSSsSsSsSo.
oSSSSSSSSSo.
oSsSSSSSSSo.
oSSssSSSSo..
.oSSSSSSSo..
..ooSSSSo...
....oSSo....
....oSSo....
....oooo....
"""
def hand_idx():
    rows = [r for r in HAND.strip().split()]
    m = {'.': 0, 'o': 1, 'S': 2, 's': 3}
    return np.array([[m[ch] for ch in r] for r in rows], np.uint8)

def idx_rgba(idx):
    sk = PAL.MATERIALS['skin_4']
    pal = {1: (46, 34, 47), 2: sk[3], 3: sk[2]}
    out = np.zeros(idx.shape + (4,), np.uint8)
    for k, c in pal.items(): out[idx == k, :3] = c; out[idx == k, 3] = 255
    return out

def pad_to(img, w, h):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); im.paste(img, ((w - img.width) // 2, (h - img.height) // 2)); return im

def c3():
    idx = hand_idx(); angles = [0, 20, 35, 50, 70]
    rows = []
    for name, fn in (('Plain rotate', naive_rot), ('RotSprite rotate', rotsprite)):
        tiles = [pad_to(Image.fromarray(idx_rgba(fn(idx, a) if a else idx)), 20, 20) for a in angles]
        strip = Image.new('RGBA', (20 * len(tiles), 20), (54, 58, 74, 255))
        for i, t in enumerate(tiles): strip.alpha_composite(t, (i * 20, 0))
        qs = [qa(np.asarray(t)) for t in tiles]
        rows.append((big(strip, 8), [name + ': 0, 20, 35, 50, 70 degrees',
                                     f"broken outline holes {sum(q['gaps'] for q in qs)} · stray px {sum(q['orphans'] for q in qs)}"]))
    return sheet(rows, 'C3 · One authored hand, turned by code (8x)', f'{OUT}/C3_hand.png', cols=1)

# ================================================================ C4 walk cycle, 8 frames (Slynyrd / Pixel Overload timing)
# Key poses from Slynyrd's walk tutorial: contact, down, passing, up; the second half swaps the legs.
# (thigh angle from vertical, + = forward; knee bend in degrees)
KEYS = [((24, 4), (-20, 14)),    # contact: front heel down, back toe pushing
        ((14, 16), (-24, 36)),   # down: front knee takes the weight, back foot lifts
        ((2, 6), (8, 62)),       # passing: support leg straight, swing foot tucked
        ((-12, 4), (26, 28))]    # up: push off the toe, swing leg reaches
def walk_pose(f, stride=1.0, arm_swing=1.0):
    a, b = KEYS[f % 4]
    if f >= 4: a, b = b, a
    a = (a[0] * stride, a[1]); b = (b[0] * stride, b[1])
    return dict(legs=(a, b), arms=(-a[0] * 0.9 * arm_swing, -b[0] * 0.9 * arm_swing))

def joint(x, y, ang1, ang2, l1, l2):
    a1 = math.radians(ang1); a2 = math.radians(ang1 - ang2)
    kx, ky = x + math.sin(a1) * l1, y + math.cos(a1) * l1
    return (kx, ky), (kx + math.sin(a2) * l2, ky + math.cos(a2) * l2)

def walker(f, ss=4, ground=47, **kw):
    p = walk_pose(f, **kw)
    rb, sk, hr, wd, gd = MID['robe_blue'], MID['skin'], MID['hair_grey'], MID['wood'], MID['gold']
    hipx, L1, L2 = 15, 8.5, 8.5
    (lA, kA), (lB, kB) = p['legs']
    # simple ground contact: drop the body until the lowest foot touches the ground (no floating, natural bob)
    feet = [joint(hipx, 0, l, k, L1, L2)[1][1] for (l, k) in p['legs']]
    hy = ground - 1.5 - max(feet)
    c = Canvas(34, 50, ss)
    def leg(l, k, w):
        (kx, ky), (fx, fy) = joint(hipx, hy, l, k, L1, L2)
        c.capsule((hipx, hy), (kx, ky), w, rb); c.capsule((kx, ky), (fx, fy), w * 0.85, rb)
        c.poly([(fx - 1.5, fy - 1.2), (fx + 3.8, fy - 0.6), (fx + 4.2, fy + 1.6), (fx - 1.8, fy + 1.6)], wd, shape='flat')
    def arm(sw, w):
        sx, sy = hipx + 1, hy - 13
        (ex, ey), (hx, hy2) = joint(sx, sy, sw, -14, 6, 5.5)
        c.capsule((sx, sy), (ex, ey), w, rb); c.capsule((ex, ey), (hx, hy2), w * 0.85, rb)
        c.ell(hx, hy2 + 0.5, 1.6, 1.6, sk)
    aA, aB = p['arms']
    leg(lB, kB, 3.6); arm(aB, 3.0)                                                  # far side first
    c.poly([(hipx - 5, hy - 16), (hipx + 5, hy - 16), (hipx + 6, hy + 2), (hipx - 5.5, hy + 2)], rb, shape='cyl')   # torso
    c.rect(hipx - 5, hy - 2, hipx + 5, hy - 1, gd, shape='flat')                    # belt
    hx0, hy0 = hipx + 1.5, hy - 21
    c.ell(hx0, hy0, 5.2, 5.6, sk)                                                    # head
    c.poly([(hx0 - 5.5, hy0 - 1), (hx0 - 4, hy0 - 5), (hx0 + 1, hy0 - 6.5), (hx0 + 5, hy0 - 4), (hx0 + 1, hy0 - 3), (hx0 - 2, hy0 + 1)], hr)
    c.poly([(hx0 + 1, hy0 + 1.5), (hx0 + 5.5, hy0 + 1.5), (hx0 + 4.5, hy0 + 6.5), (hx0 + 1, hy0 + 5.5)], hr)      # beard
    leg(lA, kA, 4.0); arm(aA, 3.3)                                                  # near side last
    m, pp = c.maps()
    img = shade(m, pp, c.shape, RAMPS, full=c.full_masks(), dither_min_area=10 ** 9, light=(0.35, -0.7, 0.62))
    img = pix2.cleanup(img)
    a = img.copy(); ey, ex = int(round(hy0 - 0.5)), int(round(hx0 + 2.5))
    a[ey, ex, :3] = (46, 34, 47)
    return PAL.enforce(a)

def c4():
    frames = [walker(f) for f in range(8)]
    strip = Image.new('RGBA', (34 * 8, 50), (54, 58, 74, 255))
    for i, fr in enumerate(frames): strip.alpha_composite(Image.fromarray(fr), (i * 34, 0))
    qs = [qa(f) for f in frames]
    # animated preview at 12 fps (Pixel Overload: animate on twos at 24 = 12 drawings a second)
    gif = [big(on_bg(Image.fromarray(f)), 6).convert('P', palette=Image.ADAPTIVE) for f in frames]
    gif[0].save(f'{OUT}/C4_walk.gif', save_all=True, append_images=gif[1:], duration=83, loop=0, disposal=2)
    return sheet([(big(strip, 5), ['8 frames: contact, down, pass, up, then the other leg',
                                   f"stray px {sum(q['orphans'] for q in qs)} · holes {sum(q['gaps'] for q in qs)} · colours {max(q['colours'] for q in qs)} max"])],
                 'C4 · Walk cycle from one pose formula (5x, 12 fps preview in the GIF)', f'{OUT}/C4_walk.png')

# ================================================================ C5 stone wall tile (must repeat with no seams)
def c5():
    # Shade a 3-tile-wide strip and keep the middle, so a brick cut by the tile edge keeps one volume (no seam).
    T = 32; c = Canvas(T * 3, T, 1); st = MID['stone']
    rows = [(0, 8, 0), (8, 16, 8), (16, 24, 3), (24, 32, 11)]
    for y0, y1, off in rows:
        x = -off
        while x < T:
            w = 12 if ((x + off) // 11) % 2 else 10
            x0, x1 = max(0, x + 1), min(T - 1, x + w - 1)
            if x1 >= x0: c.rect(x0, y0 + 1, x1, y1 - 1, st, shape='dome')
            x += w
        # make the strip periodic: copy the first tile's layout into tiles 2 and 3
    m, p = c.maps()
    m = np.tile(m[:, :T], (1, 3)); p = np.tile(p[:, :T], (1, 3))
    # parts cut by the edge get joined with their wrapped half: relabel so the same brick shares one id
    lab, _ = __import__('scipy.ndimage', fromlist=['label']).label(p > 0)
    img = shade(m, lab.astype(np.int32), {}, RAMPS, outline=None, interior_lines=False, dither_min_area=10 ** 9, ambient=0.28)
    img = img[:, T:2 * T]
    mm = m[:, T:2 * T] == 0
    img[mm, :3] = RAMPS[st][0]; img[mm, 3] = 255
    img = pix2.cleanup(img)
    tile = Image.fromarray(img)
    grid = Image.new('RGBA', (T * 3, T * 3))
    for i in range(3):
        for j in range(3): grid.paste(tile, (i * T, j * T))
    q = qa(img)
    return sheet([(big(tile, 8), ['One 32x32 tile', qa_text(q)]),
                  (big(grid, 3), ['Repeated 3x3: no seam at the tile edges', 'mortar = darkest step of the same ramp'])],
                 'C5 · Stone wall tile', f'{OUT}/C5_tile.png')

# ================================================================ C6 one light, three positions (torch moving round a column)
def c6():
    panels = []
    for name, pt in (('Torch left', (-4, 20, 22, 95)), ('Torch front', (16, 26, 30, 95)), ('Torch right', (36, 20, 22, 95))):
        c = Canvas(32, 56, 4); st, gd = MID['stone'], MID['gold']
        c.rect(4, 46, 27, 53, st, shape='flat'); c.rect(8, 8, 23, 46, st, shape='cyl'); c.rect(5, 3, 26, 9, st, shape='flat')
        c.ell(16, 28, 4, 4, gd)
        m, p = c.maps()
        img = shade(m, p, c.shape, RAMPS, point=pt, ambient=0.16, full=c.full_masks(), dither_min_area=10 ** 9)
        img = pix2.cleanup(img)
        bg = Image.new('RGBA', (48, 56), (24, 22, 34, 255)); bg.alpha_composite(Image.fromarray(img), (8, 0))
        d = ImageDraw.Draw(bg); tx = max(1, min(46, int(pt[0]) + 8)); d.ellipse((tx - 2, 18, tx + 2, 22), fill=(255, 214, 120, 255))
        panels.append((big(bg, 6), [name, qa_text(qa(img))]))
    return sheet(panels, 'C6 · Lighting pass: same column, light moved (6x)', f'{OUT}/C6_light.png')

def c7():
    c4_ = head_canvas(ss=4); m4, p4 = c4_.maps()
    base = eyes(shade(m4, p4, c4_.shape, RAMPS, dither_min_area=10 ** 9, full=c4_.full_masks()), clean=True)
    panels = []
    for mood in ('day', 'dawn', 'dusk', 'night', 'fire', 'holo'):
        im = PAL.apply_mood(base, mood)
        panels.append((big(on_bg(Image.fromarray(im), (32, 34, 48)), 5), [mood, f"off-palette {PAL.off_palette(im)}"]))
    return sheet(panels, 'C7 · Lighting moods as palette swaps (every colour stays in the palette)', f'{OUT}/C7_moods.png', cols=6)

def c8():
    from pbs.library.doll import SPECS
    from pbs.library.character import Character, walk_pose as dwalk
    rows, qs, gifs = [], [], []
    for name, carry in (('seldon', False), ('settler1', True), ('settler2', False)):
        d = Character(SPECS[name]); fr = []
        for f in range(8):
            p = dwalk(f); p['carry'] = carry; fr.append(d.frame(p)[0])
        strip = Image.new('RGBA', (d.W * 8, d.H), (54, 58, 74, 255))
        for i, f in enumerate(fr): strip.alpha_composite(Image.fromarray(f), (i * d.W, 0))
        qs += [qa(f) for f in fr]; rows.append(strip)
        if name == 'seldon':
            g = [big(on_bg(Image.fromarray(f)), 6).convert('P', palette=Image.ADAPTIVE) for f in fr]
            g[0].save(f'{OUT}/C8_doll_walk.gif', save_all=True, append_images=g[1:], duration=83, loop=0, disposal=2)
    S = Image.new('RGBA', (rows[0].width, sum(r.height for r in rows)), (54, 58, 74, 255)); y = 0
    for r in rows: S.alpha_composite(r, (0, y)); y += r.height
    tot = {k: sum(q[k] for q in qs) for k in ('orphans', 'gaps', 'off_palette')}
    return sheet([(big(S, 4), ['Paper doll: locked head, robe hem follows the feet, far limbs one step darker',
                               f"24 frames: stray px {tot['orphans']} (incl. eyes) · holes {tot['gaps']} · off-palette {tot['off_palette']}"])],
                 'C8 · Walk, rebuilt as a paper doll (4x, 12 fps preview in the GIF)', f'{OUT}/C8_doll_walk.png')

ALL = ['c1', 'c2', 'c3', 'c4', 'c5', 'c6', 'c7', 'c8']

def run(out, which=None):
    global OUT
    OUT = out; os.makedirs(OUT, exist_ok=True)
    for w in (which or ALL): globals()[w](); print('component', w, 'written to', OUT)
