# Master palette and material ramps.
# Every pixel of every asset comes from MASTER (checked by enforce/check). Materials are ramps of master colours,
# darkest first; the shader picks a step, so shading can never leave the palette.
#
# MASTER = "Resurrect 64" by Kerrie Lake plus four deep shadows from "Apollo" by AdamCYounis, from the Lospec palette list (lospec.com/palette-list/resurrect-64).
# Chosen because it is laid out as hue-shifted ramps (shadows lean purple, lights lean warm), has six skin
# ramps from deep to pale, and has full ramps for every material we use. Its Lospec page states no licence;
# we credit the maker here and in the README.
import numpy as np

def _hex(h): return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

RESURRECT_64 = [_hex(h) for h in (
    '2e222f 3e3546 625565 966c6c ab947a 694f62 7f708a 9babb2 c7dcd0 ffffff 6e2727 b33831 ea4f36 f57d4a ae2334 e83b3b '
    'fb6b1d f79617 f9c22b 7a3045 9e4539 cd683d e6904e fbb954 4c3e24 676633 a2a947 d5e04b fbff86 165a4c 239063 1ebc73 '
    '91db69 cddf6c 313638 374e4a 547e64 92a984 b2ba90 0b5e65 0b8a8f 0eaf9b 30e1b9 8ff8e2 323353 484a77 4d65b4 4d9be6 '
    '8fd3ff 45293f 6b3e75 905ea9 a884f3 eaaded 753c54 a24b6f cf657f ed8099 831c5d c32454 f04f78 f68181 fca790 fdcbb0').split()]
# Resurrect 64's darkest colour is a mid purple-black (luma 37), so night scenes had no true deep shadow.
# Four blue-blacks from "Apollo" by AdamCYounis (also on Lospec) add that depth without changing any ramp.
APOLLO_DEEP = [_hex(h) for h in ('090a14', '10141f', '151d28', '202e37')]
MASTER = RESURRECT_64 + APOLLO_DEEP

# Compared before choosing (all from the Lospec palette list, makers credited):
COMPARED = {
    'Resurrect 64 (Kerrie Lake)': RESURRECT_64,
    'Apollo, 46 (AdamCYounis)': [_hex(h) for h in (
        '172038 253a5e 3c5e8b 4f8fba 73bed3 a4dddb 19332d 25562e 468232 75a743 a8ca58 d0da91 4d2b32 7a4841 ad7757 c09473 '
        'd7b594 e7d5b3 341c27 602c2c 884b2b be772b de9e41 e8c170 241527 411d31 752438 a53030 cf573c da863e 1e1d39 402751 '
        '7a367b a23e8c c65197 df84a5 090a14 10141f 151d28 202e37 394a50 577277 819796 a8b5b2 c7cfcc ebede9').split()],
    'Endesga 64 (ENDESGA)': [_hex(h) for h in (
        'ff0040 131313 1b1b1b 272727 3d3d3d 5d5d5d 858585 b4b4b4 ffffff c7cfdd 92a1b9 657392 424c6e 2a2f4e 1a1932 0e071b '
        '1c121c 391f21 5d2c28 8a4836 bf6f4a e69c69 f6ca9f f9e6cf edab50 e07438 c64524 8e251d ff5000 ed7614 ffa214 ffc825 '
        'ffeb57 d3fc7e 99e65f 5ac54f 33984b 1e6f50 134c4c 0c2e44 00396d 0069aa 0098dc 00cdf9 0cf1ff 94fdff fdd2ed f389f5 '
        'db3ffd 7a09fa 3003d9 0c0293 03193f 3b1443 622461 93388f ca52c9 c85086 f68187 f5555d ea323c c42430 891e2b 571c27').split()],
    'AAP-64 (Adigun A. Polack)': [_hex(h) for h in (
        '060608 141013 3b1725 73172d b4202a df3e23 fa6a0a f9a31b ffd541 fffc40 d6f264 9cdb43 59c135 14a02e 1a7a3e 24523b '
        '122020 143464 285cc4 249fde 20d6c7 a6fcdb ffffff fef3c0 fad6b8 f5a097 e86a73 bc4a9b 793a80 403353 242234 221c1a '
        '322b28 71413b bb7547 dba463 f4d29c dae0ea b3b9d1 8b93af 6d758d 4a5462 333941 422433 5b3138 8e5252 ba756a e9b5a3 '
        'e3e6ff b9bffb 849be4 588dbe 477d85 23674e 328464 5daf8d 92dcba cdf7e2 e4d2aa c7b08b a08662 796755 5a4e44 423934').split()],
}

