# Candidate master palette (v2), built from the references Boah chose. Not applied to renders until approved:
# palette.py stays the live palette. `python -m pbs palette` draws this candidate next to the live one.
#
# Sources and makers (all from the Lospec palette list unless noted; hex values from each palette's Lospec
# download file, or sampled from the Pixilart reference sheet Boah sent):
#   Apollo (46)        AdamCYounis           base for sets: muted ramps and deep blue-blacks
#   Fantasy 24 (24)    Gabriel C.            earthy browns, olive, teal and warm orange accents
#   Lospec500 (42)     Lospec community      broad accents for clothes and props
#   Resurrect 64 (64)  Kerrie Lake           saturated accents, kept where nothing calmer is close
#   SLSO8 (8)          Luis Miguel Maldonado limited mood set (dusk)
#   Oil 6 (6)          GrafxKid              limited mood set (soft night)
#   Pixilart palette sheet (skin tones, browns, metals), sent by Boah
import numpy as np
from pbs.engine.palette import _hex, RESURRECT_64, COMPARED

def H(s): return [_hex(h) for h in s.split()]

APOLLO = COMPARED['Apollo, 46 (AdamCYounis)']
FANTASY_24 = H('1f240a 39571c a58c27 efac28 efd8a1 ab5c1c 183f39 ef692f efb775 a56243 773421 724113 '
               '2a1d0d 392a1c 684c3c 927e6a 276468 ef3a0c 45230d 3c9f9c 9b1a0a 36170c 550f0a 300f0a')
LOSPEC_500 = H('10121c 2c1e31 6b2643 ac2847 ec273f 94493a de5d3a e98537 f3a833 4d3533 6e4c30 a26d3f ce9248 dab163 '
               'e8d282 f7f3b7 1e4044 006554 26854c 5ab552 9de64e 008b8b 62a477 a6cb96 d3eed3 3e3b65 3859b3 3388de '
               '36c5f4 6dead6 5e5b8c 8c78a5 b0a7b8 deceed 9a4d76 c878af cc99ff fa6e79 ffa2ac ffd1d5 f6e8e0 ffffff')
SLSO8 = H('0d2b45 203c56 544e68 8d697a d08159 ffaa5e ffd4a3 ffecd6')
OIL_6 = H('fbf5ef f2d3ab c69fa5 8b6d9c 494d7e 272744')

# Skin ramps, deep to pale, dark -> light. Each has its own red-brown shadow steps (not shared with wood or hair),
# built from the Pixilart skin, brown and metal-rose rows plus Fantasy 24's deep browns.
SKINS = {
    'skin_1': H('300f0a 45230d 633225 824131 a9543f'),
    'skin_2': H('36170c 513111 743a2c a86a26 cc812d'),
    'skin_3': H('45230d 633225 954a37 c58170 dfad75'),
    'skin_4': H('633225 954a37 be7461 e2b583 efd3b6'),
    'skin_5': H('824131 b7644f d09a8c e9c69e f3ddc7'),
    'skin_6': H('a35643 ca8c7d e6c7bf f3e1cd f7eadb'),
}
PIXILART_BROWNS = H('a67340 845b33 654627 ae8a66 876747 685037 e1d0b0 ceb380 b78f46 d69145 a86a26 794d1c '
                    '784818 5e3813 43290e b75b44 954a37 743a2c')
PIXILART_METALS = H('f7e87d ebcf0e c9b10c ad990a f5f5f5 d8d8d8 b2b2b2 9d9d9d e2c09a cd8f8d b65c5a')

def _lab(c):
    v = np.asarray(c, np.float64) / 255.0
    v = np.where(v <= 0.04045, v / 12.92, ((v + 0.055) / 1.055) ** 2.4)
    M = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    x, y, z = (M @ v.T).T.T / np.array([[0.9505], [1.0], [1.089]])
    f = lambda t: np.where(t > 0.008856, np.cbrt(t), 7.787 * t + 16 / 116)
    fx, fy, fz = f(x), f(y), f(z)
    return np.stack([116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz)], -1)

def merge(sources, min_de=8.0, protected=('Apollo', 'Skin ramps')):
    """Join palettes in priority order, dropping colours within min_de (CIE76) of one already kept.
    Protected sources are kept whole, so their ramps stay intact."""
    kept, origin = [], []
    for name, cols in sources:
        for c in cols:
            if tuple(c) in kept: continue
            if kept and name not in protected:
                d = np.sqrt(((_lab(np.array(kept)) - _lab(np.array([c]))) ** 2).sum(-1)).min()
                if d < min_de: continue
            kept.append(tuple(c)); origin.append(name)
    return kept, origin

SOURCES = [('Apollo', APOLLO), ('Skin ramps', [c for r in SKINS.values() for c in r]), ('Fantasy 24', FANTASY_24),
           ('Pixilart browns', PIXILART_BROWNS), ('Pixilart metals', PIXILART_METALS), ('Lospec500', LOSPEC_500),
           ('SLSO8', SLSO8), ('Oil 6', OIL_6)]
# Resurrect 64 is left out of the candidate: its saturated ramps were what made v3's robes loud on muted sets.
CANDIDATE, ORIGIN = merge(SOURCES)
SUBSETS = {'full': CANDIDATE, 'apollo_sets': APOLLO, 'slso8_dusk': SLSO8, 'oil6_night': OIL_6, 'fantasy24_earthy': FANTASY_24}
