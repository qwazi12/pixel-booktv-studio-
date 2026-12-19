"""Layer 5, light. No colour lives here: it only says which ramp each pixel reads from and nudges tone."""
import numpy as np

from cel.core import Light, ellipse_mask, poly_mask

LAMP = (268, 46)


def build(sc):
    W, H = sc.w, sc.h
    lt = Light(W, H)
    yy, xx = np.mgrid[0:H, 0:W]
    checker = (xx + yy) % 2 == 0
    fg = sc.layers["foreground"].covered()
    ch = sc.layers["character"].covered()

    # cold: night coming through the open door, across the floor
    cold = poly_mask(W, H, [(30, 140), (76, 140), (168, H), (14, H)])
    fringe = poly_mask(W, H, [(76, 140), (84, 140), (182, H), (168, H)])
    cold |= fringe & checker
    cold |= poly_mask(W, H, [(75, 38), (79, 37), (79, 140), (75, 139)])       # edge of the door leaf
    # cold rim: any character pixel whose neighbour toward the door is empty
    left_open = ch & ~np.roll(ch, 1, axis=1)
    cold |= left_open & (xx < 226)
    # cold kiss along the tops of the foreground freight
    top_open = fg & ~np.roll(fg, 1, axis=0)
    cold |= top_open & (xx < 120)
    lt.ramp[cold] = 2

    # warm: the shade cuts the light off above a curve, as a lamp does on a wall; below it the light is a round pool that
    # fades in two stepped, dithered bands, so no straight edge is drawn anywhere
    lx, ly = LAMP
    dist = np.hypot((xx - lx) * 0.9, (yy - ly) * 1.05)
    below = (yy - ly) > (xx - lx) ** 2 / 150.0 - 2
    soft = (yy - ly) > (xx - lx) ** 2 / 150.0 - 8
    coarse = (xx % 2 == 0) & (yy % 2 == 0)
    warm = below & (dist < 118)
    warm |= soft & ~below & (dist < 112) & checker                  # feathered shade line
    solid = ch | sc.layers["midground"].covered()
    warm |= below & (dist >= 118) & (dist < 126) & solid            # props and figure: a clean edge
    warm |= below & (dist >= 118) & (dist < 134) & checker & ~solid # floor and wall: half strength
    warm |= below & (dist >= 134) & (dist < 148) & coarse & ~solid  # last trace
    lt.ramp[warm] = 1
    far = warm & ((dist > 84) | ((dist > 72) & checker & ~solid))
    lt.shift[far] -= 1
    near = warm & (dist < 30) & ~solid                               # glow on the wall behind the shade
    lt.shift[near | (warm & (dist < 38) & checker & ~solid)] += 1
    # the lamp cannot reach under the desk slab
    under = (yy >= 124) & (yy <= 128) & (xx >= 244) & (xx <= 350)
    lt.shift[under] -= 1
    # the worker blocks it: a shadow thrown back along the floor toward the door
    cast = poly_mask(W, H, [(202, 181), (226, 181), (214, 190), (150, 200), (128, 196), (150, 188)])
    lt.ramp[cast & ~ch] = 0
    lt.shift[cast & ~ch] = -1
    # desk throws one too
    dcast = poly_mask(W, H, [(244, 177), (350, 177), (372, 184), (246, 184)])
    lt.shift[dcast & ~sc.layers["midground"].covered() & ~ch] -= 1
    # hot pool on the desk top where the slip is
    lt.shift[ellipse_mask(W, H, 276, 114, 30, 5) & warm & (yy >= 110) & (yy <= 118)] += 1
    # the side of the worker turned from the lamp: a band inside the back silhouette stays unlit
    back = np.zeros_like(ch)
    for y in range(H):
        n = 0
        for x in range(W):
            n = n + 1 if ch[y, x] else 0
            back[y, x] = ch[y, x] and 1 < n <= (5 if y < 134 else 3)
    lt.ramp[back & (xx < 232)] = 0
    lt.ramp[left_open & (xx < 226)] = 2
    # room corners fall off
    lt.shift[(lt.ramp == 0) & ((yy < 14) | (xx > 372))] -= 1

    # foreground is nearer than either light: keep it dark except the rim placed above
    lt.ramp[fg & ~(top_open & (xx < 120))] = 0
    lt.shift[fg] = 0
    return lt