def R(*hs): return [_hex(h) for h in hs]
# Material ramps, darkest -> lightest, every colour a Resurrect 64 colour. Ramps start from a shared deep shadow
# where the material needs depth, so all shadows in a scene belong together.
MATERIALS = {
    'coat_slate': R('2e222f', '3e3546', '625565', '7f708a', '9babb2'),   # muted slate coat (calm against lit sets)
    'coat_tan': R('4c3e24', '694f62', '966c6c', 'ab947a', 'c7dcd0'),     # muted tan-mauve coat
    # skin, deep -> pale. Skins keep their own shadow steps (purple-reds), not the browns used by wood and hair,
    # so a face never shades into the clothes or the props next to it.
    'skin_1': R('151d28', '45293f', '6e2727', '7a3045', '9e4539'),
    'skin_2': R('2e222f', '6e2727', '7a3045', '9e4539', 'cd683d'),
    'skin_3': R('45293f', '7a3045', '9e4539', 'cd683d', 'e6904e'),
    'skin_4': R('753c54', '9e4539', 'cd683d', 'e6904e', 'fbb954'),
    'skin_5': R('753c54', 'a24b6f', 'cf657f', 'f68181', 'fca790', 'fdcbb0'),
    'skin_6': R('a24b6f', 'cf657f', 'ed8099', 'fca790', 'fdcbb0', 'ffffff'),
    # cloth (darkest steps differ by family so shadows of different materials do not merge)
    'robe_blue': R('090a14', '323353', '484a77', '4d65b4', '4d9be6', '8fd3ff'),
    'robe_purple': R('2e222f', '45293f', '6b3e75', '905ea9', 'a884f3', 'eaaded'),
    'robe_red': R('10141f', '6e2727', 'ae2334', 'e83b3b', 'f68181', 'fca790'),
    'robe_green': R('10141f', '165a4c', '239063', '1ebc73', '91db69', 'cddf6c'),
    'robe_ivory': R('625565', '7f708a', '9babb2', 'c7dcd0', 'ffffff'),
    'cloth_olive': R('151d28', '4c3e24', '676633', 'a2a947', 'd5e04b', 'fbff86'),
    # hair
    'hair_grey': R('3e3546', '625565', '7f708a', '9babb2', 'c7dcd0', 'ffffff'),
    'hair_white': R('7f708a', '9babb2', 'c7dcd0', 'ffffff'),
    'hair_dark': R('090a14', '151d28', '202e37', '3e3546', '625565'),
    'hair_brown': R('090a14', '2e222f', '4c3e24', '966c6c', 'ab947a'),
    'hair_blond': R('4c3e24', '9e4539', 'f79617', 'f9c22b', 'fbff86'),
    # materials
    'gold': R('4c3e24', '9e4539', 'f79617', 'f9c22b', 'fbff86', 'ffffff'),
    'wood': R('151d28', '4c3e24', '694f62', '966c6c', 'ab947a'),
    'stone': R('151d28', '2e222f', '3e3546', '625565', '966c6c', 'ab947a', 'c7dcd0'),
    'metal': R('202e37', '694f62', '7f708a', '9babb2', 'c7dcd0', 'ffffff'),
    'leaf': R('10141f', '165a4c', '239063', '1ebc73', '91db69', 'cddf6c'),
    'moss': R('202e37', '313638', '374e4a', '547e64', '92a984', 'b2ba90'),
    'holo': R('0b5e65', '0b8a8f', '0eaf9b', '30e1b9', '8ff8e2', 'ffffff'),
    'fire': R('6e2727', 'b33831', 'ea4f36', 'fb6b1d', 'f79617', 'f9c22b', 'fbff86'),
    'night_sky': R('090a14', '10141f', '151d28', '202e37', '323353', '484a77'),
    'deep_shadow': R('090a14', '10141f', '151d28', '2e222f'),
    'sand': R('4c3e24', '966c6c', 'ab947a', 'e6904e', 'fbb954', 'fdcbb0'),
    # everyday clothing (modern and grounded shows)
    'denim': R('090a14', '323353', '484a77', '4d65b4', '8fd3ff'),
    'suit_charcoal': R('090a14', '151d28', '202e37', '313638', '374e4a'),
    'suit_navy': R('090a14', '10141f', '323353', '484a77', '4d65b4'),
    'shirt_white': R('7f708a', '9babb2', 'c7dcd0', 'ffffff'),
    'tee_red': R('45293f', '6e2727', 'b33831', 'ea4f36', 'f57d4a'),
    'tee_green': R('202e37', '374e4a', '547e64', '92a984', 'b2ba90'),
    'jacket_brown': R('151d28', '4c3e24', '7a3045', '9e4539', 'cd683d'),
    'jacket_leather': R('090a14', '151d28', '2e222f', '45293f', '694f62'),
    'police_tan': R('4c3e24', '966c6c', 'ab947a', 'e6904e', 'fbb954'),
    'hair_black': R('090a14', '10141f', '151d28', '2e222f', '3e3546'),
    'hair_red': R('45293f', '6e2727', 'b33831', 'ea4f36', 'f57d4a'),
    # everyday places and things
    'concrete': R('202e37', '313638', '625565', '7f708a', '9babb2', 'c7dcd0'),
    'asphalt': R('090a14', '10141f', '151d28', '202e37', '313638'),
    'brick': R('2e222f', '45293f', '6e2727', '7a3045', '9e4539', 'cd683d'),
    'glass': R('202e37', '0b5e65', '0b8a8f', '4d9be6', '8fd3ff', 'ffffff'),
    'plastic_white': R('7f708a', '9babb2', 'c7dcd0', 'ffffff'),
    'screen': R('0b5e65', '0eaf9b', '30e1b9', '8ff8e2', 'ffffff'),
    'chrome': R('202e37', '313638', '7f708a', '9babb2', 'c7dcd0', 'ffffff'),
    'car_red': R('10141f', '6e2727', 'ae2334', 'e83b3b', 'f68181'),
    'car_black': R('090a14', '10141f', '151d28', '202e37', '625565'),
    'car_cream': R('966c6c', 'ab947a', 'e6904e', 'fbb954', 'fdcbb0'),
    'grass': R('10141f', '165a4c', '239063', '1ebc73', '91db69'),
    'field_dry': R('4c3e24', '676633', 'a2a947', 'd5e04b', 'fbff86'),
    'sky_day': R('4d65b4', '4d9be6', '8fd3ff', 'c7dcd0'),
    'neon_pink': R('831c5d', 'c32454', 'f04f78', 'ed8099', 'fdcbb0'),
}

_M = np.array(MASTER, np.int32)

def nearest(rgb):
    d = ((_M - np.array(rgb, np.int32)) ** 2).sum(1); return tuple(int(v) for v in _M[int(d.argmin())])

def enforce(rgba):
    """Snap every opaque pixel to its nearest master colour (use on anything drawn outside the ramps)."""
    a = np.asarray(rgba).copy(); m = a[..., 3] > 0
    px = a[m][:, :3].astype(np.int32)
    d = ((px[:, None, :] - _M[None]) ** 2).sum(-1)
    a[m, :3] = _M[d.argmin(1)]; return a

def off_palette(rgba):
    """How many opaque pixels are not master colours (the check fails if this is above 0)."""
    a = np.asarray(rgba); m = a[..., 3] > 0
    keys = set(map(tuple, _M.tolist()))
    return int(sum(1 for p in a[m][:, :3].tolist() if tuple(p) not in keys))

# Lighting moods are palette swaps (each master colour -> another master colour), the classic way games
# change time of day without leaving the palette.
MOODS = {'day': (1.0, 1.0, 1.0, 0), 'dawn': (1.04, 0.97, 0.93, 6), 'dusk': (0.98, 0.86, 0.94, -8),
         'night': (0.55, 0.62, 0.95, -18), 'fire': (1.08, 0.94, 0.8, 0), 'holo': (0.6, 1.05, 1.05, 0)}

def mood_map(mood):
    r, g, b, lift = MOODS[mood]
    out = {}
    for c in MASTER:
        t = (min(255, max(0, c[0] * r + lift)), min(255, max(0, c[1] * g + lift)), min(255, max(0, c[2] * b + lift)))
        out[c] = nearest(t)
    return out

def apply_mood(rgba, mood):
    if mood == 'day': return np.asarray(rgba)
    mp = mood_map(mood); a = np.asarray(rgba).copy(); m = a[..., 3] > 0
    px = a[m][:, :3]
    a[m, :3] = np.array([mp.get(tuple(int(v) for v in p), tuple(p)) for p in px], np.uint8)
    return a

def stats(pal):
    import colorsys
    hsv = [colorsys.rgb_to_hsv(*(v / 255 for v in c)) for c in pal]
    lum = [0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2] for c in pal]
    skin = sum(1 for (h, s, v) in hsv if 0.0 <= h <= 0.11 and 0.2 <= s <= 0.75 and 0.35 <= v <= 1.0)
    fam = len({int(h * 12) for (h, s, v) in hsv if s > 0.25})
    darks = sum(1 for l in lum if l < 60)
    return dict(colours=len(pal), hue_families=fam, skin_like=skin, darks=darks,
                darkest=round(min(lum)), lightest=round(max(lum)))

# ------------------------------------------------------------------ switching palettes per show
ACTIVE = 'live'
_LIVE_MASTER = tuple(MASTER)
_LIVE_MATERIALS = {name: tuple(ramp) for name, ramp in MATERIALS.items()}

def use_palette(name, extra_materials=None):
    """Make a named palette the master for this process (a show pack picks it). Every material ramp is moved to its
    nearest colours in the new palette, skins are replaced by that palette's own skin ramps, and a show's own
    materials (hex lists) are added after checking that every colour is in the palette."""
    global MASTER, _M, ACTIVE
    if name in (None, 'live'): name, pal, skins = 'live', _LIVE_MASTER, {}
    elif name == 'candidate':
        from pbs.engine import palette_candidate as C
        pal, skins = list(C.CANDIDATE), C.SKINS
    else: raise SystemExit(f'unknown palette {name!r}')
    MASTER = list(pal); _M = np.array(MASTER, np.int32); ACTIVE = name
    MATERIALS.clear()
    for k, r in _LIVE_MATERIALS.items():
        if name == 'live': MATERIALS[k] = list(r); continue
        if k in skins: MATERIALS[k] = [tuple(c) for c in skins[k]]; continue
        out = []
        for c in r:
            n = nearest(c)
            if not out or out[-1] != n: out.append(n)
        while len(out) < 3: out.append(out[-1])
        MATERIALS[k] = out
    keys = set(map(tuple, _M.tolist()))
    for k, hexes in (extra_materials or {}).items():
        r = [_hex(h) for h in hexes]
        bad = [h for h, c in zip(hexes, r) if c not in keys]
        if bad: raise SystemExit(f'material {k!r} uses colours outside the {name} palette: {bad}')
        MATERIALS[k] = r

_LUT = {}
def snap(img):
    """Fast snap of a whole RGBA image to the active master palette (5-bit lookup table, built once per palette).
    Lets sets drawn with hex colours follow a palette switch without being redrawn."""
    key = (ACTIVE, len(MASTER))
    if key not in _LUT:
        g = (np.arange(32) * 8 + 4).astype(np.int32)
        cube = np.stack(np.meshgrid(g, g, g, indexing='ij'), -1).reshape(-1, 3)
        idx = np.empty(len(cube), np.int64)
        for i in range(0, len(cube), 4096):
            d = ((cube[i:i + 4096, None, :] - _M[None]) ** 2).sum(-1); idx[i:i + 4096] = d.argmin(1)
        _LUT[key] = _M[idx].astype(np.uint8).reshape(32, 32, 32, 3)
    a = np.array(img); m = a[..., 3] > 0; q = (a[..., :3] >> 3).astype(np.int64)
    out = _LUT[key][q[..., 0], q[..., 1], q[..., 2]]
    # Preserve exact palette pixels, including close colours that share a 5-bit bin.
    packed = (a[..., 0].astype(np.int32) << 16) | (a[..., 1].astype(np.int32) << 8) | a[..., 2]
    legal = np.array([(r << 16) | (g << 8) | b for r, g, b in MASTER], dtype=np.int32)
    change = m & ~np.isin(packed, legal)
    a[change, :3] = out[change]
    return a
